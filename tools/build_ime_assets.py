#!/usr/bin/env python3
"""IME-এর asset তৈরি: data/ime/roman_rules.json আর data/lexicon/lexicon.json থেকে
android/ime/src/main/assets/-এ NFC করা কপি।

Phase 1-এ অভিধান ছোট (seed), তাই JSON asset; Phase 2-এ SQLite আসবে।
চালাও (প্রজেক্ট রুট থেকে): python3 tools/build_ime_assets.py
"""
import json
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "android", "ime", "src", "main", "assets")


def nfc(x):
    if isinstance(x, str):
        return unicodedata.normalize("NFC", x.replace("\u00a0", " "))
    if isinstance(x, list):
        return [nfc(v) for v in x]
    if isinstance(x, dict):
        return {nfc(k): nfc(v) for k, v in x.items()}
    return x


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(ROOT, "data", "ime", "roman_rules.json"), encoding="utf-8") as f:
        rules = nfc(json.load(f))
    with open(os.path.join(ROOT, "data", "lexicon", "lexicon.json"), encoding="utf-8") as f:
        lex = nfc(json.load(f))

    entries = []
    for e in lex:
        word = e["chatgaiya"].strip()
        if not word:
            continue
        roman = e.get("roman") or []
        if isinstance(roman, str):
            roman = [roman] if roman else []
        entries.append({
            "w": word,
            "variants": [v for v in e.get("variants", []) if v],
            "roman": [r.strip().lower() for r in roman if r.strip()],
            "freq": int(e.get("frequency", 0)),
        })
    seed = {"source": "data/lexicon/lexicon.json", "count": len(entries), "entries": entries}

    with open(os.path.join(OUT, "roman_rules.json"), "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(OUT, "lexicon_seed.json"), "w", encoding="utf-8") as f:
        json.dump(seed, f, ensure_ascii=False, separators=(",", ":"))
    print(f"wrote roman_rules.json ({rules['version']}) and lexicon_seed.json ({len(entries)} entries) to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
