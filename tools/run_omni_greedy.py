#!/usr/bin/env python3
"""Run sherpa-onnx Omnilingual CTC (greedy) over the Ben-10 Chittagong test set."""
import json, os, time
import soundfile as sf
import sherpa_onnx

BASE = os.environ.get('CHATGA_BASE', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_DIR = f'{BASE}/models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-v2-int8-2026-02-05'
DATA = f'{BASE}/data/external/ben10_chittagong'

recognizer = sherpa_onnx.OfflineRecognizer.from_omnilingual_asr_ctc(
    model=f'{MODEL_DIR}/model.int8.onnx',
    tokens=f'{MODEL_DIR}/tokens.txt',
    num_threads=2,
    decoding_method='greedy_search',
)

manifest = json.load(open(f'{DATA}/test_manifest.json', encoding='utf-8'))
out = []
t0 = time.time()
for i, m in enumerate(manifest, 1):
    audio, sr = sf.read(f"{DATA}/{m['file']}", dtype='float32')
    if audio.ndim > 1:
        audio = audio[:, 0]
    stream = recognizer.create_stream()
    stream.accept_waveform(sr, audio)
    recognizer.decode_stream(stream)
    out.append({"file": m['file'], "hypotheses": [stream.result.text]})
    if i % 25 == 0:
        print(f'{i}/{len(manifest)} elapsed {time.time()-t0:.0f}s', flush=True)

json.dump(out, open(f'{DATA}/hyp_omni_greedy.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done', len(out), 'clips in', round(time.time() - t0), 's')
for o in out[:3]:
    print(o['file'], '->', o['hypotheses'][0][:100])
