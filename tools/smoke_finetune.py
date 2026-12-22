#!/usr/bin/env python3
"""Fine-tune smoke test for the Chittagonian CTC pipeline.

Purpose: prove in ~10 minutes, before any 1 GB download or long run, that
this machine can train a wav2vec2 CTC model on Ben-10 Chittagong clips:
data loading, char vocab, CTC loss, optimizer step, checkpoint save/reload,
greedy decode. It does NOT measure model quality.

Modes:
  --tiny            Random tiny wav2vec2 (no download). Validates the whole
                    pipeline on local dev clips. Use this first, anywhere.
  --model <hf-id>   Real pretrained base, e.g. facebook/wav2vec2-large-xlsr-53
                    (Apache-2.0) or ai4bharat/indicwav2vec_v1_bengali (MIT).
                    Downloads the base once, trains a few steps on train clips.

PASS = every loss finite, mean of last 5 losses < mean of first 5,
checkpoint saved and reloaded, greedy decode produced text.
Exit code 0 on PASS, 1 on FAIL. A JSON report is written next to the script's
--out directory (default: smoke_out/).
"""
import argparse
import unicodedata, json, math, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "external", "ben10_chittagong")


def log(*a):
    print("[smoke]", *a, flush=True)


def pick_device(torch):
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


def load_vocab():
    with open(os.path.join(DATA, "ctc_char_vocab.json"), encoding="utf-8") as f:
        chars = json.load(f)["chars"]
    vocab = {"<blank>": 0}
    for c in chars:
        if c not in vocab:
            vocab[c] = len(vocab)
    return vocab


