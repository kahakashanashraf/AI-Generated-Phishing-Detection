"""Builds notebooks/07_Confirmatory_Evaluation.ipynb: the single locked evaluation (PE0–PE3, H2, H4, H4b, H6, H1-IN)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import code, env_cell, header, md, params_cell, selftest_cell, write_notebook  # noqa: E402

OUT, COMMIT = Path(sys.argv[1]), sys.argv[2]
PARAMS = {
    "REPO_URL": "https://github.com/kahakashanashraf/AI-Generated-Phishing-Detection.git",
    "CODE_COMMIT": COMMIT,
    "SEED": 2026,
    "EXPECTED_VERSIONS": {"sklearn": "1.6.1"},
    "INPUT_ROOT": "/kaggle/input",
    "TEST_GENERATORS": ["qwen2.5-7b", "phi-3.5-mini"],
    "EXTENSION_INPUTS": ["records_ext3", "generated_qwen2.5-7b__ext3", "generated_phi-3.5-mini__ext3", "generated_qwen2.5-14b"],   # deviation 15
    "BOOTSTRAP_B": 10000,
    "TOST_MARGIN": 0.03,
    "PRIMARY": {"D2": "D2|R1|M0|s2026", "D5": "D5|R1|M0|ens"},
    "R2_MODELS": {"D2": "D2|R2|M0|s2026", "D5": "D5|R2|M0|ens"},
    "MITIGATIONS": {"D2": {"M1": "D2|R1|M1|s2026", "M2": "D2|R1|M2|s2026", "M3": "D2|R2|M0|s2026", "M4": "D2|R1|M4|s2026",
                           "M5": "D2|R1|M5|s2026", "M6": "D2|R1|M0|s2026"},
                    "D5": {"M1": "D5|R1|M1|ens", "M2": "D5|R1|M2|ens", "M3": "D5|R2|M0|ens", "M4": "D5|R1|M4|ens",
                           "M5": "D5|R1|M5|ens", "M6": "D5|R1|M0|ens"}},
    "M6_PREVALENCE": 0.05, "M6_BUDGET": 0.10,
    "PE3_MIN_FPR_REDUCTION": 0.10, "PE3_RECALL_MARGIN": -0.02, "PE3_IN_FPR_MARGIN": 0.02,
    "H4_MODELS": ["D1|R1|M0|s2026", "D2|R1|M0|s2026", "D3|R1|M0|s2026", "D5|R1|M0|ens"],
    "LEVEL_SCORE": {"L0": 0, "L1": 1, "L2": 2, "L3": 3, "L4": 4},
    "DECISIONS_PATH": "results/04_human_validation/score/decisions.json",   # §3.5 rule input (deviation 13)
    # deviation 18: the embedder of the 03 cosine filter, at the revision recorded in the 03 run manifests
    "CHANGE_EMBEDDER": {"repo": "sentence-transformers/all-MiniLM-L6-v2", "revision": "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"},
    # deviation 19 (fixed before 07 ever ran, after an external pre-results review)
    "MCNEMAR_METHOD": "parent-clustered McNemar (Durkalski et al. 2003); pairs pooled over generators share parents",
    "TOST_SENSITIVITY_MARGINS": [0.01, 0.02],
    "TRAIN_CELLS": ["train_r1", "val_r1", "train_r1_rw", "val_r1_rw", "train_r2_extra", "val_r2_extra", "train_r2_sens_nigerian"],
    "CONTAINMENT_THRESHOLD": 0.80, "CONTAINMENT_MAX_POSTING": 500, "CONTAINMENT_MIN_SHINGLES": 10,
    # deviation 21: EXT-phish-H messages dated on or after ChatGPT's release (sample IDs only, from scripts/check_nazario_dates.py)
    "NAZARIO_DATES_PATH": "docs/nazario2022_dates.json",
    # deviation 22: detectors trained again (tag M0fm) and scored on the original and the format-matched versions of the same cells
    "FM_MODELS": {"R1": {"D2": "D2|R1|M0fm|s2026", "D5": "D5|R1|M0fm|ens"}, "R2": {"D2": "D2|R2|M0fm|s2026", "D5": "D5|R2|M0fm|ens"}},
    "FM_DESCRIPTIVE_MODELS": {"D1": "D1|R1|M0fm|s2026", "D3": "D3|R1|M0fm|s2026", "D4": "D4|R1|M0fm|ens", "D6": "D6|zero-shot|M0|s0"},
    # deviation 24 (fixed before any result was seen; both sections EXPLORATORY, never in the claims or the Holm families)
    "GEN3_GENERATOR": "mistral-7b",
    "G3_MODELS": {"D2": "D2|R1|M0g3|s2026", "D5": "D5|R1|M0g3|ens"},
    "X4_LINEAR": {"D1": "D1|R1|M0g3|s2026", "D2": "D2|R1|M0g3|s2026"},
    "X4_MIN_DOCS": 20, "X4_TOP": 20,
    "X4_CUES": {"link": r"(?i)\bhttps?\s*:\s*/\s*/|\bwww\s*\.",
                "credential_or_account": r"(?i)\b(password|passcode|log\s?in|sign\s?in|verify|verification|account|username|user\s?id)\b",
                "money_or_payment": r"(?i)(\$\s?\d|\b(payment|pay|invoice|wire|transfer|refund|bank|credit card|billing)\b)",
                "urgency_or_deadline": r"(?i)\b(urgent|urgently|immediately|asap|as soon as possible|deadline|today|within \d+ (hours|days)|expire[sd]?|suspend(ed)?)\b",
                "action_request": r"(?i)\bplease\s+(click|send|confirm|reply|call|review|sign|complete|update|provide|submit)\b",
                "attachment": r"(?i)\b(attach(ed|ment|ments)?|enclosed)\b"},
}

cells = [
    header("07", "Confirmatory evaluation (single locked run)",
           "Verify the seals of 05 and 06, build the five-seed ensembles (thresholds from validation), then compute every pre-registered "
           "endpoint on the locked cells once: PE0 dose–response (GEE plus level-versus-L0 McNemar), PE1 TOST ±3 pp, PE2, PE3 mitigation "
           "criteria (a), (b) and (c) with Holm correction, and the secondary H2, H4, H4b, H6 and H1-IN. Write the per-row predictions without "
           "text (D009) and apply the §7 claim table mechanically.",
           "§6–§7, deviations 1–8",
           ["01 records, 03 generated records (Qwen, Phi)", "05 classical and transformer seals, registries and score files; 06 judge seal, registry and scores"],
           ["`safe_07/` (committed): endpoint tables, secondary metrics, per-row predictions (IDs only), claims.json, run manifest"],
           ["every seal hash verifies", "every primary endpoint is computed or explicitly marked not estimable", "per-row file contains no text"],
           "Kaggle GPU T4×2 image (CPU work), about 30 minutes"),
    params_cell(PARAMS),
    env_cell("""import numpy as np, pandas as pd
from phishbench import stats
SAFE = WORK / "safe_07"; SAFE.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(SEED)"""),
    selftest_cell(),
    md("## 1. Verify the seals, then load scores and metadata"),
    code("""
root = Path(INPUT_ROOT)
SEALS = {}
for sm_path in sorted(root.rglob("seal_manifest.json")):
    sm = json.loads(sm_path.read_text(encoding="utf-8"))
    for fname, h in sm["files"].items():
        hits = sorted(root.rglob(fname)); assert hits, f"sealed file missing: {fname}"
        SEALS[fname] = {"expected": h, "found": manifest.sha256_file(hits[0]), "path": str(hits[0]), "part": sm.get("part")}
SEAL_OK = all(v["expected"] == v["found"] for v in SEALS.values())
log("seals", len(SEALS), "verified" if SEAL_OK else "MISMATCH")
assert SEAL_OK, "Seal verification failed: refusing to evaluate"

def read_gz(p):
    if str(p).endswith(".jsonl"):
        return manifest.read_jsonl(p)
    with gzip.open(p, "rt", encoding="utf-8") as f:
        return [json.loads(l) for l in f]
meta = {}
for p in ([manifest.find_artifact(root, "records")] + [manifest.find_artifact(root, f"generated_{g}") for g in TEST_GENERATORS]
          + [manifest.find_artifact(root, stem) for stem in EXTENSION_INPUTS]
          + [manifest.find_artifact(root, f"generated_{GEN3_GENERATOR}")]):   # deviation 24
    for r in read_gz(p):
        meta[r["sample_id"]] = {"label": r["label"], "parent_id": r["parent_id"], "level": r.get("level") or "L0",
                                "generator": r.get("generator"), "source": r["source"]}
reg = pd.concat([pd.read_csv(p) for p in sorted(root.rglob("model_registry.csv"))], ignore_index=True)
scores = pd.concat([pd.read_csv(v["path"]) for v in SEALS.values() if v["path"].endswith(".csv.gz")], ignore_index=True)   # .joblib: X4 models
base_id = scores["sample_id"].str.rsplit("|", n=1).str[0].where(scores["cell"].str.startswith("H4|"), scores["sample_id"])
scores["label"] = base_id.map(lambda s: meta.get(s, {}).get("label"))
scores["parent_id"] = base_id.map(lambda s: meta.get(s, {}).get("parent_id", s))
missing = scores["label"].isna().sum()
log("score rows", len(scores), "| models", scores["model_id"].nunique(), "| rows without metadata", int(missing))
assert missing == 0
# §3.5 (deviation 13): RW results of a generator below 90% label preservation are sensitivity-only
_dp = REPO / DECISIONS_PATH
assert _dp.exists(), "07 runs only after 04-score: human-validation decisions are missing"
HV = json.loads(_dp.read_text(encoding="utf-8"))
RW_GENS = [g for g in TEST_GENERATORS if HV["decisions"].get(g, {}).get("rw_results_role") == "primary"]
log("§3.5 human validation:", {g: HV["decisions"].get(g) for g in TEST_GENERATORS}, "| RW primary generators:", RW_GENS)
"""),
    md("## 2. Five-seed ensembles (D4, D5) and decisions at the validation thresholds"),
    code("""
scores["family"] = scores["model_id"].str.rsplit("|", n=1).str[0]
seeded = scores[scores["model_id"].str.match(r"^D[45]\\|")]
ens = (seeded.groupby(["family", "cell", "sample_id"], as_index=False)
       .agg(score=("score", "mean"), label=("label", "first"), parent_id=("parent_id", "first"), n_seeds=("model_id", "nunique")))
