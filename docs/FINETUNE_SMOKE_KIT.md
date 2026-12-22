# Fine-tune smoke kit — Mac ঝুঁকি আগেই যাচাই (Muse, 2026-12-19)

v16 অনুযায়ী এজেন্ট এখন অডিও নামিয়ে fine-tune শুরু করবে। একটা ঝুঁকি এখনো অপরীক্ষিত ছিল: Md-এর Mac-এ (MPS) training pipeline আদৌ চলবে কিনা। 1 GB ডাউনলোড আর ঘণ্টার run শুরুর আগে ১০ মিনিটের smoke test-এ সেটা নিশ্চিত করার জন্য এই কিট।

## যা Muse নিজে যাচাই করেছে (2026-12-19)

- `tools/smoke_finetune.py` লেখা ও চালানো হয়েছে: tiny mode-এ (random ছোট wav2vec2, কোনো ডাউনলোড নয়) Ben-10 dev ক্লিপে পুরো pipeline PASS — data loading, 60-অক্ষরের CTC vocab, CTC loss mean reduction-এ (first5 9.33 → last5 3.47, 20 step, v19 পুনঃচালনা), checkpoint save/reload, greedy decode। CPU-তে ~25 সেকেন্ড।
- Real-base mode-ও Muse-এর CPU-তে PASS: `facebook/wav2vec2-base` (94.4M params, encoder frozen, batch 1, 6 step) loss কমেছে, checkpoint reload ঠিক। CPU-তে epoch estimate ~696 মিনিট — অর্থাৎ CPU-তে full run বাস্তবসম্মত নয়; Mac MPS-এ গতি smoke-এই মাপতে হবে, estimate 2 ঘণ্টার বেশি হলে Colab/Kaggle GPU পথ। রিপোর্ট: `SMOKE_BASE_REPORT.json`।
- Full training স্ক্রিপ্ট `tools/train_finetune.py`-ও Muse লিখে চালিয়ে যাচাই করেছে (v21, 2026-12-19): tiny mode-এ 2 epoch (loss 10.36 → 10.22), dev CER/WER/recall হিসাব, best checkpoint save/reload, ONNX export (argmax agreement 1.0000, decode torch-এর সঙ্গে হুবহু মিলেছে)। Real-base (`wav2vec2-base`, 1 epoch, 3 ক্লিপ) পথও চলেছে: loss 9.40, dev মূল্যায়ন ও best checkpoint ঠিক; ONNX export 377.9 MB, argmax agreement 1.0। এগুলো pipeline-এর প্রমাণ, মডেলের মানের নয় — মান মাপা হবে full run-এর dev/test CER দিয়ে।
- Base model-এর লাইসেন্স HF API দিয়ে যাচাই: `facebook/wav2vec2-large-xlsr-53` Apache-2.0; `ai4bharat/indicwav2vec_v1_bengali` MIT (Bengali-pretrained CTC); `tanmoyio/wav2vec2-large-xlsr-bengali` CC-BY-SA-4.0 (share-alike শর্ত আছে, বাণিজ্যিক অ্যাপে সতর্কতা — প্রথম পছন্দ নয়)।
- Omnilingual fine-tune-এর টুলচেইন (fairseq2) Mac/MPS-এ অপরীক্ষিত; wav2vec2 + Hugging Face transformers MPS-এ প্রতিষ্ঠিত পথ। তাই smoke-এর মূল পথ wav2vec2।

## এজেন্টের ধাপ (Mac-এ, ক্রম অনুযায়ী)

1. পরিবেশ: `pip install torch transformers soundfile onnx onnxruntime` (Mac-এ torch-এর MPS build default-ই আসে; ইনস্টল কয়েকশো MB; onnx/onnxruntime লাগে শেষ ধাপের ONNX export যাচাইয়ে)। MPS-এ CTC loss না থাকলে যাতে CPU-তে fallback হয়, চালানোর সময় `PYTORCH_ENABLE_MPS_FALLBACK=1` সেট রাখো।
   ডাউনলোডের মোট হিসাব (অনুমান): torch+transformers কয়েকশো MB, xlsr-53 মডেল ~1.2 GB, train অডিও ~1 GB — সব মিলিয়ে ~2.5 GB। ডিস্কে আরও জায়গা রাখো: best checkpoint ও ONNX ফাইল প্রতিটি xlsr-53-এর জন্য ~1.2 GB করে। প্রতিটি বড় ডাউনলোডের আগে Md-কে আকার জানাও।
2. আগে dev অডিও নামাও (tiny smoke dev ক্লিপ পড়ে, প্যাকেজে অডিও নেই): `python3 tools/download_ben10.py --dev-only` (শুধু 34টি dev ক্লিপ, কয়েক MB; flag ছাড়া চালালে পুরো ~1 GB নামবে, সেটা পরে)। তারপর Tiny smoke (~১ মিনিট):
   `PYTORCH_ENABLE_MPS_FALLBACK=1 python3 tools/smoke_finetune.py --tiny --clips 4 --steps 20`
   PASS না হলে এখানেই থামো, smoke_report.json Muse-কে পাঠাও।
