#!/usr/bin/env python3
"""Download Ben-10 Chittagong train audio (1,406 clips, CC0-1.0) from Hugging Face.
Resumable: skips files that already exist with non-zero size.
Usage: download_ben10_train.py [manifest] [out_dir] [--limit N]
Default manifest: data/external/ben10_chittagong/train_manifest.json
"""
import json, os, sys, urllib.parse, urllib.request

BASE = "https://huggingface.co/datasets/bengaliAI/Ben-10/resolve/main/"

def main():
    manifest = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'data/external/ben10_chittagong/train_manifest.json'
    out_dir = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'data/external/ben10_chittagong/train_audio'
    limit = None
    if '--limit' in sys.argv:
        limit = int(sys.argv[sys.argv.index('--limit') + 1])
    items = json.load(open(manifest, encoding='utf-8'))
    if limit: items = items[:limit]
    os.makedirs(out_dir, exist_ok=True)
    ok = skip = fail = 0
    for i, it in enumerate(items, 1):
        dest = os.path.join(out_dir, it['file_name'].replace(' ', '_'))
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            skip += 1; continue
        url = BASE + urllib.parse.quote(it['hf_path'])
        try:
            urllib.request.urlretrieve(url, dest)
            ok += 1
        except Exception as e:
            fail += 1; print(f'FAIL {it["file_name"]}: {e}')
        if i % 100 == 0: print(f'{i}/{len(items)} ok={ok} skip={skip} fail={fail}')
    print(f'done ok={ok} skip={skip} fail={fail} total={len(items)}')

if __name__ == '__main__':
    main()
