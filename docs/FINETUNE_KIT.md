# Fine-tune স্টার্টার কিট — এজেন্টের জন্য (Muse, 2026-12-19)

Phase 0-র সিদ্ধান্ত: zero-shot CTC-র CER 87% — LM/সংশোধনে voice চলবে না। মূল পথ Ben-10 train চট্টগ্রাম অডিওতে CTC fine-tune। এই কিটে ডাউনলোড, ডেটা-প্রস্তুতি ও মূল্যায়নের সব তৈরি; এজেন্ট শুধু training চালাবে।

## তৈরি জিনিস (যাচাই করা)

- `tools/download_ben10_train.py` — 1,406 train ক্লিপ HF থেকে নামায় (CC0-1.0), resumable, skip-existing। 3 ক্লিপ দিয়ে পরীক্ষা করা হয়েছে। আনুমানিক মোট আকার ~1.0 GB (নমুনা গড় 0.74 MB/ক্লিপ থেকে অনুমান; আসল আকার ডাউনলোডের পর মাপবে)। অডিও git-এ তুলবে না।
- `tools/prepare_finetune_data.py` — train/dev/test JSONL বানায়। চালিয়ে যাচাই করা: train 1,406 ক্লিপ / 54,538 টোকেন / 9,230 type; dev 34; test 140 (test-এ কখনো train নয়)।
- `data/external/ben10_chittagong/finetune_train.jsonl` ইত্যাদি — `transcript` ক্ষেত্র measure.py-র normalization-এ পরিষ্কার করা; `transcript_raw` মূল রূপ।
- `data/external/ben10_chittagong/ctc_char_vocab.json` — train transcript থেকে 59টি অক্ষরের CTC inventory (spaceসহ)।
- `data/external/ben10_chittagong/variant_map.json` — canonical ম্যাপ (তিন-স্তরের কাঠামো Md-এর অর্পিত সিদ্ধান্তে ঠিক করা; Md-এর অনুমোদন বাকি; training-এ প্রয়োগ নয়, output স্তরে)।
- LM: `chatgaiya_lm_v3.arpa` ব্যবহার হবে (normalization ঠিক করা, KenLM-এ লোড যাচাই করা; v1/v2 ARPA বাতিল)। `corpus_v2.txt` অপরিবর্তিত। আগের `corpus_v2_stats.json`-এর 2,812 সংখ্যাটা ভুল ছিল (মাঝের ফাইলে দ্বিগুণ গণনা); সঠিক হিসাব `corpus_v3_stats.json`-এ: 5,415 লাইন, 75,877 টোকেন।

## Training পরিকল্পনা

1. ডাউনলোড: `python3 tools/download_ben10_train.py` তারপর `python3 tools/prepare_finetune_data.py` আবার চালিয়ে `audio_present` 1,406 নিশ্চিত করো ও মোট ঘণ্টা রিপোর্ট করো (প্রত্যাশা ~6.5 ঘণ্টা, পেপার অনুযায়ী)।
2. মডেল বাছাই (দুটোই মাপবে, সিদ্ধান্ত dev দিয়ে):
   - ক) Omnilingual ASR CTC 300M — sherpa-onnx-এ সরাসরি চলে, int8 ~366 MB (কিবোর্ডে আলাদা ডাউনলোড মডিউল লাগবে)। 40 সেকেন্ডের বেশি অডিও নেয় না; আমাদের ক্লিপ তার নিচে।
   - খ) IndicWav2Vec-Bengali CTC — Bengali-নির্দিষ্ট; sherpa-onnx-এ চালাতে রূপান্তর লাগবে, রূপান্তরের ধাপ রিপোর্টে লিখবে।
3. CTC training: transcript যেমন আছে (Ben-10 রীতি: আঁই ধাঁচ; দ্বিতীয় পুরুষে তুই বেশি) তেমনই রাখো; canonical ম্যাপ training-এ প্রয়োগ কোরো না। Character-level CTC, vocab = ctc_char_vocab.json। Feature encoder প্রথম কয়েক epoch freeze করে পরে unfreeze; SpecAugment; learning rate ও epoch dev CER দেখে ঠিক করবে, প্রতিটি run-এর config লগ রাখবে।
4. Md-এর Mac (MPS) থাকলে সেখানেই চালাও; সময় বেশি লাগলে প্রথমে 200 ক্লিপের ছোট run-এ pipeline যাচাই করে তারপর পুরো run।
5. মূল্যায়ন: প্রতিটি checkpoint-এ `tools/measure.py` দিয়ে dev (34) মাপো; সেরা checkpoint একবার test (140)-এ মাপো। প্রথম মাইলফলক: **test CER_codepoint ≤ 55%, dialect recall ≥ 15%** (পেপারের fine-tuned CER 45% codepoint-ঘরানার, তাই লক্ষ্য codepoint পদ্ধতিতে; grapheme CER-ও পাশাপাশি রিপোর্ট করবে)।
6. Fine-tuned মডেলের ওপর `tools/correct.py` সংশোধন স্তর আবার মাপো — acoustic ভালো হলে LM-এর লাভ বাড়ার কথা; সংখ্যা রিপোর্টে দেবে।
7. Export: সেরা মডেল sherpa-onnx int8-এ রূপান্তর করে আকার ও latency (ফোনে/এমুলেটরে) মাপো। Top-3-এর জন্য নিজস্ব beam search-ই পথ (sherpa-onnx Kotlin API N-best দেয় না — v4 জবাবে বিস্তারিত)।

## রিপোর্টে যা থাকবে

ডাউনলোডের মোট আকার ও ঘণ্টা, প্রতিটি run-এর config, dev/test CER-WER-recall টেবিল (zero-shot শুরুর মান, r42 test 140 ক্লিপ: WER 98.4%, CER_grapheme 94.5%, CER_codepoint 87.0%, recall 1.8%; dev 34: WER 98.5%, CER_grapheme 94.7%, CER_codepoint 87.6%, recall 1.8% — এগুলোর সঙ্গে তুলনাসহ), সংশোধন স্তরের আগের/পরের সংখ্যা, export করা মডেলের আকার ও latency, আর ব্যর্থ run থাকলে কারণ। কোনো সংখ্যা অনুমান করে বসাবে না।

## বানান নোট

সর্বনামের প্রমাণ `PRONOUN_EVIDENCE.md`-তে: Ben-10 বাস্তব বক্তৃতায় আঁই ধাঁচ; দ্বিতীয় পুরুষে তিন স্তর (অনে/তুই/তুঁই) — Md-এর অর্পিত সিদ্ধান্তে ঠিক করা, তাঁর অনুমোদন বাকি। variant ম্যাপ output স্তরে বসবে, training-এ নয়।