3. Real-base smoke (base model একবার নামবে):
   `PYTORCH_ENABLE_MPS_FALLBACK=1 python3 tools/smoke_finetune.py --model facebook/wav2vec2-large-xlsr-53 --clips 8 --steps 30 --batch 2 --lr 3e-5 --freeze-encoder`
   PASS-এর মানে: MPS-এ CTC training চলছে, loss কমছে, checkpoint reload হচ্ছে। রিপোর্টে sec/step আর epoch-এর আনুমানিক সময় আসবে। শুধু loss-এর ধারা না কমায় FAIL হলে `--lr 1e-3` দিয়ে আবার চালাও — smoke-এর কাজ pipeline যাচাই, মডেলের মান মাপা নয়; তাতেও FAIL হলে smoke_report.json Muse-কে পাঠাও।
4. সময়ের হিসাব: smoke-এর epoch estimate যদি 2 ঘণ্টার বেশি হয়, পুরো run Mac-এ না চালিয়ে বিকল্প নাও (নিচে)। Estimate-টা অনুমান মাত্র, রিপোর্টে সেভাবেই লিখবে।

## Mac ধীর বা ব্যর্থ হলে বিকল্প (খরচ ছাড়া)

- Google Colab free GPU (T4): একই script Colab-এ চালানো যায় (`--model ...` mode, device cuda নিজে ধরে)। Ben-10 train অডিও HF থেকে Colab-এই নামবে (CC0)। Checkpoint Drive-এ রেখে নামিয়ে নাও।
- Kaggle free GPU-ও একইভাবে চলবে।
- যেখানেই run হোক, মূল্যায়ন একই: dev দিয়ে checkpoint বাছাই, test একবার, CER (grapheme + codepoint দুটোই) ও dialect recall `tools/measure.py` দিয়ে।

## Full run-এর নির্দেশনা (smoke PASS-এর পর)

Training কোড লিখতে হবে না — `tools/train_finetune.py` তৈরি ও পরীক্ষিত (উপরে যাচাইয়ের বিবরণ)। ক্রম:

1. Train অডিও নামাও: `python3 tools/download_ben10_train.py` (1,406 ক্লিপ, ~1 GB, resumable)। আকার আগে Md-কে জানাও।
2. দুটো base-ই চালাও, dev CER দিয়ে বাছাই:
   - `PYTORCH_ENABLE_MPS_FALLBACK=1 python3 tools/train_finetune.py --model facebook/wav2vec2-large-xlsr-53 --epochs 15 --batch 4 --out runs/xlsr53`
   - `PYTORCH_ENABLE_MPS_FALLBACK=1 python3 tools/train_finetune.py --model ai4bharat/indicwav2vec_v1_bengali --epochs 15 --batch 4 --out runs/indicwav2vec`
   Mac-এ memory চাপ হলে `--batch 2 --accum 2`। স্ক্রিপ্ট নিজে করে: পরিষ্কার transcript + NFC, vocab-এর বাইরের অক্ষর থাকলে জোরে FAIL, feature encoder প্রথম epoch freeze, প্রতি epoch-এ dev মূল্যায়ন (CER grapheme + codepoint, WER, dialect recall), dev CER_codepoint সবচেয়ে কম epoch-এর checkpoint-ই `best/`-এ রাখে, `history.json` ও `train_report.json` লেখে। Transcript Ben-10 রীতিতেই থাকে; canonical ম্যাপ training-এ নয়, output স্তরে।
3. যে base-এর dev CER_codepoint কম, সেটাই বাছাই। তারপর test একবারই চালাও (আগে নয়), `--eval-only` দিয়ে — training আবার চলবে না, সংরক্ষিত best checkpoint-ই মাপা হবে:
   `python3 tools/train_finetune.py --model <বাছাই করা base> --eval-only --eval-test --export-onnx --out runs/<নাম>`
   test চালানোর আগে Md-কে জানাও যে test এখন একবার মাপা হচ্ছে। লক্ষ্য (milestone): test CER_codepoint ≤ 55%, dialect recall ≥ 15%। রিপোর্টে speaker-overlap সতর্কতা থাকবেই (Ben-10-তে speaker তথ্য নেই, test স্কোর আশাবাদী হতে পারে)।
4. Export যাচাই স্ক্রিপ্টেই আছে (ONNX বনাম torch argmax agreement ও decode মিল)। এরপর sherpa-onnx-এ চালিয়ে আকার ও latency মাপবে; int8 quantization-এর পর CER আবার মাপবে (quantization-এ মান পড়তে পারে)। এই ধাপের ফল Muse-কে পাঠাও, পরের সিদ্ধান্ত সেখান থেকে।