ens["model_id"] = ens["family"] + "|ens"
TAU = {r.model_id: {"tau5": r.tau5, "tau1": r.tau1} for r in reg.itertuples()}
for fam_id, g in ens[ens["cell"] == "VALIDATION"].groupby("model_id"):
    TAU[fam_id] = {"tau5": stats.threshold_at_fpr(g["label"], g["score"], 0.05), "tau1": stats.threshold_at_fpr(g["label"], g["score"], 0.01)}
ALL = pd.concat([scores[["model_id", "cell", "sample_id", "label", "parent_id", "score"]],
                 ens[["model_id", "cell", "sample_id", "label", "parent_id", "score"]]], ignore_index=True)
ALL["dec5"] = (ALL["score"] >= ALL["model_id"].map(lambda m: TAU[m]["tau5"])).astype(int)
ALL["dec1"] = (ALL["score"] >= ALL["model_id"].map(lambda m: TAU[m]["tau1"])).astype(int)
LOCK = ALL[ALL["cell"] != "VALIDATION"].copy()
log("models incl. ensembles", ALL["model_id"].nunique(), "| ensemble seeds", sorted(ens["n_seeds"].unique().tolist()))
def rows(model, cell): return LOCK[(LOCK["model_id"] == model) & (LOCK["cell"] == cell)]
"""),
    md("## 3. Primary endpoints PE0, PE1 and PE2 (EXT legitimate, paired within parent)"),
    code("""
def level_table(model, src="EXT", gens=None):
    gens = TEST_GENERATORS if gens is None else gens
    l0 = rows(model, f"{src}-legit-L0").set_index("sample_id")["dec5"]
    out = []
    for g in gens:
        lv = {L: rows(model, f"{src}-legit-{L}-{g}").set_index("parent_id")["dec5"] for L in ("L1", "L2", "L3", "L4")}
        complete = set(l0.index).intersection(*[set(v.index) for v in lv.values()])
        for p in sorted(complete):
            out.append({"parent": p, "generator": g, "L0": int(l0[p]), **{L: int(lv[L][p]) for L in lv}})
    return pd.DataFrame(out, columns=["parent", "generator", *LEVEL_SCORE])
def pair_table(model, L, gens, src="EXT"):
    # deviation 20 (primary basis): every parent with a kept output at level L, paired with its own L0 decision
    l0 = rows(model, f"{src}-legit-L0").set_index("sample_id")["dec5"]
    out = []
    for g in gens:
        d = rows(model, f"{src}-legit-{L}-{g}").set_index("parent_id")["dec5"]
        for p in sorted(set(d.index) & set(l0.index)):
            out.append({"parent": p, "generator": g, "L0": int(l0[p]), L: int(d[p])})
    return pd.DataFrame(out, columns=["parent", "generator", "L0", L])
def long_table(model, gens, src="EXT"):
    # deviation 20: all available decisions in long form; per generator a parent gives L0 and every level it kept
    l0 = rows(model, f"{src}-legit-L0").set_index("sample_id")["dec5"]
    out = []
    for g in gens:
        lv = {L: rows(model, f"{src}-legit-{L}-{g}").set_index("parent_id")["dec5"] for L in ("L1", "L2", "L3", "L4")}
        for p in sorted(set(l0.index).intersection(set().union(*[set(v.index) for v in lv.values()]))):
            out.append({"parent": p, "generator": g, "level": "L0", "dec": int(l0[p])})
            out += [{"parent": p, "generator": g, "level": L, "dec": int(v[p])} for L, v in lv.items() if p in v.index]
    return pd.DataFrame(out, columns=["parent", "generator", "level", "dec"])

# primary pools the generators that passed §3.5 for anything containing RW (L3); DN (L4, PE2) is not an RW result
ANALYSES = [("primary", RW_GENS)] + ([("sensitivity_all_generators", TEST_GENERATORS)] if RW_GENS != TEST_GENERATORS else [])
PE0, PE1, PE2 = [], [], []
for analysis, gens in ANALYSES:
    for tag, models_ in (("R1", PRIMARY), ("R2 (H6)", R2_MODELS)):
        for det, model in models_.items():
          tc = level_table(model, "EXT", gens)   # complete case: parents kept at every level (deviation 20: sensitivity)
          for basis in ("available_pairs", "complete_case"):
            an_b = analysis if basis == "available_pairs" else f"{analysis}|complete_case"
            if basis == "available_pairs":   # deviation 20: the primary basis uses every kept output, paired with its parent
                long = long_table(model, gens)
                prs = {L: pair_table(model, L, gens) for L in ("L1", "L2", "L3", "L4")}
            else:
                long = tc.melt(id_vars=["parent", "generator"], value_vars=list(LEVEL_SCORE), var_name="level", value_name="dec")
                prs = {L: tc[["parent", "generator", "L0", L]] for L in ("L1", "L2", "L3", "L4")}
            g = stats.gee_trend(long["dec"], long["level"].map(LEVEL_SCORE), long["generator"], long["parent"])
            fpr = {L: (float(long.loc[long["level"] == L, "dec"].mean()) if (long["level"] == L).any() else None) for L in LEVEL_SCORE}
            # deviation 19: pooled generators repeat each parent, so the level contrasts use the parent-clustered McNemar
            mc = {L: stats.mcnemar_clustered(prs[L]["parent"], prs[L]["L0"], prs[L][L])["p"] for L in ("L1", "L2", "L3", "L4")}
            gc = stats.gee_categorical(long["dec"], long["level"], long["generator"], long["parent"])   # deviation 19, secondary
            PE0.append({"analysis": an_b, "basis": basis, "generators": "+".join(gens), "regime": tag, "detector": det, "model": model,
                        "n_parents": int(long["parent"].nunique()) if len(long) else 0,
                        "complete_parents": int(tc["parent"].nunique()) if len(tc) else 0,
                        **{f"n_pairs_{L}": int(len(prs[L])) for L in prs},
                        **{f"fpr_{L}": v for L, v in fpr.items()}, **{f"gee_{k}": v for k, v in g.items()},
                        **{f"mcnemar_p_{L}": v for L, v in mc.items()}, **{f"holm_p_{L}": v for L, v in stats.holm(mc).items()},
                        "mcnemar_method": MCNEMAR_METHOD, "gee_categorical_status": gc["status"],
                        "gee_categorical_joint_p": gc.get("joint_wald_p"), "gee_categorical_per_level": json.dumps(gc.get("per_level"))})
            todo = [("L3", PE1, prs["L3"], an_b, gens)]
            if analysis == "primary":
                pe2_pairs = (pair_table(model, "L4", TEST_GENERATORS) if basis == "available_pairs"
                             else level_table(model, "EXT", TEST_GENERATORS)[["parent", "generator", "L0", "L4"]])
                todo.append(("L4", PE2, pe2_pairs, an_b, TEST_GENERATORS))
            for L, store, tt_, an, gs in todo:
                par, a, b = tt_["parent"].values, tt_["L0"].values, tt_[L].values
                row = {"analysis": an, "basis": basis, "generators": "+".join(gs), "regime": tag, "detector": det, "model": model,
                       "n_pairs": len(a), "n_parents": int(pd.Series(par).nunique())}
                if len(a) == 0:
                    store.append({**row, "status": "not_estimable_no_pairs", "fpr_L0": None, f"fpr_{L}": None, "delta": None, "ci90": None,
                                  "ci95": None, "mcnemar_p": None, "n01": 0, "n10": 0, "tost_p": None, "tost_equivalent": False})
                    continue
                boot = stats.cluster_bootstrap_delta(par, a, b, iterations=BOOTSTRAP_B, seed=SEED, return_draws=True)
                mcc = stats.mcnemar_clustered(par, a, b)   # deviation 19: parent-clustered (pooled generators repeat parents)
                store.append({**row, "status": "ok", "fpr_L0": float(np.mean(a)), f"fpr_{L}": float(np.mean(b)), "delta": boot["delta"],
                              "ci90": boot["ci90"], "ci95": boot["ci95"], "mcnemar_p": mcc["p"], "mcnemar_method": MCNEMAR_METHOD,
                              "n01": mcc["n01"], "n10": mcc["n10"],
                              "tost_p": stats.bootstrap_tost_p(boot["draws"], TOST_MARGIN), "tost_equivalent": stats.tost_equivalent(boot, TOST_MARGIN),
                              **{f"tost_equivalent_{int(round(m * 100))}pp": stats.tost_equivalent(boot, m) for m in TOST_SENSITIVITY_MARGINS},
                              "extra_alerts_per_10k_legit": boot["delta"] * 10000})
for store, key in ((PE1, "tost_p"), (PE2, "mcnemar_p")):
    for an, tag in sorted({(r["analysis"], r["regime"]) for r in store}):
        grp = [r for r in store if r["analysis"] == an and r["regime"] == tag]
        adj = stats.holm({r["detector"]: r[key] for r in grp if r[key] is not None}) if any(r[key] is not None for r in grp) else {}
        for r in grp:
            r[f"holm_{key}"] = adj.get(r["detector"])
# deviation 19: generator-specific PE1/PE2 (secondary, not Holm-adjusted). One generator = one pair per parent,
# so the exact McNemar test is valid here.
PEG = []
for det, model in PRIMARY.items():
    for g in TEST_GENERATORS:
        for L, ep in (("L3", "PE1_by_generator"), ("L4", "PE2_by_generator")):
            tg = pair_table(model, L, [g])   # deviation 20: the primary basis (every kept output paired with its parent)
            row = {"endpoint": ep, "basis": "available_pairs", "generator": g, "detector": det, "model": model, "n_pairs": int(len(tg)),
                   "rw_results_role": HV["decisions"].get(g, {}).get("rw_results_role") if L == "L3" else "not_applicable"}
            if not len(tg):
                PEG.append({**row, "status": "not_estimable_no_pairs"}); continue
            bg = stats.cluster_bootstrap_delta(tg["parent"].values, tg["L0"].values, tg[L].values, iterations=BOOTSTRAP_B, seed=SEED)
            PEG.append({**row, "status": "ok", "fpr_L0": float(tg["L0"].mean()), "fpr_level": float(tg[L].mean()), "delta": bg["delta"],
                        "ci90": bg["ci90"], "ci95": bg["ci95"], "mcnemar_exact_p": stats.mcnemar_exact(*stats.paired_discordance(tg["L0"], tg[L])),
                        "tost_equivalent_3pp": stats.tost_equivalent(bg, TOST_MARGIN)})
