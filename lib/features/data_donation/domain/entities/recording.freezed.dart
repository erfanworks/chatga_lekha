// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'recording.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;

/// @nodoc
mixin _$Recording {

 String get id; String get promptId; String get text; String? get sourceText; String get promptVersion; String get region; String get consentVersion; String get createdAt;/// File name inside the app's private donation/audio folder.
 String get file; int get durationMs;
/// Create a copy of Recording
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$RecordingCopyWith<Recording> get copyWith => _$RecordingCopyWithImpl<Recording>(this as Recording, _$identity);

  /// Serializes this Recording to a JSON map.
  Map<String, dynamic> toJson();


@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is Recording&&(identical(other.id, id) || other.id == id)&&(identical(other.promptId, promptId) || other.promptId == promptId)&&(identical(other.text, text) || other.text == text)&&(identical(other.sourceText, sourceText) || other.sourceText == sourceText)&&(identical(other.promptVersion, promptVersion) || other.promptVersion == promptVersion)&&(identical(other.region, region) || other.region == region)&&(identical(other.consentVersion, consentVersion) || other.consentVersion == consentVersion)&&(identical(other.createdAt, createdAt) || other.createdAt == createdAt)&&(identical(other.file, file) || other.file == file)&&(identical(other.durationMs, durationMs) || other.durationMs == durationMs));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode => Object.hash(runtimeType,id,promptId,text,sourceText,promptVersion,region,consentVersion,createdAt,file,durationMs);

@override
String toString() {
  return 'Recording(id: $id, promptId: $promptId, text: $text, sourceText: $sourceText, promptVersion: $promptVersion, region: $region, consentVersion: $consentVersion, createdAt: $createdAt, file: $file, durationMs: $durationMs)';
}


}

/// @nodoc
abstract mixin class $RecordingCopyWith<$Res>  {
  factory $RecordingCopyWith(Recording value, $Res Function(Recording) _then) = _$RecordingCopyWithImpl;
@useResult
$Res call({
 String id, String promptId, String text, String? sourceText, String promptVersion, String region, String consentVersion, String createdAt, String file, int durationMs
});




}
/// @nodoc
class _$RecordingCopyWithImpl<$Res>
    implements $RecordingCopyWith<$Res> {
  _$RecordingCopyWithImpl(this._self, this._then);

  final Recording _self;
  final $Res Function(Recording) _then;

/// Create a copy of Recording
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? id = null,Object? promptId = null,Object? text = null,Object? sourceText = freezed,Object? promptVersion = null,Object? region = null,Object? consentVersion = null,Object? createdAt = null,Object? file = null,Object? durationMs = null,}) {
  return _then(Recording(
id: null == id ? _self.id : id // ignore: cast_nullable_to_non_nullable
as String,promptId: null == promptId ? _self.promptId : promptId // ignore: cast_nullable_to_non_nullable
as String,text: null == text ? _self.text : text // ignore: cast_nullable_to_non_nullable
as String,sourceText: freezed == sourceText ? _self.sourceText : sourceText // ignore: cast_nullable_to_non_nullable
as String?,promptVersion: null == promptVersion ? _self.promptVersion : promptVersion // ignore: cast_nullable_to_non_nullable
as String,region: null == region ? _self.region : region // ignore: cast_nullable_to_non_nullable
as String,consentVersion: null == consentVersion ? _self.consentVersion : consentVersion // ignore: cast_nullable_to_non_nullable
as String,createdAt: null == createdAt ? _self.createdAt : createdAt // ignore: cast_nullable_to_non_nullable
as String,file: null == file ? _self.file : file // ignore: cast_nullable_to_non_nullable
as String,durationMs: null == durationMs ? _self.durationMs : durationMs // ignore: cast_nullable_to_non_nullable
as int,
  ));
}

}


/// Adds pattern-matching-related methods to [Recording].
extension RecordingPatterns on Recording {
/// A variant of `map` that fallback to returning `orElse`.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case _:
///     return orElse();
/// }
/// ```

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _Recording value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _Recording() when $default != null:
return $default(_that);case _:
  return orElse();

}
}
/// A `switch`-like method, using callbacks.
///
/// Callbacks receives the raw object, upcasted.
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case final Subclass2 value:
///     return ...;
/// }
/// ```

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _Recording value)  $default,){
final _that = this;
switch (_that) {
case _Recording():
return $default(_that);case _:
  throw StateError('Unexpected subclass');

}
}
/// A variant of `map` that fallback to returning `null`.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case _:
///     return null;
/// }
/// ```

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _Recording value)?  $default,){
final _that = this;
switch (_that) {
case _Recording() when $default != null:
return $default(_that);case _:
  return null;

}
}
/// A variant of `when` that fallback to an `orElse` callback.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case _:
///     return orElse();
/// }
/// ```

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( String id,  String promptId,  String text,  String? sourceText,  String promptVersion,  String region,  String consentVersion,  String createdAt,  String file,  int durationMs)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _Recording() when $default != null:
return $default(_that.id,_that.promptId,_that.text,_that.sourceText,_that.promptVersion,_that.region,_that.consentVersion,_that.createdAt,_that.file,_that.durationMs);case _:
  return orElse();

}
}
/// A `switch`-like method, using callbacks.
///
/// As opposed to `map`, this offers destructuring.
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case Subclass2(:final field2):
///     return ...;
/// }
/// ```

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( String id,  String promptId,  String text,  String? sourceText,  String promptVersion,  String region,  String consentVersion,  String createdAt,  String file,  int durationMs)  $default,) {final _that = this;
switch (_that) {
case _Recording():
return $default(_that.id,_that.promptId,_that.text,_that.sourceText,_that.promptVersion,_that.region,_that.consentVersion,_that.createdAt,_that.file,_that.durationMs);case _:
  throw StateError('Unexpected subclass');

}
}
/// A variant of `when` that fallback to returning `null`
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case _:
///     return null;
/// }
/// ```

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( String id,  String promptId,  String text,  String? sourceText,  String promptVersion,  String region,  String consentVersion,  String createdAt,  String file,  int durationMs)?  $default,) {final _that = this;
switch (_that) {
case _Recording() when $default != null:
return $default(_that.id,_that.promptId,_that.text,_that.sourceText,_that.promptVersion,_that.region,_that.consentVersion,_that.createdAt,_that.file,_that.durationMs);case _:
  return null;

}
}

}

