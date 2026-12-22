import 'package:freezed_annotation/freezed_annotation.dart';

part 'ime_status.freezed.dart';

@freezed
abstract class ImeStatus with _$ImeStatus {
  const factory ImeStatus({required bool enabled, required bool selected}) =
      _ImeStatus;
}