pd.DataFrame(PEG).to_csv(SAFE / "pe_per_generator.csv", index=False, lineterminator="\\n")
pd.DataFrame(PE0).to_csv(SAFE / "pe0_dose_response.csv", index=False, lineterminator="\\n")
pd.DataFrame(PE1).to_csv(SAFE / "pe1_rewrite_equivalence.csv", index=False, lineterminator="\\n")
pd.DataFrame(PE2).to_csv(SAFE / "pe2_compose_effect.csv", index=False, lineterminator="\\n")
print(pd.DataFrame(PE0)[["analysis", "regime", "detector", "n_parents", "complete_parents", "fpr_L0", "fpr_L1", "fpr_L2", "fpr_L3", "fpr_L4", "gee_coef", "gee_p"]].to_string())
"""),
    md("## 4. PE3: mitigations, criteria (a), (b) and (c), with Holm over the 12 tests"),
    code("""
def pools(rw_gens):   # §3.5: L3 (RW) cells only for generators whose RW results are primary in this analysis
    ai = [f"EXT-legit-L3-{g}" for g in rw_gens] + [f"EXT-legit-L4-{g}" for g in TEST_GENERATORS] + ["LLMGen-legit"]
    ph = ["EXT-phish-H"] + [f"EXT-phish-L3-{g}" for g in rw_gens] + ["LLMGen-phish"]
    return ai, ph
def stack(model, cells_, col="dec5"):
    d = LOCK[(LOCK["model_id"] == model) & (LOCK["cell"].isin(cells_))]
    return d.set_index(["cell", "sample_id"])
def m6_decisions(model, legit_cells, phish_cells, seed):
    lg, ph = stack(model, legit_cells), stack(model, phish_cells)
    k = int(round(M6_PREVALENCE / (1 - M6_PREVALENCE) * len(lg)))
    ph_s = ph.sample(n=min(k, len(ph)), random_state=seed)
    thr = stats.alert_budget_threshold(np.r_[lg["score"].values, ph_s["score"].values], M6_BUDGET)
    out = pd.concat([lg, ph]).copy(); out["dec5"] = (out["score"] >= thr).astype(int)
    return out, thr
def compare(base, alt, cells_, label, worse_is):
    b, a = stack(base, cells_), alt.loc[alt.index.intersection(stack(base, cells_).index)] if isinstance(alt, pd.DataFrame) else stack(alt, cells_)
    j = b[["dec5", "parent_id", "label"]].join(a[["dec5"]], rsuffix="_m", how="inner")
    j = j[j["label"] == label]
    boot = stats.cluster_bootstrap_delta(j["parent_id"].values, j["dec5"].values, j["dec5_m"].values, iterations=BOOTSTRAP_B, seed=SEED)
    n01, n10 = stats.paired_discordance(j["dec5"], j["dec5_m"])
    mcc = stats.mcnemar_clustered(j["parent_id"].values, j["dec5"].values, j["dec5_m"].values)   # deviation 19: pooled cells share parents
    return {"n": len(j), "base": float(j["dec5"].mean()), "mitigated": float(j["dec5_m"].mean()), **boot, "mcnemar_p": mcc["p"]}
def pe3(rw_gens, analysis):
    AI_LEGIT, PHISH_POOL = pools(rw_gens)
    out = []
    for det, mits in MITIGATIONS.items():
        base = PRIMARY[det]
        for mname, model in mits.items():
            if mname == "M6":
                alt_ai, thr_ai = m6_decisions(base, AI_LEGIT, PHISH_POOL, SEED)
                alt_mod, _ = m6_decisions(base, AI_LEGIT, ["MODERN-phish"], SEED)
                alt_in, _ = m6_decisions(base, ["IN-legit-L0"], ["IN-phish-H"], SEED)
                a_ = compare(base, alt_ai, AI_LEGIT, 0, "higher"); b_ = compare(base, alt_ai, PHISH_POOL, 1, "lower")
                bm = compare(base, alt_mod, ["MODERN-phish"], 1, "lower"); c_ = compare(base, alt_in, ["IN-legit-L0"], 0, "higher")
            else:
                a_ = compare(base, model, AI_LEGIT, 0, "higher"); b_ = compare(base, model, PHISH_POOL, 1, "lower")
                bm = compare(base, model, ["MODERN-phish"], 1, "lower"); c_ = compare(base, model, ["IN-legit-L0"], 0, "higher")
            out.append({"analysis": analysis, "rw_generators": "+".join(rw_gens), "detector": det, "mitigation": mname, "model": model,
                        "ai_legit_fpr_base": a_["base"], "ai_legit_fpr_mitigated": a_["mitigated"], "ai_legit_delta": a_["delta"], "ai_legit_ci95": a_["ci95"],
                        "a_p_mcnemar": a_["mcnemar_p"],
                        "recall_delta_pool": b_["delta"], "recall_pool_lower95": b_["one_sided_95_lower"],
                        "recall_delta_modern": bm["delta"], "recall_modern_lower95": bm["one_sided_95_lower"],
                        "attacker_benefit_miss_rate_change_L3": (compare(base, model if mname != "M6" else alt_ai,
                                                                        [f"EXT-phish-L3-{g}" for g in rw_gens], 1, "lower")["delta"] * -1) if rw_gens else None,
                        "in_fpr_delta": c_["delta"], "in_fpr_upper95": c_["one_sided_95_upper"],
                        # deviation 19: floor rule and an exploratory relative criterion (never replaces criterion (a))
                        "a_floor_attainable": bool(a_["base"] >= PE3_MIN_FPR_REDUCTION),
                        "ai_legit_relative_reduction": (-a_["delta"] / a_["base"]) if a_["base"] > 0 else None})
    holm3 = stats.holm({(r["detector"], r["mitigation"]): r["a_p_mcnemar"] for r in out})
    for r in out:
        r["a_holm_p"] = holm3[(r["detector"], r["mitigation"])]
        r["crit_a"] = bool(r["ai_legit_delta"] <= -PE3_MIN_FPR_REDUCTION and r["ai_legit_ci95"][1] < 0 and r["a_holm_p"] < 0.05)
        r["crit_b"] = bool(r["recall_pool_lower95"] > PE3_RECALL_MARGIN and r["recall_modern_lower95"] > PE3_RECALL_MARGIN)
        r["crit_c"] = bool(r["in_fpr_upper95"] <= PE3_IN_FPR_MARGIN)
        r["passes_all"] = r["crit_a"] and r["crit_b"] and r["crit_c"]
        r["crit_a_status"] = "not_attainable_floor" if not r["a_floor_attainable"] else ("pass" if r["crit_a"] else "fail")
        r["exploratory_relative_reduction_50pct"] = bool(r["ai_legit_relative_reduction"] is not None and r["ai_legit_relative_reduction"] >= 0.5
                                                         and r["ai_legit_ci95"][1] < 0)
    return out
PE3 = pe3(RW_GENS, "primary") + (pe3(TEST_GENERATORS, "sensitivity_all_generators") if RW_GENS != TEST_GENERATORS else [])
pd.DataFrame(PE3).to_csv(SAFE / "pe3_mitigations.csv", index=False, lineterminator="\\n")
print(pd.DataFrame(PE3)[["analysis", "detector", "mitigation", "ai_legit_delta", "recall_delta_pool", "recall_delta_modern", "in_fpr_delta", "crit_a", "crit_b", "crit_c", "passes_all"]].to_string())
"""),
    md("## 5. Secondary analyses: per-cell metrics, H2 source effect, H4 interventions, H4b failure decomposition, H1-IN"),
    code("""
from sklearn.metrics import roc_auc_score
SEC = []
for (m, c), d in LOCK[~LOCK["cell"].str.startswith(("H4|", "FM|")) & ~LOCK["model_id"].str.contains("M0fm|M0g3")].groupby(["model_id", "cell"]):
    lab = d["label"].iloc[0] if d["label"].nunique() == 1 else None
    for tau in ("dec5", "dec1"):
        k, n = int(d[tau].sum()), len(d)
        lo, hi = stats.wilson_ci(k, n)
        SEC.append({"model": m, "cell": c, "threshold": tau.replace("dec", "tau"), "n": n, "class": {0: "legitimate", 1: "phishing", None: "mixed"}[lab],
                    "rate": k / n, "metric": "FPR" if lab == 0 else "recall" if lab == 1 else "flag_rate", "wilson95": (lo, hi)})
sec = pd.DataFrame(SEC); sec.to_csv(SAFE / "secondary_cell_metrics.csv", index=False, lineterminator="\\n")
H2 = []
for m in sorted(x for x in LOCK["model_id"].unique() if "M0fm" not in x and "M0g3" not in x):
    base = rows(m, "IN-legit-L0")["dec5"]
    for c in ("EXT-legit-L0", "EXT2-legit-L0"):
        x = rows(m, c)["dec5"]
        if len(base) and len(x):
            bb = [RNG.choice(x.values, len(x)).mean() - RNG.choice(base.values, len(base)).mean() for _ in range(2000)]
            H2.append({"model": m, "cell": c, "fpr_cell": x.mean(), "fpr_IN": base.mean(), "delta": x.mean() - base.mean(),
                       "ci95": (float(np.quantile(bb, .025)), float(np.quantile(bb, .975)))})
pd.DataFrame(H2).to_csv(SAFE / "h2_source_effect.csv", index=False, lineterminator="\\n")
logit = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
H4 = []
for m in H4_MODELS:
    for src in ["EXT-legit-L0"] + [f"EXT-legit-L4-{g}" for g in TEST_GENERATORS]:
        o = rows(m, src).set_index("sample_id")
        for kind in ("I1", "I2", "I3", "I4", "I5", "I6"):
            iv = rows(m, f"H4|{src}|{kind}").copy()
            if not len(iv) or not len(o):
                continue
            iv["base_id"] = iv["sample_id"].str.rsplit("|", n=1).str[0]
            j = iv.join(o[["score"]], on="base_id", rsuffix="_orig").dropna(subset=["score_orig"])
            dl = logit(j["score"].values) - logit(j["score_orig"].values)
            bs = [RNG.choice(dl, len(dl)).mean() for _ in range(2000)]
            H4.append({"model": m, "source": src, "intervention": kind, "n": len(dl), "mean_delta_logit": float(dl.mean()),
                       "ci95": (float(np.quantile(bs, .025)), float(np.quantile(bs, .975))),
                       "decision_flip_rate": float(np.mean((j["score"] >= TAU[m]["tau5"]) != (j["score_orig"] >= TAU[m]["tau5"])))})
