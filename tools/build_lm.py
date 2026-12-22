#!/usr/bin/env python3
"""Build a modified Kneser-Ney trigram ARPA LM with normalized backoff weights.

Usage: build_lm.py corpus.txt out.arpa [--order 3]
Backoff weights satisfy the ARPA normalization condition exactly:
  sum_w P(w|h) = 1  for every history h,
computed bottom-up as bow(h) = (1 - sum_seen p) / sum_unseen P_lower.
Pure Python; for production, rebuild with KenLM lmplz and compare.
"""
import sys, math, collections

def main():
    corpus_path, out_path = sys.argv[1], sys.argv[2]
    order = 3
    if '--order' in sys.argv:
        order = int(sys.argv[sys.argv.index('--order') + 1])

    sents = []
    with open(corpus_path, encoding='utf-8') as f:
        for line in f:
            toks = line.split()
            if toks:
                sents.append(['<s>'] + toks + ['</s>'])

    vocab = set()
    for s in sents:
        vocab.update(s)
    vocab.add('<unk>')
    vocab.discard('<s>')  # <s> is never predicted
    V = len(vocab) + 1

    counts = [collections.Counter() for _ in range(order + 1)]
    for s in sents:
        for n in range(1, order + 1):
            for i in range(len(s) - n + 1):
                counts[n][tuple(s[i:i + n])] += 1

    # continuation counts
    left_ctx = [collections.defaultdict(set) for _ in range(order + 2)]
    for n in range(2, order + 1):
        for gram in counts[n]:
            left_ctx[n][gram[1:]].add(gram[0])
    cont = [collections.Counter() for _ in range(order + 1)]
    for w in vocab:
        cont[1][(w,)] = len(left_ctx[2][(w,)]) if (w,) in left_ctx[2] else 0
    for n in range(2, order):
        for gram in counts[n]:
            cont[n][gram] = len(left_ctx[n + 1][gram]) if gram in left_ctx[n + 1] else 0

    def discounts(n):
        c = counts[n] if n == order else cont[n]
        n1 = sum(1 for v in c.values() if v == 1)
        n2 = sum(1 for v in c.values() if v == 2)
        n3 = sum(1 for v in c.values() if v == 3)
        n4 = sum(1 for v in c.values() if v == 4)
        if n1 == 0 or n2 == 0:
            return (0.5, 1.0, 1.5)
        Y = n1 / (n1 + 2 * n2)
        D1 = 1 - 2 * Y * (n2 / n1)
        D2 = 2 - 3 * Y * (n3 / n2) if n3 else 1.0
        D3 = 3 - 4 * Y * (n4 / n3) if n3 and n4 else 1.5
        return (max(D1, 0.05), max(D2, 0.05), max(D3, 0.05))

    def discounts_counts(n):
        c = counts[n]
        n1 = sum(1 for v in c.values() if v == 1)
        n2 = sum(1 for v in c.values() if v == 2)
        n3 = sum(1 for v in c.values() if v == 3)
        n4 = sum(1 for v in c.values() if v == 4)
        if n1 == 0 or n2 == 0:
            return (0.5, 1.0, 1.5)
        Y = n1 / (n1 + 2 * n2)
        D1 = 1 - 2 * Y * (n2 / n1)
        D2 = 2 - 3 * Y * (n3 / n2) if n3 else 1.0
        D3 = 3 - 4 * Y * (n4 / n3) if n3 and n4 else 1.5
        return (max(D1, 0.05), max(D2, 0.05), max(D3, 0.05))

    def D_of(c, ds):
        return ds[0] if c == 1 else (ds[1] if c == 2 else ds[2])

    probs = [dict() for _ in range(order + 1)]
    bow = [dict() for _ in range(order + 1)]

    # unigram: continuation probability, epsilon for zero-count, renormalized
    total_cont = sum(cont[1].values()) or 1
    eps = 0.5 / total_cont
    raw = {w: (cont[1][(w,)] / total_cont if cont[1][(w,)] > 0 else eps) for w in vocab}
    z = sum(raw.values())
    for w, p in raw.items():
        probs[1][(w,)] = p / z

    # full lower-order probability P_n(w | hist) with backoff, memoized per (n, hist, w) via recursion
    from functools import lru_cache

    # seen sets per history per order. For order < max, a history whose
    # continuation counts are all zero (e.g. <s>-initial histories) falls
    # back to raw counts so every trigram context exists as a bigram
    # (required by KenLM/arpa2fst).
    seen = [collections.defaultdict(set) for _ in range(order + 1)]
    use_counts_hist = [set() for _ in range(order + 1)]
    for n in range(2, order + 1):
        use = counts[n] if n == order else cont[n]
        for gram, c in use.items():
            if c > 0:
                seen[n][gram[:-1]].add(gram[-1])
        if n < order:
            for gram, c in counts[n].items():
                if c > 0 and gram[:-1] not in seen[n]:
                    use_counts_hist[n].add(gram[:-1])
                    seen[n][gram[:-1]].add(gram[-1])
                elif c > 0:
                    seen[n][gram[:-1]].add(gram[-1])

    def full_prob(n, hist, w):
        # probability at order n (hist length n-1)
        if n == 1:
            return probs[1].get((w,), probs[1][('<unk>',)])
        gram = hist + (w,)
        if gram in probs[n]:
            return probs[n][gram]
        return bow[n].get(hist, 1.0) * full_prob(n - 1, hist[1:], w)

    for n in range(2, order + 1):
        ds = discounts(n)
        use = counts[n] if n == order else cont[n]
        by_hist = collections.defaultdict(list)
        for gram, c in use.items():
            if c > 0:
                by_hist[gram[:-1]].append((gram, c))
        if n < order:
            # histories with zero continuation mass: use raw counts
            ds_counts = discounts_counts(n)
            for hist in use_counts_hist[n]:
                items = [(g, c) for g, c in counts[n].items() if g[:-1] == hist and c > 0]
                denom = sum(c for _, c in items)
                for gram, c in items:
                    probs[n][gram] = max(c - D_of(c, ds_counts), 0.0) / denom
                by_hist[hist] = items
            # histories mixing: add count-only grams with continuation formula floor
            for hist, items in list(by_hist.items()):
                if hist in use_counts_hist[n]:
                    continue
                extra = [(g, c) for g, c in counts[n].items()
                         if g[:-1] == hist and c > 0 and g not in probs[n]]
                if extra:
                    denom = sum(c for _, c in items)
                    for gram, c in extra:
                        probs[n][gram] = max(1 - D_of(1, ds), 0.0) / denom
                    by_hist[hist] = items + extra
        for hist, items in by_hist.items():
            if n < order and hist in use_counts_hist[n]:
                continue
            denom = sum(c for _, c in items if n == order or hist not in use_counts_hist[n])
            base_items = [(g, c) for g, c in items if (n == order or cont[n].get(g, 0) > 0)]
            denom = sum(c for _, c in base_items)
            for gram, c in base_items:
                probs[n][gram] = max(c - D_of(c, ds), 0.0) / denom
        # backoff weights from the normalization condition:
        # bow = (1 - sum_seen p) / sum_unseen P_lower, and
        # sum_unseen P_lower = 1 - sum_seen P_lower (lower order is normalized)
        for hist, items in by_hist.items():
            seen_words = seen[n][hist]
            sum_seen = sum(probs[n][hist + (w,)] for w in seen_words)
            sum_seen_lower = sum(full_prob(n - 1, hist[1:], w) for w in seen_words)
            sum_unseen_lower = 1.0 - sum_seen_lower
            if sum_unseen_lower <= 1e-12:
                bow[n][hist] = 0.0
            else:
                bow[n][hist] = max(1.0 - sum_seen, 0.0) / sum_unseen_lower

    # verify normalization on sample histories
    def check(hist):
        return sum(full_prob(order, hist, w) for w in vocab)

    samples = [('<s>',), ('<s>', '<s>')]
    for gram in list(counts[2])[:5]:
        samples.append(gram)
    for h in samples:
        hh = h[-(order - 1):] if len(h) >= order - 1 else (('<s>',) * (order - 1 - len(h)) + h)
        print('norm check', hh, round(check(hh), 6))

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\\data\\\n')
        for n in range(1, order + 1):
            f.write(f'ngram {n}={len(probs[n]) + (1 if n == 1 else 0)}\n')
        f.write('\n')
        for n in range(1, order + 1):
            f.write(f'\\{n}-grams:\n')
            if n == 1:
                # <s> entry required by KenLM/arpa2fst: prob ~0, with backoff weight
                b = bow[2].get(('<s>',), 1.0)
                f.write(f'-99.000000\t<s>\t{math.log10(max(b, 1e-12)):.6f}\n')
            for gram in sorted(probs[n]):
                p = probs[n][gram]
                if p <= 0:
                    continue
                line = f'{math.log10(p):.6f}\t' + ' '.join(gram)
                if n < order and gram in bow[n + 1]:
                    b = bow[n + 1][gram]
                    if b > 0:
                        line += f'\t{math.log10(b):.6f}'
                f.write(line + '\n')
            f.write('\n')
        f.write('\\end\\\n')

    def sent_logprob(s):
        lp = 0.0
        for i in range(1, len(s)):
            hist = tuple(s[max(0, i - (order - 1)):i])
            while len(hist) < order - 1:
                hist = ('<s>',) + hist
            lp += math.log10(max(full_prob(order, hist, s[i]), 1e-12))
        return lp

    total_lp = sum(sent_logprob(s) for s in sents)
    total_toks = sum(len(s) - 1 for s in sents)
    print(f'vocab={V} sentences={len(sents)} tokens={total_toks} train_ppl={10 ** (-total_lp / total_toks):.2f}')

if __name__ == '__main__':
    main()
