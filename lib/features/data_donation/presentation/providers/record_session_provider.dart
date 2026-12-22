import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:just_audio/just_audio.dart';
import 'package:record/record.dart';

import '../../../../core/di/injection.dart';
import '../../domain/entities/consent.dart';
import '../../domain/entities/prompt.dart';
import '../../domain/repositories/donation_repository.dart';
import 'donation_providers.dart';

part 'record_session_provider.freezed.dart';

enum TakePhase { idle, recording, recorded, saving }

@freezed
abstract class RecordSession with _$RecordSession {
  const factory RecordSession({
    @Default(0) int index,
    @Default(TakePhase.idle) TakePhase phase,
    String? takePath,
    String? error,
    @Default(0) int savedThisSession,
  }) = _RecordSession;
}

/// One prompt at a time: record → (listen) → save or redo → next.
/// The mic opens only when the person presses "রেকর্ড" (AGENT_PLAN §5).
class RecordSessionNotifier extends Notifier<RecordSession> {
  final _recorder = AudioRecorder();
  final _player = AudioPlayer();
  DonationRepository get _repo => getIt<DonationRepository>();

  @override
  RecordSession build() {
    ref.onDispose(() async {
      if (await _recorder.isRecording()) await _recorder.cancel();
      await _recorder.dispose();
      await _player.dispose();
    });
    return const RecordSession();
  }

  Future<void> start() async {
    if (!await _recorder.hasPermission()) {
      state = state.copyWith(
        error:
            'মাইকের অনুমতি পাওয়া যায়নি। Settings থেকে অনুমতি দিলে রেকর্ড করা যাবে।',
      );
      return;
    }
    await _player.stop();
    final path = (await _repo.takePath()).match((f) => null, (p) => p);
    if (path == null) {
      state = state.copyWith(error: 'রেকর্ডের ফাইল তৈরি করা গেল না');
      return;
    }
    // 16 kHz mono WAV: the format the voice model trains on.
    await _recorder.start(
      const RecordConfig(
        encoder: AudioEncoder.wav,
        sampleRate: 16000,
        numChannels: 1,
      ),
      path: path,
    );
    state = state.copyWith(
      phase: TakePhase.recording,
      takePath: path,
      error: null,
    );
  }

  Future<void> stop() async {
    final path = await _recorder.stop();
    state = state.copyWith(
      phase: path == null ? TakePhase.idle : TakePhase.recorded,
      takePath: path,
    );
  }

  Future<void> listen() async {
    final p = state.takePath;
    if (p == null) return;
    await _player.setFilePath(p);
    await _player.play();
  }

  Future<void> redo() async {
    await _player.stop();
    final p = state.takePath;
    if (p != null) await _repo.discardTake(p);
    state = state.copyWith(phase: TakePhase.idle, takePath: null);
  }

  Future<void> save({
    required Prompt prompt,
    required String promptVersion,
    required ConsentRecord consent,
  }) async {
    final p = state.takePath;
    if (p == null) return;
    await _player.stop();
    state = state.copyWith(phase: TakePhase.saving);
    final r = await _repo.saveTake(
      takePath: p,
      prompt: prompt,
      promptVersion: promptVersion,
      consent: consent,
    );
    r.match(
      (f) =>
          state = state.copyWith(phase: TakePhase.recorded, error: f.message),
      (_) {
        ref.invalidate(recordingsProvider);
        state = state.copyWith(
          phase: TakePhase.idle,
          takePath: null,
          index: state.index + 1,
          savedThisSession: state.savedThisSession + 1,
        );
      },
    );
  }

  Future<void> skip() async {
    await redo();
    state = state.copyWith(index: state.index + 1);
  }
}

final recordSessionProvider =
    NotifierProvider.autoDispose<RecordSessionNotifier, RecordSession>(
      RecordSessionNotifier.new,
    );
