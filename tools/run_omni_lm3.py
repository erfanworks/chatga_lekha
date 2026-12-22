#!/usr/bin/env python3
"""CTC beam search v3: trie-soft lexicon constraint + LM v2.

Usage: run_omni_lm3.py ALPHA BETA SPLIT(dev|test|all)
- Char extension allowed freely if the growing word stays a prefix of some
  vocabulary word; otherwise a per-char penalty applies (soft constraint).
- Word completion (space): LM score + beta; OOV word penalty if not in vocab.
- Vocabulary/LM from corpus_v2 (ChatgaiyyaAlap + Ben-10 train Chittagong).
"""
import json, os, math, time, sys, unicodedata
import numpy as np

BASE = os.environ.get('CHATGA_BASE', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_DIR = f'{BASE}/models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-v2-int8-2026-02-05'
DATA = f'{BASE}/data/external/ben10_chittagong'
ARPA = f'{DATA}/chatgaiya_lm_v2.arpa'
ALPHA = float(sys.argv[1]); BETA = float(sys.argv[2]); SPLIT = sys.argv[3] if len(sys.argv) > 3 else 'all'
BEAM = 50
OOV_WORD_PENALTY = -3.0
NONTRIE_CHAR_PENALTY = -1.0

id2tok = {}
for line in open(f'{MODEL_DIR}/tokens.txt', encoding='utf-8'):
    p = line.rstrip('\n').rsplit(' ', 1)
    if len(p) == 2:
        id2tok[int(p[1])] = p[0]
SPACE_ID = [i for i, t in id2tok.items() if t == ' '][0]
BLANK_ID = 0

def allowed(tok_id):
    if tok_id in (BLANK_ID, SPACE_ID):
        return True
    t = id2tok.get(tok_id, '')
    if not t or t.startswith('<'):
        return False
    for ch in t:
        if '\u0980' <= ch <= '\u09ff' and ch not in 'ৰৱ':
            continue
        if ch.isdigit():
            continue
        return False
    return True

ALLOWED = set(i for i in id2tok if allowed(i))

vocab = set()
for line in open(f'{DATA}/corpus_v2.txt', encoding='utf-8'):
    vocab.update(line.split())
vocab = set(unicodedata.normalize('NFC', w) for w in vocab)
prefixes = set()
for w in vocab:
    for i in range(1, len(w) + 1):
        prefixes.add(w[:i])

lm_p, lm_bow = {}, {}
for line in open(ARPA, encoding='utf-8'):
    line = line.strip()
    if not line or line.startswith('\\') or line.startswith('ngram'):
        continue
    parts = line.split('\t')
    if len(parts) < 2:
        continue
    gram = tuple(parts[1].split())
    lm_p[gram] = 10 ** float(parts[0])
    if len(parts) > 2:
        lm_bow[gram] = 10 ** float(parts[2])

def lm_ln(word, hist):
    for n in (3, 2, 1):
        h = hist[-(n - 1):] if n > 1 else ()
        gram = h + (word,)
        if gram in lm_p:
            p = lm_p[gram]
            for m in range(n + 1, 4):
                p *= lm_bow.get(hist[-(m - 1):], 1.0)
            return math.log(max(p, 1e-12))
    return math.log(lm_p.get(('<unk>',), 1e-8))

def word_score(word, hist_words):
    hist = tuple(['<s>'] + hist_words)[-2:]
    s = ALPHA * lm_ln(word, hist) + BETA
    if word not in vocab:
        s += OOV_WORD_PENALTY
    return s

def beam_search(idx, vals):
    T = idx.shape[0]
    NEG = -1e30
    beam = {(): [0.0, NEG, 0.0, (), '']}
    for t in range(T):
        cands = [(int(idx[t, j]), float(vals[t, j])) for j in range(idx.shape[1])
                 if int(idx[t, j]) in ALLOWED]
        if not any(c[0] == BLANK_ID for c in cands):
            continue
        new_beam = {}
        def add(prefix, pb, pnb, lm, words, cur):
            if prefix in new_beam:
                e = new_beam[prefix]
                e[0] = np.logaddexp(e[0], pb)
                e[1] = np.logaddexp(e[1], pnb)
            else:
                new_beam[prefix] = [pb, pnb, lm, words, cur]
        for prefix, (pb, pnb, lm, words, cur) in beam.items():
            total = np.logaddexp(pb, pnb)
            for tok, lp in cands:
                if tok == BLANK_ID:
                    add(prefix, total + lp, NEG, lm, words, cur)
                elif prefix and prefix[-1] == tok:
                    add(prefix, NEG, pb + lp, lm, words, cur)
                    ncur = cur + id2tok[tok]
                    pen = 0.0 if unicodedata.normalize('NFC', ncur) in prefixes else NONTRIE_CHAR_PENALTY
                    add(prefix + (tok,), NEG, pnb + lp, lm + pen, words, ncur)
                elif tok == SPACE_ID:
                    if not cur:
                        continue
                    nlm = lm + word_score(unicodedata.normalize('NFC', cur), list(words))
                    add(prefix + (tok,), NEG, total + lp, nlm, words + (cur,), '')
                else:
                    ncur = cur + id2tok[tok]
                    pen = 0.0 if unicodedata.normalize('NFC', ncur) in prefixes else NONTRIE_CHAR_PENALTY
                    add(prefix + (tok,), NEG, total + lp, lm + pen, words, ncur)
        scored = sorted(new_beam.items(),
                        key=lambda kv: np.logaddexp(kv[1][0], kv[1][1]) + kv[1][2],
                        reverse=True)[:BEAM]
        beam = dict(scored)
    finals = []
    for prefix, (pb, pnb, lm, words, cur) in beam.items():
        ws = list(words) + ([cur] if cur else [])
        extra = 0.0
        if cur:
            extra += word_score(unicodedata.normalize('NFC', cur), list(words))
        if ws:
            extra += ALPHA * lm_ln('</s>', tuple(['<s>'] + ws)[-2:])
        finals.append((float(np.logaddexp(pb, pnb)) + lm + extra, ' '.join(ws)))
    finals.sort(reverse=True)
    out, seen = [], set()
    for _, text in finals:
        if text and text not in seen:
            seen.add(text)
            out.append(text)
        if len(out) == 3:
            break
    return out or ['']

manifest = json.load(open(f'{DATA}/test_manifest.json', encoding='utf-8'))
if SPLIT == 'dev':
    manifest = manifest[:34]
elif SPLIT == 'test':
    manifest = manifest[34:]
out = []
t0 = time.time()
for i, m in enumerate(manifest, 1):
    name = os.path.basename(m['file']).replace('.wav', '.npz')
    d = np.load(f'{DATA}/logits_cache/{name}')
    hyps = beam_search(d['idx'], d['vals'].astype(np.float64))
    out.append({"file": m['file'], "hypotheses": hyps})
    if i % 20 == 0:
        print(f'{i}/{len(manifest)} elapsed {time.time()-t0:.0f}s', flush=True)
outname = f'hyp_omni_lm3_a{ALPHA}_b{BETA}_{SPLIT}.json'
json.dump(out, open(f'{DATA}/{outname}', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done', len(out), 'in', round(time.time() - t0), 's ->', outname)
for o in out[:3]:
    print(o['file'], '->', o['hypotheses'][0][:120])
