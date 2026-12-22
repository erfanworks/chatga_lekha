// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'consent.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;

/// @nodoc
mixin _$ConsentRecord {

 String get version; String get acceptedAt; String get region;
/// Create a copy of ConsentRecord
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$ConsentRecordCopyWith<ConsentRecord> get copyWith => _$ConsentRecordCopyWithImpl<ConsentRecord>(this as ConsentRecord, _$identity);

  /// Serializes this ConsentRecord to a JSON map.
  Map<String, dynamic> toJson();


@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is ConsentRecord&&(identical(other.version, version) || other.version == version)&&(identical(other.acceptedAt, acceptedAt) || other.acceptedAt == acceptedAt)&&(identical(other.region, region) || other.region == region));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode => Object.hash(runtimeType,version,acceptedAt,region);

@override
String toString() {
  return 'ConsentRecord(version: $version, acceptedAt: $acceptedAt, region: $region)';
}


}

/// @nodoc
abstract mixin class $ConsentRecordCopyWith<$Res>  {
  factory $ConsentRecordCopyWith(ConsentRecord value, $Res Function(ConsentRecord) _then) = _$ConsentRecordCopyWithImpl;
@useResult
$Res call({
 String version, String acceptedAt, String region
});




}
/// @nodoc
class _$ConsentRecordCopyWithImpl<$Res>
    implements $ConsentRecordCopyWith<$Res> {
  _$ConsentRecordCopyWithImpl(this._self, this._then);

  final ConsentRecord _self;
  final $Res Function(ConsentRecord) _then;

/// Create a copy of ConsentRecord
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? version = null,Object? acceptedAt = null,Object? region = null,}) {
  return _then(ConsentRecord(
version: null == version ? _self.version : version // ignore: cast_nullable_to_non_nullable
as String,acceptedAt: null == acceptedAt ? _self.acceptedAt : acceptedAt // ignore: cast_nullable_to_non_nullable
as String,region: null == region ? _self.region : region // ignore: cast_nullable_to_non_nullable
as String,
  ));
}

}


/// Adds pattern-matching-related methods to [ConsentRecord].
extension ConsentRecordPatterns on ConsentRecord {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _ConsentRecord value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _ConsentRecord() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _ConsentRecord value)  $default,){
final _that = this;
switch (_that) {
case _ConsentRecord():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _ConsentRecord value)?  $default,){
final _that = this;
switch (_that) {
case _ConsentRecord() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( String version,  String acceptedAt,  String region)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _ConsentRecord() when $default != null:
return $default(_that.version,_that.acceptedAt,_that.region);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( String version,  String acceptedAt,  String region)  $default,) {final _that = this;
switch (_that) {
case _ConsentRecord():
return $default(_that.version,_that.acceptedAt,_that.region);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( String version,  String acceptedAt,  String region)?  $default,) {final _that = this;
switch (_that) {
case _ConsentRecord() when $default != null:
return $default(_that.version,_that.acceptedAt,_that.region);case _:
  return null;

}
}

}

/// @nodoc
@JsonSerializable()

class _ConsentRecord implements ConsentRecord {
  const _ConsentRecord({required this.version, required this.acceptedAt, required this.region});
  factory _ConsentRecord.fromJson(Map<String, dynamic> json) => _$ConsentRecordFromJson(json);

@override final  String version;
@override final  String acceptedAt;
@override final  String region;

/// Create a copy of ConsentRecord
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$ConsentRecordCopyWith<_ConsentRecord> get copyWith => __$ConsentRecordCopyWithImpl<_ConsentRecord>(this, _$identity);

@override
Map<String, dynamic> toJson() {
  return _$ConsentRecordToJson(this, );
}

@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _ConsentRecord&&(identical(other.version, version) || other.version == version)&&(identical(other.acceptedAt, acceptedAt) || other.acceptedAt == acceptedAt)&&(identical(other.region, region) || other.region == region));
}

@JsonKey(includeFromJson: false, includeToJson: false)
@override
int get hashCode => Object.hash(runtimeType,version,acceptedAt,region);

@override
String toString() {
  return 'ConsentRecord(version: $version, acceptedAt: $acceptedAt, region: $region)';
}


}

/// @nodoc
abstract mixin class _$ConsentRecordCopyWith<$Res> implements $ConsentRecordCopyWith<$Res> {
  factory _$ConsentRecordCopyWith(_ConsentRecord value, $Res Function(_ConsentRecord) _then) = __$ConsentRecordCopyWithImpl;
@override @useResult
$Res call({
 String version, String acceptedAt, String region
});




}
/// @nodoc
class __$ConsentRecordCopyWithImpl<$Res>
    implements _$ConsentRecordCopyWith<$Res> {
  __$ConsentRecordCopyWithImpl(this._self, this._then);

  final _ConsentRecord _self;
  final $Res Function(_ConsentRecord) _then;

/// Create a copy of ConsentRecord
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? version = null,Object? acceptedAt = null,Object? region = null,}) {
  return _then(_ConsentRecord(
version: null == version ? _self.version : version // ignore: cast_nullable_to_non_nullable
as String,acceptedAt: null == acceptedAt ? _self.acceptedAt : acceptedAt // ignore: cast_nullable_to_non_nullable
as String,region: null == region ? _self.region : region // ignore: cast_nullable_to_non_nullable
as String,
  ));
}


}

// dart format on