/// @nodoc
@JsonSerializable()

class _Recording implements Recording {
  const _Recording({required this.id, required this.promptId, required this.text, this.sourceText, required this.promptVersion, required this.region, required this.consentVersion, required this.createdAt, required this.file, required this.durationMs});
  factory _Recording.fromJson(Map<String, dynamic> json) => _$RecordingFromJson(json);

@override final  String id;
@override final  String promptId;
@override final  String text;
@override final  String? sourceText;
@override final  String promptVersion;
@override final  String region;
@override final  String consentVersion;
@override final  String createdAt;
/// File name inside the app's private donation/audio folder.
@override final  String file;
@override final  int durationMs;

/// Create a copy of Recording
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$RecordingCopyWith<_Recording> get copyWith => __$RecordingCopyWithImpl<_Recording>(this, _$identity);

@override
Map<String, dynamic> toJson() {
  return _$RecordingToJson(this, );
}

@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _Recording&&(identical(other.id, id) || other.id == id)&&(identical(other.promptId, promptId) || other.promptId == promptId)&&(identical(other.text, text) || other.text == text)&&(identical(other.sourceText, sourceText) || other.sourceText == sourceText)&&(identical(other.promptVersion, promptVersion) || other.promptVersion == promptVersion)&&(identical(other.region, region) || other.region == region)&&(identical(other.consentVersion, consentVersion) || other.consentVersion == consentVersion)&&(identical(other.createdAt, createdAt) || other.createdAt == createdAt)&&(identical(other.file, file) || other.file == file)&&(identical(other.durationMs, durationMs) || other.durationMs == durationMs));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode => Object.hash(runtimeType,id,promptId,text,sourceText,promptVersion,region,consentVersion,createdAt,file,durationMs);

@override
String toString() {
  return 'Recording(id: $id, promptId: $promptId, text: $text, sourceText: $sourceText, promptVersion: $promptVersion, region: $region, consentVersion: $consentVersion, createdAt: $createdAt, file: $file, durationMs: $durationMs)';
}


}

/// @nodoc
abstract mixin class _$RecordingCopyWith<$Res> implements $RecordingCopyWith<$Res> {
  factory _$RecordingCopyWith(_Recording value, $Res Function(_Recording) _then) = __$RecordingCopyWithImpl;
@override @useResult
$Res call({
 String id, String promptId, String text, String? sourceText, String promptVersion, String region, String consentVersion, String createdAt, String file, int durationMs
});




}
/// @nodoc
class __$RecordingCopyWithImpl<$Res>
    implements _$RecordingCopyWith<$Res> {
  __$RecordingCopyWithImpl(this._self, this._then);

  final _Recording _self;
  final $Res Function(_Recording) _then;

/// Create a copy of Recording
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? id = null,Object? promptId = null,Object? text = null,Object? sourceText = freezed,Object? promptVersion = null,Object? region = null,Object? consentVersion = null,Object? createdAt = null,Object? file = null,Object? durationMs = null,}) {
  return _then(_Recording(
id: null == id ? _self.id : id // ignore: cast_nullable_to_non_nullable
as String,promptId: null == promptId ? _self.promptId : promptId // ignore: cast_nullable_to_non_nullable
as String,text: null == text ? _self.text : text // ignore: cast_nullable_to_non_nullable
as String,sourceText: freezed == sourceText ? _self.sourceText : sourceText // ignore: cast_nullable_to_non_nullable
as String?,promptVersion: null == promptVersion ? _self.promptVersion : promptVersion // ignore: cast_nullable_to_non_nullable
as String,region: null == region ? _self.region : region // ignore: cast_nullable_to_non_nullable
as String,consentVersion: null == consentVersion ? _self.consentVersion : consentVersion // ignore: cast_nullable_to_non_nullable
as String,createdAt: null == createdAt ? _self.createdAt : createdAt // ignore: cast_nullable_to_non_nullable
as String,file: null == file ? _self.file : file // ignore: cast_nullable_to_non_nullable
as String,durationMs: null == durationMs ? _self.durationMs : durationMs // ignore: cast_nullable_to_non_nullable
as int,
  ));
}


}

// dart format on
