import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../features/data_donation/presentation/screens/consent_screen.dart';
import '../../features/data_donation/presentation/screens/my_recordings_screen.dart';
import '../../features/data_donation/presentation/screens/record_screen.dart';
import '../../features/home/presentation/screens/home_screen.dart';
import '../../features/setup_guide/presentation/screens/setup_guide_screen.dart';
import 'route_names.dart';

final routerProvider = Provider<GoRouter>((ref) {
  return GoRouter(
    initialLocation: RoutePaths.home,
    routes: [
      GoRoute(path: RoutePaths.home, builder: (_, _) => const HomeScreen()),
      GoRoute(
        path: RoutePaths.setup,
        builder: (_, _) => const SetupGuideScreen(),
      ),
      GoRoute(
        path: RoutePaths.consent,
        builder: (_, _) => const ConsentScreen(),
      ),
      GoRoute(path: RoutePaths.record, builder: (_, _) => const RecordScreen()),
      GoRoute(
        path: RoutePaths.myRecordings,
        builder: (_, _) => const MyRecordingsScreen(),
      ),
    ],
  );
});
