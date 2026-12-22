# AGENT BUNDLE V5 (Muse, 2026-12-19)

এই বান্ডলটা পেস্ট করলে docs/-এ FINETUNE_KIT.md ও PRONOUN_EVIDENCE.md হিসেবে ফাইল করো, tools/-এ দুটি স্ক্রিপ্ট রাখো। আগের v4 বান্ডলের ডেটা (corpus, LM v2, manifest) আগের মতোই চলবে।

---

# Fine-tune স্টার্টার কিট — এজেন্টের জন্য (Muse, 2026-12-19)

Phase 0-র সিদ্ধান্ত: zero-shot CTC-র CER 87% — LM/সংশোধনে voice চলবে না। মূল পথ Ben-10 train চট্টগ্রাম অডিওতে CTC fine-tune। এই কিটে ডাউনলোড, ডেটা-প্রস্তুতি ও মূল্যায়নের সব তৈরি; এজেন্ট শুধু training চালাবে।

## তৈরি জিনিস (যাচাই করা)

- `tools/download_ben10_train.py` — 1,406 train ক্লিপ HF থেকে নামায় (CC0-1.0), resumable, skip-existing। 3 ক্লিপ দিয়ে পরীক্ষা করা হয়েছে। আনুমানিক মোট আকার ~1.0 GB (নমুনা গড় 0.74 MB/ক্লিপ থেকে অনুমান; আসল আকার ডাউনলোডের পর মাপবে)। অডিও git-এ তুলবে না।
- `tools/prepare_finetune_data.py` — train/dev/test JSONL বানায়। চালিয়ে যাচাই করা: train 1,406 ক্লিপ / 54,538 টোকেন / 9,230 type; dev 34; test 140 (test-এ কখনো train নয়)।
- `data/external/ben10_chittagong/finetune_train.jsonl` ইত্যাদি — `transcript` ক্ষেত্র measure.py-র normalization-এ পরিষ্কার করা; `transcript_raw` মূল রূপ।
- `data/external/ben10_chittagong/ctc_char_vocab.json` — train transcript থেকে 59টি অক্ষরের CTC inventory (spaceসহ)।
- `data/external/ben10_chittagong/variant_map_proposal.json` — বানান-রীতি ম্যাপের প্রস্তাব (Md-এর সিদ্ধান্ত বাকি; training-এ প্রয়োগ নয়, output স্তরে)।
- LM যাচাই: `corpus_v2.txt` ও `chatgaiya_lm_v2.arpa` ঠিক আছে (পুনর্নির্মাণে হুবহু একই ARPA পাওয়া গেছে)। আগের `corpus_v2_stats.json`-এর 2,812 সংখ্যাটা ভুল ছিল (মাঝের ফাইলে দ্বিগুণ গণনা); সঠিক হিসাব `corpus_v3_stats.json`-এ: 5,415 লাইন, 75,877 টোকেন।

## Training পরিকল্পনা

1. ডাউনলোড: `python3 tools/download_ben10_train.py` তারপর `python3 tools/prepare_finetune_data.py` আবার চালিয়ে `audio_present` 1,406 নিশ্চিত করো ও মোট ঘণ্টা রিপোর্ট করো (প্রত্যাশা ~6.5 ঘণ্টা, পেপার অনুযায়ী)।
2. মডেল বাছাই (দুটোই মাপবে, সিদ্ধান্ত dev দিয়ে):
   - ক) Omnilingual ASR CTC 300M — sherpa-onnx-এ সরাসরি চলে, int8 ~235 MB+ (কিবোর্ডে আলাদা ডাউনলোড মডিউল লাগবে)। 40 সেকেন্ডের বেশি অডিও নেয় না; আমাদের ক্লিপ তার নিচে।
   - খ) IndicWav2Vec-Bengali CTC — Bengali-নির্দিষ্ট; sherpa-onnx-এ চালাতে রূপান্তর লাগবে, রূপান্তরের ধাপ রিপোর্টে লিখবে।
