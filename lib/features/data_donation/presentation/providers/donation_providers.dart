import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/di/injection.dart';
import '../../domain/entities/consent.dart';
import '../../domain/entities/prompt.dart';
import '../../domain/entities/recording.dart';
import '../../domain/repositories/donation_repository.dart';

DonationRepository get _repo => getIt<DonationRepository>();

class ConsentNotifier extends AsyncNotifier<ConsentRecord?> {
  @override
  Future<ConsentRecord?> build() async =>
      (await _repo.consent()).match((f) => throw f.message, (c) => c);

  Future<void> give(String region) async {
    state = await AsyncValue.guard(
      () async => (await _repo.giveConsent(
        region,
      )).match((f) => throw f.message, (c) => c),
    );
  }

  /// Deletes every recording and the consent.
  Future<void> withdraw() async {
    (await _repo.withdrawConsent()).match((f) => throw f.message, (_) {});
    state = const AsyncData(null);
    ref.invalidate(recordingsProvider);
  }
}

final consentProvider = AsyncNotifierProvider<ConsentNotifier, ConsentRecord?>(
  ConsentNotifier.new,
);

final promptsProvider = FutureProvider<PromptSet>(
  (ref) async =>
      (await _repo.prompts()).match((f) => throw f.message, (p) => p),
);

class RecordingsNotifier extends AsyncNotifier<List<Recording>> {
  @override
  Future<List<Recording>> build() async =>
      (await _repo.recordings()).match((f) => throw f.message, (r) => r);

  Future<void> delete(String id) async {
    (await _repo.deleteRecording(id)).match((f) => throw f.message, (_) {});
    ref.invalidateSelf();
  }

  Future<void> deleteAll() async {
    (await _repo.deleteAllRecordings()).match((f) => throw f.message, (_) {});
    ref.invalidateSelf();
  }
}

final recordingsProvider =
    AsyncNotifierProvider<RecordingsNotifier, List<Recording>>(
      RecordingsNotifier.new,
    );
