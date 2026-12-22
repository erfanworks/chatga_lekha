#!/usr/bin/env python3
"""Draft the read-aloud prompts for the companion app's recording page.

Source: ChatgaiyyaAlap (CC BY 4.0), Chittagonian column. The output is a DRAFT:
Md approves (or edits) every sentence before release.

Rules:
- NFC, NBSP → space; 4-9 words; Bengali letters and basic punctuation only.
- Approved unconditional canonical_map entries are applied (variant_map.json);
  sentences with the context-dependent forms (তোই, বালা) are left out.
- Test data never becomes a prompt: anything that equals or shares a 3-word
  sequence with the locked-1 test set or with Ben-10 dev/test (r42) transcripts
  is excluded, comparing raw and canonical forms on both sides, so recordings made from prompts can be used for training.

Modes (run from the project root):
  python3 -I tools/draft_record_prompts.py
      random draft (seed 21) -> data/sentences/record_prompts_draft.json only.
  python3 -I tools/draft_record_prompts.py --curated data/sentences/record_prompts_curated.json
      Md-approved curated list (prompts-1): every listed source row must pass all the rules
      above and its text must equal the canonical form computed here; then writes
      data/sentences/record_prompts.json and the app asset assets/prompts/record_prompts.json.
"""
import argparse
import csv
import json
import os
import random
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N_PROMPTS = 30
SEED = 21


def norm(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s.replace("\u00a0", " "))).strip()


def words(s):
    return re.findall(r"[\u0980-\u09FF]+", s)


def trigrams(ws):
    return {tuple(ws[i:i + 3]) for i in range(len(ws) - 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--curated", help="approved curated list (ids + source_row + text)")
    args = ap.parse_args()

    vm = json.load(open(os.path.join(ROOT, "data/external/ben10_chittagong/variant_map.json"), encoding="utf-8"))
    cmap = {norm(k): norm(v) for k, v in vm["canonical_map"].items()}
    context_forms = {"তোই", "বালা"}
    for k in list(cmap):
        if k in context_forms:
            del cmap[k]

    # Held-out text: locked-1 test set + Ben-10 dev/test transcripts.
    held_sent, held_tri = set(), set()

    def add_held(ws):
        # Raw and canonical forms both (v27): an অ্যাঁই/আঁই spelling difference must not hide a match.
        for form in (ws, [cmap.get(w, w) for w in ws]):
            held_sent.add(" ".join(form))
            held_tri.update(trigrams(form))

    ts = json.load(open(os.path.join(ROOT, "data/sentences/test_set.json"), encoding="utf-8"))
    for s in ts["sentences"]:
        for key in ("spoken", "expected", "md_spoken_form"):
            if s.get(key):
                add_held(words(norm(s[key])))
    for name in ("manifest_dev_r42.json", "manifest_test_r42.json"):
        for m in json.load(open(os.path.join(ROOT, "data/external/ben10_chittagong", name), encoding="utf-8")):
            add_held(words(norm(m["transcript"])))

    eligible, seen = [], set()
    with open(os.path.join(ROOT, "data/external/chatgaiyyaalap/Dataset_Chittagong_2.0.csv"), encoding="utf-8") as f:
        for row_no, row in enumerate(csv.reader(f), start=1):
            if row_no == 1 or len(row) < 2:
                continue
            src = norm(row[1])
            if not re.fullmatch(r"[\u0980-\u09FF ,।?!]+", src):
                continue
            ws = words(src)
            if not 4 <= len(ws) <= 9 or any(w in context_forms for w in ws):
                continue
            canon_ws = [cmap.get(w, w) for w in ws]
            key = " ".join(canon_ws)
            if key in seen:
                continue
            seen.add(key)
            if key in held_sent or " ".join(ws) in held_sent:
                continue
            if trigrams(canon_ws) & held_tri or trigrams(ws) & held_tri:
                continue
            text = src
            for w, c in zip(ws, canon_ws):
                if w != c:
                    text = re.sub(rf"(?<![\u0980-\u09FF]){re.escape(w)}(?![\u0980-\u09FF])", c, text)
            if not re.search(r"[।?!]$", text):
                text += "।"
            eligible.append({"source_row": row_no, "source_text": src, "text": text,
                             "standard_bn": norm(row[0]), "canonicalized": text.rstrip("।?!") != src.rstrip("।?!")})

    if args.curated:
        return write_curated(args.curated, {e["source_row"]: e for e in eligible}, len(eligible))

    random.Random(SEED).shuffle(eligible)
    picked = sorted(eligible[:N_PROMPTS], key=lambda e: e["source_row"])
    for i, e in enumerate(picked, start=1):
        e["id"] = f"p{i:02d}"
    out = {
        "version": "prompts-draft-1",
        "status": "draft_pending_md_approval",
        "source": "ChatgaiyyaAlap (CC BY 4.0, DOI 10.17632/wtms9xbkkw.1), Chittagonian column",
        "rules": "NFC; 4-9 words; approved canonical_map applied (তোই/বালা sentences excluded); "
                 "no exact or 3-word overlap with locked-1 test set or Ben-10 dev/test r42 (raw and canonical forms on both sides)",
        "eligible_count": len(eligible),
        "prompts": [{k: e[k] for k in ("id", "text", "standard_bn", "source_text", "source_row", "canonicalized")}
                    for e in picked],
    }
    dst = os.path.join(ROOT, "data/sentences/record_prompts_draft.json")
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    # The app asset now holds the approved list; the random draft never overwrites it.
    print(f"eligible {len(eligible)}, picked {len(picked)} -> {dst} (app asset untouched)")
    return 0


def write_curated(path, by_row, eligible_count):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        cur = json.load(f)
    errors, prompts = [], []
    for p in cur["prompts"]:
        e = by_row.get(p["source_row"])
        if e is None:
            errors.append(f'{p["id"]}: source row {p["source_row"]} fails the rules (length, context form, test overlap or duplicate)')
            continue
        if norm(p["text"]) != e["text"]:
            errors.append(f'{p["id"]}: text {p["text"]!r} != canonical {e["text"]!r}')
            continue
        prompts.append({"id": p["id"], "text": e["text"], "standard_bn": e["standard_bn"],
                        "source_text": e["source_text"], "source_row": e["source_row"]})
    if len({p["id"] for p in cur["prompts"]}) != len(cur["prompts"]):
        errors.append("duplicate ids")
    if errors:
        print("CURATED LIST REJECTED:\n  " + "\n  ".join(errors))
        return 1
    out = {"version": cur["version"], "status": cur["status"], "approved": cur.get("approved"),
           "source": "ChatgaiyyaAlap (CC BY 4.0, DOI 10.17632/wtms9xbkkw.1), Chittagonian column",
           "eligible_count": eligible_count, "prompts": prompts}
    dst = os.path.join(ROOT, "data/sentences/record_prompts.json")
    with open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    app_dst = os.path.join(ROOT, "assets/prompts/record_prompts.json")
    os.makedirs(os.path.dirname(app_dst), exist_ok=True)
    with open(app_dst, "w", encoding="utf-8") as f:
        json.dump({"version": out["version"], "status": out["status"],
                   "prompts": [{"id": p["id"], "text": p["text"], "source_text": p["source_text"]} for p in prompts]},
                  f, ensure_ascii=False, indent=1)
    print(f"curated {cur['version']} ({cur['status']}): {len(prompts)} prompts verified -> {dst} and {app_dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
