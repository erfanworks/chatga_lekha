#!/usr/bin/env python3
"""Shrink the fine-tuned CTC model to int8 and measure what it costs — on DEV only.

Input: the ONNX that train_finetune.py --export-onnx wrote (best/model.onnx, fp32).
Steps:
1. Dynamic int8 quantization of the MatMul/Gemm weights (onnxruntime). The conv
   feature encoder stays fp32: it is small, and int8 convs are the usual source of
   accuracy loss and of unsupported-op errors on mobile runtimes.
2. Run fp32 and int8 on every dev clip (CPU, 1 thread and all threads), greedy CTC decode.
3. Report: file sizes, latency (ms per clip, real-time factor), frame-level argmax
   agreement int8 vs fp32, and dev WER/CER/dialect recall via tools/measure.py.
4. Write dev hypotheses (measure.py format) so the correction layer can be measured
   on them afterwards (tools/correct.py needs the LM, which is not in the Colab bundle).

5. Optional --dump-logits: save per-frame CTC log-probabilities of the dev clips
   (dev_logits_<name>.npz + dev_logits_meta.json) so LM beam-search decoding can be
   tried offline without the model.

The test split is refused on purpose: the one allowed test run is done (Md 2026-12-31).

Run from the project root (Colab: /content/chatga):
  python3 tools/quantize_eval.py --onnx /path/to/best/model.onnx --out quant_out
  python3 tools/quantize_eval.py --onnx /path/to/best/model.onnx --out quant_out --dump-logits
Logits only, from a model that is already quantized (no quantization, latency or metrics):
  python3 tools/quantize_eval.py --onnx quant_out/model.int8.onnx --out logits_out --logits-only
"""
import argparse
import json
import os
import subprocess
import sys
import time
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B10 = os.path.join(ROOT, "data", "external", "ben10_chittagong")


def load_vocab():
    # Same id layout as train_finetune.load_vocab(): 0 = CTC blank, then the chars in file order.
    with open(os.path.join(B10, "ctc_char_vocab.json"), encoding="utf-8") as f:
        chars = json.load(f)["chars"]
    vocab = {"<blank>": 0}
    for c in chars:
        if c not in vocab:
            vocab[c] = len(vocab)
    return {i: c for c, i in vocab.items() if i != 0}


def resolve(p):
    if os.path.isabs(p) and os.path.exists(p):
        return p
    for cand in (os.path.join(ROOT, p), os.path.join(B10, p), os.path.join(B10, "audio", os.path.basename(p))):
        if os.path.exists(cand):
            return cand
    raise FileNotFoundError(p)


def dev_rows():
    """finetune_dev.jsonl rows mapped to the manifest key that measure.py uses."""
    with open(os.path.join(B10, "manifest_dev_r42.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    by_base = {os.path.basename(m["file"]): m["file"] for m in manifest}
    rows = []
    with open(os.path.join(B10, "finetune_dev.jsonl"), encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            base = os.path.basename(r["file"])
            rows.append({"key": by_base[base], "path": resolve(r["file"])})
    assert len(rows) == len(manifest), (len(rows), len(manifest))
    return rows


def normalize_wave(x, np):
    # Same as Wav2Vec2FeatureExtractor(do_normalize=True): zero mean, unit variance per clip.
    return ((x - x.mean()) / np.sqrt(x.var() + 1e-7)).astype(np.float32)


def decode(ids, id2char):
    out, prev = [], None
    for i in ids:
        if i != prev and i != 0:
            out.append(id2char.get(int(i), ""))
        prev = i
    return unicodedata.normalize("NFC", "".join(out))


def log_softmax(x, np):
    m = x.max(axis=-1, keepdims=True)
    return (x - m - np.log(np.exp(x - m).sum(axis=-1, keepdims=True))).astype(np.float32)


def run_model(path, rows, waves, id2char, threads, ort, np, keep_logits=False):
    so = ort.SessionOptions()
    so.intra_op_num_threads = threads
    sess = ort.InferenceSession(path, so, providers=["CPUExecutionProvider"])
    sess.run(None, {"input_values": waves[0][None, :]})  # warm-up
    hyps, argmaxes, times, audio_s, kept = [], [], [], 0.0, []
    for r, w in zip(rows, waves):
        t0 = time.perf_counter()
        logits = sess.run(None, {"input_values": w[None, :]})[0][0]
        times.append(time.perf_counter() - t0)
        audio_s += len(w) / 16000
        am = logits.argmax(axis=-1)
        argmaxes.append(am)
        if keep_logits:
            kept.append(log_softmax(logits, np))
        hyps.append({"file": r["key"], "hypotheses": [decode(am, id2char)]})
    total = sum(times)
    return hyps, argmaxes, kept, {
        "threads": threads,
        "ms_per_clip_mean": round(1000 * total / len(times), 1),
        "ms_per_clip_max": round(1000 * max(times), 1),
        "real_time_factor": round(total / audio_s, 4),
        "audio_seconds": round(audio_s, 1),
    }


def measure(hyp_path):
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "measure.py"),
         os.path.join(B10, "manifest_dev_r42.json"), hyp_path,
         "--lexicon", os.path.join(ROOT, "data", "external", "chatgaiyyaalap", "lexicon_candidates.json")],
        capture_output=True, text=True, check=True, cwd=os.path.dirname(hyp_path),
    ).stdout
    j = json.loads(out[out.index("{"):out.rindex("}") + 1])
    return {k: j[k] for k in ("clips", "WER", "CER_grapheme", "CER_codepoint", "dialect_recall", "dialect_ref_words")}


