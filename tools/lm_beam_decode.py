#!/usr/bin/env python3
"""CTC prefix beam search with word-level n-gram LM shallow fusion — offline, DEV logits only.

Input: dev_logits_<name>.npz + dev_logits_meta.json (tools/quantize_eval.py --logits-only,
or the equivalent Colab bundle whose npz keys are the manifest file names).
Output: hypotheses in measure.py format (top-N per clip).

Score of a prefix = ln P_ctc(prefix) + alpha * ln P_lm(words) + beta * (number of words).
The LM is applied when a word is completed (space emitted) and at the end of the clip
(last word + </s>). No look-ahead inside a word. Pure Python: no kenlm or pyctcdecode needed.

Usage:
  lm_beam_decode.py logits.npz meta.json lm.arpa out_hyp.json [--alpha 0.5] [--beta 1.0]
                    [--beam 32] [--nbest 3] [--clips c1,c2,...]
  lm_beam_decode.py logits.npz meta.json corpus.txt out_hyp.json --char-lm [--order 6] ...
alpha 0 and beta 0 = plain beam search without LM.
With --char-lm the third argument is a text corpus; tools/char_lm.py builds a character LM
from it, and every emitted character (space included) adds alpha * ln P_char + beta.

Known limitation (dev, 2026-12-31): with a word LM and no in-word look-ahead, the search
learns to skip spaces (one long "word" pays the LM cost once), so at alpha >= 0.3 the output
has far fewer words than the reference (620 vs 1085 at alpha 0.3, beta 1.0) and WER looks
better for the wrong reason. Check word counts before trusting WER. Plain beam (alpha 0) is fine.
"""
import argparse
import json
import math
import sys
import unicodedata

LN10 = math.log(10.0)
NEG = -1e30


class ArpaLM:
    """Back-off n-gram LM read from an ARPA file; scores in natural log."""

    def __init__(self, path):
        self.prob, self.bow, self.order = {}, {}, 0
        section = 0
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if not line or line.startswith("\\data\\") or line.startswith("ngram "):
                    continue
                if line.startswith("\\") and line.endswith("-grams:"):
                    section = int(line[1:line.index("-")])
                    self.order = max(self.order, section)
                    continue
                if line.startswith("\\end\\"):
                    break
                if section == 0:
                    continue
                parts = line.split("\t")
                ngram = tuple(parts[1].split(" "))
                self.prob[ngram] = float(parts[0]) * LN10
                if len(parts) > 2:
                    self.bow[ngram] = float(parts[2]) * LN10
        self.cache = {}

    def score(self, word, hist):
        """ln P(word | hist); hist is a tuple of previous words (<s> included)."""
        if (word,) not in self.prob:
            word = "<unk>"
        hist = tuple(hist[-(self.order - 1):]) if self.order > 1 else ()
        key = (word, hist)
        if key in self.cache:
            return self.cache[key]
        bo = 0.0
        h = hist
        while True:
            ng = h + (word,)
            if ng in self.prob:
                res = bo + self.prob[ng]
                break
            if not h:
                res = bo + self.prob.get(("<unk>",), -99 * LN10)
                break
            bo += self.bow.get(h, 0.0)
            h = h[1:]
        self.cache[key] = res
        return res


def logsumexp(a, b):
    if a < b:
        a, b = b, a
    if b <= NEG:
        return a
    return a + math.log1p(math.exp(b - a))


def char_tok(vocab, c):
    return "|" if vocab[c] == " " else vocab[c]


