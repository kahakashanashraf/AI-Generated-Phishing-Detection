"""D9: an instruction LLM fine-tuned for phishing detection with QLoRA (deviation 26, exploratory).

The model, the prompt and the score are those of the zero-shot judge D6: the score is the sigmoid of the difference between
the log-sum-exp first-token logits of "phishing" and of "legitimate". Training lowers the weighted binary cross-entropy of
that same score, so D6 and D9 differ only in the fine-tuning and in the shorter email window.

One process per GPU and seed:  python -m phishbench.llm_lora --dir DIR --seed S [--smoke]
DIR/task.json (private, temporary) holds the texts; the process writes out_s<S>.npz (scores) and hist_s<S>.json (no text).
torch, transformers, peft and bitsandbytes are imported lazily, so the pure helpers stay testable without them.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

from .transformer_train import head_tail


def token_batches(lengths, token_budget: int, max_batch: int) -> list[list[int]]:
    """Group indices by length so that (batch size) x (longest item) stays within token_budget."""
    order = [int(i) for i in np.argsort(lengths, kind="stable")]
    out, i = [], 0
    while i < len(order):
        j = i + 1
        while j < len(order) and j - i < max_batch and (j - i + 1) * lengths[order[j]] <= token_budget:
            j += 1
        out.append(order[i:j])
        i = j
    return out


def estimated_hours(train_s_per_token: float, score_s_per_token: float, train_tokens: int, val_tokens: int, score_tokens: int,
                    epochs: int, seeds: int, gpus: int) -> float:
    """Wall-clock estimate for all seeds when each GPU runs one seed at a time."""
    one = epochs * (train_tokens * train_s_per_token + val_tokens * score_s_per_token) + score_tokens * score_s_per_token
    return math.ceil(seeds / gpus) * one / 3600


def run(d: Path, seed: int, smoke: bool) -> None:
    import torch
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from sklearn.metrics import average_precision_score
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, get_linear_schedule_with_warmup

    from .models import balanced_weights

    task = json.loads((d / "task.json").read_text(encoding="utf-8"))
    cfg = task["config"]
    t0 = time.time()
    log = lambda *a: print(f"[s{seed} {time.time() - t0:7.0f}s]", *a, flush=True)
    torch.manual_seed(seed)
    np.random.seed(seed)
    tok = AutoTokenizer.from_pretrained(task["model_path"])
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    pad = tok.pad_token_id
    first = lambda w: tok(w, add_special_tokens=False)["input_ids"][0]
    ids_for = lambda w: sorted({first(w), first(" " + w), first(w.capitalize())})
    ph, lg = ids_for("phishing"), ids_for("legitimate")
    assert not set(ph) & set(lg), "label words share a first token"

    def encode(text: str) -> list[int]:
        body = tok(text, add_special_tokens=False)["input_ids"]
        body = tok.decode(head_tail(body, cfg["email_max_tokens"], cfg["email_max_tokens"] // 2))
        chat = tok.apply_chat_template([{"role": "user", "content": task["prompt"].format(email=body)}], add_generation_prompt=True, tokenize=False)
        return tok(chat, add_special_tokens=False)["input_ids"]

    train = [encode(t) for t in task["train"]]
    val = [encode(t) for t in task["val"]]
    score = [encode(t) for t in (task["score"][:64] if smoke else task["score"])]
    y, yv = np.asarray(task["y"]), np.asarray(task["yv"])
    all_score_tokens = sum(len(x) for x in score)

    model = AutoModelForCausalLM.from_pretrained(
        task["model_path"], device_map={"": 0}, dtype=torch.float16,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True,
                                               bnb_4bit_compute_dtype=torch.float16))
    model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True, gradient_checkpointing_kwargs={"use_reentrant": False})
    model = get_peft_model(model, LoraConfig(r=cfg["r"], lora_alpha=cfg["alpha"], lora_dropout=cfg["dropout"], bias="none",
                                             task_type="CAUSAL_LM", target_modules=cfg["target_modules"]))
    params = [p for p in model.parameters() if p.requires_grad]
    assert params and all(p.dtype == torch.float32 for p in params), "LoRA weights must be float32 for mixed-precision training"
    log("loaded; trainable parameters", sum(p.numel() for p in params))

    def z(batch):   # left padding: the last position is the first answer token
        L = max(len(x) for x in batch)
        ids = torch.full((len(batch), L), pad, dtype=torch.long)
        att = torch.zeros((len(batch), L), dtype=torch.long)
        for i, x in enumerate(batch):
            ids[i, L - len(x):] = torch.tensor(x)
            att[i, L - len(x):] = 1
        with torch.autocast("cuda", dtype=torch.float16):
            lo = model(input_ids=ids.cuda(), attention_mask=att.cuda(), use_cache=False, logits_to_keep=1).logits[:, -1, :]
        lo = lo.float()
        return torch.logsumexp(lo[:, ph], -1) - torch.logsumexp(lo[:, lg], -1)

    @torch.no_grad()
    def predict(enc):
        model.eval()
        out = np.zeros(len(enc))
        bs = token_batches([len(x) for x in enc], cfg["score_token_budget"], cfg["score_max_batch"])
        for k, b in enumerate(bs):
            out[b] = torch.sigmoid(z([enc[i] for i in b]).double()).cpu().numpy()
            if k and k % 200 == 0:
                log(f"  scored {k}/{len(bs)} batches")
        for i in np.flatnonzero(~np.isfinite(out)):   # fp16 overflow in a padded batch: that email alone
            out[i] = float(torch.sigmoid(z([enc[i]]).double())[0])
        assert np.isfinite(out).all(), "non-finite scores"
        return out

    sw = balanced_weights(y, None)
    sw = torch.tensor(sw / sw.mean(), dtype=torch.float32)
    yt = torch.tensor(y, dtype=torch.float32)
    n = 32 if smoke else len(train)
    epochs, batch, micro = (1 if smoke else cfg["epochs"]), cfg["batch"], cfg["micro_batch"]
    steps = math.ceil(n / batch)
    opt = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=cfg["weight_decay"])
    sched = get_linear_schedule_with_warmup(opt, int(cfg["warmup"] * steps * epochs), steps * epochs)
    scaler = torch.amp.GradScaler("cuda")
    rng = np.random.default_rng(seed)
    best, best_ap, hist, train_sec, train_tok = None, -1.0, [], 0.0, 0
    for ep in range(epochs):
        model.train()
        t1, tot, perm = time.time(), 0.0, rng.permutation(len(train))[:n]
        for s in range(steps):
            idx = perm[s * batch:(s + 1) * batch]
            opt.zero_grad(set_to_none=True)
            for m in range(0, len(idx), micro):
                part = idx[m:m + micro]
                loss = (torch.nn.functional.binary_cross_entropy_with_logits(z([train[i] for i in part]), yt[part].cuda(), reduction="none")
                        * sw[part].cuda()).sum() / len(idx)
                scaler.scale(loss).backward()
                tot += float(loss.detach())
                train_tok += sum(len(train[i]) for i in part)
            scaler.unscale_(opt)
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            scaler.step(opt)
            scaler.update()
            sched.step()
            if s and s % 20 == 0:
                log(f"  epoch {ep + 1} step {s}/{steps} mean loss {tot / (s + 1):.4f}")
        train_sec += time.time() - t1
        t2 = time.time()
        pv = predict(val)
        val_sec = time.time() - t2
        ap = float(average_precision_score(yv, pv))
        hist.append({"epoch": ep + 1, "train_loss": tot / steps, "val_ap": ap, "seconds": round(time.time() - t1, 1)})
        log(f"epoch {ep + 1}: loss {tot / steps:.4f} val AP {ap:.4f}")
        assert math.isfinite(tot), "training diverged"
        if ap > best_ap:
            best_ap, best = ap, {k: v.detach().cpu().clone() for k, v in model.named_parameters() if v.requires_grad}
    with torch.no_grad():
        for k, v in model.named_parameters():
            if k in best:
                v.copy_(best[k].to(v.device))
    pv = predict(val)
    assert abs(float(average_precision_score(yv, pv)) - best_ap) < 1e-9, "the restored epoch does not reproduce its validation result"
    np.savez(d / f"{'smoke' if smoke else 'out'}_s{seed}.npz", val=pv, score=predict(score))
    (d / f"{'smoke' if smoke else 'hist'}_s{seed}.json").write_text(json.dumps({
        "history": hist, "seconds": round(time.time() - t0, 1), "train_s_per_token": train_sec / max(1, train_tok),
        "score_s_per_token": val_sec / max(1, sum(len(x) for x in val)), "train_tokens": sum(len(x) for x in train),
        "val_tokens": sum(len(x) for x in val), "scored_tokens": all_score_tokens, "peak_gpu_gb": torch.cuda.max_memory_allocated() / 1e9}),
        encoding="utf-8")
    log("finished")


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser()
    ap_.add_argument("--dir", type=Path, required=True)
    ap_.add_argument("--seed", type=int, required=True)
    ap_.add_argument("--smoke", action="store_true")
    a = ap_.parse_args()
    run(a.dir, a.seed, a.smoke)
