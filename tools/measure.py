#!/usr/bin/env python3
"""Phase 0 ASR measurement: WER, CER (grapheme), top-3, dialect recall.

Usage: measure.py manifest.json hypotheses.json [--lexicon lexicon_candidates.json]
manifest: [{"file": ..., "transcript": ...}]
hypotheses: [{"file": ..., "hypotheses": ["best", "2nd", "3rd"]}]  (1+ entries)
Normalization (documented): Unicode NFC; remove <> markers and punctuation
(। , . ; : ! ? ( ) [ ] { } " ' “ ” ‘ ’ — – -); collapse whitespace.
CER uses grapheme clusters (Bengali conjuncts/vowel signs stay intact).
Dialect recall: share of reference words that are Chittagonian lexicon forms
(chatgaiya side of lexicon_candidates.json, excluding forms identical to
their standard_bn) and appear in the best hypothesis.
"""
import sys, json, re, unicodedata, collections

PUNCT = '।,.;:!?()[]{}"\'“”‘’—–-<>'

def normalize(s):
    s = unicodedata.normalize('NFC', s or '')
    s = s.replace('<>', ' ')
    for p in PUNCT:
        s = s.replace(p, ' ')
    return re.sub(r'\s+', ' ', s).strip()

def graphemes(s):
    # Bengali grapheme clusters: a base char plus following marks
    # (Mn/Mc/Me incl. vowel signs া ি ু ে and ঁ), virama chains join the
    # next consonant into the same cluster (conjuncts stay intact).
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

def edit_distance(a, b):
    la, lb = len(a), len(b)
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        prev = cur
    return prev[lb]

def main():
    manifest = json.load(open(sys.argv[1], encoding='utf-8'))
    hyps = {h['file']: h['hypotheses'] for h in json.load(open(sys.argv[2], encoding='utf-8'))}
    dialect_forms = set()
    if '--lexicon' in sys.argv:
        lex = json.load(open(sys.argv[sys.argv.index('--lexicon') + 1], encoding='utf-8'))
        for e in lex:
            if e['chatgaiya'] != e['standard_bn']:
                dialect_forms.add(normalize(e['chatgaiya']))

    tot_w_err = tot_w_ref = 0
    tot_c_err = tot_c_ref = 0
    tot_cp_err = tot_cp_ref = 0
    exact1 = top3 = n = 0
    d_hit = d_tot = 0
    per_clip = []
    for m in manifest:
        ref = normalize(m['transcript'])
        hs = [normalize(h) for h in hyps.get(m['file'], [''])]
        if not hs:
            hs = ['']
        ref_w, hyp_w = ref.split(), hs[0].split()
        we = edit_distance(ref_w, hyp_w)
        ce = edit_distance(graphemes(ref.replace(' ', '')), graphemes(hs[0].replace(' ', '')))
        cpe = edit_distance(list(ref.replace(' ', '')), list(hs[0].replace(' ', '')))
        tot_w_err += we; tot_w_ref += len(ref_w)
        tot_c_err += ce; tot_c_ref += len(graphemes(ref.replace(' ', '')))
        tot_cp_err += cpe; tot_cp_ref += len(ref.replace(' ', ''))
        exact1 += int(ref == hs[0])
        top3 += int(ref in hs[:3])
        n += 1
        if dialect_forms:
            ref_d = [w for w in ref_w if w in dialect_forms]
            hyp_set = collections.Counter(hyp_w)
            hit = 0
            for w in ref_d:
                if hyp_set[w] > 0:
                    hit += 1
                    hyp_set[w] -= 1
            d_hit += hit; d_tot += len(ref_d)
        per_clip.append({"file": m['file'], "wer": round(we / max(len(ref_w), 1), 3),
                         "ref_words": len(ref_w), "hyp": hs[0][:120]})

    result = {
        "clips": n,
        "WER": round(tot_w_err / max(tot_w_ref, 1), 4),
        "CER_grapheme": round(tot_c_err / max(tot_c_ref, 1), 4),
        "CER_codepoint": round(tot_cp_err / max(tot_cp_ref, 1), 4),
        "exact_top1_rate": round(exact1 / n, 4),
        "exact_top3_rate": round(top3 / n, 4),
        "dialect_recall": round(d_hit / d_tot, 4) if d_tot else None,
        "dialect_ref_words": d_tot,
        "ref_words": tot_w_ref,
    }
    print(json.dumps(result, ensure_ascii=False, indent=1))
    with open('measure_result.json', 'w', encoding='utf-8') as f:
        json.dump({"summary": result, "per_clip": per_clip}, f, ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
