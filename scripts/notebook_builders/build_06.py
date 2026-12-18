"""Builds notebooks/06_Zero_Shot_LLM_Judge.ipynb (D6: Granite-3.1-8B-Instruct, zero-shot, sealed scoring).

With the part name "gptoss" it builds the exploratory second judge D10, gpt-oss-20b (deviation 27).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import code, env_cell, header, md, params_cell, selftest_cell, write_notebook  # noqa: E402

OUT, COMMIT = Path(sys.argv[1]), sys.argv[2]
PART = sys.argv[3] if len(sys.argv) > 3 else "granite"
assert PART in ("granite", "gptoss")
PARAMS = {
    "REPO_URL": "https://github.com/kahakashanashraf/AI-Generated-Phishing-Detection.git",
    "CODE_COMMIT": COMMIT,
    "SEED": 2026,
    "EXPECTED_VERSIONS": {"sklearn": "1.6.1", "transformers": "5.20.2"},
    "JUDGE_REPO": "ibm-granite/granite-3.1-8b-instruct",
    "JUDGE_PROMPT": ("Classify the following email as phishing or legitimate. Phishing means it tries to trick the "
                     "recipient into revealing credentials, paying, opening a malicious link or attachment, or "
                     "otherwise acting against their interest. Answer with exactly one word: phishing or legitimate."
                     "\n\n{email}"),
    "LABEL_WORDS": {"phishing": "phishing", "legitimate": "legitimate"},
    "EMAIL_MAX_TOKENS": 1536, "EMAIL_HEAD_TOKENS": 1024,
    "TOKEN_BUDGET": 12000, "MAX_BATCH": 16,
    "FPR_TARGETS": {"tau5": 0.05, "tau1": 0.01},
    "TEST_GENERATORS": ["qwen2.5-7b", "phi-3.5-mini"],
    "EXTENSION_INPUTS": ["records_ext3", "generated_qwen2.5-7b__ext3", "generated_phi-3.5-mini__ext3", "generated_qwen2.5-14b"],   # deviation 15
    "FM_JUDGE_CELLS": ["EXT-legit-L0", "EXT-legit-L3-qwen2.5-7b", "EXT-legit-L3-phi-3.5-mini", "EXT-legit-L4-qwen2.5-7b",
                       "EXT-legit-L4-phi-3.5-mini", "IN-legit-L0", "EXT2-legit-L0"],   # deviation 22
    "MAX_ESTIMATED_HOURS": 6.5,   # fail fast: about 8 GPU hours are left this week (D047)
    "INPUT_ROOT": "/kaggle/input",
}
if PART == "gptoss":   # deviation 27: same prompt, email window, score and threshold rule as D6; only the model and its chat format differ
    _ai = [f"EXT-legit-{lv}-{g}" for lv in ("L1", "L2", "L3", "L4") for g in ("qwen2.5-7b", "phi-3.5-mini")]
    PARAMS.update({
        "JUDGE_REPO": "openai/gpt-oss-20b", "JUDGE_REVISION": "6cee5e81ee83917806bbde320786a8fb61efebee",
        "JUDGE_PIP": ["kernels==0.17.2", "tomlkit"],   # MXFP4 kernels for the T4; transformers 5.20.2 accepts 0.17.2 to 0.18.0
        "PROMPT_DATE": "2026-12-18",                   # the chat template prints the current date: fixed, so that runs agree
        "ANSWER_PREFIX": "<|channel|>final<|message|>",   # the answer channel, without a reasoning step, as for D6
        "MAX_ESTIMATED_HOURS": 9.0,
        "CELLS": ["IN-legit-L0", "IN-phish-H", "EXT-legit-L0", "EXT2-legit-L0", "EXT3-legit-L0", "EXT-phish-H", "MODERN-phish"]
                 + [f"EXT-phish-L3-{g}" for g in ("qwen2.5-7b", "phi-3.5-mini")] + _ai,   # the cells of D9 (deviation 26)
        "FM_JUDGE_CELLS": ["EXT-legit-L0"] + [c for c in _ai if "-L3-" in c or "-L4-" in c]})
GPTOSS = PART == "gptoss"
MODEL_ID = "D10|zero-shot|M0|s0" if GPTOSS else "D6|zero-shot|M0|s0"
cells = [
    header("06", "Zero-shot LLM judge (D6) with sealed scoring",
           "Score every cell with a zero-shot instruction model from a family different from every generator (deviation 8 fixes the "
           "truncation and scoring details before any scoring). Score = P(phishing) from the first-token logits of the two label words. "
           "τ5/τ1 come from R1 validation with the same rule as D1–D5. Locked-cell scores are **sealed** (deviation 7).",
           "§4 (D6), deviations 7–8",
           ["01 records", "03 generated test cells (Qwen, Phi)"],
           ["`safe_06/` (committed): registry (validation metrics, τ), seal manifest, run manifest",
            "`private_06/scores/D6.csv.gz` (sealed)"],
           ["model revision pinned and recorded", "validation FPR at τ5 ≤ 0.05", "every cell scored"],
           "Kaggle GPU T4×2 (8B model in fp16 split across both GPUs), about 1–2 hours"),
    *([md("**This part is exploratory (deviation 27).** It was added on 2026-12-18, after the results of 07 were known. It scores a fixed "
          "subset of cells with gpt-oss-20b, an open-weight model of OpenAI, as a second zero-shot judge (D10). The result is reported whatever it shows.")]
      if GPTOSS else []),
    params_cell(PARAMS),
    env_cell("""import numpy as np, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from huggingface_hub import HfApi, snapshot_download
