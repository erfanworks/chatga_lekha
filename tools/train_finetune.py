#!/usr/bin/env python3
"""Full CTC fine-tune for the Chittagonian voice model (Phase 0 -> Phase 3).

Trains a wav2vec2 CTC model on the 1,406 Ben-10 Chittagong train clips,
selects the best checkpoint by dev CER, and (only with --eval-test)
evaluates the held-out test set once. Written so the training code itself
does not need to be re-derived (and re-audited) after the smoke test.

Data rules baked in (lessons from the v18/v19 audits):
  - Transcripts come from finetune_*.jsonl "transcript" (cleaned), NFC-
    normalized before encoding. Raw manifest transcripts are never used.
  - Encoding fails loudly if any character falls outside the 60-char vocab
    (a silently dropped char corrupts the label, e.g. ভাইয়া -> ভাইা).
  - Train/dev/test come from the r42 split only. Test audio/transcripts are
    read only when --eval-test is given, after checkpoint selection.
  - Canonical spelling map is NOT applied in training (output layer only).

Usage (after smoke PASS and train audio download):
  PYTORCH_ENABLE_MPS_FALLBACK=1 python3 tools/train_finetune.py \
      --model facebook/wav2vec2-large-xlsr-53 --epochs 15 --batch 4 \
      --out runs/xlsr53
  PYTORCH_ENABLE_MPS_FALLBACK=1 python3 tools/train_finetune.py \
      --model ai4bharat/indicwav2vec_v1_bengali --epochs 15 --batch 4 \
      --out runs/indicwav2vec
  # choose the base with the lower dev CER_codepoint, then once:
  python3 tools/train_finetune.py --model <chosen> --eval-only --eval-test \
      --out runs/<chosen> --export-onnx      (loads saved best, no retraining)

--tiny builds a random small model on a few clips: pipeline test only,
proves data loading, label encoding, training loop, dev evaluation,
checkpoint save/reload and ONNX export without any download.

Milestone (FINETUNE_KIT): test CER_codepoint <= 55%, dialect recall >= 15%.
Caveat kept in every report: Ben-10 has no speaker metadata, so train/test
speaker overlap cannot be ruled out; test scores may be optimistic.
"""
import os

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

import argparse, json, math, random, sys, time, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "external", "ben10_chittagong")
LEXICON = os.path.join(ROOT, "data", "external", "chatgaiyyaalap", "lexicon_candidates.json")

sys.path.insert(0, HERE)
from measure import normalize, graphemes, edit_distance  # noqa: E402


def log(*a):
    print("[train]", *a, flush=True)


def load_vocab():
    with open(os.path.join(DATA, "ctc_char_vocab.json"), encoding="utf-8") as f:
        chars = json.load(f)["chars"]
    vocab = {"<blank>": 0}
    for c in chars:
        if c not in vocab:
            vocab[c] = len(vocab)
    return vocab


def resolve_audio(p):
    if not p:
        return None
    if os.path.isabs(p) and os.path.exists(p):
        return p
    cand = os.path.join(ROOT, p)
    if os.path.exists(cand):
        return cand
    for sub in ("audio", "train_audio"):
        cand = os.path.join(DATA, sub, os.path.basename(p).replace(" ", "_"))
        if os.path.exists(cand):
            return cand
    return None


