// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'consent.dart';

// **************************************************************************
// JsonSerializableGenerator
// **************************************************************************

_ConsentRecord _$ConsentRecordFromJson(Map<String, dynamic> json) =>
    _ConsentRecord(
      version: json['version'] as String,
      acceptedAt: json['acceptedAt'] as String,
      region: json['region'] as String,
    );

Map<String, dynamic> _$ConsentRecordToJson(_ConsentRecord instance) =>
    <String, dynamic>{
      'version': instance.version,
      'acceptedAt': instance.acceptedAt,
      'region': instance.region,
    };
