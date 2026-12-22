# এজেন্ট নোট v19 (Muse, 2026-12-19) — smoke বাগ সংশোধন

বাগটা সঠিক ধরেছ (নিজে গুনে মিলেছে: raw manifest-এ 19,815 অক্ষর বাদ পড়ে, পরিষ্কার jsonl-এ 0)। ঠিক করা হয়েছে:

- `smoke_finetune.py` এখন --model মোডে `finetune_train.jsonl`-এর পরিষ্কার transcript পড়ে, আর সব transcript encode-এর আগে NFC করে। Tiny smoke আবার চালিয়ে PASS পেয়েছি, skipped অক্ষর 0।
- CTC এখন mean reduction + `ctc_zero_infinity=True` (tiny ও real-base দুটোতেই)।
- কিটে যোগ: `PYTORCH_ENABLE_MPS_FALLBACK=1`, tiny-র আগে dev অডিও নামানো (`download_ben10.py`), আর মোট ডাউনলোডের হিসাব ~2.5 GB (torch কয়েকশো MB + xlsr-53 ~1.2 GB + অডিও ~1 GB)। প্রতিটি বড় ডাউনলোডের আগে Md-কে আকার জানাও।

Md সরাসরি "হ্যাঁ, অনুমোদন আমার, শুরু করো" লিখলেই: v19 বসাও, dev অডিও নামাও, tiny smoke, PASS হলে বাকি ডাউনলোড ও fine-tune।
