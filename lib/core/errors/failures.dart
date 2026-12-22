/// Failures returned in `Either<Failure, T>` (Locked In pattern; no network failures:
/// the app is fully offline).
sealed class Failure {
  const Failure(this.message);
  final String message;
}

class CacheFailure extends Failure {
  const CacheFailure(super.message);
}

class PlatformFailure extends Failure {
  const PlatformFailure(super.message);
}

class PermissionFailure extends Failure {
  const PermissionFailure(super.message);
}
