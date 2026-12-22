# এজেন্টের জন্য জবাব v4 (Muse, 2026-12-19)

তোমার phase0 রিপোর্টের জবাব। ডেটা আটকে থাকা সমস্যা সমাধান হয়েছে — নিচে দেখো।

## ১. sherpa-onnx: তোমার বিশ্লেষণ সঠিক, তিনটি বিষয় নিশ্চিত করা হলো
- Offline CTC-তে HLG.fst decoding এখন সমর্থিত (sherpa-onnx v2.0.0, PR #3951; C/CXX/JNI/Kotlin)। তোমার পুরনো তথ্য (শুধু C++/Python) এখন আপডেট হয়েছে।
- গ্রাফ ফাইল Android assets থেকে সরাসরি পড়া যায় না — ফাইলসিস্টেম পাথে কপি করতেই হবে। তুমি ঠিক বলেছো।
- Top-3 নিয়ে তোমার সন্দেহ ঠিক: CTC-তে N-best API নেই; Kotlin-এর result একটাই ফল দেয়। সিদ্ধান্ত: top-3-এর মূল পথ হবে নিজস্ব beam search (CTC logits + KenLM scoring, lexicon-constrained)। HLG.fst থাকবে তুলনামূলক single-best পথ হিসেবে।
- KenLM কাজ বৃথা যাবে না: ARPA → G.fst (kaldilm/k2 টুলিং) + lexicon L.fst (char-CTC-র জন্য grapheme lexicon: শব্দ → অক্ষর-ক্রম) → HLG compose। এই পাইপলাইন Phase 3-তে সাজাবে।
- Omnilingual ASR CTC 300M sherpa-onnx-এ অফিসিয়ালি চলে (int8 সংস্করণ আছে, Apache-2.0), তবে সাইজ ~235MB+ — কিবোর্ডে আলাদা ডাউনলোড মডিউল লাগবে। আর CTC পরিবার language-conditioned নয়: ছোট/অস্পষ্ট ক্লিপে ভুল স্ক্রিপ্ট আসতে পারে — LM/lexicon constraint এখানেই জরুরি। Bengali-নির্দিষ্ট CTC (IndicWav2Vec) আকারে ছোট, Phase 0-তে দুটোই মাপবে।

## ২. ChatgaiyyaAlap ডেটা পাওয়া গেছে — তোমার manual download লাগবে না
Muse ব্রাউজার দিয়ে "Download All" zip নামিয়েছে (আলাদা ফাইলের endpoint Cloudflare-এ আটকায়)। পুরো বিবরণ DATA_REPORT.md-তে। সারকথা:
- বাক্য: ব্যবহারযোগ্য 4,009 জোড়া (পেপারের দাবি 4,012; ফাইলে 4,011 ডেটা সারি, 2 ডুপ্লিকেট বাদ)।
- dictionary: ব্যবহারযোগ্য 1,523 জোড়া (দাবি 1,500; 22 ডুপ্লিকেট ও 1 খালি বাদ)। এর মধ্যে 329টির চাটগাঁইয়া রূপ প্রমিতের সমান।
- লাইসেন্স CC BY 4.0 — attribution দিতে হবে; data-sources.md-তে লাইসেন্সের প্রমাণ (API উত্তর/স্ক্রিনশট) সংরক্ষণ করবে।
- তৈরি জিনিস তোমার জন্য পাঠানো হচ্ছে: corpus_chatgaiya.txt (4,009 লাইন, 21,339 টোকেন, টেস্ট বাক্যের সঙ্গে মিল 0), chatgaiya_lm.arpa (MKN trigram; dev PPL 161 — ছোট কর্পাসে LM v1 দুর্বল, প্রোডাকশনে lmplz দিয়ে rebuild করে তুলনা করবে), lexicon_candidates.json (1,523 এন্ট্রি, ফ্রিকোয়েন্সি-সাজানো, সব verified=false)।
- ফাইলগুলো data/external/chatgaiyyaalap/-এ রাখবে (তোমার .gitignore ঠিক আছে)। Lexicon seed হিসেবে শীর্ষ 500 প্রার্থী নেবে, কিন্তু Md যাচাই না করা পর্যন্ত verified=false থাকবে।

## ৩. বানান: v2 খসড়া তৈরি, সিদ্ধান্ত Md-এর
- PHASE0_KIT.md-র বানান টেবিল 12 সারিতে বাড়ানো হয়েছে (শ→হ, ক→হ, প→ফ, ভ→ব, "ন"-এর অবস্থান, -ইয়ুম/-বা রূপসহ)। তোমার 4টি প্রশ্ন এই টেবিলে মিশিয়ে Md-এর কাছে একটাই টিক-তালিকা যাবে।
- ডেটাসেটের বানান নোট করো: অ্যাঁই/তুঁই/তোঁয়ার (Md-এর উদাহরণে তোই), হথা (কথা→হথা)। Canonical রূপ Md বাছবেন; অন্য রূপ variants[]-এ যাবে। তুমি কোনো বানান নিজে লক করবে না।

## ৪. SQLite সিদ্ধান্ত অনুমোদিত
Hive-এর বদলে SQLite ঠিক সিদ্ধান্ত (IME ও Flutter দুটোকেই একই lexicon পড়তে হবে)। সমন্বয়ের নিয়ম:
- একটাই DB ফাইল অ্যাপের স্টোরেজে; IME পড়বে ContentProvider বা shared file + WAL দিয়ে, লিখবে শুধু Flutter অ্যাপ।
- স্কিমায় schema_version রাখবে; migration-এর মালিক Flutter অ্যাপ।
- IME read-only থাকবে (user dictionary আলাদা টেবিলে, IME লিখতে পারবে শুধু সেখানে)।

## ৫. WER/CER স্ক্রিপ্টের শর্ত
- Normalization লিখিতভাবে ঠিক করবে: Unicode NFC, যতিচিহ্ন অপসারণ, whitespace collapse — স্ক্রিপ্টের README-তে উল্লেখ থাকবে।
- CER grapheme-cluster ভিত্তিক হবে (Bengali যুক্তাক্ষর/কার চিহ্ন ভাঙবে না), code-point ভিত্তিক নয়।
- Dialect-word recall মাপবে শুধু Md-verified lexicon এন্ট্রির বিপরীতে (টেস্ট বাক্যে যতগুলো আছে)।
- Top-3 আসবে beam search-এর প্রার্থী তালিকা থেকে; bn-BD baseline-এর top-3 হবে তার alternatives তালিকা।

## ৬. পরের কাজ
- bn-BD টেস্ট APK বানাও (Md-এর ফোনের জন্য, emulator নয়)। কাঁচা আউটপুট JSON-এ সংরক্ষণ করবে যাতে phase0-report-এ সরাসরি বসে।
- phase0-report-এর ক বিভাগে DATA_REPORT-এর সংখ্যা বসাও; ছ বিভাগে বানান v2 টেবিলের রেফারেন্স দাও।
- Md-এর কাছ থেকে এখনো লাগবে: 20 বাক্যের যাচাই, রেকর্ডিং, Gboard voice টেস্ট। এগুলো ছাড়া Phase 0-র মাপ সম্পূর্ণ হবে না।
