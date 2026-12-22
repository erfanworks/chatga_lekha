import 'package:fpdart/fpdart.dart';
import 'package:injectable/injectable.dart';

import '../../../../core/errors/failures.dart';
import '../../domain/entities/consent.dart';
import '../../domain/entities/consent_text.dart';
import '../../domain/entities/prompt.dart';
import '../../domain/entities/recording.dart';
import '../../domain/repositories/donation_repository.dart';
import '../datasources/donation_local_datasource.dart';
import '../datasources/prompts_asset_datasource.dart';

@LazySingleton(as: DonationRepository)
class DonationRepositoryImpl implements DonationRepository {
  DonationRepositoryImpl(this._local, this._prompts);
  final DonationLocalDataSource _local;
  final PromptsAssetDataSource _prompts;

  Future<Either<Failure, T>> _guard<T>(Future<T> Function() f) async {
    try {
      return Right(await f());
    } catch (e) {
      return Left(CacheFailure('$e'));
    }
  }

  @override
  Future<Either<Failure, ConsentRecord?>> consent() =>
      _guard(_local.readConsent);

  @override
  Future<Either<Failure, ConsentRecord>> giveConsent(String region) =>
      _guard(() async {
        final c = ConsentRecord(
          version: ConsentText.version,
          acceptedAt: DateTime.now().toIso8601String(),
          region: region,
        );
        await _local.writeConsent(c);
        return c;
      });

  @override
  Future<Either<Failure, Unit>> withdrawConsent() => _guard(() async {
    await _local.deleteAllAudio();
    await _local.deleteConsent();
    return unit;
  });

  @override
  Future<Either<Failure, PromptSet>> prompts() => _guard(_prompts.load);

  @override
  Future<Either<Failure, List<Recording>>> recordings() =>
      _guard(_local.readIndex);

  @override
  Future<Either<Failure, String>> takePath() => _guard(_local.takePath);

  @override
  Future<Either<Failure, Recording>> saveTake({
    required String takePath,
    required Prompt prompt,
    required String promptVersion,
    required ConsentRecord consent,
  }) => _guard(() async {
    final now = DateTime.now();
    final id = '${now.millisecondsSinceEpoch}_${prompt.id}';
    final duration = await _local.moveTake(takePath, '$id.wav');
    final r = Recording(
      id: id,
      promptId: prompt.id,
      text: prompt.text,
      sourceText: prompt.sourceText,
      promptVersion: promptVersion,
      region: consent.region,
      consentVersion: consent.version,
      createdAt: now.toIso8601String(),
      file: '$id.wav',
      durationMs: duration,
    );
    try {
      await _writeMeta(r);
    } catch (_) {
      // No clip without its metadata (v28 note): roll the WAV back.
      await _local.deleteFile(await _local.audioPath(r.file));
      await _local.deleteFile(await _local.clipMetaPath(r.file));
      rethrow;
    }
    await _local.writeIndex([...await _local.readIndex(), r]);
    return r;
  });

  Future<void> _writeMeta(Recording r) => _local.writeClipMeta(r.file, {
    'prompt_id': r.promptId,
    'canonical_text': r.text,
    'source_text': r.sourceText,
    'area_tag': r.region,
    'recorded_at': r.createdAt,
    'consent_version': r.consentVersion,
    'prompt_version': r.promptVersion,
    'duration_ms': r.durationMs,
    'audio_file': r.file,
    'format': 'wav',
    'sample_rate': 16000,
    'channels': 1,
  });

  @override
  Future<Either<Failure, Unit>> discardTake(String takePath) =>
      _guard(() async {
        await _local.deleteFile(takePath);
        return unit;
      });

  @override
  Future<Either<Failure, String>> audioPath(Recording r) =>
      _guard(() => _local.audioPath(r.file));

  @override
  Future<Either<Failure, Unit>> deleteRecording(String id) => _guard(() async {
    final items = await _local.readIndex();
    for (final r in items.where((e) => e.id == id)) {
      await _local.deleteFile(await _local.audioPath(r.file));
      await _local.deleteFile(await _local.clipMetaPath(r.file));
    }
    await _local.writeIndex(items.where((e) => e.id != id).toList());
    return unit;
  });

  @override
  Future<Either<Failure, Unit>> deleteAllRecordings() => _guard(() async {
    await _local.deleteAllAudio();
    return unit;
  });
}
