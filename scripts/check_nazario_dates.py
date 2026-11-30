"""Date the Nazario 2022 messages (deviation 21): how many of the EXT-phish-H test messages are dated on or after
ChatGPT's public release (30 November 2022). Reads only the Date header per message; writes counts and sample IDs, never text.

Usage: python scripts/check_nazario_dates.py <phishing-2022 file> <records.jsonl.gz> <out.json>
The file is the public https://monkey.org/~jose/phishing/phishing-2022 (hash-checked against results/01_data/source_receipts.json).
"""
import email.utils
import gzip
import hashlib
import json
import mailbox
import sys
from collections import Counter

RELEASE = "2022-11-30"


def main(mbox_path: str, records_path: str, out: str) -> None:
    sha = hashlib.sha256(open(mbox_path, "rb").read()).hexdigest()
    receipts = json.load(open("results/01_data/source_receipts.json", encoding="utf-8"))
    if sha != receipts["nazario/2022"]["sha256"]:
        sys.exit("the file does not match the committed receipt; nothing written")
    dates = {}
    box = mailbox.mbox(mbox_path, create=False)
    try:
        for i, m in enumerate(box):   # same index as phishbench.loaders.load_nazario_mbox (sample_id nazario2022:<i>)
            try:
                dates[str(i)] = email.utils.parsedate_to_datetime(str(m.get("Date"))).strftime("%Y-%m-%d")
            except Exception:
                dates[str(i)] = None
    finally:
        box.close()
    kept = [r["native_id"] for r in (json.loads(l) for l in gzip.open(records_path, "rt", encoding="utf-8"))
            if r["cell"] == "EXT-phish-H"]
    d = {i: dates.get(i) for i in kept}
    res = {
        "source_sha256": sha,
        "chatgpt_public_release": RELEASE,
        "messages_in_file": len(dates),
        "ext_phish_h_total": len(kept),
        "ext_phish_h_unparseable_date": sum(v is None for v in d.values()),
        "ext_phish_h_by_month": dict(sorted(Counter((v or "none")[:7] for v in d.values()).items())),
        "ext_phish_h_on_release_day": sorted(f"nazario2022:{i}" for i, v in d.items() if v == RELEASE),
        "ext_phish_h_after_release_day": sorted(f"nazario2022:{i}" for i, v in d.items() if v and v > RELEASE),
    }
    res["ext_phish_h_on_or_after_release_ids"] = sorted(res["ext_phish_h_on_release_day"] + res["ext_phish_h_after_release_day"])
    json.dump(res, open(out, "w", encoding="utf-8", newline="\n"), indent=2)
    print({k: (v if not isinstance(v, list) else len(v)) for k, v in res.items()})


if __name__ == "__main__":
    main(*sys.argv[1:4])