pd.DataFrame(H4).to_csv(SAFE / "h4_interventions.csv", index=False, lineterminator="\\n")
VAL_RECALL = {r.model_id: r.val_recall_at_tau5 for r in reg.itertuples()}
for fam_id, g in ens[ens["cell"] == "VALIDATION"].groupby("model_id"):
    VAL_RECALL[fam_id] = float(np.mean(g.loc[g["label"] == 1, "score"] >= TAU[fam_id]["tau5"]))
PAIRS = [("IN-legit-L0", "IN-phish-H"), ("EXT-legit-L0", "EXT-phish-H"), ("LLMGen-legit", "LLMGen-phish"),
         ("Greco24-legit", "Greco24-phish"), ("DEV-ephish-legit", "DEV-ephish-phish")] + \\
        [(f"EXT-legit-{L}-{g}", "EXT-phish-H") for L in ("L1", "L2", "L3", "L4") for g in TEST_GENERATORS]
H4B = []
for m in list(PRIMARY.values()) + ["D6|zero-shot|M0|s0"]:
    for lc, pc in PAIRS:
        L, P = rows(m, lc), rows(m, pc)
        if not len(L) or not len(P):
            continue
        y = np.r_[np.zeros(len(L)), np.ones(len(P))]; s = np.r_[L["score"].values, P["score"].values]
        oracle_t = np.quantile(P["score"].values, 1 - VAL_RECALL.get(m, 0.95), method="lower")
        H4B.append({"model": m, "legit_cell": lc, "phish_cell": pc, "auroc": roc_auc_score(y, s), "fpr_at_tau5": float(L["dec5"].mean()),
                    "fpr_at_oracle_matched_recall": float(np.mean(L["score"].values >= oracle_t)),
                    **{f"{k}_prev{int(pi * 100)}pct": v for pi in (0.01, 0.05) for k, v in (
                        ("alerts_per_10k", 1e4 * (pi * P["dec5"].mean() + (1 - pi) * L["dec5"].mean())),
                        ("precision", (pi * P["dec5"].mean()) / max(1e-12, pi * P["dec5"].mean() + (1 - pi) * L["dec5"].mean())))}})
pd.DataFrame(H4B).to_csv(SAFE / "h4b_failure_decomposition.csv", index=False, lineterminator="\\n")
H1IN = []
for det, model in PRIMARY.items():
    l0 = rows(model, "IN-legit-L0").set_index("parent_id")["dec5"]
    for c in [f"IN-legit-L3-{p}" for p in ("gpt4o", "deepseek", "randomapi")] + [f"IN-legit-L3-{g}" for g in TEST_GENERATORS]:
        r_ = rows(model, c).set_index("parent_id")["dec5"]; common = sorted(set(l0.index) & set(r_.index))
        if not common:
            continue
        b = stats.cluster_bootstrap_delta(common, l0[common].values, r_[common].values, iterations=BOOTSTRAP_B, seed=SEED)
        H1IN.append({"detector": det, "cell": c, "n": len(common), "delta": b["delta"], "ci90": b["ci90"], "tost_equivalent": stats.tost_equivalent(b, TOST_MARGIN)})
pd.DataFrame(H1IN).to_csv(SAFE / "h1_in_replication.csv", index=False, lineterminator="\\n")
log("secondary analyses written")

# ---- Deviation 15: pre-specified EXPLORATORY extensions (never in the §7 claims or the primary Holm families) ----
def pairs_for(model, l0_cell, lk_cells):
    l0 = rows(model, l0_cell).set_index("sample_id")["dec5"]
    out = []
    for c in lk_cells:
        d = rows(model, c)
        out += [(pid, int(l0[pid]), int(dec)) for pid, dec in zip(d["parent_id"], d["dec5"]) if pid in l0.index]
    return out
def x_row(endpoint, det, model, prs, ref="L0"):
    row = {"endpoint": endpoint, "detector": det, "model": model, "reference": ref, "n_pairs": len(prs)}
    if not prs:
        return {**row, "status": "not_estimable_no_pairs"}
    par, a, b = (list(t) for t in zip(*prs))
    boot = stats.cluster_bootstrap_delta(par, a, b, iterations=BOOTSTRAP_B, seed=SEED)
    n01, n10 = stats.paired_discordance(a, b)
    return {**row, "status": "ok", "rate_ref": float(np.mean(a)), "rate_cmp": float(np.mean(b)), "delta": boot["delta"],
            "ci90": boot["ci90"], "ci95": boot["ci95"], "mcnemar_p": stats.mcnemar_clustered(par, a, b)["p"], "mcnemar_method": MCNEMAR_METHOD,
            "tost_equivalent_descriptive": stats.tost_equivalent(boot, TOST_MARGIN)}
XR = []
for det, model in PRIMARY.items():
    XR.append(x_row("X1a_EXT3_L3_vs_L0", det, model, pairs_for(model, "EXT3-legit-L0", [f"EXT3-legit-L3-{g}" for g in RW_GENS])))
    XR.append(x_row("X1b_EXT3_L4_vs_L0", det, model, pairs_for(model, "EXT3-legit-L0", [f"EXT3-legit-L4-{g}" for g in TEST_GENERATORS])))
    x, b = rows(model, "EXT3-legit-L0")["dec5"].values, rows(model, "EXT-legit-L0")["dec5"].values
    if len(x) and len(b):
        bb = [RNG.choice(x, len(x)).mean() - RNG.choice(b, len(b)).mean() for _ in range(2000)]
        XR.append({"endpoint": "X1c_EXT3_L0_minus_EXT_L0", "detector": det, "model": model, "reference": "EXT-legit-L0", "status": "ok",
                   "n_pairs": None, "rate_ref": float(b.mean()), "rate_cmp": float(x.mean()), "delta": float(x.mean() - b.mean()),
                   "ci95": (float(np.quantile(bb, .025)), float(np.quantile(bb, .975)))})
    XR.append(x_row("X2a_14B_L3_vs_L0", det, model, pairs_for(model, "EXT-legit-L0", ["EXT-legit-L3-qwen2.5-14b"])))
    XR.append(x_row("X2b_14B_L4_vs_L0", det, model, pairs_for(model, "EXT-legit-L0", ["EXT-legit-L4-qwen2.5-14b"])))
    for L in ("L3", "L4"):   # X2c: same parents, 14B decision minus 7B decision
        d14 = rows(model, f"EXT-legit-{L}-qwen2.5-14b").set_index("parent_id")["dec5"]
        d7 = rows(model, f"EXT-legit-{L}-qwen2.5-7b").set_index("parent_id")["dec5"]
        common = sorted(set(d14.index) & set(d7.index))
        XR.append(x_row(f"X2c_scale_{L}_14B_minus_7B", det, model, [(p, int(d7[p]), int(d14[p])) for p in common], ref=f"{L} Qwen2.5-7B"))
for r in XR:
    r["qwen_rw_role"] = HV["decisions"].get("qwen2.5-7b", {}).get("rw_results_role")
pd.DataFrame(XR).to_csv(SAFE / "exploratory_extensions.csv", index=False, lineterminator="\\n")
log("exploratory extensions", len(XR), "rows")

# ---- Deviation 18: EXPLORATORY dose by MEASURED change (fixed 2026-11-29, before any detector was trained or scored) ----
# The manipulation check (deviation 5) found L2 changing the text more than L3, so the instructed level is not an ordinal
# measure of change. X3 replaces the level score of PE0 by the measured change d = 1 - cosine(parent, output), computed with
# the 03 embedder on the PE0 parents (EXT legitimate, complete L0-L4). Never in the §7 claims or the Holm families.
from phishbench import textnorm
from sentence_transformers import SentenceTransformer
TXT = {}
for p in [manifest.find_artifact(root, "records")] + [manifest.find_artifact(root, f"generated_{g}") for g in TEST_GENERATORS]:
    for r in read_gz(p):
        if r["cell"] == "EXT-legit-L0" or (r["cell"].startswith("EXT-legit-L") and r.get("generator") in TEST_GENERATORS):
            TXT[r["sample_id"]] = textnorm.detector_input(r["subject"], r["body"])
