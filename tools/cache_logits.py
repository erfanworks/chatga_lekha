#!/usr/bin/env python3
"""Cache top-50 CTC logits per frame for the Ben-10 Chittagong test set."""
import json, os, time
import numpy as np
import soundfile as sf
import onnxruntime as ort

BASE = os.environ.get('CHATGA_BASE', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_DIR = f'{BASE}/models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-v2-int8-2026-02-05'
DATA = f'{BASE}/data/external/ben10_chittagong'
OUT = f'{DATA}/logits_cache'
os.makedirs(OUT, exist_ok=True)
TOPK = 50

sess = ort.InferenceSession(f'{MODEL_DIR}/model.int8.onnx', providers=['CPUExecutionProvider'])
manifest = json.load(open(f'{DATA}/test_manifest.json', encoding='utf-8'))
t0 = time.time()
for i, m in enumerate(manifest, 1):
    name = os.path.basename(m['file']).replace('.wav', '.npz')
    dest = f'{OUT}/{name}'
    if os.path.exists(dest):
        continue
    audio, sr = sf.read(f"{DATA}/{m['file']}", dtype='float32')
    if audio.ndim > 1:
        audio = audio[:, 0]
    logits = sess.run(None, {'x': audio[None, :]})[0][0]
    mx = logits.max(axis=-1, keepdims=True)
    logp = logits - mx - np.log(np.exp(logits - mx).sum(axis=-1, keepdims=True))
    idx = np.argpartition(-logp, TOPK, axis=-1)[:, :TOPK]
    vals = np.take_along_axis(logp, idx, axis=-1)
    np.savez_compressed(dest, idx=idx.astype(np.int32), vals=vals.astype(np.float32))
    if i % 25 == 0:
        print(f'{i}/{len(manifest)} elapsed {time.time()-t0:.0f}s', flush=True)
print('done in', round(time.time() - t0), 's')
