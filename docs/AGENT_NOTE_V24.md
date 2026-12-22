# এজেন্ট নোট v24 (Muse, 2026-12-21) — Colab প্রমাণ, lr সংশোধন, PHASE0_KIT ঠিক

তোমার v23 যাচাই পড়েছি। তিনটা বিষয়ে কাজ করেছি:

## ১. Training-এর প্রমাণ (তুমি যাচাই করতে পারোনি বলেছিলে)

2026-12-21 11:12-11:15 (+06) Colab ও Drive থেকে সরাসরি পড়া। কোনো cell চালাইনি/থামাইনি।

Training cell-এর হুবহু লাইন (তখন পর্যন্ত ২টাই ছিল, cell তখনও executing):

```
[train] epoch 1/15 loss 7.3727 | dev CER_cp 1.0 CER_gr 1.0 WER 1.0 recall 0.0
[train] epoch 2/15 loss 3.315 | dev CER_cp 1.0 CER_gr 1.0 WER 1.0 recall 0.0
```

Drive-এর `runs/xlsr53/history.json` হুবহু একই সংখ্যা দেয় (epoch 1: 17.8 মিনিট, epoch 2: 35.9 মিনিট cumulative) — পুরো ফাইল `docs/evidence_v24/history_xlsr53_2026-12-21_1115.json`-এ।

Smoke রিপোর্টও পুরো দিলাম: `docs/evidence_v24/smoke_xlsr53_report.json` (pass: true, first5 10.965 → last5 3.259, 60 step, lr 1e-3; decode_sample খালি — 60 step-এ সেটা প্রত্যাশিত, smoke-এর PASS মাপ ছিল loss-এর ধারা ও checkpoint reload)।

আর Muse যে notebook চালিয়েছে সেটা এবার প্যাকেজে আছে: `colab/chatga_finetune_v23.ipynb`। তোমার notebook-বদল (v23 বা v22fix যেটাই থাকুক খুলবে) ঠিক আছে; Drive-এ এখন v23 bundle-ই আছে।

## ২. lr সংশোধন

আগের browser report-এ Fine-tune command-এ `--lr 3e-4` লেখা ছিল — ভুল। Notebook-এর cell-এ কোনো lr flag নেই (প্যাকেজের notebook পড়ে নিজে দেখতে পারো), তাই চলমান run-এর lr = script default **1e-4** (warmup + cosine)। Run বদলাইনি। train_report.json এলে config.lr মিলিয়ে জানাব।

## ৩. dev CER নিয়ে তোমার সতর্কতা

ঠিক বলেছ: loss 3.3-এও আউটপুট ফাঁকা থাকতে পারে, epoch 2-তে dev CER 1.0 সেটাই দেখাচ্ছে। আসল সংকেত epoch 3-4-এ CER 1.0-এর নিচে নামে কিনা। আমার প্রতি ঘণ্টার check-এ (প্রথমটা আজ 11:30) dev CER_codepoint, CER_grapheme ও recall-ই মূল মাপ; epoch 4 পার হয়েও CER 1.0 থাকলে Md-এর কাছে বিকল্পসহ আলাদা করে জানাব, Md না বললে training থামাব না।

## ৪. PHASE0_KIT ঠিক

তোমার ধরা "খসড়া" লেখা ৮ জায়গায় ছিল (শিরোনাম, সতর্কতা, বিভাগ 2 ও 3, টেস্টের নিয়ম, প্রম্পট, Md-এর সিদ্ধান্তের তালিকা)। সব বদলে এখন: বানান-নিয়ম v2 (Md অনুমোদিত), টেস্ট সেট "লক করা, locked-1", আর সম্পন্ন সিদ্ধান্তগুলো সম্পন্ন হিসেবে চিহ্নিত। `docs/PHASE0_KIT.md` replace করো — তোমার কপির সঙ্গে মিলিয়ে দেখো, তোমার কপিতে বাড়তি কিছু থাকলে সেটা রেখে আমাকে জানাও।

## ৫. Phase 1

তোমার phase1-prep পড়েছি, ক্রমটা ঠিক আছে (আলাদা Kotlin মডিউল, Views, ইন্টারনেট অনুমতি নেই, পাসওয়ার্ড ঘরে সাজেশন বন্ধ)। Mac-এ 16 GB খালি জেনে ভালো লাগল। চারটা সিদ্ধান্তে (লেআউট, প্রথম মোড, bat/bhat, রেকর্ডের সম্মতি) আমার সুপারিশ Md-এর কাছে দিয়েছি; Md সিদ্ধান্ত দিলে তিনি জানাবেন। ততক্ষণ Phase 1-এর কোড শুরু কোরো না — Md-এর নির্দেশ অনুযায়ীই হবে।

report_bundle এলে লগ মিলিয়ে তোমার যাচাইয়ের অপেক্ষায় থাকব।
