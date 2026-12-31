#!/usr/bin/env python3
"""Character n-gram LM (interpolated Kneser-Ney) over the CTC character set.

Why characters: a word LM fused into CTC beam search without in-word look-ahead lets the
search skip spaces (see tools/lm_beam_decode.py). A character LM scores every emitted
character, including the word boundary, so skipping spaces is not free, and unknown words
still get a sensible score.

Tokens: the CTC vocabulary characters (no blank); a space becomes "|"; "</s>" ends a line.
Lines are padded with (order-1) "<s>". Characters outside the CTC vocabulary are dropped
(counted and reported). Fixed, untuned settings: order 6, discount 0.75.

  P_n(w|h) = max(c(h,w) - D, 0) / c(h)  +  D * N1+(h .) / c(h) * P_{n-1}(w|h')
Highest order uses raw counts; lower orders use continuation counts N1+(. h w).
P_0 is uniform over the token set. If c(h) = 0 the model backs off to P_{n-1} directly.

Self-check (run as a script): prints sum_w P(w|h) for sample histories, which must be 1.
  char_lm.py corpus.txt ctc_char_vocab.json [--order 6]
"""
import collections
import json
import math
import sys
import unicodedata

SPACE = "|"
BOS = "<s>"
EOS = "</s>"


class CharLM:
    def __init__(self, corpus_path, vocab_chars, order=6, discount=0.75):
        self.order, self.D = order, discount
        self.chars = [c for c in vocab_chars if c != " "]
        self.tokens = self.chars + [SPACE, EOS]
        allowed = set(self.chars)
        self.dropped = collections.Counter()
        counts = [collections.Counter() for _ in range(order + 1)]
        lines = 0
        with open(corpus_path, encoding="utf-8") as f:
            for line in f:
                text = " ".join(unicodedata.normalize("NFC", line).split())
                if not text:
                    continue
                toks = []
                for ch in text:
                    if ch == " ":
                        if toks and toks[-1] != SPACE:
                            toks.append(SPACE)
                    elif ch in allowed:
                        toks.append(ch)
                    else:
                        self.dropped[ch] += 1
                while toks and toks[-1] == SPACE:
                    toks.pop()
                if not toks:
                    continue
                lines += 1
                s = [BOS] * (order - 1) + toks + [EOS]
                for i in range(order - 1, len(s)):
                    counts[order][tuple(s[i - order + 1:i + 1])] += 1
        self.lines = lines
        # continuation counts for lower orders: N1+(. g) over distinct left extensions
        self.c = {order: counts[order]}
        for n in range(order - 1, 0, -1):
            cn = collections.Counter()
            for g in self.c[n + 1]:
                cn[g[1:]] += 1
            self.c[n] = cn
        # per-history totals and number of distinct followers
        self.tot, self.n1 = {}, {}
        for n in range(1, order + 1):
            tot, n1 = collections.Counter(), collections.Counter()
            for g, v in self.c[n].items():
                tot[g[:-1]] += v
                n1[g[:-1]] += 1
            self.tot[n], self.n1[n] = tot, n1
        self.cache = {}

    def prob(self, w, hist):
        """P(w | hist), hist = tuple of the previous tokens (any length; padded with <s>)."""
        k = self.order - 1
        hist = tuple(hist[-k:]) if k else ()
        if len(hist) < k:
            hist = (BOS,) * (k - len(hist)) + hist
        key = (w, hist)
        r = self.cache.get(key)
        if r is None:
            r = self._p(w, hist, self.order)
            self.cache[key] = r
        return r

    def _p(self, w, hist, n):
        if n == 0:
            return 1.0 / len(self.tokens)
        h = hist[len(hist) - (n - 1):] if n > 1 else ()
        lower = self._p(w, hist, n - 1)
        t = self.tot[n].get(h, 0)
        if t == 0:
            return lower
        c = self.c[n].get(h + (w,), 0)
        return max(c - self.D, 0.0) / t + self.D * self.n1[n][h] / t * lower

    def score(self, w, hist):
        """ln P(w | hist)."""
        return math.log(self.prob(w, hist))


def main():
    corpus, vocab_path = sys.argv[1], sys.argv[2]
    order = int(sys.argv[sys.argv.index("--order") + 1]) if "--order" in sys.argv else 6
    with open(vocab_path, encoding="utf-8") as f:
        chars = list(dict.fromkeys(json.load(f)["chars"]))
    lm = CharLM(corpus, chars, order=order)
    print(f"order={order} lines={lm.lines} tokens={len(lm.tokens)} dropped={sum(lm.dropped.values())} "
          f"{lm.dropped.most_common(8)}")
    samples = [(), ("আ",), ("আ", "ঁ", "র"), ("ক", "ি", SPACE), tuple("বেয়াগ"), ("ঞ", "ঞ", "ঞ")]
    for h in samples:
        print("norm check", h, round(sum(lm.prob(w, h) for w in lm.tokens), 9))


if __name__ == "__main__":
    main()
