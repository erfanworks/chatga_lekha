#!/usr/bin/env python3
"""Download Ben-10 Chittagong audio (test + train) from Hugging Face.

Run from the project root. Audio goes to data/external/ben10_chittagong/audio/
(test) and data/external/ben10_chittagong/train_audio/ (train).
License: CC0-1.0 (bengaliAI/Ben-10 card).
"""
import argparse, json, os, urllib.request, urllib.parse

ap = argparse.ArgumentParser()
ap.add_argument("--dev-only", action="store_true", help="download only the 34 dev_r42 clips (a few MB)")
args = ap.parse_args()

BASE = "https://huggingface.co/datasets/bengaliAI/Ben-10/resolve/main/"
DATA = "data/external/ben10_chittagong"

def dl(path, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return True
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    urllib.request.urlretrieve(BASE + urllib.parse.quote(path), dest)
    return os.path.getsize(dest) > 0

manifest = json.load(open(f"{DATA}/test_manifest.json", encoding="utf-8"))
if args.dev_only:
    dev = json.load(open(f"{DATA}/manifest_dev_r42.json", encoding="utf-8"))
    dev_files = {d["file"] for d in dev}
    manifest = [m for m in manifest if m["file"] in dev_files]
    print(f"dev-only: {len(manifest)} clips")
ok = 0
for m in manifest:
    if dl(f"valid/{m['orig_name']}", f"{DATA}/{m['file']}"):
        ok += 1
print(f"test audio: {ok}/{len(manifest)}")

if args.dev_only:
    raise SystemExit(0)
train = json.load(open(f"{DATA}/train_manifest.json", encoding="utf-8"))
ok = 0
for i, r in enumerate(train, 1):
    dest = f"{DATA}/train_audio/" + r["file_name"].replace(" ", "_")
    if dl(r["hf_path"], dest):
        ok += 1
    if i % 200 == 0:
        print(f"train {i}/{len(train)}")
print(f"train audio: {ok}/{len(train)}")