def load_rows(jsonl_name, limit=None):
    rows, missing = [], 0
    with open(os.path.join(DATA, jsonl_name), encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            p = resolve_audio(r.get("file") or r.get("audio") or "")
            if p is None:
                missing += 1
                continue
            rows.append({"audio": p, "transcript": r.get("transcript", "")})
            if limit and len(rows) >= limit:
                break
    return rows, missing


def encode_checked(text, vocab):
    tr = unicodedata.normalize("NFC", text)
    bad = {}
    ids = []
    for ch in tr:
        if ch in vocab:
            ids.append(vocab[ch])
        else:
            bad[ch] = bad.get(ch, 0) + 1
    return ids, bad


def build_items(rows, vocab, sf):
    items, bad_total, too_long = [], {}, 0
    for r in rows:
        wav, sr = sf.read(r["audio"], dtype="float32")
        if wav.ndim > 1:
            wav = wav[:, 0]
        assert sr == 16000, f"{r['audio']} sr={sr}"
        ids, bad = encode_checked(r["transcript"], vocab)
        for ch, n in bad.items():
            bad_total[ch] = bad_total.get(ch, 0) + n
        # wav2vec2 conv stack downsamples ~320x; CTC needs frames >= labels
        if len(ids) > len(wav) // 320:
            too_long += 1
            continue
        if len(ids) >= 5:
            items.append((wav, ids, r["transcript"]))
    return items, bad_total, too_long


def greedy_decode(model, fe, wav, id2char, torch, device):
    feats = fe([wav], sampling_rate=16000, return_tensors="pt")
    with torch.no_grad():
        logits = model(input_values=feats.input_values.to(device)).logits
    pred_ids = logits.argmax(dim=-1)[0].tolist()
    text, prev = "", None
    for i in pred_ids:
        if i != prev and i != 0:
            text += id2char.get(i, "")
        prev = i
    return text


def evaluate(model, fe, items, id2char, torch, device, dialect_forms):
    tot_w_err = tot_w_ref = tot_c_err = tot_c_ref = tot_cp_err = tot_cp_ref = 0
    d_hit = d_tot = 0
    hyps = []
    was_training = model.training
    model.eval()
    for wav, _ids, ref_raw in items:
        hyp = greedy_decode(model, fe, wav, id2char, torch, device)
        hyps.append(hyp)
        ref, h = normalize(ref_raw), normalize(hyp)
        ref_w, hyp_w = ref.split(), h.split()
        tot_w_err += edit_distance(ref_w, hyp_w)
        tot_w_ref += len(ref_w)
        tot_c_err += edit_distance(graphemes(ref.replace(" ", "")), graphemes(h.replace(" ", "")))
        tot_c_ref += len(graphemes(ref.replace(" ", "")))
        tot_cp_err += edit_distance(list(ref.replace(" ", "")), list(h.replace(" ", "")))
        tot_cp_ref += len(ref.replace(" ", ""))
        if dialect_forms:
            hyp_counts = {}
            for w in hyp_w:
                hyp_counts[w] = hyp_counts.get(w, 0) + 1
            for w in ref_w:
                if w in dialect_forms:
                    d_tot += 1
                    if hyp_counts.get(w, 0) > 0:
                        d_hit += 1
                        hyp_counts[w] -= 1
    model.train(was_training)
    return {
        "clips": len(items),
        "WER": round(tot_w_err / max(tot_w_ref, 1), 4),
        "CER_grapheme": round(tot_c_err / max(tot_c_ref, 1), 4),
        "CER_codepoint": round(tot_cp_err / max(tot_cp_ref, 1), 4),
        "dialect_recall": round(d_hit / d_tot, 4) if d_tot else None,
        "dialect_ref_words": d_tot,
    }, hyps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=None, help="HF model id, e.g. facebook/wav2vec2-large-xlsr-53")
    ap.add_argument("--tiny", action="store_true", help="random tiny model, pipeline test only")
    ap.add_argument("--epochs", type=int, default=15)
    ap.add_argument("--batch", type=int, default=4)
    ap.add_argument("--accum", type=int, default=1, help="gradient accumulation steps")
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--warmup-ratio", type=float, default=0.1)
    ap.add_argument("--freeze-epochs", type=int, default=None, help="freeze feature encoder for first N epochs (default: all epochs; unfreezing the CNN on ~6.5h of data risks instability)")
    ap.add_argument("--resume", action="store_true", help="resume from --out/last checkpoint and history (fresh optimizer)")
    ap.add_argument("--limit-train", type=int, default=None)
    ap.add_argument("--max-dev", type=int, default=None)
    ap.add_argument("--eval-test", action="store_true", help="evaluate held-out test once (after dev selection)")
    ap.add_argument("--eval-only", action="store_true",
                    help="skip training; load --out/best and evaluate/export only (use for the one test run)")
    ap.add_argument("--export-onnx", action="store_true", help="export best checkpoint to ONNX and verify decode")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=os.path.join(ROOT, "runs", "finetune"))
    args = ap.parse_args()
    if not args.tiny and not args.model:
        ap.error("give --tiny or --model <hf-id>")

    import numpy as np  # noqa: F401
    import soundfile as sf
    import torch
    from transformers import Wav2Vec2Config, Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    log("device", device, "| torch", torch.__version__)

    vocab = load_vocab()
    id2char = {i: c for c, i in vocab.items()}
    log("vocab size", len(vocab))

    train_rows, train_missing = load_rows("finetune_train.jsonl", args.limit_train)
    dev_rows, dev_missing = load_rows("finetune_dev.jsonl", args.max_dev)
    log(f"train clips present {len(train_rows)} (missing {train_missing}) | dev {len(dev_rows)} (missing {dev_missing})")
    if train_missing and not args.limit_train and not args.eval_only:
        log("FAIL: train audio incomplete - run tools/download_ben10_train.py first")
        return 1
    if (len(train_rows) < 2 and not args.eval_only) or len(dev_rows) < 1:
        log("FAIL: not enough audio present")
        return 1

    train_items, bad, too_long = build_items(train_rows, vocab, sf)
    dev_items, bad_dev, _ = build_items(dev_rows, vocab, sf)
    bad.update({k: bad.get(k, 0) + v for k, v in bad_dev.items()})
    if bad:
        log("FAIL: chars outside vocab would corrupt labels:", bad)
        return 1
    if too_long:
        log(f"skipped {too_long} clips whose label is longer than CTC frames")
    log(f"usable train {len(train_items)} | dev {len(dev_items)} | skipped chars 0")

    dialect_forms = set()
    if os.path.exists(LEXICON):
        with open(LEXICON, encoding="utf-8") as f:
            for e in json.load(f):
                if e["chatgaiya"] != e["standard_bn"]:
                    dialect_forms.add(normalize(e["chatgaiya"]))

    fe = Wav2Vec2FeatureExtractor(sampling_rate=16000, do_normalize=True, return_attention_mask=True)

    if args.eval_only:
        if not os.path.isdir(os.path.join(args.out, "best")):
            log("FAIL: --eval-only needs an existing best checkpoint at", os.path.join(args.out, "best"))
            return 1
        model = None
    elif args.tiny:
        cfg = Wav2Vec2Config(
            vocab_size=len(vocab), hidden_size=128, num_hidden_layers=2,
            num_attention_heads=4, intermediate_size=256,
            conv_dim=[64] * 7, conv_stride=[5, 2, 2, 2, 2, 2, 2],
            conv_kernel=[10, 3, 3, 3, 3, 2, 2], num_conv_pos_embeddings=64,
            pad_token_id=0, ctc_loss_reduction="mean", ctc_zero_infinity=True,
        )
        model = Wav2Vec2ForCTC(cfg)
    else:
        model = Wav2Vec2ForCTC.from_pretrained(
            args.model, vocab_size=len(vocab), pad_token_id=0,
            ctc_loss_reduction="mean", ctc_zero_infinity=True,
            ignore_mismatched_sizes=True,
        )
    if model is not None:
        model.to(device).train()
        log("params", f"{sum(p.numel() for p in model.parameters())/1e6:.1f}M")
    if args.eval_only:
        args.epochs = 0

    steps_per_epoch = math.ceil(len(train_items) / (args.batch * args.accum))
    total_steps = steps_per_epoch * args.epochs
    warmup_steps = max(1, int(total_steps * args.warmup_ratio))
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01) if model is not None else None

    def lr_at(step):
        if step < warmup_steps:
            return args.lr * (step + 1) / warmup_steps
        t = (step - warmup_steps) / max(1, total_steps - warmup_steps)
        return args.lr * 0.5 * (1 + math.cos(math.pi * t))

    os.makedirs(args.out, exist_ok=True)
    history = []
    best_cer, best_epoch = None, None
    if (args.eval_only or args.resume) and os.path.exists(os.path.join(args.out, "history.json")):
        with open(os.path.join(args.out, "history.json"), encoding="utf-8") as f:
            history = json.load(f)
        if history:
            best_row = min(history, key=lambda r: r["dev"]["CER_codepoint"])
            best_cer, best_epoch = best_row["dev"]["CER_codepoint"], best_row["epoch"]
    global_step = 0
    t0 = time.time()

    freeze_epochs = args.epochs if args.freeze_epochs is None else args.freeze_epochs
    start_epoch = 1
    if args.resume and os.path.exists(os.path.join(args.out, "last")) and history:
        from transformers import Wav2Vec2ForCTC as _W
        del model, opt
        model = _W.from_pretrained(os.path.join(args.out, "last")).to(device).train()
        # optimizer must point at the reloaded model's parameters (fresh state)
        opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
        start_epoch = len(history) + 1
        # continue the LR schedule where it stopped instead of re-warming up
        global_step = (start_epoch - 1) * steps_per_epoch
        if device == "cuda":
            torch.cuda.empty_cache()
        log(f"resumed from last checkpoint at epoch {start_epoch} (global step {global_step})")
    for epoch in range(start_epoch, args.epochs + 1):
        if epoch <= freeze_epochs:
            model.freeze_feature_encoder()
        else:
            for p in model.wav2vec2.feature_extractor.parameters():
                p.requires_grad = True
        order = list(range(len(train_items)))
        random.Random(args.seed + epoch).shuffle(order)
        ep_losses = []
        for bi in range(0, len(order), args.batch):
            batch = [train_items[i] for i in order[bi:bi + args.batch]]
            feats = fe([b[0] for b in batch], sampling_rate=16000, padding=True, return_tensors="pt")
            maxlen = max(len(b[1]) for b in batch)
            labels = torch.full((len(batch), maxlen), -100, dtype=torch.long)
            for j, b in enumerate(batch):
                labels[j, :len(b[1])] = torch.tensor(b[1])
            out = model(input_values=feats.input_values.to(device),
                        attention_mask=feats.attention_mask.to(device),
                        labels=labels.to(device))
            loss = out.loss / args.accum
            if not torch.isfinite(loss):
                log(f"FAIL: non-finite loss epoch {epoch}")
                return 1
            loss.backward()
            ep_losses.append(float(out.loss.detach().cpu()))
            if (bi // args.batch + 1) % args.accum == 0 or bi + args.batch >= len(order):
                for g in opt.param_groups:
                    g["lr"] = lr_at(global_step)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                opt.step()
                opt.zero_grad()
                global_step += 1
        dev_metrics, _ = evaluate(model, fe, dev_items, id2char, torch, device, dialect_forms)
        row = {"epoch": epoch, "train_loss": round(sum(ep_losses) / len(ep_losses), 4),
               "dev": dev_metrics, "minutes": round((time.time() - t0) / 60, 1)}
        history.append(row)
        log(f"epoch {epoch}/{args.epochs} loss {row['train_loss']} | dev CER_cp {dev_metrics['CER_codepoint']} "
            f"CER_gr {dev_metrics['CER_grapheme']} WER {dev_metrics['WER']} recall {dev_metrics['dialect_recall']}")
        if best_cer is None or dev_metrics["CER_codepoint"] < best_cer:
            best_cer, best_epoch = dev_metrics["CER_codepoint"], epoch
            model.save_pretrained(os.path.join(args.out, "best"))
            log(f"  new best (epoch {epoch}) saved")
        model.save_pretrained(os.path.join(args.out, "last"))
        with open(os.path.join(args.out, "history.json"), "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=1)

    report = {
        "model": "tiny" if args.tiny else args.model,
        "config": vars(args),
        "device": device,
        "train_clips": len(train_items),
        "dev_clips": len(dev_items),
        "best_epoch": best_epoch,
        "best_dev_CER_codepoint": best_cer,
        "history": history,
        "caveat": "Ben-10 has no speaker metadata; train/test speaker overlap cannot be ruled out, test scores may be optimistic.",
    }

    best = Wav2Vec2ForCTC.from_pretrained(os.path.join(args.out, "best")).to(device).eval()
    dev_metrics, _ = evaluate(best, fe, dev_items, id2char, torch, device, dialect_forms)
    report["best_dev"] = dev_metrics
    log("best checkpoint dev:", dev_metrics)

    if args.eval_test:
        test_rows, test_missing = load_rows("finetune_test.jsonl")
        if test_missing:
            log(f"FAIL: test audio incomplete ({test_missing} missing) - run tools/download_ben10.py (without --dev-only)")
            return 1
        test_items, bad_t, _ = build_items(test_rows, vocab, sf)
        if bad_t:
            log("FAIL: test chars outside vocab:", bad_t)
            return 1
        test_metrics, hyps = evaluate(best, fe, test_items, id2char, torch, device, dialect_forms)
        report["test"] = test_metrics
        report["milestone"] = {
            "CER_codepoint<=0.55": test_metrics["CER_codepoint"] <= 0.55,
            "dialect_recall>=0.15": (test_metrics["dialect_recall"] or 0) >= 0.15,
        }
        with open(os.path.join(args.out, "test_hypotheses.json"), "w", encoding="utf-8") as f:
            json.dump([{"file": r["audio"], "hypotheses": [h]} for r, h in zip(test_rows, hyps)],
                      f, ensure_ascii=False, indent=1)
        log("test:", test_metrics, "| milestone:", report["milestone"])

    export_failed = False
    if args.export_onnx:
        onnx_path = os.path.join(args.out, "best", "model.onnx")
        dummy = torch.randn(1, 16000 * 5).to(device)
        try:
            # dynamo=False: legacy TorchScript exporter (new dynamo exporter
            # needs the onnxscript package, absent in minimal installs)
            torch.onnx.export(
                best, (dummy,), onnx_path,
                input_names=["input_values"], output_names=["logits"],
                dynamic_axes={"input_values": {0: "batch", 1: "time"}, "logits": {0: "batch", 1: "time"}},
                opset_version=17, dynamo=False,
            )
        except Exception as e:
            export_failed = True
            report["onnx"] = {"export_error": str(e)}
            log("onnx export failed:", e)
        if not export_failed:
            size_mb = round(os.path.getsize(onnx_path) / 1e6, 1)
            report["onnx"] = {"path": onnx_path, "size_mb": size_mb}
        try:
            if export_failed:
                raise RuntimeError("export failed, verification skipped")
            import onnxruntime as ort
            sess = ort.InferenceSession(onnx_path, providers=["CPUExecutionProvider"])
            wav, _ids, ref = dev_items[0]
            feats = fe([wav], sampling_rate=16000, return_tensors="np")
            logits = sess.run(None, {"input_values": feats.input_values})[0]
            best.eval()
            with torch.no_grad():
                torch_logits = best(input_values=torch.tensor(feats.input_values).to(device)).logits.cpu().numpy()
            import numpy as np
            report["onnx"]["logits_max_abs_diff"] = float(np.abs(logits - torch_logits).max())
            report["onnx"]["argmax_agreement"] = float((logits.argmax(axis=-1) == torch_logits.argmax(axis=-1)).mean())
            pred_ids = logits.argmax(axis=-1)[0].tolist()
            text, prev = "", None
            for i in pred_ids:
                if i != prev and i != 0:
                    text += id2char.get(i, "")
                prev = i
            torch_text = greedy_decode(best, fe, wav, id2char, torch, device)
            report["onnx"]["decode_match_torch"] = (normalize(text) == normalize(torch_text))
            report["onnx"]["decode_sample"] = text[:200]
            log(f"onnx exported {size_mb} MB | argmax agreement {report['onnx']['argmax_agreement']:.4f} "
                f"| decode matches torch: {report['onnx']['decode_match_torch']}")
        except Exception as e:
            report["onnx"]["verify_error"] = str(e)
            log("onnx exported but verification failed:", e)

    with open(os.path.join(args.out, "train_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    log("done - report:", os.path.join(args.out, "train_report.json"))
    return 1 if export_failed else 0


if __name__ == "__main__":
    sys.exit(main())
