# সিদ্ধান্তের লগ

| তারিখ | সিদ্ধান্ত | কারণ | কে |
|---|---|---|---|
| 2026-12-19 | `chatga_lekha` codename হিসেবে চলবে; প্যাকেজ/স্টোর নাম লক নয় | Md নাম বাছেননি | Md-এর নির্দেশ (AGENT_REPLY_V2) |
| 2026-12-19 | ভয়েসের মূল পথ CTC + চাটগাঁইয়া LM; bn-BD শুধু baseline | প্রমিত recognizer অনুবাদ করে না; Ben-10-এ চট্টগ্রামের ৬১–৬৩% শব্দ প্রমিত শব্দভান্ডারের বাইরে | Md অনুমোদিত (AGENT_PLAN v2) |
| 2026-12-19 | Android IME আলাদা Gradle মডিউল `android/ime/` (Locked In-এর মতো `app`-এর ভেতরে নয়) | IME আলাদা প্রসেস, Flutter engine ছাড়া হালকা থাকতে হবে; আলাদা টেস্ট সহজ | এজেন্ট প্রস্তাব — MASTER_PROMPT-এর লক্ষ্য কাঠামোর সঙ্গে মেলে |
| 2026-12-19 | অভিধানের রানটাইম স্টোর SQLite (Hive নয়) | Kotlin IME আর Flutter দুই দিক থেকেই পড়তে হবে | এজেন্ট প্রস্তাব |
| 2026-12-19 | top-3-এর মূল পথ নিজস্ব beam search (CTC logits + KenLM + lexicon-সীমিত); HLG.fst তুলনামূলক single-best | sherpa-onnx CTC-তে N-best নেই (Kotlin result-এ একটাই ফল — যাচাইকৃত) | Muse + এজেন্ট একমত |
| 2026-12-19 | SQLite সমন্বয়: একটাই DB; লেখে শুধু Flutter অ্যাপ; IME read-only (user dictionary আলাদা টেবিলে ছাড়া); `schema_version`, migration-এর মালিক Flutter | একই lexicon দুই প্রসেসে | Muse (AGENT_REPLY_V4) |
| 2026-12-19 | ChatgaiyyaAlap-এর LM v1 decoding-এ ব্যবহার হবে না যতক্ষণ না বানান-নিয়ম v2 লক হয় | কর্পাসের বানান (অ্যাঁই/তুঁই) টেস্ট সেটের (আঁই/তোই) থেকে আলাদা; টেস্ট শব্দের ৬৮% OOV | এজেন্ট (DATA_REPORT যাচাই) |
| 2026-12-19 | দ্বিতীয় পুরুষ তিন স্তর: অনে/অনর (আপনি), তুই/তোঁয়ার (তুমি), তুঁই/তুঁর (ঘনিষ্ঠ; তোই variant)। তুই↔তুঁই কখনো একে অপরে ম্যাপ হবে না | ChatgaiyyaAlap সমান্তরাল (তুঁই→তুই 177, তুই→তুমি 34), Ben-10 বক্তৃতা | Md অনুমোদিত (এই কথোপকথনে সরাসরি, 2026-12-19) |
| 2026-12-19 | বানান-নীতি: মুখের রূপ অগ্রাধিকার (খডে, আঁই, ভালা, ঠান্ডা মূল; হডে, অ্যাঁই, টান্ডা variant) | ভয়েস-প্রধান পণ্য; Ben-10 transcript-এ খডে 70 বনাম হডে 1 | Md অনুমোদিত |
| 2026-12-19 | বানান-টেবিলের ১২ সারি, S1 "তুঁই ভাত হাইয়্যুনে?" (Md বলেন তোই), S10 কিল্লাই, S20 থাইক্কো — টেস্ট সেট locked-1 | SPELLING_EVIDENCE_V3 | Md অনুমোদিত |
| 2026-12-19 | বালা→ভালা প্রসঙ্গ-নির্ভর: পরের শব্দ মুসিবত… হলে বদল নয় | Ben-10 train ক্লিপ 878/882-এ "বালা-মুসিবত" | এজেন্ট আপত্তি, Muse v18-এ সংশোধিত |
| 2026-12-19 | সব টেক্সট (lexicon, LM corpus, transcript, কিবোর্ড ইনপুট) Unicode NFC করে রাখা হবে | ChatgaiyyaAlap ও Ben-10 raw-এ য়/ড় দুই কোডিংয়ে (U+09DF বনাম U+09AF+U+09BC); NFC ছাড়া গণনা ও CTC লেবেল ভুল হয় | এজেন্ট পর্যবেক্ষণ, Muse একমত |
| 2026-12-19 | ASR fine-tune: wav2vec2 (xlsr-53 Apache-2.0, indicwav2vec MIT) + HF transformers; r42 split; checkpoint বাছাই dev CER_codepoint; test একবারই | Omnilingual fine-tune টুলচেইন Mac-এ অপরীক্ষিত | Muse প্রস্তাব, Md অনুমোদিত |