def decode_clip(lp, vocab, lm, alpha, beta, beam, nbest, space_id, prune=10.0, blank_skip=0.999, char_lm=None):
    """lp: [T, V] log-probs (blank = 0). Returns list of (text, score).
    char_lm given: the LM scores every new character; lm (word LM) is then ignored."""
    if char_lm is not None:
        return decode_clip_char(lp, vocab, char_lm, alpha, beta, beam, nbest, space_id, prune, blank_skip)
    # Beam entry: prefix (tuple of char ids, no blanks, collapsed) ->
    #   [p_blank, p_nonblank, lm_score, words(tuple), cur_word(str)]
    beams = {(): [0.0, NEG, 0.0, ("<s>",), ""]}
    log_skip = math.log(blank_skip)
    for t in range(lp.shape[0]):
        row = lp[t]
        lb = float(row[0])
        if lb > log_skip:
            # Almost surely blank: every prefix only collects the blank.
            for st in beams.values():
                st[0] = logsumexp(st[0], st[1]) + lb
                st[1] = NEG
            continue
        top = float(row.max())
        cand = [i for i in range(1, row.shape[0]) if row[i] >= top - prune]
        nxt = {}

        def get(prefix, like):
            st = nxt.get(prefix)
            if st is None:
                st = [NEG, NEG, like[2], like[3], like[4]]
                nxt[prefix] = st
            return st

        for prefix, (pb, pnb, lms, words, cur) in beams.items():
            total = logsumexp(pb, pnb)
            # blank
            st = get(prefix, (0, 0, lms, words, cur))
            st[0] = logsumexp(st[0], total + lb)
            last = prefix[-1] if prefix else None
            for c in cand:
                lc = float(row[c])
                if c == last:
                    # repeat without blank collapses into the same prefix
                    st = get(prefix, (0, 0, lms, words, cur))
                    st[1] = logsumexp(st[1], pnb + lc)
                    # repeat after blank extends
                    if c == space_id:
                        st[1] = logsumexp(st[1], pb + lc)  # never two spaces in a row: same prefix
                        continue
                    np_ = prefix + (c,)
                    st2 = get(np_, (0, 0, lms, words, cur + vocab[c]))
                    st2[1] = logsumexp(st2[1], pb + lc)
                    continue
                if c == space_id:
                    if not prefix or last == space_id:
                        # leading space: no new prefix
                        st = get(prefix, (0, 0, lms, words, cur))
                        st[1] = logsumexp(st[1], total + lc)
                        continue
                    w = unicodedata.normalize("NFC", cur)
                    new_lms = lms + alpha * lm.score(w, words) + beta
                    np_ = prefix + (c,)
                    st2 = get(np_, (0, 0, new_lms, words + (w,), ""))
                    st2[1] = logsumexp(st2[1], total + lc)
                else:
                    np_ = prefix + (c,)
                    st2 = get(np_, (0, 0, lms, words, cur + vocab[c]))
                    st2[1] = logsumexp(st2[1], total + lc)
        ranked = sorted(nxt.items(), key=lambda kv: logsumexp(kv[1][0], kv[1][1]) + kv[1][2], reverse=True)
        beams = dict(ranked[:beam])

    finals = []
    for prefix, (pb, pnb, lms, words, cur) in beams.items():
        score = logsumexp(pb, pnb) + lms
        ws = list(words[1:])
        if cur:
            w = unicodedata.normalize("NFC", cur)
            score += alpha * lm.score(w, words) + beta
            ws.append(w)
            words = words + (w,)
        score += alpha * lm.score("</s>", words)
        finals.append((" ".join(ws), score))
    finals.sort(key=lambda x: x[1], reverse=True)
    out, seen = [], set()
    for text, s in finals:
        if text not in seen:
            seen.add(text)
            out.append((text, s))
        if len(out) == nbest:
            break
    return out


