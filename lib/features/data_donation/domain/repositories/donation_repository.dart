import 'package:fpdart/fpdart.dart';

import '../../../../core/errors/failures.dart';
import '../entities/consent.dart';
import '../entities/prompt.dart';
import '../entities/recording.dart';

abstract interface class DonationRepository {
  Future<Either<Failure, ConsentRecord?>> consent();
  Future<Either<Failure, ConsentRecord>> giveConsent(String region);

  /// Withdrawing consent deletes every recording and the consent itself.
  Future<Either<Failure, Unit>> withdrawConsent();

  Future<Either<Failure, PromptSet>> prompts();
  Future<Either<Failure, List<Recording>>> recordings();

  /// Path for the next take (overwritten by each new take until saved).
  Future<Either<Failure, String>> takePath();
  Future<Either<Failure, Recording>> saveTake({
    required String takePath,
    required Prompt prompt,
    required String promptVersion,
    required ConsentRecord consent,
  });
  Future<Either<Failure, Unit>> discardTake(String takePath);
  Future<Either<Failure, String>> audioPath(Recording r);
  Future<Either<Failure, Unit>> deleteRecording(String id);
  Future<Either<Failure, Unit>> deleteAllRecordings();
}
