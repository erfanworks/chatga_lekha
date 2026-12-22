// GENERATED CODE - DO NOT MODIFY BY HAND
// dart format width=80

// **************************************************************************
// InjectableConfigGenerator
// **************************************************************************

// ignore_for_file: type=lint
// coverage:ignore-file

// ignore_for_file: no_leading_underscores_for_library_prefixes

import 'package:chatga_lekha/features/data_donation/data/datasources/donation_local_datasource.dart'
    as _i487;
import 'package:chatga_lekha/features/data_donation/data/datasources/prompts_asset_datasource.dart'
    as _i430;
import 'package:chatga_lekha/features/data_donation/data/repositories/donation_repository_impl.dart'
    as _i452;
import 'package:chatga_lekha/features/data_donation/domain/repositories/donation_repository.dart'
    as _i963;
import 'package:chatga_lekha/features/setup_guide/data/datasources/ime_platform_datasource.dart'
    as _i869;
import 'package:chatga_lekha/features/setup_guide/data/repositories/ime_repository_impl.dart'
    as _i46;
import 'package:chatga_lekha/features/setup_guide/domain/repositories/ime_repository.dart'
    as _i360;
import 'package:get_it/get_it.dart' as _i174;
import 'package:injectable/injectable.dart' as _i526;

extension GetItInjectableX on _i174.GetIt {
  // initializes the registration of main-scope dependencies inside of GetIt
  _i174.GetIt init({
    String? environment,
    _i526.EnvironmentFilter? environmentFilter,
  }) {
    final gh = _i526.GetItHelper(this, environment, environmentFilter);
    gh.lazySingleton<_i487.DonationLocalDataSource>(
      () => _i487.DonationLocalDataSource(),
    );
    gh.lazySingleton<_i430.PromptsAssetDataSource>(
      () => _i430.PromptsAssetDataSource(),
    );
    gh.lazySingleton<_i869.ImePlatformDataSource>(
      () => _i869.ImePlatformDataSource(),
    );
    gh.lazySingleton<_i360.ImeRepository>(
      () => _i46.ImeRepositoryImpl(gh<_i869.ImePlatformDataSource>()),
    );
    gh.lazySingleton<_i963.DonationRepository>(
      () => _i452.DonationRepositoryImpl(
        gh<_i487.DonationLocalDataSource>(),
        gh<_i430.PromptsAssetDataSource>(),
      ),
    );
    return this;
  }
}
