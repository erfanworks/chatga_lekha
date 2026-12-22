# কাঠামো নোট — Locked In রেপো থেকে কী নেব

উৎস: https://github.com/erfanworks/locked-in-riverpod (দেখা হয়েছে 2026-12-19, পাবলিক GitHub API দিয়ে ফাইল-ট্রি ও মূল ফাইল পড়ে)

## ১. Locked In-এ যা আছে (যাচাই করা)

| স্তর | Locked In-এ কী ব্যবহার হয়েছে | প্রমাণ (ফাইল) |
|---|---|---|
| State management | `flutter_riverpod` ^2.5.1 — `StateNotifier` + আলাদা `XxxState` ক্লাস (`copyWith` সহ) | `lib/features/contacts/presentation/providers/contacts_provider.dart` |
| DI | `get_it` + `injectable` (`@injectable` use case, `configureDependencies()`) | `lib/core/services/injection.dart` |
| Error | `fpdart` `Either<Failure, T>`; `Failure` → `ServerFailure` / `CacheFailure` / `NetworkFailure` | `lib/core/errors/failures.dart` |
| Navigation | `go_router` — `routerProvider` (Riverpod Provider), redirect লজিক, `route_names.dart`-এ `RoutePaths` | `lib/core/router/app_router.dart` |
| Local storage | `hive` + `flutter_secure_storage` + `shared_preferences` | `pubspec.yaml`, `lib/core/services/hive_service.dart` |
| মডেল | `freezed` + `json_serializable` (data/models → domain/entities) | `lib/features/auth/data/models/user_model.dart` |
| UI স্কেল | `flutter_screenutil` (designSize 430×932) | `lib/main.dart` |
| লগ | `logger` → `LoggerService` | `lib/core/services/logger_service.dart` |
| Feature ভাগ | `features/<f>/{data/{datasources,models,repositories}, domain/{entities,repositories,usecases}, presentation/{providers,screens,widgets}}` | `lib/features/*` |
| Native (Android) | Kotlin সার্ভিসগুলো `android/app/src/main/kotlin/...`-এর ভেতরেই (আলাদা Gradle মডিউল নয়) | `AppMonitoringService.kt` ইত্যাদি |
| Native (iOS) | `ShieldConfig`, `ShieldMonitor` আলাদা extension target | `ios/ShieldConfig/`, `ios/ShieldMonitor/` |

## ২. এই প্রকল্পে কীভাবে প্রয়োগ হবে

- **Companion অ্যাপ (Flutter):** উপরের প্যাটার্ন হুবহু — Riverpod `StateNotifier`, get_it/injectable, fpdart `Either`, go_router, freezed। Feature: `onboarding/ setup_guide/ dictionary/ voice_test/ data_donation/ settings/ about/`।
- **যা লাগবে না:** `dio`, `firebase_*`, নেটওয়ার্ক স্তর (`core/network/`) — প্রথম দিকে অ্যাপ সম্পূর্ণ অফলাইন (গোপনীয়তা নিয়ম, AGENT_PLAN বিভাগ 5)। ডেটা-দান আপলোড এলে তখন `core/network/` যোগ হবে।
- **লোকাল ডেটা:** অভিধানের জন্য Hive নয়, SQLite — কারণ IME (Kotlin) আর Flutter অ্যাপ একই অভিধান পড়বে; SQLite দুই দিক থেকেই পড়া যায়। ব্যক্তিগত সেটিংসের জন্য Hive/shared_preferences চলবে।
- **Android IME:** Locked In-এ native কোড `app` মডিউলের ভেতরে আছে, কিন্তু MASTER_PROMPT অনুযায়ী IME আলাদা Gradle মডিউল `android/ime/` হবে। কারণ: IME আলাদা প্রসেসে চলে, Flutter engine ছাড়া হালকা থাকতে হবে, আর আলাদা টেস্ট/বিল্ড সহজ। ⚠️ এটা Locked In থেকে ইচ্ছাকৃত ভিন্নতা — `docs/decisions.md`-এ লেখা আছে।
- **iOS:** `KeyboardExtension` আলাদা target (Locked In-এর ShieldConfig-এর মতো), Phase 5-এ।

## ৩. এখনকার প্রজেক্টের অবস্থা

`chatga_lekha` এখন Flutter-এর ডিফল্ট টেমপ্লেট (শুধু `lib/main.dart`)। কাঠামো তৈরি হবে Phase 1-এ। প্যাকেজ নাম/অ্যাপ নাম Md-এর সিদ্ধান্তের আগে লক করা হবে না।

## ৪. টেক্সট এনকোডিং নিয়ম (বাধ্যতামূলক)

- **সব বাংলা টেক্সট Unicode NFC করে সংরক্ষণ ও তুলনা করতে হবে**: lexicon এন্ট্রি (SQLite-এ লেখার আগে), LM corpus, ASR transcript, কিবোর্ডে টাইপ করা ইনপুট (lookup-এর আগে), ASR আউটপুট।
- কারণ: ChatgaiyyaAlap-এ "য়" এক কোডে (U+09AF+U+09BC), Ben-10 raw transcript-এ অন্য কোডে (U+09DF); "ড়"-ও তাই (U+09DC বনাম U+09A1+U+09BC)। NFC ছাড়া একই শব্দ দুই রকম ধরা পড়ে, আর CTC vocab-এর বাইরে পড়ে লেবেল নষ্ট হয় (v18 smoke বাগ: 7,649টি য় বাদ পড়ছিল)।
- Kotlin: `java.text.Normalizer.normalize(s, Normalizer.Form.NFC)`; Dart: `unorm_dart` বা সমতুল্য প্যাকেজ (প্যাকেজ বাছাই অযাচাইকৃত); Python: `unicodedata.normalize('NFC', s)`।
- NBSP (U+00A0) সাধারণ space-এ বদলাতে হবে (ChatgaiyyaAlap CSV-তে আছে)।