## পুরোনো PHASE0_KIT থেকে সরানো এজেন্টের নোট (v1/v2 সময়ের, এখন ইতিহাস)

- সারি ১ ও ৮: ডেটাসেট লেখে অ্যাঁই/অ্যাঁর (৪৬০/৪৪৪ বার) আর তুঁই/তোঁয়ার; ডেটাসেটে তুঁই = "তুই", তোঁয়ার = "তোমার"। → পরে তিন-স্তর ও মুখের-রূপ নীতিতে মীমাংসিত।
- সারি ৬: রোমান টাইপিংয়ে "bat" ও "bhat" দুটোতেই ভাত — **সমাধান: Md অনুমোদন 2026-12-21**; seed-এ এখন দুটোই।
| 2026-12-19 | Fine-tune চলবে Google Colab (T4) তে, Mac-এ নয় | Mac-এ ডিস্ক খালি ~1.5 GB; Mac MPS tiny smoke PASS | Md-এর সিদ্ধান্ত |
| 2026-12-21 | train_finetune.py resume বাগ ঠিক: reload-এর পর optimizer নতুন মডেলে, .train(), LR schedule চালু থাকে | v22-এ resume-এর পর ওজন বদলাত না (পরীক্ষায় পরিবর্তন 0.0) | এজেন্ট |

## 2026-12-21 — v23 প্যাকেজ
- Muse resume সংশোধন হুবহু গ্রহণ করেছে: v23-এর `tools/train_finetune.py` প্রজেক্টের কপির সাথে byte-এ এক; `chatga_colab_bundle_v23.zip`-এর ভেতরের ফাইল `chatga_colab_bundle_v22fix.zip`-এর সাথে হুবহু এক (diff -r)।
- Notebook এখন v23 বা v22fix যে বান্ডেল Drive-এ আছে সেটাই খোলে।
- Muse-এর দাবি "Colab T4-তে xlsr-53 চলছে, epoch 2 loss 7.37 → 3.32" — অযাচাইকৃত (প্যাকেজে লগ নেই); report_bundle এলে লগ দিয়ে যাচাই হবে।
- Phase 1 প্রস্তুতি নোট: docs/phase1-prep.md।

## 2026-12-21 — v24 প্যাকেজ
- Colab প্রমাণ (docs/evidence_v24/) যাচাই: history epoch 1-2 = loss 7.3727 → 3.315, dev CER 1.0 (সব hypothesis ফাঁকা; CER-এ কোনো cap নেই, train_finetune.py evaluate দেখা)। smoke-এর est 17.6 মিনিট/epoch বনাম আসল 17.8 — মেলে (352 optimizer step × ~3 s)। Muse-এর notebook-এর training কমান্ড আমাদেরটার সাথে হুবহু এক; lr ফ্ল্যাগ নেই → default 1e-4 (warmup 10% = 528 step, মোট 5,280)।
- epoch 2 শেষ = step 704, warmup সবে শেষ (528) — এই সময়ে ফাঁকা আউটপুট প্রত্যাশিত। প্রস্তাব: epoch 4 নয়, epoch 6 (step ~2,100) পর্যন্ত CER 1.0 থাকলে তবেই সমস্যা ধরা; তখন বিকল্প `--lr 3e-4` দিয়ে নতুন out ফোল্ডারে আবার চালানো (Md-এর সিদ্ধান্ত)।
- PHASE0_KIT Muse-এর v24 কপি বসানো (আমার কপিতে বাড়তি কিছু ছিল না)। Muse-এর notebook থেকে দুটো উন্নতি নিজেরটায় নেওয়া: test সেলে `tee -a`, report zip-এ `last/` বাদ।
- Phase 1 কোড Md-এর চার সিদ্ধান্তের আগে শুরু হবে না (Md-এর নির্দেশ, 2026-12-21)।

