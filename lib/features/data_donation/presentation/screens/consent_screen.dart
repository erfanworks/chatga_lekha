import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/router/route_names.dart';
import '../../domain/entities/consent_text.dart';
import '../../domain/entities/regions.dart';
import '../providers/donation_providers.dart';

class ConsentScreen extends ConsumerStatefulWidget {
  const ConsentScreen({super.key});

  @override
  ConsumerState<ConsentScreen> createState() => _ConsentScreenState();
}

class _ConsentScreenState extends ConsumerState<ConsentScreen> {
  bool _agreed = false;
  String? _region;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final canGo = _agreed && _region != null;
    return Scaffold(
      appBar: AppBar(title: const Text(ConsentText.title)),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (ConsentText.isDraft)
            Card(
              color: theme.colorScheme.tertiaryContainer,
              child: const ListTile(
                leading: Icon(Icons.edit_note),
                title: Text('খসড়া লেখা (${ConsentText.version})'),
                subtitle: Text('প্রকাশের আগে Md অনুমোদন করবেন।'),
              ),
            ),
          for (final (head, body) in ConsentText.points)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 6),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(head, style: theme.textTheme.titleSmall),
                  const SizedBox(height: 2),
                  Text(body),
                ],
              ),
            ),
          const Divider(height: 32),
          Text('আপনার এলাকা', style: theme.textTheme.titleMedium),
          const Text(
            'নাম নয়, শুধু এলাকা জমা থাকবে — উচ্চারণের পার্থক্য বুঝতে কাজে লাগে।',
          ),
          RadioGroup<String>(
            groupValue: _region,
            onChanged: (v) => setState(() => _region = v),
            child: Column(
              children: [
                for (final r in kRegions)
                  RadioListTile<String>(value: r, title: Text(r)),
              ],
            ),
          ),
          CheckboxListTile(
            value: _agreed,
            onChanged: (v) => setState(() => _agreed = v ?? false),
            title: const Text(ConsentText.agree),
            controlAffinity: ListTileControlAffinity.leading,
          ),
          const SizedBox(height: 12),
          FilledButton(
            onPressed: canGo
                ? () async {
                    await ref.read(consentProvider.notifier).give(_region!);
                    if (context.mounted) {
                      context.pushReplacement(RoutePaths.record);
                    }
                  }
                : null,
            child: const Text('রাজি, রেকর্ড শুরু করি'),
          ),
          TextButton(
            onPressed: () => context.pop(),
            child: const Text('এখন না'),
          ),
        ],
      ),
    );
  }
}
