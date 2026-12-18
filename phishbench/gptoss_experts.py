"""Plain PyTorch expert layer and blockwise attention for gpt-oss on GPUs without bf16 hardware (T4); written for D10 (D069).

NOT USED for any result: it did not meet the agreement rules of D069 and D070, and D10 was dropped. Kept for the record.

The released MXFP4 weights stay packed on the GPU. Each expert is unpacked exactly (4-bit value times a power of two) to fp16 when it
is needed, so the weights are the same as in the reference kernel. The rest of the model runs in fp32. The formulas are those of
GptOssExperts in transformers 5.20.2.
"""

import json
from contextlib import nullcontext
from pathlib import Path

import torch
from torch import nn

FP4 = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, -0.0, -0.5, -1.0, -1.5, -2.0, -3.0, -4.0, -6.0)


def byte_table(device=None) -> torch.Tensor:
    """Two fp16 values (low nibble first) for every byte, stored as one int32."""
    v = torch.tensor(FP4, dtype=torch.float16)
    b = torch.arange(256)
    return torch.stack([v[b & 15], v[b >> 4]], dim=1).contiguous().view(torch.int32).reshape(256).to(device)


def unpack(blocks: torch.Tensor, scales: torch.Tensor, table: torch.Tensor) -> torch.Tensor:
    """blocks [rows, groups, 16] uint8 and scales [rows, groups] uint8 -> [rows, groups * 32] fp16."""
    w = table.index_select(0, blocks.reshape(-1).int()).view(torch.float16).reshape(*scales.shape, 32)
    s = torch.ldexp(torch.ones(scales.shape, device=scales.device), scales.int() - 127).to(torch.float16)
    return (w * s[..., None]).reshape(scales.shape[0], -1)


class FastExperts(nn.Module):
    """Mixture of experts of one layer: same routing, SwiGLU and weights as the reference."""

    def __init__(self, tensors: dict, alpha: float, limit: float, device):
        super().__init__()
        for k, t in tensors.items():      # gate_up_proj_* and down_proj_*: blocks, scales, bias
            self.register_buffer(k, t.to(device) if t.dtype == torch.uint8 else t.to(device, torch.float32), persistent=False)
        self.register_buffer("table", byte_table(device), persistent=False)
        self.alpha, self.limit = alpha, limit

    def forward(self, x: torch.Tensor, indices: torch.Tensor, weights: torch.Tensor) -> torch.Tensor:
        out, h = torch.zeros_like(x), x.to(torch.float16)
        order = torch.argsort(indices.reshape(-1), stable=True)
        counts = torch.bincount(indices.reshape(-1), minlength=self.gate_up_proj_blocks.shape[0]).tolist()
        k, start = indices.shape[1], 0
        for e, c in enumerate(counts):
            if not c:
                continue
            sel = order[start:start + c]
            start += c
            tok = sel // k
            gu = (h[tok] @ unpack(self.gate_up_proj_blocks[e], self.gate_up_proj_scales[e], self.table).T).float() + self.gate_up_proj_bias[e]
            gate, up = gu[:, ::2].clamp(max=self.limit), gu[:, 1::2].clamp(-self.limit, self.limit)
            g = (up + 1) * gate * torch.sigmoid(gate * self.alpha)
            y = (g.to(torch.float16) @ unpack(self.down_proj_blocks[e], self.down_proj_scales[e], self.table).T).float() + self.down_proj_bias[e]
            out.index_add_(0, tok, (y * weights.reshape(-1)[sel, None]).to(out.dtype))
        return out


def mlp_forward(self, hidden_states):
    shape = hidden_states.shape
    x = hidden_states.reshape(-1, shape[-1])
    top, idx = torch.topk(nn.functional.linear(x, self.router.weight, self.router.bias), self.router.top_k, dim=-1)
    w = torch.softmax(top.float(), dim=-1)
    # the model is split over two GPUs: the kernels of this layer must run with its own GPU as the current device
    with torch.cuda.device(x.device) if x.is_cuda else nullcontext():
        return self.experts(x, idx, w).reshape(shape), w


def blockwise_attention(module, query, key, value, attention_mask, scaling, dropout=0.0, block=2 ** 26, **kwargs):
    """eager_attention_forward of gpt-oss in transformers 5.20.2, computed for a block of query positions at a time (less memory)."""
    n = module.num_key_value_groups
    key, value = key.repeat_interleave(n, dim=1), value.repeat_interleave(n, dim=1)
    b, h, q, _ = query.shape
    step = max(1, block // (b * h * key.shape[2]))
    sinks, out = module.sinks.reshape(1, -1, 1, 1), []
    for i in range(0, q, step):
        a = torch.matmul(query[:, :, i:i + step], key.transpose(2, 3)) * scaling
        if attention_mask is not None:
            a = a + attention_mask[:, :, i:i + step]
        a = torch.cat([a, sinks.expand(b, -1, a.shape[2], -1)], dim=-1)
        a = torch.softmax(a - a.max(dim=-1, keepdim=True).values, dim=-1)
        out.append(torch.matmul(a[..., :-1].to(value.dtype), value))
    return torch.cat(out, dim=2).transpose(1, 2).contiguous(), None


def install(model, path) -> None:
    """Replace the expert layers of a loaded gpt-oss model by FastExperts with the weights of the same files.

    Attention uses the same formula in blocks, because the eager version does not fit two long emails in fp32 on a T4.
    """
    from types import MethodType

    from transformers.models.gpt_oss import modeling_gpt_oss

    assert model.config._attn_implementation == "eager"
    modeling_gpt_oss.eager_attention_forward = blockwise_attention

    from safetensors import safe_open

    wmap = json.loads((Path(path) / "model.safetensors.index.json").read_text(encoding="utf-8"))["weight_map"]
    for i, layer in enumerate(model.model.layers):
        mlp, pre = layer.mlp, f"model.layers.{i}.mlp.experts."
        device = mlp.router.weight.device
        limit, alpha = mlp.experts.limit, mlp.experts.alpha
        mlp.experts = None                # frees the packed copy of the reference kernel first
        t = {}
        for name in (n for n in wmap if n.startswith(pre)):
            with safe_open(Path(path) / wmap[name], framework="pt") as f:
                t[name[len(pre):]] = f.get_tensor(name)
        assert sorted(t) == ["down_proj_bias", "down_proj_blocks", "down_proj_scales", "gate_up_proj_bias", "gate_up_proj_blocks", "gate_up_proj_scales"]
        mlp.experts = FastExperts(t, alpha, limit, device)
        mlp.forward = MethodType(mlp_forward, mlp)
