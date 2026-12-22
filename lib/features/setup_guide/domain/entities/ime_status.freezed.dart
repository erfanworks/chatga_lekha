// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint, type=warning, deprecated_member_use, deprecated_member_use_from_same_package
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'ime_status.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$ImeStatus {

 bool get enabled; bool get selected;
/// Create a copy of ImeStatus
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$ImeStatusCopyWith<ImeStatus> get copyWith => _$ImeStatusCopyWithImpl<ImeStatus>(this as ImeStatus, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is ImeStatus&&(identical(other.enabled, enabled) || other.enabled == enabled)&&(identical(other.selected, selected) || other.selected == selected));
}


@override
int get hashCode => Object.hash(runtimeType,enabled,selected);

@override
String toString() {
  return 'ImeStatus(enabled: $enabled, selected: $selected)';
}


}

/// @nodoc
abstract mixin class $ImeStatusCopyWith<$Res>  {
  factory $ImeStatusCopyWith(ImeStatus value, $Res Function(ImeStatus) _then) = _$ImeStatusCopyWithImpl;
@useResult
$Res call({
 bool enabled, bool selected
});




}
/// @nodoc
class _$ImeStatusCopyWithImpl<$Res>
    implements $ImeStatusCopyWith<$Res> {
  _$ImeStatusCopyWithImpl(this._self, this._then);

  final ImeStatus _self;
  final $Res Function(ImeStatus) _then;

/// Create a copy of ImeStatus
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? enabled = null,Object? selected = null,}) {
  return _then(ImeStatus(
enabled: null == enabled ? _self.enabled : enabled // ignore: cast_nullable_to_non_nullable
as bool,selected: null == selected ? _self.selected : selected // ignore: cast_nullable_to_non_nullable
as bool,
  ));
}

}


/// Adds pattern-matching-related methods to [ImeStatus].
extension ImeStatusPatterns on ImeStatus {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _ImeStatus value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _ImeStatus() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _ImeStatus value)  $default,){
final _that = this;
switch (_that) {
case _ImeStatus():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _ImeStatus value)?  $default,){
final _that = this;
switch (_that) {
case _ImeStatus() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( bool enabled,  bool selected)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _ImeStatus() when $default != null:
return $default(_that.enabled,_that.selected);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( bool enabled,  bool selected)  $default,) {final _that = this;
switch (_that) {
case _ImeStatus():
return $default(_that.enabled,_that.selected);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( bool enabled,  bool selected)?  $default,) {final _that = this;
switch (_that) {
case _ImeStatus() when $default != null:
return $default(_that.enabled,_that.selected);case _:
  return null;

}
}

}

/// @nodoc


class _ImeStatus implements ImeStatus {
  const _ImeStatus({required this.enabled, required this.selected});
  

@override final  bool enabled;
@override final  bool selected;

/// Create a copy of ImeStatus
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$ImeStatusCopyWith<_ImeStatus> get copyWith => __$ImeStatusCopyWithImpl<_ImeStatus>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _ImeStatus&&(identical(other.enabled, enabled) || other.enabled == enabled)&&(identical(other.selected, selected) || other.selected == selected));
}


@override
int get hashCode => Object.hash(runtimeType,enabled,selected);

@override
String toString() {
  return 'ImeStatus(enabled: $enabled, selected: $selected)';
}


}

/// @nodoc
abstract mixin class _$ImeStatusCopyWith<$Res> implements $ImeStatusCopyWith<$Res> {
  factory _$ImeStatusCopyWith(_ImeStatus value, $Res Function(_ImeStatus) _then) = __$ImeStatusCopyWithImpl;
@override @useResult
$Res call({
 bool enabled, bool selected
});




}
/// @nodoc
class __$ImeStatusCopyWithImpl<$Res>
    implements _$ImeStatusCopyWith<$Res> {
  __$ImeStatusCopyWithImpl(this._self, this._then);

  final _ImeStatus _self;
  final $Res Function(_ImeStatus) _then;

/// Create a copy of ImeStatus
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? enabled = null,Object? selected = null,}) {
  return _then(_ImeStatus(
enabled: null == enabled ? _self.enabled : enabled // ignore: cast_nullable_to_non_nullable
as bool,selected: null == selected ? _self.selected : selected // ignore: cast_nullable_to_non_nullable
as bool,
  ));
}


}

// dart format on