3. CTC training: transcript যেমন আছে (Ben-10 রীতি: আঁই + তুঁই ধাঁচ) তেমনই রাখো; canonical ম্যাপ training-এ প্রয়োগ কোরো না। Character-level CTC, vocab = ctc_char_vocab.json। Feature encoder প্রথম কয়েক epoch freeze করে পরে unfreeze; SpecAugment; learning rate ও epoch dev CER দেখে ঠিক করবে, প্রতিটি run-এর config লগ রাখবে।
4. Md-এর Mac (MPS) থাকলে সেখানেই চালাও; সময় বেশি লাগলে প্রথমে 200 ক্লিপের ছোট run-এ pipeline যাচাই করে তারপর পুরো run।
5. মূল্যায়ন: প্রতিটি checkpoint-এ `tools/measure.py` দিয়ে dev (34) মাপো; সেরা checkpoint একবার test (140)-এ মাপো। প্রথম মাইলফলক: **test CER ≤ 55%, dialect recall ≥ 15%** (পেপারের fine-tuned: CER 45%, recall 20%)।
6. Fine-tuned মডেলের ওপর `tools/correct.py` সংশোধন স্তর আবার মাপো — acoustic ভালো হলে LM-এর লাভ বাড়ার কথা; সংখ্যা রিপোর্টে দেবে।
7. Export: সেরা মডেল sherpa-onnx int8-এ রূপান্তর করে আকার ও latency (ফোনে/এমুলেটরে) মাপো। Top-3-এর জন্য নিজস্ব beam search-ই পথ (sherpa-onnx Kotlin API N-best দেয় না — v4 জবাবে বিস্তারিত)।

## রিপোর্টে যা থাকবে

ডাউনলোডের মোট আকার ও ঘণ্টা, প্রতিটি run-এর config, dev/test CER-WER-recall টেবিল (zero-shot 98.4%/87.3%/1.8%-এর সঙ্গে তুলনাসহ), সংশোধন স্তরের আগের/পরের সংখ্যা, export করা মডেলের আকার ও latency, আর ব্যর্থ run থাকলে কারণ। কোনো সংখ্যা অনুমান করে বসাবে না।

## বানান নোট

সর্বনামের প্রমাণ `PRONOUN_EVIDENCE.md`-তে: Ben-10 বাস্তব বক্তৃতায় আঁই ধাঁচ, দ্বিতীয় পুরুষে সব উৎসে তুঁই/তোঁয়ার। Canonical সিদ্ধান্ত Md-এর; তুমি কোনো রূপ লক কোরো না। Md সিদ্ধান্ত দিলে variant ম্যাপ output স্তরে বসবে।

---

# সর্বনামের বানান — প্রমাণ (Muse, 2026-12-19)

Md-এর canonical সিদ্ধান্তের জন্য তিনটি উৎসে সর্বনামের রূপ গুনে দেখা হয়েছে। কোনো রূপ লক করা হয়নি; চূড়ান্ত সিদ্ধান্ত Md-এর।

## গণনা

| রূপ | Ben-10 train (1,406 ক্লিপ) | Ben-10 valid (174 ক্লিপ) | ChatgaiyyaAlap (4,009 বাক্য) |
|---|---|---|---|
| আঁই | 946 | 49 | 0 |
| অ্যাঁই | 0 | 0 | 461 |
| আঁর | 622 | 39 | 0 |
| অ্যাঁর | 0 | 0 | 445 |
| আঁরা | 254 | 11 | 0 |
| অ্যাঁরা | 0 | 0 | 86 |
| আঁরে | 205 | 14 | 0 |
| অ্যাঁরে | 0 | 0 | 138 |
| তোই | 5 | 0 | 0 |
| তুঁই | 87 | 7 | 203 |
| তোয়ার | 0 | 0 | 0 |
| তোঁয়ার | 125 | 12 | 158 |

পদ্ধতি: NFC normalization, শব্দ-সীমানা অনুযায়ী গণনা।

## যা বোঝা যায়

- প্রথম পুরুষে দুই রীতি পরিষ্কারভাবে আলাদা: বাস্তব বক্তৃতার transcript (Ben-10, 1,580 ক্লিপ) সবসময় আঁই/আঁর/আঁরা/আঁরে লেখে; ChatgaiyyaAlap (লিখিত ডেটাসেট) সবসময় অ্যাঁই ধাঁচ লেখে। দুটোই প্রচলিত রীতি, একটা ভুল নয়।
- দ্বিতীয় পুরুষে তিন উৎসই একমত: তুঁই/তোঁয়ার। Md-এর উদাহরণের তোই/তোয়ার রূপ ডেটায় প্রায় নেই (তোই মাত্র 5 বার, তোয়ার 0 বার)।
- তাই প্রমাণ-ভিত্তিক প্রস্তাব (Md ঠিক করবেন): **আঁই ধাঁচ (প্রথম পুরুষ) + তুঁই/তোঁয়ার (দ্বিতীয় পুরুষ)** — Ben-10-এর বাস্তব বক্তৃতা-রীতির সঙ্গে মেলে, আর Md-এর নিজের আঁই ধাঁচের খসড়ার সঙ্গেও মেলে। শুধু তোই → তুঁই বদলাতে হয়। বিকল্প: Md চাইলে তোই-কে canonical রেখে তুঁই-কে variant করা যায়; সেটা তাঁর নিজের বানান-অগ্রাধিকার।

## Fine-tune-এর ওপর প্রভাব

