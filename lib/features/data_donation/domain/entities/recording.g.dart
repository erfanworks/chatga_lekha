// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'recording.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_Recording _$RecordingFromJson(Map<String, dynamic> json) => _Recording(
  id: json['id'] as String,
  promptId: json['promptId'] as String,
  text: json['text'] as String,
  sourceText: json['sourceText'] as String?,
  promptVersion: json['promptVersion'] as String,
  region: json['region'] as String,
  consentVersion: json['consentVersion'] as String,
  createdAt: json['createdAt'] as String,
  file: json['file'] as String,
  durationMs: (json['durationMs'] as num).toInt(),
);

Map<String, dynamic> _$RecordingToJson(_Recording instance) =>
    <String, dynamic>{
      'id': instance.id,
      'promptId': instance.promptId,
      'text': instance.text,
      'sourceText': instance.sourceText,
      'promptVersion': instance.promptVersion,
      'region': instance.region,
      'consentVersion': instance.consentVersion,
      'createdAt': instance.createdAt,
      'file': instance.file,
      'durationMs': instance.durationMs,
    };
