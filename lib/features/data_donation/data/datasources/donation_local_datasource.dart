import 'dart:convert';
import 'dart:io';

import 'package:injectable/injectable.dart';
import 'package:path_provider/path_provider.dart';

import '../../domain/entities/consent.dart';
import '../../domain/entities/recording.dart';

/// Files under the app's private support directory (not shared storage, excluded from
/// backup by data_extraction_rules.xml):
///   `donation/consent.json`, `donation/recordings.json` (list for the UI),
///   `donation/audio/ID.wav` + `donation/audio/ID.json` (the clip's own metadata — the source of
///   truth: the data survives a broken index and a training manifest can be built from it),
///   `donation/take.wav`
@lazySingleton
class DonationLocalDataSource {
  Future<Directory> _root() async {
    final base = await getApplicationSupportDirectory();
    final d = Directory('${base.path}/donation/audio');
    if (!await d.exists()) await d.create(recursive: true);
    return d.parent;
  }

  Future<File> _consentFile() async =>
      File('${(await _root()).path}/consent.json');
  Future<File> _indexFile() async =>
      File('${(await _root()).path}/recordings.json');

  Future<ConsentRecord?> readConsent() async {
    final f = await _consentFile();
    if (!await f.exists()) return null;
    return ConsentRecord.fromJson(
      jsonDecode(await f.readAsString()) as Map<String, dynamic>,
    );
  }

  Future<void> writeConsent(ConsentRecord c) async =>
      (await _consentFile()).writeAsString(jsonEncode(c.toJson()), flush: true);

  Future<void> deleteConsent() async {
    final f = await _consentFile();
    if (await f.exists()) await f.delete();
  }

  Future<List<Recording>> readIndex() async {
    final f = await _indexFile();
    if (!await f.exists()) return [];
    final list = jsonDecode(await f.readAsString()) as List<dynamic>;
    return list
        .map((e) => Recording.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  Future<void> writeIndex(List<Recording> items) async =>
      (await _indexFile()).writeAsString(
        jsonEncode(items.map((e) => e.toJson()).toList()),
        flush: true,
      );

  Future<String> takePath() async => '${(await _root()).path}/take.wav';

  Future<String> audioPath(String fileName) async =>
      '${(await _root()).path}/audio/$fileName';

  /// Moves the take into the audio folder and returns its duration (16 kHz mono 16-bit WAV).
  Future<int> moveTake(String takePath, String fileName) async {
    final dst = File(await audioPath(fileName));
    final moved = await File(takePath).rename(dst.path);
    final bytes = await moved.length();
    return ((bytes - 44).clamp(0, 1 << 31) * 1000 ~/ (16000 * 2));
  }

  /// Writes the per-clip metadata file next to the WAV (same base name, .json).
  Future<void> writeClipMeta(String fileName, Map<String, Object?> meta) async {
    final path = (await audioPath(
      fileName,
    )).replaceFirst(RegExp(r'\.wav$'), '.json');
    await File(path).writeAsString(
      const JsonEncoder.withIndent(' ').convert(meta),
      flush: true,
    );
  }

  Future<String> clipMetaPath(String fileName) async =>
      (await audioPath(fileName)).replaceFirst(RegExp(r'\.wav$'), '.json');

  Future<void> deleteFile(String path) async {
    final f = File(path);
    if (await f.exists()) await f.delete();
  }

  Future<void> deleteAllAudio() async {
    final d = Directory('${(await _root()).path}/audio');
    if (await d.exists()) await d.delete(recursive: true);
    await d.create(recursive: true);
    await deleteFile(await takePath());
    await writeIndex([]);
  }
}