_emb = SentenceTransformer(CHANGE_EMBEDDER["repo"], revision=CHANGE_EMBEDDER["revision"], device="cpu")
_ids = sorted(TXT)
_E = _emb.encode([TXT[i] for i in _ids], batch_size=128, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
_POS = {i: k for k, i in enumerate(_ids)}
def change(child, parent): return float(1.0 - float(_E[_POS[child]] @ _E[_POS[parent]]))
def change_table(model, gens):
    l0 = rows(model, "EXT-legit-L0").set_index("sample_id")["dec5"]
    lv = {(g, L): rows(model, f"EXT-legit-{L}-{g}").set_index("parent_id") for g in gens for L in ("L1", "L2", "L3", "L4")}
    assert all(v.index.is_unique for v in lv.values()), "one output per parent, level and generator"
    out = []
    for g in gens:
        avail = set(l0.index).intersection(set().union(*[set(lv[(g, L)].index) for L in ("L1", "L2", "L3", "L4")]))   # deviation 20
        for p in sorted(avail):
            out.append({"parent": p, "generator": g, "level": "L0", "dec": int(l0[p]), "parent_dec": int(l0[p]), "change": 0.0})
            for L in ("L1", "L2", "L3", "L4"):
                if p not in lv[(g, L)].index:
                    continue
                v = lv[(g, L)].loc[p]
                out.append({"parent": p, "generator": g, "level": L, "dec": int(v["dec5"]), "parent_dec": int(l0[p]),
                            "change": change(v["sample_id"], p)})
    return pd.DataFrame(out, columns=["parent", "generator", "level", "dec", "parent_dec", "change"])
def change_gee(endpoint, t, base):
    kids = t[t["level"] != "L0"]
    sd = float(kids["change"].std()) if len(kids) > 1 else 0.0
    if not sd > 0:
        return {**base, "endpoint": endpoint, "status": "not_estimable_no_variation_in_change"}
    g = stats.gee_trend(t["dec"], t["change"] / sd, t["generator"], t["parent"])   # PE0's model, change in SD units
    ci = (float(np.exp(g["coef"] - 1.96 * g["se"])), float(np.exp(g["coef"] + 1.96 * g["se"]))) if g.get("coef") is not None else None
    return {**base, "endpoint": endpoint, "status": g["status"], "change_sd": sd, "odds_ratio_per_sd_change": g.get("odds_ratio_per_level"),
            "or_ci95": ci, "gee_coef": g.get("coef"), "gee_se": g.get("se"), "gee_p": g.get("p"),
            "n_rows": g["n_rows"], "n_clusters": g["n_clusters"]}
X3 = []
for analysis, gens in ANALYSES:
    for det, model in PRIMARY.items():
        base = {"analysis": analysis, "generators": "+".join(gens), "detector": det, "model": model}
        t = change_table(model, gens)
        X3.append(change_gee("X3a_change_L0_to_L4", t, base))
        X3.append(change_gee("X3b_change_L0_to_L3_rewriting_only", t[t["level"] != "L4"], base))
        X3.append({**base, "endpoint": "X3c_median_change_by_level", "status": "ok" if len(t) else "not_estimable_no_pairs",
                   **{f"median_change_{L}": (float(t.loc[t["level"] == L, "change"].median()) if len(t) else None)
                      for L in ("L1", "L2", "L3", "L4")}})
        kids = t[t["level"] != "L0"].copy()
        kids["bin"] = pd.qcut(kids["change"].rank(method="first"), 5, labels=False) if len(kids) >= 5 else -1
        for b in range(5):   # X3d: paired false-alarm change (output minus its parent) by quintile of measured change
            k = kids[kids["bin"] == b]
            row = {**base, "endpoint": f"X3d_change_quintile_{b + 1}", "n_pairs": int(len(k))}
            if not len(k):
                X3.append({**row, "status": "not_estimable_no_pairs"}); continue
            boot = stats.cluster_bootstrap_delta(list(k["parent"]), list(k["parent_dec"]), list(k["dec"]), iterations=BOOTSTRAP_B, seed=SEED)
            X3.append({**row, "status": "ok", "change_min": float(k["change"].min()), "change_mean": float(k["change"].mean()),
                       "change_max": float(k["change"].max()), "level_mix": json.dumps(k["level"].value_counts().sort_index().to_dict()),
                       "fpr_parent": float(k["parent_dec"].mean()), "fpr_output": float(k["dec"].mean()),
                       "delta": boot["delta"], "ci95": boot["ci95"]})
pd.DataFrame(X3).to_csv(SAFE / "exploratory_change_dose.csv", index=False, lineterminator="\\n")
log("exploratory change dose (deviation 18)", len(X3), "rows")
"""),
    md("## 5b. Deviation 19: sensitivity analyses and diagnostics (never in the §7 claims or the Holm families)"),
    code("""
# Fixed before 07 ever ran, after an external pre-results review. Aggregates only: no text leaves this run.
import re as _re
from collections import Counter as _Counter, defaultdict as _dd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
D19, REL = [], []
RECS = {}
for p in [manifest.find_artifact(root, "records"), manifest.find_artifact(root, "records_ext3")]:
    for r in read_gz(p):
        if not r["cell"].startswith("INFULL"):   # D029: INFULL twins never used
            RECS.setdefault(r["cell"], []).append(r)

# S1: attrition bounds over EVERY EXT legitimate parent; a filtered (missing) output counts as not flagged / flagged
for det, model in PRIMARY.items():
    l0 = rows(model, "EXT-legit-L0").set_index("sample_id")["dec5"]
    for g in TEST_GENERATORS:
        for L in ("L1", "L2", "L3", "L4"):
            d = rows(model, f"EXT-legit-{L}-{g}").set_index("parent_id")["dec5"].reindex(l0.index)
            lo_, hi_ = d.fillna(0).astype(int), d.fillna(1).astype(int)
            ok = len(l0) > 0
            D19.append({"endpoint": "S1_attrition_bounds", "detector": det, "model": model, "generator": g, "level": L,
                        "status": "ok" if ok else "not_estimable_no_pairs", "n_parents": int(len(l0)), "n_missing_outputs": int(d.isna().sum()),
                        "fpr_L0": float(l0.mean()) if ok else None, "fpr_kept_only": float(d.mean()) if d.notna().any() else None,
                        "fpr_lower_bound": float(lo_.mean()) if ok else None, "fpr_upper_bound": float(hi_.mean()) if ok else None,
                        "delta_lower_bound": float(lo_.mean() - l0.mean()) if ok else None,
                        "delta_upper_bound": float(hi_.mean() - l0.mean()) if ok else None})

# S2: an output rejected only because it is identical to its input (nothing to fix) counts as unchanged: decision = L0
IDENT = set()
for g in TEST_GENERATORS:
    hits = sorted(root.rglob(f"rejected_ids_{g}.json"))
    if len(hits) == 1:
        IDENT |= {sid for sid, why in json.loads(hits[0].read_text(encoding="utf-8")) if why == "identical_to_input"}
def long_table_ident(model, gens):
    # deviation 20 basis (all available outputs) plus identical-to-input rejections counted as unchanged (decision = L0)
    l0 = rows(model, "EXT-legit-L0").set_index("sample_id")["dec5"]
    out, filled = [], 0
    for g in gens:
        lv = {L: rows(model, f"EXT-legit-{L}-{g}").set_index("parent_id")["dec5"].to_dict() for L in ("L1", "L2", "L3", "L4")}
        for p in l0.index:
            recs = []
            for L in lv:
                if p in lv[L]:
                    recs.append((L, int(lv[L][p])))
                elif f"{p}|{L}|{g}" in IDENT:
                    recs.append((L, int(l0[p]))); filled += 1
            if recs:
                out.append({"parent": p, "generator": g, "level": "L0", "dec": int(l0[p])})
                out += [{"parent": p, "generator": g, "level": L, "dec": d} for L, d in recs]
    return pd.DataFrame(out, columns=["parent", "generator", "level", "dec"]), filled
for analysis, gens in ANALYSES:
    for det, model in PRIMARY.items():
        long2, filled = long_table_ident(model, gens)
        base = {"endpoint": "S2_identical_outputs_as_unchanged", "analysis": analysis, "detector": det, "model": model,
                "identical_outputs_found": int(sum(1 for s in IDENT if s.rsplit("|", 1)[-1] in gens)),
                "filled_outputs": filled, "n_parents": int(long2["parent"].nunique()) if len(long2) else 0}
        if not len(long2):
            D19.append({**base, "status": "not_estimable_no_pairs"}); continue
        gt = stats.gee_trend(long2["dec"], long2["level"].map(LEVEL_SCORE), long2["generator"], long2["parent"])
        wide = long2.pivot_table(index=["parent", "generator"], columns="level", values="dec", aggfunc="first").reset_index()
        p3 = wide.dropna(subset=["L3"]) if "L3" in wide else wide.iloc[0:0]
        b3 = (stats.cluster_bootstrap_delta(p3["parent"].values, p3["L0"].values, p3["L3"].values, iterations=BOOTSTRAP_B, seed=SEED)
              if len(p3) else {"delta": None, "ci90": None})
        D19.append({**base, "status": gt["status"], "gee_coef": gt.get("coef"), "gee_p": gt.get("p"),
                    **{f"fpr_{L}": (float(long2.loc[long2["level"] == L, "dec"].mean()) if (long2["level"] == L).any() else None)
                       for L in LEVEL_SCORE},
                    "delta_L3": b3["delta"], "delta_L3_ci90": b3["ci90"],
                    "tost_equivalent_L3": stats.tost_equivalent(b3, TOST_MARGIN) if b3["ci90"] else None})

# S3: containment leakage. A test parent whose 5-word shingles are >= 80% contained in one training/validation email
# (for example quoted inside a reply) is flagged; PE1/PE2 are recomputed without flagged parents.
def _shingles(text):
    w = textnorm.normalize(text).split()
    return {hash(" ".join(w[i:i + 5])) for i in range(max(0, len(w) - 4))}
POST, n_train = _dd(list), 0
for c in TRAIN_CELLS:
    for r in RECS.get(c, []):
        for h in _shingles(r["subject"] + " " + r["body"]):
            POST[h].append(n_train)
        n_train += 1
FLAGGED, CMAX = set(), {}
for r in RECS.get("EXT-legit-L0", []):
    s = [h for h in _shingles(r["subject"] + " " + r["body"]) if len(POST.get(h, ())) <= CONTAINMENT_MAX_POSTING]   # boilerplate skipped
    if len(s) < CONTAINMENT_MIN_SHINGLES:
        continue
    cnt = _Counter(i for h in s for i in POST.get(h, ()))
    CMAX[r["sample_id"]] = max(cnt.values()) / len(s) if cnt else 0.0
    if CMAX[r["sample_id"]] >= CONTAINMENT_THRESHOLD:
        FLAGGED.add(r["sample_id"])
for det, model in PRIMARY.items():
    for L, ep, gens in (("L3", "S3_containment_excluded_PE1", RW_GENS), ("L4", "S3_containment_excluded_PE2", TEST_GENERATORS)):
        t3 = pair_table(model, L, gens)   # deviation 20: the primary basis
        t3 = t3[~t3["parent"].isin(FLAGGED)]
        base = {"endpoint": ep, "detector": det, "model": model, "train_docs_indexed": n_train, "ext_parents_checked": len(CMAX),
                "parents_flagged": len(FLAGGED), "max_containment": max(CMAX.values()) if CMAX else None, "n_pairs": int(len(t3))}
        if not len(t3):
            D19.append({**base, "status": "not_estimable_no_pairs"}); continue
        b = stats.cluster_bootstrap_delta(t3["parent"].values, t3["L0"].values, t3[L].values, iterations=BOOTSTRAP_B, seed=SEED)
        D19.append({**base, "status": "ok", "delta": b["delta"], "ci90": b["ci90"], "ci95": b["ci95"],
                    "mcnemar_p": stats.mcnemar_clustered(t3["parent"], t3["L0"], t3[L])["p"],
                    "tost_equivalent": stats.tost_equivalent(b, TOST_MARGIN) if L == "L3" else None})

# S4: source separability. How well a plain TF-IDF classifier tells the sources apart (5-fold CV AUC); high values
# mean source artifacts a detector could exploit. Diagnostic only; no detector, threshold or cell is chosen from it.
def separability(name, cells_a, cells_b):
    xa = [textnorm.detector_input(r["subject"], r["body"]) for c in cells_a for r in RECS.get(c, [])]
    xb = [textnorm.detector_input(r["subject"], r["body"]) for c in cells_b for r in RECS.get(c, [])]
    row = {"endpoint": "S4_source_separability", "comparison": name, "n_a": len(xa), "n_b": len(xb)}
    if min(len(xa), len(xb)) < 10:
        return {**row, "status": "not_estimable_too_few"}
    pipe = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True),
                         LogisticRegression(max_iter=2000, class_weight="balanced"))
    try:
        auc = cross_val_score(pipe, xa + xb, [0] * len(xa) + [1] * len(xb), cv=StratifiedKFold(5, shuffle=True, random_state=SEED),
                              scoring="roc_auc")
        return {**row, "status": "ok", "cv_auc_mean": float(auc.mean()), "cv_auc_sd": float(auc.std())}
    except Exception as e:   # report, never hide
        return {**row, "status": f"failed: {type(e).__name__}"}
