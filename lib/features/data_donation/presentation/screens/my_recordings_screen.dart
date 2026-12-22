import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/router/route_names.dart';
import '../providers/donation_providers.dart';

class MyRecordingsScreen extends ConsumerWidget {
  const MyRecordingsScreen({super.key});

  Future<bool> _confirm(
    BuildContext context,
    String title,
    String body,
  ) async =>
      await showDialog<bool>(
        context: context,
        builder: (c) => AlertDialog(
          title: Text(title),
          content: Text(body),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(c, false),
              child: const Text('না'),
            ),
            FilledButton(
              onPressed: () => Navigator.pop(c, true),
              child: const Text('হ্যাঁ, মুছুন'),
            ),
          ],
        ),
      ) ??
      false;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final items = ref.watch(recordingsProvider);
    final consent = ref.watch(consentProvider).value;
    return Scaffold(
      appBar: AppBar(title: const Text('আমার রেকর্ড')),
      body: items.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => Center(child: Text('$e')),
        data: (list) => ListView(
          padding: const EdgeInsets.all(8),
          children: [
            ListTile(
              leading: const Icon(Icons.phone_android),
              title: Text('${list.length}টা রেকর্ড, সব এই ফোনে'),
              subtitle: Text(
                consent == null
                    ? 'সম্মতি দেওয়া নেই'
                    : 'এলাকা: ${consent.region} · ${consent.version}',
              ),
            ),
            for (final r in list.reversed)
              ListTile(
                title: Text(r.text),
                subtitle: Text(
                  '${(r.durationMs / 1000).toStringAsFixed(1)} সেকেন্ড · ${r.createdAt.substring(0, 10)}',
                ),
                trailing: IconButton(
                  tooltip: 'মুছুন',
                  icon: const Icon(Icons.delete_outline),
                  onPressed: () async {
                    if (await _confirm(context, 'এই রেকর্ড মুছবেন?', r.text)) {
                      await ref.read(recordingsProvider.notifier).delete(r.id);
                    }
                  },
                ),
              ),
            const Divider(height: 32),
            if (list.isNotEmpty)
              OutlinedButton.icon(
                icon: const Icon(Icons.delete_sweep_outlined),
                label: const Text('সব রেকর্ড মুছুন'),
                onPressed: () async {
                  if (await _confirm(
                    context,
                    'সব রেকর্ড মুছবেন?',
                    'মুছলে আর ফেরত আনা যাবে না।',
                  )) {
                    await ref.read(recordingsProvider.notifier).deleteAll();
                  }
                },
              ),
            if (consent != null)
              TextButton(
                onPressed: () async {
                  if (await _confirm(
                    context,
                    'সম্মতি তুলে নেবেন?',
                    'সব রেকর্ড মুছে যাবে, আর সম্মতিও।',
                  )) {
                    await ref.read(consentProvider.notifier).withdraw();
                    if (context.mounted) context.go(RoutePaths.home);
                  }
                },
                child: const Text('সম্মতি তুলে নিন (সব মুছে যাবে)'),
              ),
          ],
        ),
      ),
    );
  }
}
