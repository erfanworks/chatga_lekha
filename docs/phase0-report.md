# Phase 0 রিপোর্ট — খসড়া (2026-12-19)

> অবস্থা: **চলমান।** যেসব অংশ Md-এর রেকর্ডিং/ফোন পরীক্ষা ছাড়া করা যায়, সেগুলো হয়েছে; বাকিগুলো "অপেক্ষমাণ" চিহ্নিত। কোনো সংখ্যা অনুমান করে বসানো হয়নি।

## (ক) টেস্ট সেট ও বক্তা
- টেস্ট সেট: `data/sentences/test_set.json` — ২০ বাক্য (PHASE0_KIT বিভাগ ৩)। বাক্য ১ Md-এর নিজের; ২–২০ খসড়া, **Md-এর যাচাই অপেক্ষমাণ**।
- বক্তা: অপেক্ষমাণ (md_s01…md_s20, সম্ভব হলে spk2/spk3)। RECORDING_GUIDE.md দেখো।
- **টেক্সট ডেটা (ChatgaiyyaAlap, এজেন্ট নিজে যাচাই করেছে — DATA_REPORT.md):** 4,009টি ব্যবহারযোগ্য বাক্য-জোড়া, 1,523টি শব্দ-জোড়া; কর্পাস 21,339 টোকেন / 2,870 টাইপ; টেস্ট সেটের সঙ্গে হুবহু মিল 0।
- ⚠️ **টেস্ট সেটের ৬০টি শব্দের ৪১টি (৬৮%) কর্পাসে নেই**, মূলত বানান-রীতির পার্থক্যে (আঁই↔অ্যাঁই, তোই↔তুঁই)। ৬টি বাক্যের কোনো শব্দই কর্পাসে নেই।

## (খ) Gboard ফল
অপেক্ষমাণ — Md-এর ফোন পরীক্ষা (RECORDING_GUIDE ধাপ ২)। Gboard-এ "Chittagonian" ও "Chittagonian, Transliteration" দুটো ভাষা আছে (Google সাপোর্ট পেজ, যাচাইকৃত)। ভয়েস চাটগাঁইয়া ধরে কিনা অজানা।

## (গ) ৪ পথের সংখ্যার টেবিল

| পথ | WER | CER | top-3 | dialect recall | latency | মডেল আকার |
|---|---|---|---|---|---|---|
| (ক) Android bn-BD | অপেক্ষমাণ | | | | | — (ক্লাউড/সিস্টেম) |
| (খ) Whisper Bengali | অপেক্ষমাণ | | | | | |
| (গ) CTC greedy | অপেক্ষমাণ | | | | | |
| (ঘ) CTC + চাটগাঁইয়া LM | অপেক্ষমাণ | | | | | |

**প্রকাশিত তুলনার সংখ্যা (চট্টগ্রাম, স্বতঃস্ফূর্ত বক্তৃতা; Ben-10 পেপার থেকে নিজে যাচাই করা):**

| মডেল | WER | CER | উৎস |
|---|---|---|---|
| Whisper-large-v3 (zero-shot) | 1.09 | 0.70 | Ben-10 Table 3 |
| Google ASR | 1.02 | 0.98 | Ben-10 Table 3 |
| Tugstugi (Whisper, প্রমিত বাংলায় fine-tune) | 0.93 | 0.62 | Ben-10 Table 3 |
| Tugstugi (Ben-10-এ fine-tune) | 0.85 | 0.45 | Ben-10 Table 3 |
| dialect-word recall: Tugstugi → Tugstugi (Ben-10) | 3.3% → 20.0% | | Ben-10 Table 4 |

আমাদের টেস্ট ছোট ডিক্টেশন বাক্য — স্বতঃস্ফূর্ত বক্তৃতার চেয়ে ফল ভালো আসতে পারে; তুলনা সরাসরি নয়।

## (ঘ) কাঁচা আউটপুটের উদাহরণ
অপেক্ষমাণ। Ben-10 Table 5-এ চট্টগ্রামের উদাহরণ: "বেককুনে" → Tugstugi: "এখনো", Ben-10 fine-tune: "একখোনো"; "হারাপ" → Tugstugi: কিছুই না (<>), fine-tune: "খালা"। অর্থাৎ মডেল কাছাকাছি-শোনা প্রমিত শব্দ বসায় বা ফাঁকা রাখে — অনুবাদ করে না।

## (ঙ) LM ও sherpa-onnx যাচাই