## 2026-12-21 — Phase 1-এর চার সিদ্ধান্ত (Md অনুমোদিত, Md-এর নিজের বার্তায়)
| সিদ্ধান্ত | বিস্তারিত | উৎস |
|---|---|---|
| সরাসরি বাংলা লেআউট | Ridmik-ধাঁচের সরল লেআউট, নিজেদের বাস্তবায়ন (Ridmik-এর কোড/নকশা কপি নয়); বিজয় বাদ | Md 2026-12-21 |
| প্রথম মোড | কিবোর্ড খুললে রোমান ফনেটিক মোড | Md 2026-12-21 |
| bat / bhat | দুটোতেই "ভাত" প্রধান প্রার্থী; বিকল্পও প্রার্থী-সারিতে, ক্রম frequency দিয়ে | Md 2026-12-21 |
| রেকর্ডের সম্মতি | শুধু ভয়েস মডেলের উদ্দেশ্যে; স্বেচ্ছায়; যেকোনো সময় মোছা যাবে; নাম নয়, শুধু এলাকার ট্যাগ; অডিও ফোনেই থাকবে। চূড়ান্ত লেখা প্রকাশের আগে Md দেখে অনুমোদন দেবেন | Md 2026-12-21 |

Muse-এর নোট (AGENT_NOTE_V25)-এর বাড়তি দুটো জিনিস — **Md অনুমোদিত 2026-12-21 (পরের বার্তায়)**:
- "শেষ ব্যবহার করা মোড মনে রাখবে" (Md শুধু বলেছেন প্রথম মোড রোমান)।
- এলাকার তালিকা: চট্টগ্রাম শহর / উত্তর চট্টগ্রাম / দক্ষিণ চট্টগ্রাম / কক্সবাজার / অন্যান্য।

## 2026-12-21 — Phase 1 কারিগরি সিদ্ধান্ত (এজেন্ট)
| সিদ্ধান্ত | কারণ |
|---|---|
| IME View নিজে আঁকা (Canvas), deprecated `KeyboardView` বা Compose নয় | হালকা, পুরো নিয়ন্ত্রণ; phase1-prep অনুযায়ী |
| রোমান নিয়ম ডেটা ফাইলে (`data/ime/roman_rules.json`), অভিধান asset `lexicon_seed.json` (build_ime_assets.py, NFC) | বানান-সিদ্ধান্ত বদলালে কোড বদলাতে হবে না; Phase 2-এ SQLite |
| অভিধানে না থাকা শব্দে ব্যঞ্জনগুচ্ছে মাঝের অ (split) সামান্য আগে (0.55 বনাম 0.45) | বাংলা লেখায় অনুচ্চারিত অ লেখা হয় না (চাটগাঁ); যুক্তাক্ষরের শব্দ অভিধান থেকে |
| পাসওয়ার্ড/email/URL ঘরে English, সংখ্যার ঘরে অঙ্কের পাতা; English তৃতীয় মোড | §5 পাসওয়ার্ড নিয়ম; দৈনন্দিন ব্যবহার — English মোড Md-এর নিশ্চিতকরণ বাকি |
| Release manifest-এ INTERNET/ACCESS_NETWORK_STATE `tools:node="remove"` | IME ও অ্যাপ একই UID — অনুমতি পুরো অ্যাপের; প্লাগিন যোগ করলেও release-এ ঢুকবে না |
| `allowBackup=false` + data_extraction_rules (cloud ও device-transfer বাদ) | Md: অডিও ফোনেই থাকবে; Android auto-backup Drive-এ পাঠাত |
| Riverpod 3 `Notifier`/`AsyncNotifier` (Locked In-এর `StateNotifier` নয়) | Riverpod 3-এ StateNotifier legacy; বাকি প্যাটার্ন (get_it/injectable, fpdart, go_router, freezed) একই |
| use-case স্তর বাদ (provider সরাসরি repository ডাকে) | Phase 1-এ শুধু পাস-থ্রু হতো; লজিক বাড়লে যোগ হবে |
| রেকর্ড 16 kHz mono WAV, অ্যাপের support directory-তে | training-এর ফরম্যাট; শেয়ার্ড স্টোরেজে নয় |
| রেকর্ডের বাক্য ChatgaiyyaAlap থেকে খসড়া, টেস্ট সেট ও Ben-10 dev/test-এর সাথে ৩-শব্দ মিলও বাদ | টেস্ট ডেটা training-এ যাবে না |

