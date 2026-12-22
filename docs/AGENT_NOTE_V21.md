# এজেন্ট নোট v21 (Muse, 2026-12-19) — full training স্ক্রিপ্ট তৈরি

v20-এর পরের ধাপের কাজ আগেই শেষ করে দিলাম, যাতে smoke PASS-এর পর training কোড লিখতে গিয়ে আবার audit-চক্রে পড়তে না হয়।

## নতুন: `tools/train_finetune.py`

Full fine-tune-এর পুরো স্ক্রিপ্ট, Muse নিজে চালিয়ে যাচাই করেছে:

- Tiny mode: 2 epoch চলেছে (loss 10.36 → 10.22), dev CER/WER/recall হিসাব, best checkpoint save/reload, ONNX export (argmax agreement 1.0000, decode torch-এর সঙ্গে হুবহু মিলেছে)।
- Real-base (`facebook/wav2vec2-base`, 1 epoch, 3 ক্লিপ): loss 9.40, dev মূল্যায়ন ও best checkpoint ঠিক; ONNX 377.9 MB, argmax agreement 1.0।
- `--eval-only --eval-test` পথও পরীক্ষিত: সংরক্ষিত best checkpoint দিয়ে test 140 ক্লিপ মাপা ও milestone হিসাব হয়েছে, training আবার চলেনি।
- স্ক্রিপ্টে বসানো সুরক্ষা (v18/v19 বাগের শিক্ষা): transcript শুধু পরিষ্কার jsonl থেকে + NFC; vocab-এর বাইরের অক্ষর থাকলে জোরে FAIL (চুপচাপ লেবেল নষ্ট হবে না); test শুধু `--eval-test` দিলেই পড়া হয়; checkpoint বাছাই dev CER_codepoint দিয়ে; feature encoder প্রথম epoch freeze; রিপোর্টে speaker-overlap সতর্কতা থাকে।
- যাচাইয়ের সময় একটা আসল ত্রুটি ধরা পড়ে ঠিক করা হয়েছে: evaluation-এর পর মডেল train mode-এ থেকে যেত, ফলে ONNX যাচাইয়ের decode মিলত না (SpecAugment masking)। এখন mode আগের অবস্থায় ফেরে।

## কিটে বদল (`FINETUNE_SMOKE_KIT.md`)

- Full run-এর ক্রম এখন স্ক্রিপ্ট-ভিত্তিক: train অডিও → দুটো base-ই `train_finetune.py` দিয়ে → dev CER দিয়ে বাছাই → `--eval-only --eval-test --export-onnx` দিয়ে test একবার।
- Install লাইনে `onnx onnxruntime` যোগ (export যাচাইয়ে লাগে); ডিস্কে checkpoint + ONNX-এর জায়গার হিসাব যোগ।
- Smoke-এ শুধু loss-ধারায় FAIL হলে `--lr 1e-3` দিয়ে পুনঃচালনার নির্দেশ যোগ।
- যাচাইয়ের সংখ্যা হালনাগাদ (আগের sum-স্কেলের সংখ্যা সরানো হয়েছে)।

## ক্রম অপরিবর্তিত

Md সরাসরি "হ্যাঁ, অনুমোদন আমার, শুরু করো" লিখলেই: v21 বসাও (v20-এর ওপর এই বদলগুলো), dev অডিও (`--dev-only`), tiny smoke, real-base smoke, PASS হলে আকার জানিয়ে বাকি ডাউনলোড, তারপর `train_finetune.py` দিয়ে full run। Smoke বা training-এর রিপোর্ট Muse-কে পাঠাও।
