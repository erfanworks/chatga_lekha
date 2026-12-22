import 'package:fpdart/fpdart.dart';

import '../../../../core/errors/failures.dart';
import '../entities/ime_status.dart';

abstract interface class ImeRepository {
  Future<Either<Failure, ImeStatus>> status();
  Future<Either<Failure, Unit>> openKeyboardSettings();
  Future<Either<Failure, Unit>> showKeyboardPicker();
}