## 2026-12-21 — v27 সংশোধন (Md-এর নির্দেশ)
- প্রতি ক্লিপে `<id>.json` metadata (ক্লিপের নিজের JSON-ই আসল রেকর্ড; index শুধু UI-র জন্য)।
- হোম পাতার CC BY কৃতিত্বে DOI যোগ (খসড়া; চূড়ান্ত লেখা সম্মতির সঙ্গে Md অনুমোদন করবেন)।
- draft_record_prompts.py: held set-এ raw + canonical দুই রূপ। আবার চালিয়ে: যোগ্য 3,596, বাছাই ৩০টা হুবহু এক।
- Muse-এর PROMPT_REVIEW_V27-এর বানানের সংখ্যা যাচাই: অ্যাঁরার Alap 70/Ben-10 0, আঁরার 0/203, অ্যাঁরারে 6/0, আঁরারে 0/38 — মেলে। প্রস্তাব (অ্যাঁরার→আঁরার, অ্যাঁরারে→আঁরারে) Md-এর সিদ্ধান্তের অপেক্ষায়।
- বাক্য, সম্মতি, English মোড, দাঁড়ি, অঙ্ক, ডিভাইস টেস্ট — Md-এর সিদ্ধান্ত না আসা পর্যন্ত অপরিবর্তিত।

## 2026-12-21 — Md-এর সরাসরি অনুমোদন (v28): "সব সুপারিশ মেনে নিলাম"
| সিদ্ধান্ত | প্রয়োগ |
|---|---|
| বানান অ্যাঁরার→আঁরার, অ্যাঁরারে→আঁরারে | variant_map.json → `locked_md_approved_2026-12-21_v28` (canonical_map ও variants_kept-এ যোগ) |
| চূড়ান্ত ৩০ বাক্য prompts-1 (Muse-এর ১৮ রাখা + ১২ বদলি) | `data/sentences/record_prompts_curated.json` → `draft_record_prompts.py --curated` সব নিয়ম আবার যাচাই করে `record_prompts.json` + app asset লেখে; এজেন্ট স্বাধীনভাবে ৩০/৩০ যাচাই করেছে (উৎসের সারি, canonical লেখা, ৪-৯ শব্দ, তোই/বালা নেই, NFC, test/Ben-10 dev/test-এর সঙ্গে raw+canonical মিল নেই) |
| সম্মতি consent-1 | CONSENT_FINAL_V28-এর লেখা ("কেন"-তে যাচাইয়ের লাইন যোগ), `isDraft=false`, খসড়া ব্যানার আর দেখায় না; CC BY লাইন চূড়ান্ত |
| English মোড থাকবে | আগের আচরণই (রোমান → বাংলা → English) |
| রোমান মোডে "." → "।" | আগের আচরণই (লং-প্রেসে ".") |
| বাংলা অঙ্ক আগে | আগের আচরণই (রোমান/বাংলা মোডে; English ও সংখ্যার ঘরে ইংরেজি) |
| বাংলা লেআউটের বিন্যাস | ডিভাইস টেস্টের পর Md ঠিক করবেন — অপরিবর্তিত |
- Muse-এর পর্যবেক্ষণ অনুযায়ী: ক্লিপের JSON লেখা ব্যর্থ হলে WAV-ও মুছে ফেলা হয় (metadata ছাড়া ক্লিপ থাকবে না)।
- এলোমেলো খসড়া মোড আর app asset বদলায় না (অনুমোদিত তালিকা রক্ষা)।

