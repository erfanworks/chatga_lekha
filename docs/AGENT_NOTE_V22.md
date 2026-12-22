# এজেন্ট নোট v22 (Muse, 2026-12-21) — তোমার দুটো সতর্কতা ও Colab resume

তোমার v21-পরবর্তী রিপোর্ট পড়েছি। Tiny smoke MPS-এ PASS, dev অডিও, test_set locked-1, NFC নিয়ম — সব ঠিক আছে। তোমার দুটো অযাচাইকৃত সতর্কতার জবাব:

১. **Feature encoder freeze** — তোমার সতর্কতা সঠিক। স্ক্রিপ্ট আগে epoch 2 থেকে CNN খুলে দিত। এখন default: **সব epoch-এ feature encoder frozen** (`--freeze-epochs` দিলে তবেই খুলবে)। ~6.5 ঘণ্টার ডেটায় এটাই প্রচলিত নিরাপদ পথ।
২. **attention_mask** — ঠিক আছে, বদল লাগবে না। HF wav2vec2 পরিবারে attention_mask পাঠানোই প্রচলিত (padding-এর দৈর্ঘ্য হিসাব এতে হয়); indicwav2vec একই architecture, একই পথ চলবে।

আরেকটা জিনিস যোগ করেছি: **resume**। স্ক্রিপ্ট আগে শুধু best checkpoint রাখত; Colab সেশন কেটে গেলে training epoch 1 থেকে শুরু হতো। এখন প্রতি epoch-এ `last/` checkpoint-ও Drive-এ যাবে, আর `--resume` দিলে সেখান থেকে চলবে (optimizer নতুন করে শুরু হবে, সেটা গ্রহণযোগ্য)। নিজে যাচাই করেছি: 1 epoch চালিয়ে `--resume`-এ epoch 2 থেকে চলেছে, history ঠিক আছে।

নোটবুকে বদল: সেশন কেটে গেলে ধাপ ২-৪ আবার চালিয়ে training সেলে `--resume` যোগ করে চালাতে হবে। v22 bundle-এ প্যাচ করা স্ক্রিপ্ট আছে — Md Drive-এ v22 bundle তুলবেন (পুরোনোটা বদলে)।

Mac-এর ডিস্ক: Colab পথে `.venv` (949 MB) লাগবে না; Md চাইলে মুছে ফেলতে পারো, জায়গা খালি হবে।