### sherpa-onnx (সোর্স কোড পড়ে যাচাই, master শাখা, 2026-12-19)
- **KenLM `.arpa`/`.bin` সরাসরি সমর্থিত নয়।** অফলাইন CTC-তে দুটোই decoding পথ: `greedy_search`, অথবা `OfflineCtcFstDecoder` — যেটা `H.fst` / `HL.fst` / `HLG.fst` গ্রাফ নেয় (`offline-ctc-fst-decoder-config.h`)। অন্য কোনো method দিলে কোড থামে: "Only greedy_search is supported at present"।
- **তবে n-gram LM ব্যবহার করা যায় HLG.fst বানিয়ে:** KenLM-এর ARPA → G.fst, অভিধান → L.fst, CTC টপোলজি → H.fst; তিনটে মিলিয়ে HLG.fst। অর্থাৎ KenLM LM বানানো বৃথা নয়, শুধু একটা রূপান্তর ধাপ লাগবে।
- **Android সীমা:** কোডে মন্তব্য আছে `TODO: Support android to read the graph from asset_manager` — গ্রাফ APK asset থেকে সরাসরি পড়া যায় না; প্রথম চালুতে ফাইলসিস্টেমে কপি করে পথ দিতে হবে। সমাধানযোগ্য।
- `OfflineLMConfig` আছে, কিন্তু সেটা ONNX নিউরাল LM (transducer-এর জন্য), KenLM নয়।
- **সমর্থিত CTC model type:** nemo_ctc, zipformer_ctc, wenet_ctc, w2v-bert CTC, **omnilingual (Meta Omnilingual ASR CTC)**, medasr, fire_red_asr_ctc ইত্যাদি। সাধারণ Hugging Face wav2vec2 CTC-র আলাদা type নেই — চালাতে export/অভিযোজন লাগবে (অযাচাইকৃত কতটা কঠিন)।
- - **হালনাগাদ (যাচাইকৃত):** HLG decoding এখন C/CXX/JNI/Kotlin/Java/WASM API-তেও আছে — PR #3951 ("Support HLG decoding for offline CTC models in the C, CXX, JNI/Kotlin/Java and WASM APIs"), মার্জ 2026-09-20; সর্বশেষ রিলিজ v2.0.4 (2026-12-09)। Kotlin-এ `OfflineCtcFstDecoderConfig(graph, maxActive)` আছে।
- **N-best নেই (যাচাইকৃত):** Kotlin `OfflineRecognizerResult`-এ text/tokens/timestamps/lang — একটাই ফল।

**সিদ্ধান্ত (Muse-এর সঙ্গে একমত, AGENT_REPLY_V4):** top-3-এর মূল পথ নিজস্ব beam search (CTC logits + KenLM স্কোর + lexicon-সীমিত); HLG.fst তুলনামূলক single-best পথ। Phase 0 পরিমাপে পাইথনে `pyctcdecode` + KenLM।

### LM v1 (Muse-এর বানানো `chatgaiya_lm.arpa`, এজেন্ট যাচাই করেছে)
- বৈধ ARPA, MKN trigram (চাওয়া হয়েছিল order-4)। n-gram: 2,873 / 13,307 / 18,611।
- ❌ দাবিকৃত "dev PPL 161" পাঠানো ফাইলে মেলে না: ফাইলটা পুরো কর্পাসে প্রশিক্ষিত; শেষ ২০০ লাইনে PPL 26.9 (সব trigram LM-এ আছে)। সত্যিকারের held-out মাপ নেই।
- টেস্ট বাক্যে PPL 93.7 (৪১টি OOV শব্দ বাদ দিয়ে)।
- **রায়:** বানান-নিয়ম ঠিক না হওয়া পর্যন্ত এই LM decoding-এ ব্যবহার করলে মডেল Md-এর বানান থেকে ডেটাসেটের বানানে সরে যাবে। পরের ধাপ: (১) Md-এর বানান-সিদ্ধান্ত → কর্পাস স্বাভাবিকীকরণ (মূল অপরিবর্তিত); (২) KenLM `lmplz` দিয়ে train/dev ভাগ করে মাপার মডেল + পুরো কর্পাসের প্রোডাকশন মডেল, আলাদা নামে।

## (চ) Phase 3-এর সুপারিশ
অপেক্ষমাণ — (গ) টেবিলের সংখ্যা ছাড়া সুপারিশ দেওয়া হবে না।

## (ছ) Md-এর সিদ্ধান্ত ও কাজের তালিকা

**Md-এর কাজ (এগুলো ছাড়া Phase 0 এগোবে না):**
1. ২০ বাক্য যাচাই/সংশোধন (PHASE0_KIT বিভাগ ৩)।
2. রেকর্ডিং md_s01…md_s20 (+ সম্ভব হলে অন্য বক্তা)।
3. Gboard ভয়েস পরীক্ষা নোট/স্ক্রিনশট।

**Md-এর সিদ্ধান্ত:**
1. অ্যাপের নাম।
2. বানান-নিয়ম v1-এর ৬ সারি।
3. Android-first নিশ্চিত।
4. ভয়েসে ক্লাউড চলবে কিনা।

**বানানের প্রশ্ন:** একটাই টিক-তালিকা — PHASE0_KIT.md বিভাগ ২ (বানান-নিয়ম v2, ১২ সারি)। এজেন্টের আগের ৪টি প্রশ্ন সেখানে মেশানো হয়েছে; সবচেয়ে জরুরি সারি ১ (আঁই না অ্যাঁই) ও ৮ (তোই না তুঁই, আর কোন সম্মান-স্তরে)।

## (জ) উৎস ও লাইসেন্স
`docs/data-sources.md` দেখো।

## এজেন্টের পরের কাজ (Md-এর ইনপুট ছাড়াই করা যায়)
- bn-BD টেস্ট অ্যাপ (APK): SpeechRecognizer `bn-BD`, কাঁচা ফল + সব বিকল্প (N-best) + latency দেখায় ও JSON-এ সংরক্ষণ করে।
- পরীক্ষার পাইপলাইন (`tools/`): WER/CER/top-3/dialect-recall হিসাবের স্ক্রিপ্ট, Whisper ও CTC মডেল চালানোর স্ক্রিপ্ট — রেকর্ডিং এলেই চালানো যাবে।
- WER/CER স্ক্রিপ্ট AGENT_REPLY_V4 বিভাগ ৫-এর শর্তে (NFC, যতিচিহ্ন বাদ, grapheme-cluster CER, verified-only dialect recall)।