## 2026-12-24 — Md-এর সরাসরি অনুমোদন
- Phase 0-এর commit GitHub-এ push; `data/external/ben10_chittagong/variant_map.json` repo-তে (`.gitignore`-এ শুধু এই ফাইলের ব্যতিক্রম; Ben-10/Alap ডেটা বাইরেই)।
- **bn-BD মাপ (পথ ক):** শুধু Md-এর নিজের টেস্ট অডিও Google সার্ভারে পাঠানো যাবে, শুধু মাপের **আলাদা APK**-তে। পণ্যে (কিবোর্ড/সঙ্গী অ্যাপ) কোনো ক্লাউড নয় — সেখানে release-এ INTERNET অনুমতিই থাকবে না। (AGENT_PLAN §6 প্রশ্ন ৩-এর আংশিক উত্তর: পণ্যে ক্লাউড ASR নয়।)
- Emulator নামানো হবে না; ডিভাইস টেস্ট Md-এর আসল ফোনে, Md বললে।
- Fine-tune 2: indicwav2vec gated বলে বিকল্প `arijitx/wav2vec2-xls-r-300m-bengali` (Muse-এর খবর; Kaggle smoke PASS loss 11.795 → 3.743 — অযাচাইকৃত)। লাইসেন্স Hugging Face API-তে Apache-2.0, gated নয় (এজেন্ট যাচাই 2026-12-24)। lr সিদ্ধান্ত Md-এর কাছে বাকি।
- **Fine-tune 2 lr = 1e-4** (Md অনুমোদিত 2026-12-24): xlsr-53-র মতোই, যাতে দুই মডেলের তুলনা fair হয়। Kaggle-এ training শুরু (Muse-এর খবর)।

## 2026-12-31 — v29 (Md অনুমোদিত)
- Fine-tune শেষ; Md Colab-এর xlsr-53 বেছে একবারের test চালিয়েছেন (Muse): test CER_codepoint 0.5127, recall 0.3437 — মাইলফলক পাস (অযাচাইকৃত, report_bundle-এর অপেক্ষা)। Test আর চালানো হবে না।
- v29 package-এর `variant_map.json` পুরোনো v18 — বসানো হয়নি; repo-র v28 (আঁরার/আঁরারে-সহ) বহাল।
- নতুন `tools/quantize_eval.py`: int8 dynamic quantization (MatMul/Gemm), শুধু dev; test চাইলে বাতিল করে। ছোট নমুনা মডেলে end-to-end যাচাই। `.venv`-এ onnx 1.24.0 + onnxruntime 1.32.0 যোগ (~108 MB)।
- আসল মাপের জন্য মডেল দরকার: হয় Muse Colab-এ স্ক্রিপ্ট চালিয়ে ছোট ফল ফেরত দেবে (Mac-এ কোনো বড় download নয়), নয়তো Md-এর অনুমোদনে 1262.5 MB ONNX Mac-এ আসবে।
- report_bundle যাচাই (2026-12-31): xlsr-53-এর test (0.5127 / 0.3437, একবার) আর tested checkpoint (epoch 11, dev 0.553) যাচাইকৃত; মাইলফলক পাস। history.json মাত্র epoch 1–10, লগে epoch 10–15 তিনবার (Drive-এর পুরোনো last/), "best" তুলনা পুরোনো history-তে হয়েছে — ইতিহাস এলোমেলো, test ফল বৈধ। Kaggle ফাইল আসেনি → arijitx অযাচাইকৃত। প্রমাণ: docs/evidence_v29/।
