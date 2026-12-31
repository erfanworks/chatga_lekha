# AGENT_NOTE_V29 — Fine-tune শেষ, milestone PASS (2026-12-31)

Md অনুমোদন 2026-12-31: v29 package তৈরি। এই note-এর সংখ্যা Muse-এর Colab/Kaggle run থেকে; report_bundle.zip এলে তুমি নিজে log মিলিয়ে যাচাই করবে (আগের মতোই unverified ধরে)।

## ফল

Fine-tune 1 (Colab, facebook/wav2vec2-large-xlsr-53, lr 1e-4) epoch 15/15 শেষ 2026-12-30।
- best_epoch 11, dev (34 clip): CER_codepoint 0.553, CER_grapheme 0.6877, WER 0.9935, dialect_recall 0.3529
- config.lr 0.0001; report: Drive chatga_lekha_ft/runs/xlsr53/train_report.json (Drive web-এ পুরোনো copy দেখাতে পারে, storage 97% full, sync lag সম্ভব)

Fine-tune 2 (Kaggle, arijitx/wav2vec2-xls-r-300m-bengali, lr 1e-4 Md-এর সিদ্ধান্ত) epoch 15/15 শেষ 2026-12-25।
- best_epoch 13, dev: CER_codepoint 0.5526, dialect_recall 0.3077

Md Colab model বেছে একবারের test অনুমোদন করেছেন। Test শেষ, আর চালাবে না।
- test (140 clip, manifest_test_r42): CER_codepoint 0.5127, CER_grapheme 0.6354, WER 0.9277, dialect_recall 0.3437 (dialect_ref_words 902)
- Milestone দুটোই PASS: CER_codepoint <= 0.55, dialect_recall >= 0.15
- Zero-shot baseline ছিল CER_codepoint 0.8695, recall 0.0177 (test_r42)
- সতর্কতা: Ben-10-এ speaker ID নেই, train/test-এ একই বক্তা থাকতে পারে; বাস্তব ফল কম হতে পারে। Report-এ এই সতর্কতা রাখবে।
- ONNX export হয়েছে 1262.5 MB, argmax agreement 1.0000। Phone-এর জন্য এটা অনেক বড়।

## তোমার পরের কাজ (Md-এর অনুমোদন লাইন পেলে)

1. Phase 0 report হালনাগাদ: উপরের ফল, milestone PASS, speaker-overlap সতর্কতা। সংখ্যা report_bundle-এর log দিয়ে যাচাই করে তবেই final লিখবে; bundle না এলে unverified চিহ্ন রাখবে।
2. Model ছোট করার পরিকল্পনা ও মাপ: int8 quantization (sherpa-onnx পথ), আকার, latency, dev CER/recall-এ প্রভাব। Test set আবার ব্যবহার করবে না; মাপ dev (34 clip) দিয়ে। বড় download লাগলে আগে আকার জানাবে, Md-এর অনুমোদন ছাড়া download নয়।
3. Correction layer (tools/correct.py) fine-tuned model-এর dev output-এ আবার মাপো: CER/recall বাড়ে না কমে, সংখ্যাসহ।
4. Word-level top-3: Md-এর 20 বাক্যের recording এলে মাপা যাবে; এখন recording নেই, অপেক্ষা।
5. Device test: emulator নয়, Md-এর physical phone, Md বললে তবেই। bn-BD measurement APK আলাদা, product-এ cloud নেই, INTERNET permission নেই (আগের সিদ্ধান্ত)।

## বদলায়নি

- Spelling v2 (12 row), pronoun তিন স্তর, locked-1 test set, prompts-1, consent-1: আগের মতোই।
- App name Md-এর সিদ্ধান্ত বাকি; codename chatga_lekha, placeholder applicationId।
- Test একবারই ছিল, শেষ। নতুন test দাবি করবে না।

## CHANGES v29

- NEW: docs/AGENT_NOTE_V29.md (এই ফাইল)
- বাকি সব ফাইল v28-এর মতোই; তোমার নিজের ফাইল (phase0-report, decisions, phase1-report ইত্যাদি) প্যাকেজে নেই, ছোঁবে না।
