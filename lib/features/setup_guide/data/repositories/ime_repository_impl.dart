import 'package:flutter/services.dart';
import 'package:fpdart/fpdart.dart';
import 'package:injectable/injectable.dart';

import '../../../../core/errors/failures.dart';
import '../../domain/entities/ime_status.dart';
import '../../domain/repositories/ime_repository.dart';
import '../datasources/ime_platform_datasource.dart';

@LazySingleton(as: ImeRepository)
class ImeRepositoryImpl implements ImeRepository {
  ImeRepositoryImpl(this._ds);
  final ImePlatformDataSource _ds;

  @override
  Future<Either<Failure, ImeStatus>> status() => _guard(() async {
    final m = await _ds.status();
    return ImeStatus(
      enabled: m['enabled'] ?? false,
      selected: m['selected'] ?? false,
    );
  });

  @override
  Future<Either<Failure, Unit>> openKeyboardSettings() => _guard(() async {
    await _ds.openSettings();
    return unit;
  });

  @override
  Future<Either<Failure, Unit>> showKeyboardPicker() => _guard(() async {
    await _ds.showPicker();
    return unit;
  });

  Future<Either<Failure, T>> _guard<T>(Future<T> Function() f) async {
    try {
      return Right(await f());
    } on PlatformException catch (e) {
      return Left(PlatformFailure(e.message ?? e.code));
    } on MissingPluginException {
      return const Left(PlatformFailure('এই সুবিধা শুধু Android-এ'));
    }
  }
}
