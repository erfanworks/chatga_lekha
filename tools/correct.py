#!/usr/bin/env python3
"""Correction layer prototype: DP word segmentation + vocab correction.

Usage: correct.py in_hyp.json out_hyp.json
Segmentation runs over grapheme clusters (never splits a conjunct or
vowel sign), and no produced word may start with a combining mark.
1. Strip spaces from hypothesis -> grapheme sequence.
2. DP segmentation maximizing LM trigram score over vocabulary words
   (corpus_v2 vocab); OOV spans allowed with per-grapheme penalty.
3. Word correction: OOV segmented words replaced by nearest vocab word
   (grapheme edit distance <= 2) when LM score improves.
"""
import json, os, math, sys, unicodedata

BASE = os.environ.get('CHATGA_BASE', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = f'{BASE}/data/external/ben10_chittagong'
ARPA = f'{DATA}/chatgaiya_lm_v3.arpa'
MAXLEN = 10  # graphemes
OOV_GRAPHEME_PENALTY = float(sys.argv[4]) if len(sys.argv) > 4 else -2.5
WORD_BONUS = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0

def graphemes(s):
    out, cur = [], ''
    for ch in s:
        cat = unicodedata.category(ch)
        if cur and (cat.startswith('M') or ch in '‍‌' or cur.endswith('্')):
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ch
    if cur:
        out.append(cur)
    return out

def starts_with_mark(g):
    return unicodedata.category(g[0]).startswith('M')

vocab = set()
for line in open(f'{DATA}/corpus_v2.txt', encoding='utf-8'):
    vocab.update(line.split())
vocab = set(unicodedata.normalize('NFC', w) for w in vocab)
vocab_g = {}
for w in vocab:
    g = tuple(graphemes(w))
    if g and not starts_with_mark(g[0]):
        vocab_g[g] = w
by_len = {}
for g, w in vocab_g.items():
    by_len.setdefault(len(g), set()).add(g)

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
    hist = (('<s>',) + tuple(hist))[-2:] if len(hist) < 2 else tuple(hist)[-2:]
    g3 = hist + (word,)
    if g3 in lm_p:
        return math.log(max(lm_p[g3], 1e-12))
    b3 = lm_bow.get(hist, 1.0)
    g2 = (hist[1], word)
    if g2 in lm_p:
        return math.log(max(b3 * lm_p[g2], 1e-12))
    return math.log(max(b3 * lm_bow.get((hist[1],), 1.0) * lm_p.get((word,), lm_p[('<unk>',)]), 1e-12))

def edit_distance(a, b):
    la, lb = len(a), len(b)
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        prev = cur
    return prev[lb]

vocab_by_first = {}
for g, w in vocab_g.items():
    vocab_by_first.setdefault(g[0], []).append((g, w))

def segment(gs):
    n = len(gs)
    dp = [dict() for _ in range(n + 1)]
    dp[0]['<s>'] = (0.0, ())
    for pos in range(n + 1):
        if not dp[pos]:
            continue
        if len(dp[pos]) > 12:
            dp[pos] = dict(sorted(dp[pos].items(), key=lambda kv: kv[1][0], reverse=True)[:12])
        if pos < n and starts_with_mark(gs[pos]):
            # a word cannot start with a combining mark: force-attach to previous
            for last, (score, words) in list(dp[pos].items()):
                if words:
                    nw = words[:-1] + (words[-1] + gs[pos],)
                    tgt = dp[pos + 1]
                    key = nw[-1]
                    if key not in tgt or score > tgt[key][0]:
                        tgt[key] = (score, nw)
            continue
        for last, (score, words) in list(dp[pos].items()):
            hist = tuple(['<s>'] + list(words))[-2:]
            for L in range(1, MAXLEN + 1):
                if pos + L > n:
                    break
                cand_g = tuple(gs[pos:pos + L])
                if cand_g in by_len.get(L, ()):
                    cand = vocab_g[cand_g]
                    ns = score + lm_ln(cand, hist) + WORD_BONUS
                    tgt = dp[pos + L]
                    if cand not in tgt or ns > tgt[cand][0]:
                        tgt[cand] = (ns, words + (cand,))
            for L in range(2, 6):
                if pos + L > n:
                    break
                cand_g = tuple(gs[pos:pos + L])
                if cand_g in vocab_g:
                    continue
                cand = ''.join(cand_g)
                ns = score + lm_ln('<unk>', hist) + OOV_GRAPHEME_PENALTY * L
                tgt = dp[pos + L]
                if cand not in tgt or ns > tgt[cand][0]:
                    tgt[cand] = (ns, words + (cand,))
    best = None
    for last, (score, words) in dp[n].items():
        s = score + lm_ln('</s>', tuple(['<s>'] + list(words))[-2:])
        if best is None or s > best[0]:
            best = (s, words)
    return list(best[1]) if best else []

def correct_words(words):
    out = []
    for w in words:
        g = graphemes(w)
        if w in vocab or len(g) < 3:
            out.append(w)
            continue
        hist = tuple(['<s>'] + out)[-2:]
        best_w, best_s = w, lm_ln(w, hist)
        for cg, c in vocab_by_first.get(g[0], []):
            if abs(len(cg) - len(g)) > 2:
                continue
            d = edit_distance(g, list(cg))
            if d <= 2:
                s = lm_ln(c, hist) - 0.7 * d
                if s > best_s:
                    best_s, best_w = s, c
        out.append(best_w)
    return out

inp = json.load(open(sys.argv[1], encoding='utf-8'))
out = []
for h in inp:
    text = h['hypotheses'][0]
    chars = unicodedata.normalize('NFC', text).replace(' ', '')
    chars = ''.join(c for c in chars if ('\u0980' <= c <= '\u09ff' and c not in 'ৰৱ') or c.isdigit())
    words = correct_words(segment(graphemes(chars)))
    out.append({"file": h['file'], "hypotheses": [' '.join(words)]})
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done', len(out))
for o in out[:3]:
    print(o['file'], '->', o['hypotheses'][0][:120])