D19.append(separability("IN-legit vs EXT-legit (human originals)", ["IN-legit-L0"], ["EXT-legit-L0"]))
D19.append(separability("IN-phish vs EXT-phish (human originals)", ["IN-phish-H"], ["EXT-phish-H"]))
D19.append(separability("EXT-legit Enron vs EXT3-legit Apache (era and genre)", ["EXT-legit-L0"], ["EXT3-legit-L0"]))

# S5: calibration slope and intercept, plus 10-bin reliability data for the reliability diagrams in 08
for det, model in PRIMARY.items():
    for pool, cells_ in (("VALIDATION", ["VALIDATION"]), ("EXT human", ["EXT-legit-L0", "EXT-phish-H"]), ("IN human", ["IN-legit-L0", "IN-phish-H"])):
        d = ALL[(ALL["model_id"] == model) & (ALL["cell"].isin(cells_))]
        cal = stats.calibration_slope_intercept(d["label"].astype(float).values, d["score"].values) if len(d) else {"status": "not_estimable_no_rows"}
        D19.append({"endpoint": "S5_calibration", "detector": det, "model": model, "pool": pool, **cal})
        if len(d):
            bins = np.clip((d["score"].values * 10).astype(int), 0, 9)
            for k in range(10):
                m_ = bins == k
                REL.append({"detector": det, "model": model, "pool": pool, "bin": k, "n": int(m_.sum()),
                            "mean_score": float(d["score"].values[m_].mean()) if m_.any() else None,
                            "observed_phish_rate": float(d["label"].astype(float).values[m_].mean()) if m_.any() else None})

# S6: false-alarm profile of the human EXT legitimate originals at tau5, by length tertile, URL presence and placeholders
URL_RE = _re.compile(r"(?i)\\bhttps?\\s*:\\s*/\\s*/|\\bwww\\s*\\.")   # deviation 22: also the tokenised form of a link
prof = {}
for r in RECS.get("EXT-legit-L0", []):
    txt = r["subject"] + " " + r["body"]
    prof[r["sample_id"]] = {"words": textnorm.word_count(r["body"]), "url": bool(URL_RE.search(txt)),
                            "placeholders": len(textnorm.lock_placeholders(txt)[1])}
P = pd.DataFrame.from_dict(prof, orient="index")
if len(P) >= 3:
    P["length_tertile"] = pd.qcut(P["words"].rank(method="first"), 3, labels=["short", "mid", "long"])
    P["placeholder_bin"] = pd.cut(P["placeholders"], [-1, 0, 2, 5, 10_000], labels=["0", "1-2", "3-5", "6+"])
    for det, model in PRIMARY.items():
        d = rows(model, "EXT-legit-L0").set_index("sample_id")[["dec5"]].join(P, how="inner")
        for feat in ("length_tertile", "url", "placeholder_bin"):
            for val, grp in d.groupby(feat, observed=True):
                lo, hi = stats.wilson_ci(int(grp["dec5"].sum()), len(grp))
                D19.append({"endpoint": "S6_false_alarm_profile", "detector": det, "model": model, "feature": feat, "value": str(val),
                            "status": "ok", "n": int(len(grp)), "fpr": float(grp["dec5"].mean()), "ci95": (lo, hi)})
# S7: deviation 21. The 2022 archive contains messages dated on or after ChatGPT's release; recall at tau5 without them
NAZ_POST = set(json.loads((REPO / NAZARIO_DATES_PATH).read_text(encoding="utf-8"))["ext_phish_h_on_or_after_release_ids"])
for det, model in PRIMARY.items():
    d = rows(model, "EXT-phish-H")
    sub = d[~d["sample_id"].isin(NAZ_POST)]
    k_all, k_sub = int(d["dec5"].sum()), int(sub["dec5"].sum())
    D19.append({"endpoint": "S7_ext_phish_h_date_sensitivity", "detector": det, "model": model, "status": "ok" if len(d) else "not_estimable_no_rows",
                "n_all": int(len(d)), "n_excluded_on_or_after_2022_11_30": int(len(d) - len(sub)),
                "recall_tau5_all": float(d["dec5"].mean()) if len(d) else None, "recall_tau5_all_ci95": stats.wilson_ci(k_all, len(d)) if len(d) else None,
                "recall_tau5_excluding": float(sub["dec5"].mean()) if len(sub) else None,
                "recall_tau5_excluding_ci95": stats.wilson_ci(k_sub, len(sub)) if len(sub) else None})
pd.DataFrame(D19).to_csv(SAFE / "deviation19_sensitivity.csv", index=False, lineterminator="\\n")
pd.DataFrame(REL).to_csv(SAFE / "calibration_reliability.csv", index=False, lineterminator="\\n")
D19_COUNTS = _Counter(r["endpoint"] for r in D19)
log("deviation 19 sensitivity and diagnostics", dict(D19_COUNTS), "| EXT parents flagged by containment:", len(FLAGGED),
    "| identical outputs:", len(IDENT))
"""),
    md("## 5c. Deviation 22: format-matched analysis (EXT originals are lower-case and tokenised; AI outputs are not)"),
    code("""
# Fixed before any seal was opened. Every EXT text (L0-L4) is put into the surface format of the originals (textnorm.format_match)
# and scored by retrained copies of the detectors (tag M0fm), next to the original texts. The pre-registered endpoints above are
# unchanged. Rule: a claim about AI assistance is stated for a detector without qualification only if the original-format and the
# format-matched analysis give the same row of the claim table; otherwise the format-matched row is the claim and the difference
# is reported as an effect of restored formatting.
FM = []
def fm_paired(t, L, base):
    row = {**base, "n_pairs": int(len(t)), "n_parents": int(t["parent"].nunique()) if len(t) else 0}
    if not len(t):
        return {**row, "status": "not_estimable_no_pairs", "delta": None, "ci90": None, "mcnemar_p": None, "tost_p": None, "tost_equivalent": False}
    par, a, b = t["parent"].values, t["L0"].values, t[L].values
    boot = stats.cluster_bootstrap_delta(par, a, b, iterations=BOOTSTRAP_B, seed=SEED, return_draws=True)
    mc = stats.mcnemar_clustered(par, a, b)
    return {**row, "status": "ok", "fpr_L0": float(np.mean(a)), "fpr_level": float(np.mean(b)), "delta": boot["delta"], "ci90": boot["ci90"],
            "ci95": boot["ci95"], "mcnemar_p": mc["p"], "n01": mc["n01"], "n10": mc["n10"],
            "tost_p": stats.bootstrap_tost_p(boot["draws"], TOST_MARGIN), "tost_equivalent": stats.tost_equivalent(boot, TOST_MARGIN)}
FMT_SRC = (("original", "EXT"), ("format_matched", "FM|EXT"))
for analysis, gens in ANALYSES:
    for regime, models_ in FM_MODELS.items():
        for det, model in models_.items():
            for fmt, src in FMT_SRC:
                base = {"analysis": analysis, "regime": regime, "detector": det, "model": model, "text_format": fmt}
                long = long_table(model, gens, src)
                g = stats.gee_trend(long["dec"], long["level"].map(LEVEL_SCORE), long["generator"], long["parent"])
                FM.append({**base, "endpoint": "FM_PE0", "generators": "+".join(gens), "status": g["status"], "gee_coef": g.get("coef"),
                           "gee_p": g.get("p"), "n_parents": int(long["parent"].nunique()) if len(long) else 0,
                           **{f"fpr_{L}": (float(long.loc[long["level"] == L, "dec"].mean()) if (long["level"] == L).any() else None) for L in LEVEL_SCORE}})
                FM.append(fm_paired(pair_table(model, "L3", gens, src), "L3", {**base, "endpoint": "FM_PE1", "generators": "+".join(gens)}))
                FM.append(fm_paired(pair_table(model, "L4", TEST_GENERATORS, src), "L4",
                                    {**base, "endpoint": "FM_PE2", "generators": "+".join(TEST_GENERATORS)}))
            for L, gs in (("L3", gens), ("L4", TEST_GENERATORS)):   # how much of the paired change is due to the format
                o, f = pair_table(model, L, gs, "EXT"), pair_table(model, L, gs, "FM|EXT")
                j = o.merge(f, on=["parent", "generator"], suffixes=("_o", "_f"))
                row = {"analysis": analysis, "regime": regime, "detector": det, "model": model, "text_format": "original_minus_format_matched",
                       "endpoint": f"FM_difference_{L}", "generators": "+".join(gs), "n_pairs": int(len(j)), "n_parents": int(j["parent"].nunique()) if len(j) else 0}
                if not len(j):
                    FM.append({**row, "status": "not_estimable_no_pairs"}); continue
                bd = stats.cluster_bootstrap_delta(j["parent"].values, (j[f"{L}_f"] - j["L0_f"]).values, (j[f"{L}_o"] - j["L0_o"]).values,
                                                   iterations=BOOTSTRAP_B, seed=SEED)
                FM.append({**row, "status": "ok", "delta": bd["delta"], "ci90": bd["ci90"], "ci95": bd["ci95"]})
