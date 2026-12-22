import 'dart:convert';
import 'dart:io';

import 'package:chatga_lekha/features/data_donation/data/datasources/donation_local_datasource.dart';
import 'package:chatga_lekha/features/data_donation/data/datasources/prompts_asset_datasource.dart';
import 'package:chatga_lekha/features/data_donation/data/repositories/donation_repository_impl.dart';
import 'package:chatga_lekha/features/data_donation/domain/entities/consent.dart';
import 'package:chatga_lekha/features/data_donation/domain/entities/prompt.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:plugin_platform_interface/plugin_platform_interface.dart';

class _FakePaths extends Fake
    with MockPlatformInterfaceMixin
    implements PathProviderPlatform {
  _FakePaths(this.dir);
  final String dir;
  @override
  Future<String?> getApplicationSupportPath() async => dir;
}

/// v27: every saved clip gets its own metadata JSON next to the WAV.
void main() {
  late Directory tmp;
  late DonationRepositoryImpl repo;

  setUp(() async {
    tmp = await Directory.systemTemp.createTemp('chatga_clip_test');
    PathProviderPlatform.instance = _FakePaths(tmp.path);
    repo = DonationRepositoryImpl(
      DonationLocalDataSource(),
      PromptsAssetDataSource(),
    );
  });

  tearDown(() => tmp.delete(recursive: true));

  test('saveTake writes ID.json beside ID.wav; delete removes both', () async {
    final take = (await repo.takePath()).getOrElse((f) => throw f.message);
    // 1 s of silence: 44-byte header + 16000 samples * 2 bytes.
    await File(take).writeAsBytes(List.filled(44 + 32000, 0));

    const prompt = Prompt(
      id: 'p01',
      text: 'আঁর বহুত শরীর হারাপ।',
      sourceText: 'অ্যাঁর বহুত শরীর হারাপ',
    );
    const consent = ConsentRecord(
      version: 'consent-draft-1',
      acceptedAt: '2026-12-21T12:00:00',
      region: 'দক্ষিণ চট্টগ্রাম',
    );
    final rec = (await repo.saveTake(
      takePath: take,
      prompt: prompt,
      promptVersion: 'prompts-draft-1',
      consent: consent,
    )).getOrElse((f) => throw f.message);

    final wav = File('${tmp.path}/donation/audio/${rec.file}');
    final meta = File(wav.path.replaceFirst(RegExp(r'\.wav$'), '.json'));
    expect(wav.existsSync(), isTrue);
    expect(meta.existsSync(), isTrue);

    final m = jsonDecode(meta.readAsStringSync()) as Map<String, dynamic>;
    expect(m, {
      'prompt_id': 'p01',
      'canonical_text': 'আঁর বহুত শরীর হারাপ।',
      'source_text': 'অ্যাঁর বহুত শরীর হারাপ',
      'area_tag': 'দক্ষিণ চট্টগ্রাম',
      'recorded_at': rec.createdAt,
      'consent_version': 'consent-draft-1',
      'prompt_version': 'prompts-draft-1',
      'duration_ms': 1000,
      'audio_file': rec.file,
      'format': 'wav',
      'sample_rate': 16000,
      'channels': 1,
    });
    expect(
      m.keys.any((k) => k.contains('name')),
      isFalse,
      reason: 'no personal name is stored',
    );

    await repo.deleteRecording(rec.id);
    expect(wav.existsSync(), isFalse);
    expect(meta.existsSync(), isFalse);
  });

  test('withdrawing consent deletes every clip and its metadata', () async {
    final take = (await repo.takePath()).getOrElse((f) => throw f.message);
    await File(take).writeAsBytes(List.filled(44 + 16000, 0));
    const consent = ConsentRecord(
      version: 'consent-draft-1',
      acceptedAt: 'x',
      region: 'কক্সবাজার',
    );
    await repo.giveConsent('কক্সবাজার');
    await repo.saveTake(
      takePath: take,
      prompt: const Prompt(id: 'p02', text: 'ক'),
      promptVersion: 'v',
      consent: consent,
    );

    await repo.withdrawConsent();
    final audio = Directory('${tmp.path}/donation/audio');
    expect(audio.listSync(), isEmpty);
    expect(File('${tmp.path}/donation/consent.json').existsSync(), isFalse);
  });
}
