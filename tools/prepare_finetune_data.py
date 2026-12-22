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
    dev = json.load(open(os.path.join(base, 'manifest_dev_r42.json'), encoding='utf-8'))
    test = json.load(open(os.path.join(base, 'manifest_test_r42.json'), encoding='utf-8'))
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