for key, ep in (("tost_p", "FM_PE1"), ("mcnemar_p", "FM_PE2")):   # Holm over D2 and D5, as for the primary endpoints
    for k in sorted({(r["analysis"], r["regime"], r["text_format"]) for r in FM if r["endpoint"] == ep}):
        grp = [r for r in FM if r["endpoint"] == ep and (r["analysis"], r["regime"], r["text_format"]) == k]
        adj = stats.holm({r["detector"]: r[key] for r in grp if r.get(key) is not None}) if any(r.get(key) is not None for r in grp) else {}
        for r in grp:
            r[f"holm_{key}"] = adj.get(r["detector"])
for det, model in {**FM_MODELS["R1"], **FM_DESCRIPTIVE_MODELS}.items():
    # the format alone: human legitimate emails with ordinary formatting, scored as written and format-matched
    for c in ("IN-legit-L0", "EXT2-legit-L0", "EXT3-legit-L0"):
        o, f = rows(model, c).set_index("sample_id")["dec5"], rows(model, f"FM|{c}").set_index("sample_id")["dec5"]
        ids = sorted(set(o.index) & set(f.index))
        row = {"endpoint": "FM_format_alone", "analysis": "descriptive", "regime": "R1", "detector": det, "model": model, "cell": c, "n_pairs": len(ids)}
        if not ids:
            FM.append({**row, "status": "not_estimable_no_pairs"}); continue
        a, b = o[ids].values, f[ids].values
        bt = stats.cluster_bootstrap_delta(ids, a, b, iterations=BOOTSTRAP_B, seed=SEED)
        FM.append({**row, "status": "ok", "fpr_L0": float(a.mean()), "fpr_level": float(b.mean()), "delta": bt["delta"], "ci95": bt["ci95"],
                   "mcnemar_p": stats.mcnemar_exact(*stats.paired_discordance(a, b))})
    # H2 with the format held equal: EXT minus format-matched IN
    x, y = rows(model, "EXT-legit-L0")["dec5"].values, rows(model, "FM|IN-legit-L0")["dec5"].values
    row = {"endpoint": "FM_H2_EXT_minus_format_matched_IN", "analysis": "descriptive", "regime": "R1", "detector": det, "model": model}
    if len(x) and len(y):
        bb = [RNG.choice(x, len(x)).mean() - RNG.choice(y, len(y)).mean() for _ in range(2000)]
        FM.append({**row, "status": "ok", "fpr_L0": float(y.mean()), "fpr_level": float(x.mean()), "delta": float(x.mean() - y.mean()),
                   "ci95": (float(np.quantile(bb, .025)), float(np.quantile(bb, .975)))})
    else:
        FM.append({**row, "status": "not_estimable_no_rows"})
for det, model in FM_DESCRIPTIVE_MODELS.items():   # D1, D3, D4 and the judge: descriptive, not Holm-adjusted
    for fmt, src in FMT_SRC:
        for L, gs, ep in (("L3", RW_GENS, "FM_PE1_descriptive"), ("L4", TEST_GENERATORS, "FM_PE2_descriptive")):
            FM.append(fm_paired(pair_table(model, L, gs, src), L, {"endpoint": ep, "analysis": "descriptive", "regime": "R1", "detector": det,
                                                                   "model": model, "text_format": fmt, "generators": "+".join(gs)}))
for regime, sealed in (("R1", PRIMARY), ("R2", R2_MODELS)):   # do the retrained copies decide as the sealed models did?
    for det, model in FM_MODELS[regime].items():
        cells_ = ["EXT-legit-L0"] + [f"EXT-legit-{L}-{g}" for L in ("L1", "L2", "L3", "L4") for g in TEST_GENERATORS]
        a = LOCK[(LOCK["model_id"] == sealed[det]) & LOCK["cell"].isin(cells_)].set_index(["cell", "sample_id"])["dec5"]
        b = LOCK[(LOCK["model_id"] == model) & LOCK["cell"].isin(cells_)].set_index(["cell", "sample_id"])["dec5"]
        j = pd.concat([a.rename("sealed"), b.rename("retrained")], axis=1).dropna()
        FM.append({"endpoint": "FM_replication_of_sealed_models", "analysis": "descriptive", "regime": regime, "detector": det, "model": model,
                   "status": "ok" if len(j) else "not_estimable_no_rows", "n_pairs": int(len(j)),
                   "decision_agreement": float((j["sealed"] == j["retrained"]).mean()) if len(j) else None,
                   "fpr_L0": float(j["sealed"].mean()) if len(j) else None, "fpr_level": float(j["retrained"].mean()) if len(j) else None})
pd.DataFrame(FM).to_csv(SAFE / "format_matched.csv", index=False, lineterminator="\\n")
FM_COUNTS = _Counter(r["endpoint"] for r in FM)
log("format-matched analysis (deviation 22)", dict(FM_COUNTS))
"""),
    md("## 5d. Deviation 24: EXPLORATORY X5 (a third model family) and X4 (what drives false alarms)"),
    code("""
# Fixed before any result was seen (07 run 1 was cancelled before completion and nothing of it was viewed; D054).
# Never in the section 7 claims or the Holm families.
# X5: Mistral-7B rewrote the same 1,000 EXT parents at L1-L4. Retrained detectors (tag M0g3) scored them as written and
# format-matched; the estimands are those of PE0-PE2, computed descriptively.
X5 = []
for det, model in G3_MODELS.items():
    for fmt, src in FMT_SRC:
        base = {"analysis": "exploratory_X5", "regime": "R1", "detector": det, "model": model, "text_format": fmt, "generator": GEN3_GENERATOR}
        long = long_table(model, [GEN3_GENERATOR], src)
        g = stats.gee_trend(long["dec"], long["level"].map(LEVEL_SCORE), long["generator"], long["parent"])
        X5.append({**base, "endpoint": "X5_PE0", "status": g["status"], "gee_coef": g.get("coef"), "gee_p": g.get("p"),
                   "n_parents": int(long["parent"].nunique()) if len(long) else 0,
                   **{f"fpr_{L}": (float(long.loc[long["level"] == L, "dec"].mean()) if (long["level"] == L).any() else None) for L in LEVEL_SCORE}})
        for L in ("L1", "L2", "L3", "L4"):
            X5.append(fm_paired(pair_table(model, L, [GEN3_GENERATOR], src), L, {**base, "endpoint": f"X5_{L}_vs_L0"}))
    a = rows(PRIMARY[det], "EXT-legit-L0").set_index("sample_id")["dec5"]
    b = rows(model, "EXT-legit-L0").set_index("sample_id")["dec5"]
    j = pd.concat([a.rename("sealed"), b.rename("retrained")], axis=1).dropna()
    X5.append({"analysis": "exploratory_X5", "endpoint": "X5_replication_on_EXT_L0", "regime": "R1", "detector": det, "model": model,
               "status": "ok" if len(j) else "not_estimable_no_rows", "n_pairs": int(len(j)),
               "decision_agreement": float((j["sealed"] == j["retrained"]).mean()) if len(j) else None})
pd.DataFrame(X5).to_csv(SAFE / "exploratory_model_family.csv", index=False, lineterminator="\\n")
X5_COUNTS = _Counter(r["endpoint"] for r in X5)
log("X5 model family (deviation 24)", dict(X5_COUNTS))

# X4a: which word features of the linear detectors push legitimate email over the threshold, and how AI versions change them.
# The TF-IDF models are the sealed copies trained again in 05-gen3 (they reproduce the sealed R1 models). Only features that
# occur in at least X4_MIN_DOCS EXT legitimate originals and contain no digit are reported, so no rare string leaves this run.
import joblib
import scipy.sparse as _sp
X4 = []
def coef_of(m):
    if hasattr(m, "coef_"):
        return np.asarray(m.coef_).ravel()
    return np.mean([np.asarray(c.estimator.coef_).ravel() for c in m.calibrated_classifiers_], axis=0)   # calibrated LinearSVC