def dump_logits(out, name, rows, waves, kept, id2char, model_path, np):
    """dev_logits_<name>.npz: keys c000, c001, ... -> float32 log-softmax [T, V].
    dev_logits_meta.json: which key is which manifest file, vocab in id order, frame stride."""
    np.savez_compressed(os.path.join(out, f"dev_logits_{name}.npz"),
                        **{f"c{i:03d}": lp for i, lp in enumerate(kept)})
    meta_path = os.path.join(out, "dev_logits_meta.json")
    meta = {}
    if os.path.exists(meta_path):
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
    vocab = ["<blank>"] + [id2char[i] for i in range(1, len(id2char) + 1)]
    strides = [len(w) / lp.shape[0] / 16 for w, lp in zip(waves, kept)]
    meta.update({
        "split": "dev",
        "manifest": "manifest_dev_r42.json",
        "values": "float32 log-softmax over vocab, shape [T, V] per clip",
        "vocab": vocab,
        "frame_stride_ms_nominal": 20.0,
        "frame_stride_ms_measured_mean": round(sum(strides) / len(strides), 3),
        "clips": [{"key": f"c{i:03d}", "file": r["key"], "samples": int(len(w)), "frames": int(lp.shape[0])}
                  for i, (r, w, lp) in enumerate(zip(rows, waves, kept))],
    })
    meta.setdefault("models", {})[name] = {"onnx": os.path.basename(model_path),
                                           "npz": f"dev_logits_{name}.npz"}
    assert all(lp.shape[1] == len(vocab) for lp in kept), ("vocab size mismatch", kept[0].shape, len(vocab))
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--onnx", required=True, help="fp32 model.onnx from train_finetune.py --export-onnx")
    ap.add_argument("--out", default="quant_out")
    ap.add_argument("--split", default="dev", help="only 'dev' is allowed")
    ap.add_argument("--dump-logits", action="store_true", help="also save dev log-probs (npz) for offline LM decoding")
    ap.add_argument("--logits-only", action="store_true",
                    help="only run --onnx on dev and save its logits: no quantization, latency or metrics")
    args = ap.parse_args()
    if args.split != "dev":
        print("REFUSED: only the dev split may be used; the single test run is done (Md 2026-12-31).")
        return 2

    import numpy as np
    import onnxruntime as ort
    import soundfile as sf
    from onnxruntime.quantization import QuantType, quantize_dynamic

    os.makedirs(args.out, exist_ok=True)
    out = os.path.abspath(args.out)

    id2char = load_vocab()
    rows = dev_rows()
    waves = []
    for r in rows:
        w, sr = sf.read(r["path"], dtype="float32")
        assert sr == 16000, (r["path"], sr)
        if w.ndim > 1:
            w = w.mean(axis=1)
        waves.append(normalize_wave(w, np))

    if args.logits_only:
        name = os.path.splitext(os.path.basename(args.onnx))[0].replace("model.", "").replace("model", "fp32") or "model"
        # 1 thread, like the full run's logits pass, so both modes give the same numbers.
        _, _, kept, _ = run_model(args.onnx, rows, waves, id2char, 1, ort, np, keep_logits=True)
        dump_logits(out, name, rows, waves, kept, id2char, args.onnx, np)
        print(f"wrote {out}/dev_logits_{name}.npz and dev_logits_meta.json ({len(kept)} dev clips)")
        return 0

    int8_path = os.path.join(out, "model.int8.onnx")
    quantize_dynamic(args.onnx, int8_path, weight_type=QuantType.QInt8, op_types_to_quantize=["MatMul", "Gemm"])

    report = {
        "split": "dev",
        "clips": len(rows),
        "onnxruntime": ort.__version__,
        "size_mb": {
            "fp32": round(os.path.getsize(args.onnx) / 1e6, 1),
            "int8": round(os.path.getsize(int8_path) / 1e6, 1),
        },
    }
    threads_all = os.cpu_count() or 1
    results = {}
    for name, path in (("fp32", args.onnx), ("int8", int8_path)):
        hyps, am, kept, lat1 = run_model(path, rows, waves, id2char, 1, ort, np, keep_logits=args.dump_logits)
        _, _, _, latn = run_model(path, rows, waves, id2char, threads_all, ort, np)
        if args.dump_logits:
            dump_logits(out, name, rows, waves, kept, id2char, path, np)
        hp = os.path.join(out, f"dev_hyp_{name}.json")
        with open(hp, "w", encoding="utf-8") as f:
            json.dump(hyps, f, ensure_ascii=False, indent=1)
        results[name] = {"argmax": am, "latency_cpu": [lat1, latn], "dev": measure(hp)}

    same = sum(int((a == b).sum()) for a, b in zip(results["fp32"]["argmax"], results["int8"]["argmax"]))
    frames = sum(len(a) for a in results["fp32"]["argmax"])
    report["argmax_agreement_int8_vs_fp32"] = round(same / frames, 4)
    for name in ("fp32", "int8"):
        report[name] = {"latency_cpu": results[name]["latency_cpu"], "dev": results[name]["dev"]}
    report["note"] = ("Latency is on this machine's CPU, not a phone. dev metrics come from tools/measure.py "
                      "(lexicon_candidates dialect list), so they can differ slightly from train_finetune.py's own numbers; "
                      "compare fp32 vs int8 within this report.")
    with open(os.path.join(out, "quant_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
