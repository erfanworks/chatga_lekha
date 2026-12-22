// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'record_session_provider.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$RecordSession {

 int get index; TakePhase get phase; String? get takePath; String? get error; int get savedThisSession;
/// Create a copy of RecordSession
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$RecordSessionCopyWith<RecordSession> get copyWith => _$RecordSessionCopyWithImpl<RecordSession>(this as RecordSession, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is RecordSession&&(identical(other.index, index) || other.index == index)&&(identical(other.phase, phase) || other.phase == phase)&&(identical(other.takePath, takePath) || other.takePath == takePath)&&(identical(other.error, error) || other.error == error)&&(identical(other.savedThisSession, savedThisSession) || other.savedThisSession == savedThisSession));
}


@override
int get hashCode => Object.hash(runtimeType,index,phase,takePath,error,savedThisSession);

@override
String toString() {
  return 'RecordSession(index: $index, phase: $phase, takePath: $takePath, error: $error, savedThisSession: $savedThisSession)';
}


}

/// @nodoc
abstract mixin class $RecordSessionCopyWith<$Res>  {
  factory $RecordSessionCopyWith(RecordSession value, $Res Function(RecordSession) _then) = _$RecordSessionCopyWithImpl;
@useResult
$Res call({
 int index, TakePhase phase, String? takePath, String? error, int savedThisSession
});




}
/// @nodoc
class _$RecordSessionCopyWithImpl<$Res>
    implements $RecordSessionCopyWith<$Res> {
  _$RecordSessionCopyWithImpl(this._self, this._then);

  final RecordSession _self;
  final $Res Function(RecordSession) _then;

/// Create a copy of RecordSession
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? index = null,Object? phase = null,Object? takePath = freezed,Object? error = freezed,Object? savedThisSession = null,}) {
  return _then(RecordSession(
index: null == index ? _self.index : index // ignore: cast_nullable_to_non_nullable
as int,phase: null == phase ? _self.phase : phase // ignore: cast_nullable_to_non_nullable
as TakePhase,takePath: freezed == takePath ? _self.takePath : takePath // ignore: cast_nullable_to_non_nullable
as String?,error: freezed == error ? _self.error : error // ignore: cast_nullable_to_non_nullable
as String?,savedThisSession: null == savedThisSession ? _self.savedThisSession : savedThisSession // ignore: cast_nullable_to_non_nullable
as int,
  ));
}

}


/// Adds pattern-matching-related methods to [RecordSession].
extension RecordSessionPatterns on RecordSession {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _RecordSession value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _RecordSession() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _RecordSession value)  $default,){
final _that = this;
switch (_that) {
case _RecordSession():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _RecordSession value)?  $default,){
final _that = this;
switch (_that) {
case _RecordSession() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( int index,  TakePhase phase,  String? takePath,  String? error,  int savedThisSession)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _RecordSession() when $default != null:
return $default(_that.index,_that.phase,_that.takePath,_that.error,_that.savedThisSession);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( int index,  TakePhase phase,  String? takePath,  String? error,  int savedThisSession)  $default,) {final _that = this;
switch (_that) {
case _RecordSession():
return $default(_that.index,_that.phase,_that.takePath,_that.error,_that.savedThisSession);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( int index,  TakePhase phase,  String? takePath,  String? error,  int savedThisSession)?  $default,) {final _that = this;
switch (_that) {
case _RecordSession() when $default != null:
return $default(_that.index,_that.phase,_that.takePath,_that.error,_that.savedThisSession);case _:
  return null;

}
}

}

/// @nodoc


class _RecordSession implements RecordSession {
  const _RecordSession({this.index = 0, this.phase = TakePhase.idle, this.takePath, this.error, this.savedThisSession = 0});
  

@override@JsonKey() final  int index;
@override@JsonKey() final  TakePhase phase;
@override final  String? takePath;
@override final  String? error;
@override@JsonKey() final  int savedThisSession;

/// Create a copy of RecordSession
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$RecordSessionCopyWith<_RecordSession> get copyWith => __$RecordSessionCopyWithImpl<_RecordSession>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _RecordSession&&(identical(other.index, index) || other.index == index)&&(identical(other.phase, phase) || other.phase == phase)&&(identical(other.takePath, takePath) || other.takePath == takePath)&&(identical(other.error, error) || other.error == error)&&(identical(other.savedThisSession, savedThisSession) || other.savedThisSession == savedThisSession));
}


@override
int get hashCode => Object.hash(runtimeType,index,phase,takePath,error,savedThisSession);

@override
String toString() {
  return 'RecordSession(index: $index, phase: $phase, takePath: $takePath, error: $error, savedThisSession: $savedThisSession)';
}


}

/// @nodoc
abstract mixin class _$RecordSessionCopyWith<$Res> implements $RecordSessionCopyWith<$Res> {
  factory _$RecordSessionCopyWith(_RecordSession value, $Res Function(_RecordSession) _then) = __$RecordSessionCopyWithImpl;
@override @useResult
$Res call({
 int index, TakePhase phase, String? takePath, String? error, int savedThisSession
});




}
/// @nodoc
class __$RecordSessionCopyWithImpl<$Res>
    implements _$RecordSessionCopyWith<$Res> {
  __$RecordSessionCopyWithImpl(this._self, this._then);

  final _RecordSession _self;
  final $Res Function(_RecordSession) _then;

/// Create a copy of RecordSession
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? index = null,Object? phase = null,Object? takePath = freezed,Object? error = freezed,Object? savedThisSession = null,}) {
  return _then(_RecordSession(
index: null == index ? _self.index : index // ignore: cast_nullable_to_non_nullable
as int,phase: null == phase ? _self.phase : phase // ignore: cast_nullable_to_non_nullable
as TakePhase,takePath: freezed == takePath ? _self.takePath : takePath // ignore: cast_nullable_to_non_nullable
as String?,error: freezed == error ? _self.error : error // ignore: cast_nullable_to_non_nullable
as String?,savedThisSession: null == savedThisSession ? _self.savedThisSession : savedThisSession // ignore: cast_nullable_to_non_nullable
as int,
  ));
}


}

// dart format on