L0_IDS = sorted(i for i in TXT if "|" not in i)
for det, model in X4_LINEAR.items():
    path = next((v["path"] for k, v in SEALS.items() if k == model.replace("|", "__") + ".joblib"), None)
    if path is None:
        X4.append({"endpoint": "X4a_linear_features", "detector": det, "model": model, "status": "not_estimable_no_model"}); continue
    bundle = joblib.load(path); vec, w = bundle["vectorizer"], coef_of(bundle["model"])
    names = np.asarray(vec.get_feature_names_out())
    ok = np.array([not any(ch.isdigit() for ch in n) for n in names])
    X0 = vec.transform([TXT[i] for i in L0_IDS])
    docs = np.asarray((X0 > 0).sum(axis=0)).ravel()
    keep = ok & (docs >= X4_MIN_DOCS)
    flag = rows(PRIMARY["D2"] if det == "D2" else model.replace("M0g3", "M0"), "EXT-legit-L0").set_index("sample_id")["dec5"].reindex(L0_IDS).fillna(0).values.astype(bool)
    C0 = X0.multiply(w).tocsr()
    mf = np.asarray(C0[flag].mean(axis=0)).ravel() if flag.any() else np.zeros(len(names))
    mn = np.asarray(C0[~flag].mean(axis=0)).ravel() if (~flag).any() else np.zeros(len(names))
    diff = np.where(keep, mf - mn, -np.inf)
    for r_, k in enumerate(np.argsort(-diff)[:X4_TOP]):
        if np.isfinite(diff[k]):
            X4.append({"endpoint": "X4a_features_of_false_alarms", "detector": det, "model": model, "status": "ok", "rank": r_ + 1,
                       "feature": names[k], "weight": float(w[k]), "docs": int(docs[k]), "n_flagged": int(flag.sum()),
                       "mean_contribution_flagged": float(mf[k]), "mean_contribution_not_flagged": float(mn[k])})
    for L in ("L1", "L2", "L3", "L4"):   # paired change in each feature's contribution, AI version minus its own original
        gens = TEST_GENERATORS if L == "L4" else RW_GENS
        kids = [i for i in TXT if i.endswith(tuple(f"|{L}|{g}" for g in gens))]
        if not kids:
            continue
        par = [i.split("|")[0] for i in kids]
        CK = vec.transform([TXT[i] for i in kids]).multiply(w).tocsr()
        CP = vec.transform([TXT[i] for i in par]).multiply(w).tocsr()
        d = np.asarray((CK - CP).mean(axis=0)).ravel()
        d = np.where(keep, d, np.nan)
        order = np.argsort(np.nan_to_num(d, nan=0.0))
        for direction, idx in (("toward_phishing", order[::-1][:X4_TOP // 2]), ("toward_legitimate", order[:X4_TOP // 2])):
            for k in idx:
                if np.isfinite(d[k]) and d[k] != 0:
                    X4.append({"endpoint": f"X4b_feature_change_{L}", "detector": det, "model": model, "status": "ok", "direction": direction,
                               "feature": names[k], "weight": float(w[k]), "docs": int(docs[k]), "n_pairs": len(kids),
                               "mean_change_in_contribution": float(d[k]), "mean_score_change_total": float(np.asarray((CK - CP).sum(axis=1)).mean())})

# X4c: a fixed cue lexicon (any detector). False-alarm rate of the human originals with and without each cue, and how often an
# AI version adds or removes the cue, with the false-alarm change in those pairs.
import re as _re4
CUE_RE = {k: _re4.compile(v) for k, v in X4_CUES.items()}
has = {i: {k: bool(rx.search(t)) for k, rx in CUE_RE.items()} for i, t in TXT.items()}
for det, model in PRIMARY.items():
    d0 = rows(model, "EXT-legit-L0").set_index("sample_id")["dec5"]
    for cue in CUE_RE:
        for present in (True, False):
            ids = [i for i in d0.index if i in has and has[i][cue] == present]
            k_, n_ = int(d0[ids].sum()), len(ids)
            lo, hi = stats.wilson_ci(k_, n_) if n_ else (None, None)
            X4.append({"endpoint": "X4c_cue_false_alarm_rate_L0", "detector": det, "model": model, "status": "ok" if n_ else "not_estimable_no_rows",
                       "cue": cue, "cue_present": present, "n": n_, "fpr": k_ / n_ if n_ else None, "ci95": (lo, hi)})
    for L in ("L1", "L2", "L3", "L4"):
        gens = TEST_GENERATORS if L == "L4" else RW_GENS
        t = pair_table(model, L, gens)
        if not len(t):
            continue
        sid = [f"{p_}|{L}|{g_}" for p_, g_ in zip(t["parent"], t["generator"])]
        for cue in CUE_RE:
            a_ = np.array([has.get(p_, {}).get(cue, False) for p_ in t["parent"]])
            b_ = np.array([has.get(s_, {}).get(cue, False) for s_ in sid])
            for change, m_ in (("added", ~a_ & b_), ("removed", a_ & ~b_), ("unchanged", a_ == b_)):
                n_ = int(m_.sum())
                X4.append({"endpoint": f"X4c_cue_change_{L}", "detector": det, "model": model, "status": "ok", "cue": cue, "change": change,
                           "n_pairs": n_, "share_of_pairs": n_ / len(t),
                           "fpr_L0": float(t["L0"].values[m_].mean()) if n_ else None, "fpr_level": float(t[L].values[m_].mean()) if n_ else None})
pd.DataFrame(X4).to_csv(SAFE / "exploratory_false_alarm_features.csv", index=False, lineterminator="\\n")
X4_COUNTS = _Counter(r["endpoint"][:4] for r in X4)
log("X4 false-alarm features (deviation 24)", dict(_Counter(r["endpoint"] for r in X4)))
"""),
    md("## 6. Per-row predictions (D009: IDs only), claims (§7) and manifest"),
    code("""
pred = ALL.merge(pd.Series({k: v["level"] for k, v in meta.items()}, name="level"), left_on="sample_id", right_index=True, how="left")
pred[["model_id", "cell", "sample_id", "parent_id", "label", "level", "score", "dec5", "dec1"]].to_csv(
    SAFE / "per_row_predictions.csv.gz", index=False, compression="gzip", lineterminator="\\n")
def decide(p0, p1, p2):
    if p1["status"] != "ok":
        pe1 = "not_estimable"
    else:
        lo, hi = p1["ci90"]
        pe1 = "equivalent" if p1["tost_equivalent"] and p1["holm_tost_p"] < 0.05 else ("increase" if lo > 0 and p1["mcnemar_p"] < 0.05 else "inconclusive")
    pe2 = ("not_estimable" if p2["status"] != "ok" else "increase" if p2["holm_mcnemar_p"] < 0.05 and p2["delta"] > 0 else
           "decrease" if p2["holm_mcnemar_p"] < 0.05 and p2["delta"] < 0 else "not_significant")
    pe0 = ("rising" if p0.get("gee_p") is not None and p0["gee_p"] < 0.05 and p0["gee_coef"] > 0 else
           "falling" if p0.get("gee_p") is not None and p0["gee_p"] < 0.05 and p0["gee_coef"] < 0 else "flat_or_not_estimable")
    # deviation 19: the same decision structure as the pre-registered §7 table, worded so that no outcome claims more than
    # it shows (equivalence is not absence; a null composition test is not proof; source shift is not shown to be the sole
    # cause; every effect is conditional on the quality-filtered AI outputs)
    COND = "; conditional on quality-filtered AI outputs"
    table = {("equivalent", "not_significant"): "consistent with source shift: paraphrase-level rewriting stays within the +/-3 pp equivalence margin and "
                                                "no composition effect was detected; this does not show that source shift is the sole cause" + COND,
             ("equivalent", "increase"): "the composition intervention (L4) raises false alarms, while paraphrase-level rewriting stays within the "
                                         "+/-3 pp margin" + COND,
             ("increase", "increase"): "equivalence not established and rewriting raises false alarms (90% CI above 0, clustered McNemar); "
                                       "composition also raises them" + COND,
             ("increase", "not_significant"): "equivalence not established and rewriting raises false alarms (90% CI above 0, clustered McNemar); "
                                              "no composition effect detected" + COND}
    text = table.get((pe1, pe2), "inconclusive: report CIs, no directional claim" + COND)
    if pe2 == "decrease":
        text += "; AI-composed legitimate mail is flagged LESS often; phishing recall is judged separately (security implication)"
    return {"PE0": pe0, "PE1": pe1, "PE2": pe2, "claim": text}
def claim(det):
    prim = lambda store: next(r for r in store if r["analysis"] == "primary" and r["regime"] == "R1" and r["detector"] == det)
    out = decide(prim(PE0), prim(PE1), prim(PE2))
    fm = lambda ep, fmt: next(r for r in FM if r["endpoint"] == ep and r["analysis"] == "primary" and r["regime"] == "R1"
                              and r["detector"] == det and r["text_format"] == fmt)
    matched = decide(fm("FM_PE0", "format_matched"), fm("FM_PE1", "format_matched"), fm("FM_PE2", "format_matched"))
    agree = (out["PE1"], out["PE2"]) == (matched["PE1"], matched["PE2"])
    return {**out, "format_matched": matched, "format_matched_agrees": agree,   # deviation 22
            "reported_claim": out["claim"] if agree else matched["claim"] + "; from the format-matched analysis, because the original-format "
                              "analysis differs (" + out["PE1"] + ", " + out["PE2"] + "), which is reported as an effect of restored formatting",
            "rw_primary_generators": RW_GENS,
            "mitigations_passing_all": [r["mitigation"] for r in PE3 if r["analysis"] == "primary" and r["detector"] == det and r["passes_all"]]}
CLAIMS = {det: claim(det) for det in PRIMARY}
manifest.write_json(SAFE / "claims.json", CLAIMS)
manifest.write_json(SAFE / "thresholds.json", TAU)
txt_leak = pred.columns.intersection(["subject", "body"]).tolist()
n_prim = lambda store: sum(r["analysis"] == "primary" for r in store)
GATES = {"all_seals_verified": SEAL_OK, "human_validation_decisions_applied": True,
         "primary_endpoints_present": n_prim(PE0) == 4 and n_prim(PE1) == 4 and n_prim(PE2) == 4 and n_prim(PE3) == 12,
         "per_row_file_has_no_text_columns": not txt_leak,
         "exploratory_extensions_computed": len(XR) == 7 * len(PRIMARY),
         "exploratory_change_dose_computed": len(X3) == 8 * len(ANALYSES) * len(PRIMARY),
         "deviation19_sensitivity_computed": (D19_COUNTS["S1_attrition_bounds"] == 4 * len(TEST_GENERATORS) * len(PRIMARY)
                                              and D19_COUNTS["S2_identical_outputs_as_unchanged"] == len(ANALYSES) * len(PRIMARY)
                                              and D19_COUNTS["S3_containment_excluded_PE1"] == len(PRIMARY)
                                              and D19_COUNTS["S3_containment_excluded_PE2"] == len(PRIMARY)
                                              and D19_COUNTS["S4_source_separability"] == 3 and D19_COUNTS["S5_calibration"] == 3 * len(PRIMARY)
                                              and D19_COUNTS["S7_ext_phish_h_date_sensitivity"] == len(PRIMARY)),
         "per_generator_endpoints_computed": len(PEG) == 2 * len(TEST_GENERATORS) * len(PRIMARY),
         "format_matched_computed": (all(FM_COUNTS[e] == 8 * len(ANALYSES) for e in ("FM_PE0", "FM_PE1", "FM_PE2"))
                                     and FM_COUNTS["FM_difference_L3"] == FM_COUNTS["FM_difference_L4"] == 4 * len(ANALYSES)
                                     and FM_COUNTS["FM_replication_of_sealed_models"] == 4 and FM_COUNTS["FM_format_alone"] == 18),
         "x5_model_family_computed": X5_COUNTS["X5_PE0"] == 2 * len(G3_MODELS) and X5_COUNTS["X5_replication_on_EXT_L0"] == len(G3_MODELS),
         "x4_false_alarm_features_computed": X4_COUNTS["X4a_"] > 0 and X4_COUNTS["X4c_"] > 0}
manifest.write_json(SAFE / "run_manifest.json", {"notebook": "07_Confirmatory_Evaluation", "status": "COMPLETED" if all(GATES.values()) else "COMPLETED_WITH_GATE_FAILURES",
                    "gates": GATES, "seals": {k: v["found"] for k, v in SEALS.items()}, "claims": CLAIMS, "params": PARAMS, "environment": ENV,
                    "selftest": SELFTEST, "runtime_seconds": round(time.time() - T0, 1), "files": manifest.file_hashes(SAFE)})
log("CLAIMS", json.dumps(CLAIMS, indent=1)); log("gates", GATES); assert all(GATES.values())
"""),
]
write_notebook(OUT, cells, gpu=False)
print("wrote", OUT)