def decode_clip_char(lp, vocab, clm, alpha, beta, beam, nbest, space_id, prune, blank_skip):
    # Beam entry: prefix (tuple of char ids) -> [p_blank, p_nonblank, lm_score]
    beams = {(): [0.0, NEG, 0.0]}
    log_skip = math.log(blank_skip)
    k = clm.order - 1

    def ext_score(prefix, c):
        ctx = tuple(char_tok(vocab, i) for i in prefix[-k:])
        return alpha * clm.score(char_tok(vocab, c), ctx) + beta

    for t in range(lp.shape[0]):
        row = lp[t]
        lb = float(row[0])
        if lb > log_skip:
            for st in beams.values():
                st[0] = logsumexp(st[0], st[1]) + lb
                st[1] = NEG
            continue
        top = float(row.max())
        cand = [i for i in range(1, row.shape[0]) if row[i] >= top - prune]
        nxt = {}

        def get(prefix, lms):
            st = nxt.get(prefix)
            if st is None:
                st = [NEG, NEG, lms]
                nxt[prefix] = st
            return st

        for prefix, (pb, pnb, lms) in beams.items():
            total = logsumexp(pb, pnb)
            st = get(prefix, lms)
            st[0] = logsumexp(st[0], total + lb)
            last = prefix[-1] if prefix else None
            for c in cand:
                lc = float(row[c])
                if c == last:
                    st = get(prefix, lms)
                    st[1] = logsumexp(st[1], pnb + lc)
                    if c == space_id:
                        st[1] = logsumexp(st[1], pb + lc)
                        continue
                    np_ = prefix + (c,)
                    st2 = get(np_, lms + ext_score(prefix, c))
                    st2[1] = logsumexp(st2[1], pb + lc)
                    continue
                if c == space_id and not prefix:
                    st = get(prefix, lms)
                    st[1] = logsumexp(st[1], total + lc)
                    continue
                np_ = prefix + (c,)
                st2 = get(np_, lms + ext_score(prefix, c))
                st2[1] = logsumexp(st2[1], total + lc)
        ranked = sorted(nxt.items(), key=lambda kv: logsumexp(kv[1][0], kv[1][1]) + kv[1][2], reverse=True)
        beams = dict(ranked[:beam])

    finals = []
    for prefix, (pb, pnb, lms) in beams.items():
        p = prefix[:-1] if prefix and prefix[-1] == space_id else prefix
        ctx = tuple(char_tok(vocab, i) for i in p[-k:])
        score = logsumexp(pb, pnb) + lms + alpha * clm.score("</s>", ctx)
        text = unicodedata.normalize("NFC", "".join(vocab[i] for i in p))
        finals.append((" ".join(text.split()), score))
    finals.sort(key=lambda x: x[1], reverse=True)
    out, seen = [], set()
    for text, s in finals:
        if text not in seen:
            seen.add(text)
            out.append((text, s))
        if len(out) == nbest:
            break
    return out


def load_logits(npz_path, meta_path):
    import numpy as np
    meta = json.load(open(meta_path, encoding="utf-8"))
    if meta.get("split") != "dev":
        sys.exit("REFUSED: only dev logits may be decoded (the single test run is done, Md 2026-12-31).")
    vocab = meta.get("vocab") or meta.get("vocab_order")
    z = np.load(npz_path, allow_pickle=False)
    if "clips" in meta and isinstance(meta["clips"], list):
        items = [(c["file"], z[c["key"]]) for c in meta["clips"]]  # quantize_eval.py layout
    else:
        items = [(k, z[k]) for k in z.files]  # Colab bundle layout: key = manifest file
    return vocab, items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("npz")
    ap.add_argument("meta")
    ap.add_argument("arpa")
    ap.add_argument("out")
    ap.add_argument("--alpha", type=float, default=0.5)
    ap.add_argument("--beta", type=float, default=1.0)
    ap.add_argument("--beam", type=int, default=32)
    ap.add_argument("--nbest", type=int, default=3)
    ap.add_argument("--clips", default="", help="comma-separated manifest file names (default: all)")
    ap.add_argument("--char-lm", action="store_true", help="third argument is a corpus; use a character LM")
    ap.add_argument("--order", type=int, default=6, help="character LM order (with --char-lm)")
    args = ap.parse_args()
    vocab, items = load_logits(args.npz, args.meta)
    if args.clips:
        keep = set(args.clips.split(","))
        items = [it for it in items if it[0] in keep]
    space_id = vocab.index(" ")
    lm = clm = None
    if args.char_lm:
        import importlib.util
        import os
        spec = importlib.util.spec_from_file_location(
            "char_lm", os.path.join(os.path.dirname(os.path.abspath(__file__)), "char_lm.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        clm = mod.CharLM(args.arpa, [c for c in vocab[1:]], order=args.order)
    else:
        lm = ArpaLM(args.arpa)
    out = []
    for f, lp in items:
        res = decode_clip(lp, vocab, lm, args.alpha, args.beta, args.beam, args.nbest, space_id, char_lm=clm)
        out.append({"file": f, "hypotheses": [t for t, _ in res]})
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(f"decoded {len(out)} clips, alpha={args.alpha} beta={args.beta} beam={args.beam}")


if __name__ == "__main__":
    main()