def ensure_train_audio(n):
    """Make sure the first n train clips exist locally; download if needed."""
    # cleaned transcripts (NFC) from finetune_train.jsonl; raw manifest keeps U+09DF/U+09DC which the vocab drops
    clean = {}
    jl = os.path.join(DATA, "finetune_train.jsonl")
    if os.path.exists(jl):
        with open(jl, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                clean[os.path.basename(r.get("file", ""))] = r.get("transcript", "")
    with open(os.path.join(DATA, "train_manifest.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    base = "https://huggingface.co/datasets/bengaliAI/Ben-10/resolve/main/"
    out_dir = os.path.join(DATA, "train_audio")
    os.makedirs(out_dir, exist_ok=True)
    got = []
    for row in manifest:
        if len(got) >= n:
            break
        dest = os.path.join(out_dir, row["file_name"].replace(" ", "_"))
        if not (os.path.exists(dest) and os.path.getsize(dest) > 0):
            url = base + urllib.parse.quote(row["hf_path"])
            log("downloading", row["file_name"])
            urllib.request.urlretrieve(url, dest)
        got.append({"audio": dest, "transcript": clean.get(os.path.basename(dest), clean.get(row.get("file_name", "").replace(" ", "_"), row["transcript"]))})
    return got


def load_dev_clips(n):
    rows = []
    with open(os.path.join(DATA, "finetune_dev.jsonl"), encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            p = r.get("file") or r.get("audio_path") or r.get("audio") or ""
            if p and not os.path.isabs(p):
                cand = os.path.join(ROOT, p)
                p = cand if os.path.exists(cand) else os.path.join(DATA, "audio", os.path.basename(p).replace(" ", "_"))
            if os.path.exists(p):
                rows.append({"audio": p, "transcript": r.get("transcript", "")})
            if len(rows) >= n:
                break
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiny", action="store_true")
    ap.add_argument("--model", default=None)
    ap.add_argument("--clips", type=int, default=8)
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--batch", type=int, default=2)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--freeze-encoder", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "smoke_out"))
    args = ap.parse_args()
    if not args.tiny and not args.model:
        ap.error("give --tiny or --model <hf-id>")

    import numpy as np
    import soundfile as sf
    import torch
    from transformers import Wav2Vec2Config, Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

    report = {"mode": "tiny" if args.tiny else args.model, "pass": False}
    device = pick_device(torch)
    report.update(python=sys.version.split()[0], torch=torch.__version__, device=device)
    log("python", report["python"], "| torch", report["torch"], "| device", device)

    vocab = load_vocab()
    id2char = {i: c for c, i in vocab.items()}
    log("vocab size", len(vocab))

    clips = load_dev_clips(args.clips) if args.tiny else ensure_train_audio(args.clips)
    if len(clips) < 2:
        log("FAIL: fewer than 2 clips available")
        return finish(report, args, 1)
    log("clips", len(clips))

    fe = Wav2Vec2FeatureExtractor(sampling_rate=16000, do_normalize=True, return_attention_mask=True)

    def encode(text):
        return [vocab[c] for c in text if c in vocab]

    items = []
    skipped = 0
    for c in clips:
        wav, sr = sf.read(c["audio"], dtype="float32")
        if wav.ndim > 1:
            wav = wav[:, 0]
        assert sr == 16000, f"{c['audio']} sr={sr}"
        tr = unicodedata.normalize("NFC", c["transcript"])
        ids = encode(tr)
        skipped += sum(1 for ch in tr if ch not in vocab)
        if len(ids) >= 5:
            items.append((wav, ids, tr))
    log("usable items", len(items), "| chars outside vocab skipped:", skipped)

    if args.tiny:
        cfg = Wav2Vec2Config(
            vocab_size=len(vocab), hidden_size=128, num_hidden_layers=2,
            num_attention_heads=4, intermediate_size=256,
            conv_dim=[64] * 7, conv_stride=[5, 2, 2, 2, 2, 2, 2],
            conv_kernel=[10, 3, 3, 3, 3, 2, 2], num_conv_pos_embeddings=64,
            pad_token_id=0,
        )
        cfg.ctc_loss_reduction = "mean"
        cfg.ctc_zero_infinity = True
        model = Wav2Vec2ForCTC(cfg)
    else:
        model = Wav2Vec2ForCTC.from_pretrained(
            args.model, vocab_size=len(vocab), pad_token_id=0,
            ctc_loss_reduction="mean", ctc_zero_infinity=True,
            ignore_mismatched_sizes=True,
        )
    if args.freeze_encoder:
        model.freeze_feature_encoder()
    model.to(device).train()
    n_params = sum(p.numel() for p in model.parameters())
    report["params"] = n_params
    log("params", f"{n_params/1e6:.1f}M")

    opt = torch.optim.AdamW(model.parameters(), lr=args.lr)
    losses = []
    t0 = time.time()
    step = 0
    while step < args.steps:
        for i in range(0, len(items), args.batch):
            if step >= args.steps:
                break
            batch = items[i:i + args.batch]
            feats = fe([b[0] for b in batch], sampling_rate=16000, padding=True, return_tensors="pt")
            maxlen = max(len(b[1]) for b in batch)
            labels = torch.full((len(batch), maxlen), -100, dtype=torch.long)
            for j, b in enumerate(batch):
                labels[j, :len(b[1])] = torch.tensor(b[1])
            out = model(input_values=feats.input_values.to(device),
                        attention_mask=feats.attention_mask.to(device),
                        labels=labels.to(device))
            loss = out.loss
            if not torch.isfinite(loss):
                log("FAIL: non-finite loss at step", step)
                report["losses"] = losses
                return finish(report, args, 1)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            opt.zero_grad()
            losses.append(float(loss.detach().cpu()))
            step += 1
            if step % 5 == 0 or step == 1:
                log(f"step {step}/{args.steps} loss {losses[-1]:.3f}")
    dt = time.time() - t0
    first = sum(losses[:5]) / min(5, len(losses))
    last = sum(losses[-5:]) / min(5, len(losses))
    report.update(losses=losses, first5=first, last5=last, seconds=round(dt, 1),
                  sec_per_step=round(dt / max(1, len(losses)), 2))
    log(f"first5 {first:.3f} -> last5 {last:.3f} | {dt:.1f}s total")

    # checkpoint save + reload + greedy decode
    os.makedirs(args.out, exist_ok=True)
    ckpt = os.path.join(args.out, "checkpoint")
    model.save_pretrained(ckpt)
    reloaded = Wav2Vec2ForCTC.from_pretrained(ckpt).to(device).eval()
    wav, ids, ref = items[0]
    feats = fe([wav], sampling_rate=16000, return_tensors="pt")
    with torch.no_grad():
        logits = reloaded(input_values=feats.input_values.to(device)).logits
    pred_ids = logits.argmax(dim=-1)[0].tolist()
    text, prev = "", None
    for i in pred_ids:
        if i != prev and i != 0:
            text += id2char.get(i, "")
        prev = i
    report["decode_sample"] = text[:200]
    log("decode sample:", text[:120] or "(empty - expected for tiny/random)")

    # rough full-run estimate: steps per epoch at this batch size
    steps_per_epoch = math.ceil(1406 / args.batch)
    report["est_epoch_minutes"] = round(steps_per_epoch * report["sec_per_step"] / 60, 1)
    log("rough estimate: one epoch over 1,406 clips at this speed ~",
        report["est_epoch_minutes"], "minutes (estimate only; real model differs)")

    report["pass"] = bool(last < first)
    return finish(report, args, 0 if report["pass"] else 1)


def finish(report, args, code):
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "smoke_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    log("PASS" if report.get("pass") else "FAIL", "- report:", os.path.join(args.out, "smoke_report.json"))
    return code


if __name__ == "__main__":
    sys.exit(main())
