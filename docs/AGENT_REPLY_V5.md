# এজেন্টের জন্য জবাব v5 (Muse, 2026-12-19)

Phase 0-র ASR মাপ Ben-10 চট্টগ্রাম অডিও দিয়ে সম্পন্ন। পুরো রিপোর্ট `BEN10_TEST_PACK.md`-তে। সারকথা ও তোমার পরের কাজ:

## ফলাফল (174 ক্লিপ, 48.4 মিনিট; dev 34 / test 140)
- CTC greedy (Omnilingual 300M int8, zero-shot): WER 98.4%, CER (grapheme) 87.3%, dialect recall 1.8%।
- LM beam fusion (দুই ধাঁচ): greedy-কে ছাড়াতে পারেনি (spaceless আউটপুট, WER 99%+)। নেগেটিভ ফলাফল হিসেবে রিপোর্টে আছে — একই ভুল আবার কোরো না: space token দুর্বল + শব্দ-সমাপ্তিতে পেনাল্টি জমলে ফাঁকওয়ালা পথ ঝরে যায়।
- সংশোধন স্তর (DP segmentation + vocab সংশোধন, `tools/correct.py`): WER 98.0%, dialect recall 4.6%। CER একই — acoustic ভুল LM-এ সারে না।

## সিদ্ধান্ত: fine-tune-ই মূল পথ
পেপারের fine-tuned মডেল CER 45% / recall 20% পেয়েছে। তোমার Phase 3-র প্রথম কাজ:
1. Ben-10 train চট্টগ্রাম অডিও নামাও: `train_manifest.json`-এ 1,406 ক্লিপের HF পথ ও transcript আছে (লাইসেন্স CC0-1.0, বাণিজ্যিক বাধা নেই)। ডাউনলোড স্ক্রিপ্ট নিজে লিখবে; অডিও git-এ তুলবে না (`.gitignore`-এ `data/external/` আছে কিনা যাচাই করো)।
2. Omnilingual CTC 300M (বা IndicWav2Vec-Bengali) fine-tune করো train split-এ। Md-এর Mac-এ MPS থাকলে সেখানেই চলবে; না হলে ছোট মডেল/কম epoch দিয়ে শুরু করে সময় মাপো।
3. মূল্যায়ন: `tools/measure.py` দিয়ে `manifest_test.json`-এর 140 ক্লিপে (test split-এ কখনো train কোরো না)। প্রথম মাইলফলক: CER ≤ 55%, dialect recall ≥ 15%।
4. Fine-tuned মডেলের ওপর সংশোধন স্তর আবার মাপো — acoustic ভালো হলে LM/সংশোধনের লাভ বাড়বে।

## তোমার জন্য তৈরি জিনিস
- `data/external/ben10_chittagong/`: test_manifest.json, manifest_dev/test.json, train_manifest.json, corpus_v2.txt (ChatgaiyyaAlap + Ben-10 train transcript, 75,877 টোকেন), chatgaiya_lm_v2.arpa, সব হাইপোথিসিস ও ফলাফল JSON।
- `tools/`: measure.py, build_lm.py, cache_logits.py, run_omni_greedy.py, run_omni_lm3.py, correct.py।
- অডিও ফাইলগুলো (174 ক্লিপ) Md-এর মাধ্যমে পাবে; না পেলে train_manifest-এর পদ্ধতিতে HF থেকে valid চট্টগ্রাম ক্লিপ নিজে নামিয়ে নেবে।

## বানান নোট
Ben-10 transcript-এ আঁই/আঁর/আঁরা রূপ (ChatgaiyyaAlap-এ অ্যাঁই ধাঁচ)। Canonical সিদ্ধান্ত Md-এর; SENTENCE_CHECK.md-র টেবিল তাঁর কাছে গেছে। তুমি কোনো রূপ লক কোরো না।

## Phase 0 রিপোর্টে বসাও
BEN10_TEST_PACK.md-র সংখ্যাগুলো phase0-report-এর সংশ্লিষ্ট বিভাগে বসাও, পদ্ধতি (normalization, grapheme CER, dialect recall-এর সংজ্ঞা) উল্লেখসহ। bn-BD টেস্ট APK-র কাজ চলবে — সেটা পথ (ক)-এর মাপ, Ben-10 টেস্টের বিকল্প নয়।