- CTC fine-tune Ben-10 transcript যেমন আছে তেমনই শিখবে (আঁই + তুঁই ধাঁচ)। Canonical সিদ্ধান্ত training আটকায় না।
- Canonical রূপ প্রয়োগ হবে output স্তরে: `variant_map_proposal.json`-এর ম্যাপ দিয়ে model-এর আউটপুট ও lexicon এক রীতিতে আনা হবে। Md সিদ্ধান্ত দিলে ম্যাপের দিক চূড়ান্ত হবে; ততদিন ম্যাপ প্রস্তাব মাত্র।

---

# tools/download_ben10_train.py
```python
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
```

# tools/prepare_finetune_data.py
```python
#!/usr/bin/env python3
"""Prepare fine-tune JSONL splits for Chittagonian CTC ASR.
Train: Ben-10 train Chittagong (1,406). Dev: valid dev 34. Test: valid test 140 (never train on test).
Transcripts normalized exactly like tools/measure.py. Audio paths resolved if downloaded.
Usage: prepare_finetune_data.py [base_dir]  (default data/external/ben10_chittagong)
"""
import json, os, re, sys, unicodedata, wave, collections

PUNCT = '।,.;:!?()[]{}"\'“”‘’—–-<>'
def norm(s):
    s = unicodedata.normalize('NFC', s or '').replace('<>', ' ')
    for p in PUNCT: s = s.replace(p, ' ')
    return re.sub(r'\s+', ' ', s).strip()

def dur(path):
    try:
        with wave.open(path) as w: return round(w.getnframes() / w.getframerate(), 2)
    except Exception: return None

def main():
    base = sys.argv[1] if len(sys.argv) > 1 else 'data/external/ben10_chittagong'
    train = json.load(open(os.path.join(base, 'train_manifest.json'), encoding='utf-8'))
    dev = json.load(open(os.path.join(base, 'manifest_dev.json'), encoding='utf-8'))
    test = json.load(open(os.path.join(base, 'manifest_test.json'), encoding='utf-8'))
    def rows(items, audio_dir, name_key):
        out = []
        for it in items:
            fname = it[name_key].replace(' ', '_')
            path = os.path.join(audio_dir, fname)
            out.append({'file': path, 'orig_name': it[name_key], 'transcript_raw': it['transcript'],
                        'transcript': norm(it['transcript']), 'duration_s': dur(path) if os.path.exists(path) else it.get('duration_s'),
                        'audio_present': os.path.exists(path)})
        return out
    splits = {'train': rows(train, os.path.join(base, 'train_audio'), 'file_name'),
              'dev': rows(dev, base, 'file'), 'test': rows(test, base, 'file')}
    stats = {}
    for name, rs in splits.items():
        with open(os.path.join(base, f'finetune_{name}.jsonl'), 'w', encoding='utf-8') as f:
            for r in rs: f.write(json.dumps(r, ensure_ascii=False) + '\n')
        durs = [r['duration_s'] for r in rs if r['duration_s']]
        stats[name] = {'clips': len(rs), 'audio_present': sum(r['audio_present'] for r in rs),
                       'tokens': sum(len(r['transcript'].split()) for r in rs),
                       'types': len(set(w for r in rs for w in r['transcript'].split())),
                       'hours_known': round(sum(durs) / 3600, 2) if durs else None,
                       'clips_over_30s': sum(1 for d in durs if d > 30)}
    json.dump(stats, open(os.path.join(base, 'finetune_stats.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(stats, ensure_ascii=False, indent=1))

if __name__ == '__main__': main()
```

# variant_map_proposal.json
```json
{"alternative_if_md_prefers_his_own_spelling":{"তুঁই":"তোই","তোঁয়ার":"তোয়ার"},"evidence":{"ben10_train_1406":{"অ্যাঁই":0,"অ্যাঁর":0,"আঁই":946,"আঁর":622,"তুঁই":87,"তোঁয়ার":125,"তোই":5,"তোয়ার":0},"ben10_valid_174":{"অ্যাঁই":0,"আঁই":49,"তুঁই":7,"তোঁয়ার":12,"তোই":0},"chatgaiyyaalap_4009":{"অ্যাঁই":461,"অ্যাঁর":445,"আঁই":0,"আঁর":0,"তুঁই":203,"তোঁয়ার":158,"তোই":0}},"note":"Canonical direction awaits Md's decision. Counts from PRONOUN_EVIDENCE.md (2026-12-19). Apply at output/lexicon layer, not to ASR training transcripts.","proposed_canonical":{"অ্যাঁই":"আঁই","অ্যাঁর":"আঁর","অ্যাঁরা":"আঁরা","অ্যাঁরে":"আঁরে","তোই":"তুঁই","তোয়ার":"তোঁয়ার"},"status":"proposal_only_not_locked"}```
