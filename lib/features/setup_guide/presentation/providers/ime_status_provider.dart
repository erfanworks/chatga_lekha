import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/di/injection.dart';
import '../../domain/entities/ime_status.dart';
import '../../domain/repositories/ime_repository.dart';

/// Keyboard enabled/selected state; refreshed when the user comes back from Settings.
class ImeStatusNotifier extends AsyncNotifier<ImeStatus> {
  ImeRepository get _repo => getIt<ImeRepository>();

  @override
  Future<ImeStatus> build() async {
    final r = await _repo.status();
    return r.match((f) => throw f.message, (s) => s);
  }

  Future<void> refresh() async {
    state = await AsyncValue.guard(build);
  }

  Future<void> openSettings() => _repo.openKeyboardSettings();
  Future<void> showPicker() => _repo.showKeyboardPicker();
}

final imeStatusProvider = AsyncNotifierProvider<ImeStatusNotifier, ImeStatus>(
  ImeStatusNotifier.new,
);
