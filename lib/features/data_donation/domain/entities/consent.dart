import 'package:freezed_annotation/freezed_annotation.dart';

part 'consent.freezed.dart';
part 'consent.g.dart';

/// What the person agreed to, kept on the phone only. No name or contact details.
@freezed
abstract class ConsentRecord with _$ConsentRecord {
  const factory ConsentRecord({
    required String version,
    required String acceptedAt,
    required String region,
  }) = _ConsentRecord;

  factory ConsentRecord.fromJson(Map<String, dynamic> json) =>
      _$ConsentRecordFromJson(json);
}