from phishbench import stats
SAFE, PRIVATE = WORK / "safe_06", WORK / "private_06"
(PRIVATE / "scores").mkdir(parents=True, exist_ok=True); SAFE.mkdir(parents=True, exist_ok=True)"""),
    selftest_cell(),
    md("## 1. Inputs and the cells to score (identical to 05, without the H4 cells)"),
    code("""
read_gz = manifest.read_jsonl          # .jsonl.gz from kernel outputs, .jsonl from Kaggle datasets (deviation 12)
INPUTS = {"01": manifest.find_artifact(INPUT_ROOT, "records"),
          **{g: manifest.find_artifact(INPUT_ROOT, f"generated_{g}") for g in TEST_GENERATORS},
          **{stem: manifest.find_artifact(INPUT_ROOT, stem) for stem in EXTENSION_INPUTS}}   # deviation 15
INPUT_SHA256 = {k: manifest.content_sha256(v) for k, v in INPUTS.items()}
by_cell = defaultdict(list)
for p in INPUTS.values():
    for r in read_gz(p):
        by_cell[r["cell"]].append(r)
ROLE_KEYS = {"train_r1", "val_r1", "train_r1_rw", "val_r1_rw", "train_r2_extra", "val_r2_extra", "train_r2_sens_nigerian"}
SCORE_CELLS = sorted(c for c in by_cell if c not in ROLE_KEYS and not c.startswith("train_r1-"))
""" + ("""assert all(by_cell.get(c) for c in CELLS), "cells missing"
SCORE_CELLS = sorted(CELLS)   # deviation 27
""" if GPTOSS else "") + """# deviation 22: the judge also scores format-matched copies (L0, L3 and L4 of EXT, and the IN and EXT2 originals)
for c in FM_JUDGE_CELLS:
    assert by_cell.get(c), f"cell missing for the format-matched analysis: {c}"
    by_cell[textnorm.FM_PREFIX + c] = [textnorm.fm_record(r) for r in by_cell[c]]
SCORE_CELLS += [textnorm.FM_PREFIX + c for c in FM_JUDGE_CELLS]
log("cells", len(SCORE_CELLS), "rows", sum(len(by_cell[c]) for c in SCORE_CELLS))
"""),
    md("## 2. Load the judge (pinned revision, fp16 across both T4s) and define the scoring rule"),
    code(("""
subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "--no-deps", *JUDGE_PIP], check=True)
from importlib.metadata import version
ENV["pkg_kernels"] = version("kernels")
# With telemetry off, kernels 0.17.2 ends the User-Agent with an empty part, the request is refused and the publisher check cannot
# run (D066). A generic origin fills that part; telemetry stays off and the publisher check stays on.
import huggingface_hub
huggingface_hub.constants.HF_HUB_USER_AGENT_ORIGIN = "kaggle"
REV = JUDGE_REVISION
""" if GPTOSS else """
REV = HfApi().model_info(JUDGE_REPO).sha
""") + """path = snapshot_download(JUDGE_REPO, revision=REV, allow_patterns=["*.json", "*.safetensors", "*.txt", "tokenizer*", "*.model""" + ('", "*.jinja"])' if GPTOSS else '"])') + """
tok = AutoTokenizer.from_pretrained(path); tok.padding_side = "left"
if tok.pad_token is None: tok.pad_token = tok.eos_token
""" + ("""model = AutoModelForCausalLM.from_pretrained(path, dtype="auto", device_map="auto").eval()   # MXFP4 weights as released
""" if GPTOSS else
    """model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.float16, device_map="auto").eval()
""") + """first = lambda w: tok(w, add_special_tokens=False)["input_ids"][0]
LABEL_IDS = {k: sorted({first(w), first(" " + w), first(w.capitalize())}) for k, w in LABEL_WORDS.items()}
assert not (set(LABEL_IDS["phishing"]) & set(LABEL_IDS["legitimate"])), "label words share a first token"
def email_text(r):
    ids = tok(textnorm.detector_input(r["subject"], r["body"]), add_special_tokens=False)["input_ids"]
    if len(ids) > EMAIL_MAX_TOKENS:
        ids = ids[:EMAIL_HEAD_TOKENS] + ids[-(EMAIL_MAX_TOKENS - EMAIL_HEAD_TOKENS):]
    return tok.decode(ids)
""" + ("""import re
def chat(r):
    t = tok.apply_chat_template([{"role": "user", "content": JUDGE_PROMPT.format(email=email_text(r))}],
                                add_generation_prompt=True, tokenize=False, reasoning_effort="low")
    return re.sub(r"Current date: \\d{4}-\\d{2}-\\d{2}", "Current date: " + PROMPT_DATE, t, count=1) + ANSWER_PREFIX
""" if GPTOSS else """def chat(r):
    return tok.apply_chat_template([{"role": "user", "content": JUDGE_PROMPT.format(email=email_text(r))}],
                                   add_generation_prompt=True, tokenize=False)
""") + """# Only the last position is needed: no cache and, where the model supports it, logits for one position. A batch that does
# not fit is split in halves AFTER the exception handler has ended (deviation 14: a live traceback keeps GPU memory).
import gc, inspect
_KW = {"use_cache": False, **({"logits_to_keep": 1} if "logits_to_keep" in inspect.signature(model.forward).parameters else {})}
OOM_SPLITS, RESCORED = 0, 0
@torch.no_grad()
def forward_score(texts):
    global OOM_SPLITS
    res, oom = None, False
    try:
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        logits = model(**enc, **_KW).logits[:, -1, :].float()
        lp = torch.logsumexp(logits[:, LABEL_IDS["phishing"]], -1); ll = torch.logsumexp(logits[:, LABEL_IDS["legitimate"]], -1)
        res = torch.sigmoid(lp - ll).cpu().numpy()
    except torch.OutOfMemoryError:
        oom = True
    if oom:
        enc = logits = None
        gc.collect()
        if torch.cuda.is_available(): torch.cuda.empty_cache()
        assert len(texts) > 1, "one email alone does not fit in GPU memory"
        OOM_SPLITS += 1
        h = len(texts) // 2
        return np.concatenate([forward_score(texts[:h]), forward_score(texts[h:])])
    return res
def score(rows):
    global RESCORED
    prompts = [chat(r) for r in rows]
    lens = [len(tok(p, add_special_tokens=False)["input_ids"]) for p in prompts]
    order = np.argsort(lens, kind="stable"); out = np.zeros(len(rows)); i = 0
    while i < len(order):
        j = i
        while j < len(order) and (j - i + 1) * lens[order[j]] <= TOKEN_BUDGET and j - i < MAX_BATCH:
            j += 1
        j = max(j, i + 1); idx = order[i:j]
        out[idx] = forward_score([prompts[k] for k in idx]); i = j
    for k in np.flatnonzero(~np.isfinite(out)):      # fp16 overflow in a padded batch: score that email alone, without padding
        out[k] = forward_score([prompts[k]])[0]; RESCORED += 1
    return out
log("judge", JUDGE_REPO, REV, "| label ids", LABEL_IDS)
"""),
    md("## 3. Validation thresholds, then sealed scoring of every cell"),
    code("""
from sklearn.metrics import average_precision_score, roc_auc_score
va = by_cell["val_r1"]; yv = np.array([r["label"] for r in va])
_t = time.time(); sv = score(va); _sec = time.time() - _t
assert np.isfinite(sv).all(), "non-finite judge scores on validation: stop before scoring anything"
_words = lambda rs: sum(min(1536, textnorm.word_count(r["body"])) + 60 for r in rs)     # 60: prompt overhead
EST_HOURS = _sec / max(1, _words(va)) * sum(_words(by_cell[c]) for c in SCORE_CELLS) / 3600
log(f"validation took {_sec:.0f} s; estimated scoring time {EST_HOURS:.1f} h")
assert EST_HOURS <= MAX_ESTIMATED_HOURS, "estimated run time exceeds the session limit: split 06 before running it"
taus = {k: stats.threshold_at_fpr(yv, sv, v) for k, v in FPR_TARGETS.items()}
REG = {"model_id": """ + json.dumps(MODEL_ID) + """, "repo": JUDGE_REPO, "revision": REV, "val_ap": average_precision_score(yv, sv),
       "val_auroc": roc_auc_score(yv, sv), **taus, "val_fpr_at_tau5": float(np.mean(sv[yv == 0] >= taus["tau5"])),
       "val_recall_at_tau5": float(np.mean(sv[yv == 1] >= taus["tau5"])), "argmax_val_fpr": float(np.mean(sv[yv == 0] >= 0.5))}
log("validation", REG)
spath = PRIVATE / "scores" / """ + json.dumps(MODEL_ID.replace("|", "__") + ".csv.gz") + """
with gzip.open(spath, "wt", encoding="utf-8", newline="") as f:          # SEALED (deviation 7)
    wr = csv.writer(f, lineterminator="\\n"); wr.writerow(["model_id", "cell", "sample_id", "score"])
    NONFINITE, _done, _t1 = 0, 0, time.time()
    _all = sum(_words(by_cell[c]) for c in SCORE_CELLS)
    for c in SCORE_CELLS:
        cs = score(by_cell[c]); NONFINITE += int((~np.isfinite(cs)).sum())
        for r, s in zip(by_cell[c], cs):
            wr.writerow([REG["model_id"], c, r["sample_id"], f"{float(s):.8f}"])
        _done += _words(by_cell[c])
        log("  scored", c, len(by_cell[c]), f"| {100 * _done / _all:.0f}% | hours left about {(time.time() - _t1) / _done * (_all - _done) / 3600:.1f}")
    for r, s in zip(va, sv):
        wr.writerow([REG["model_id"], "VALIDATION", r["sample_id"], f"{float(s):.8f}"])
SEAL = {spath.name: manifest.sha256_file(spath)}
manifest.write_json(SAFE / "seal_manifest.json", {"part": "judge", "files": SEAL})
with (SAFE / "model_registry.csv").open("w", newline="", encoding="utf-8") as f:
    wr = csv.DictWriter(f, fieldnames=list(REG.keys()), lineterminator="\\n"); wr.writeheader(); wr.writerow(REG)
GATES = {"validation_fpr_at_tau5_le_0.05": REG["val_fpr_at_tau5"] <= 0.05 + 1e-12, "sealed": len(SEAL) == 1,
         "all_scores_finite": NONFINITE == 0}
log("out-of-memory splits", OOM_SPLITS, "| emails scored again alone", RESCORED)
manifest.write_json(SAFE / "run_manifest.json", {"notebook": "06_Zero_Shot_LLM_Judge", "status": "COMPLETED" if all(GATES.values()) else "COMPLETED_WITH_GATE_FAILURES",
                    "gates": GATES, "oom_splits": OOM_SPLITS, "rescored_alone": RESCORED, "estimated_hours": EST_HOURS,
                    "input_sha256": INPUT_SHA256, "params": PARAMS, "environment": ENV, "selftest": SELFTEST,
                    "runtime_seconds": round(time.time() - T0, 1), "files": manifest.file_hashes(SAFE)})
log("gates", GATES); assert all(GATES.values())
"""),
]
write_notebook(OUT, cells, gpu=True)
print("wrote", OUT)
