import 'package:freezed_annotation/freezed_annotation.dart';

part 'recording.freezed.dart';
part 'recording.g.dart';

@freezed
abstract class Recording with _$Recording {
  const factory Recording({
    required String id,
    required String promptId,
    required String text,
    String? sourceText,
    required String promptVersion,
    required String region,
    required String consentVersion,
    required String createdAt,

    /// File name inside the app's private donation/audio folder.
    required String file,
    required int durationMs,
  }) = _Recording;

  factory Recording.fromJson(Map<String, dynamic> json) =>
      _$RecordingFromJson(json);
}
