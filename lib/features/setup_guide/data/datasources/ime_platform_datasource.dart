import 'package:flutter/services.dart';
import 'package:injectable/injectable.dart';

/// Talks to MainActivity's "chatga/ime" channel (Android only).
@lazySingleton
class ImePlatformDataSource {
  static const _channel = MethodChannel('chatga/ime');

  Future<Map<String, bool>> status() async {
    final m = await _channel.invokeMapMethod<String, bool>('status');
    return m ?? const {'enabled': false, 'selected': false};
  }

  Future<void> openSettings() => _channel.invokeMethod<void>('openSettings');
  Future<void> showPicker() => _channel.invokeMethod<void>('showPicker');
}
