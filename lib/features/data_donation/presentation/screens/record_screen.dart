import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/router/route_names.dart';
import '../providers/donation_providers.dart';
import '../providers/record_session_provider.dart';

class RecordScreen extends ConsumerWidget {
  const RecordScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final consent = ref.watch(consentProvider);
    final prompts = ref.watch(promptsProvider);
    final s = ref.watch(recordSessionProvider);
    final n = ref.read(recordSessionProvider.notifier);
    final theme = Theme.of(context);

    return Scaffold(
      appBar: AppBar(
        title: const Text('বাক্য পড়ে রেকর্ড'),
        actions: [
          IconButton(
            tooltip: 'আমার রেকর্ড',
            icon: const Icon(Icons.library_music_outlined),
            onPressed: () => context.push(RoutePaths.myRecordings),
          ),
        ],
      ),
      body: switch ((consent, prompts)) {
        (AsyncData(value: final c), AsyncData(value: final ps))
            when c != null =>
          () {
            if (s.index >= ps.prompts.length) {
              return _Done(saved: s.savedThisSession);
            }
            final prompt = ps.prompts[s.index];
            return Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  if (ps.isDraft)
                    Card(
                      color: theme.colorScheme.tertiaryContainer,
                      child: const ListTile(
                        dense: true,
                        leading: Icon(Icons.edit_note),
                        title: Text('খসড়া বাক্য — Md-এর অনুমোদনের অপেক্ষায়'),
                      ),
                    ),
                  Text(
                    'বাক্য ${s.index + 1} / ${ps.prompts.length} · ${c.region}',
                    style: theme.textTheme.labelLarge,
                  ),
                  const SizedBox(height: 24),
                  Expanded(
                    child: Center(
                      child: Text(
                        prompt.text,
                        textAlign: TextAlign.center,
                        style: theme.textTheme.headlineMedium?.copyWith(
                          height: 1.5,
                        ),
                      ),
                    ),
                  ),
                  if (s.error != null)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Text(
                        s.error!,
                        style: TextStyle(color: theme.colorScheme.error),
                      ),
                    ),
                  if (s.phase == TakePhase.recording)
                    const Padding(
                      padding: EdgeInsets.only(bottom: 8),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(Icons.fiber_manual_record, color: Colors.red),
                          SizedBox(width: 6),
                          Text('রেকর্ড হচ্ছে… শেষ হলে "থামান" চাপুন'),
                        ],
                      ),
                    ),
                  ..._buttons(
                    s,
                    n,
                    () => n.save(
                      prompt: prompt,
                      promptVersion: ps.version,
                      consent: c,
                    ),
                  ),
                ],
              ),
            );
          }(),
        (AsyncData(value: null), _) => Center(
          child: FilledButton(
            onPressed: () => context.pushReplacement(RoutePaths.consent),
            child: const Text('আগে সম্মতির পাতা দেখুন'),
          ),
        ),
        (AsyncError(:final error), _) ||
        (_, AsyncError(:final error)) => Center(child: Text('$error')),
        _ => const Center(child: CircularProgressIndicator()),
      },
    );
  }

  List<Widget> _buttons(
    RecordSession s,
    RecordSessionNotifier n,
    VoidCallback save,
  ) => switch (s.phase) {
    TakePhase.idle => [
      FilledButton.icon(
        onPressed: n.start,
        icon: const Icon(Icons.mic),
        label: const Text('রেকর্ড'),
      ),
      TextButton(onPressed: n.skip, child: const Text('এই বাক্য বাদ দিন')),
    ],
    TakePhase.recording => [
      FilledButton.icon(
        onPressed: n.stop,
        icon: const Icon(Icons.stop),
        label: const Text('থামান'),
      ),
    ],
    TakePhase.recorded => [
      OutlinedButton.icon(
        onPressed: n.listen,
        icon: const Icon(Icons.play_arrow),
        label: const Text('শুনুন'),
      ),
      const SizedBox(height: 8),
      Row(
        children: [
          Expanded(
            child: OutlinedButton(
              onPressed: n.redo,
              child: const Text('আবার রেকর্ড'),
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: FilledButton(
              onPressed: save,
              child: const Text('রাখুন, পরেরটা'),
            ),
          ),
        ],
      ),
    ],
    TakePhase.saving => [const Center(child: CircularProgressIndicator())],
  };
}

class _Done extends StatelessWidget {
  const _Done({required this.saved});
  final int saved;

  @override
  Widget build(BuildContext context) => Center(
    child: Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.favorite, size: 48),
          const SizedBox(height: 12),
          Text(
            'ধন্যবাদ! এবার $savedটা রেকর্ড রাখা হয়েছে। সব রেকর্ড এই ফোনেই আছে।',
            textAlign: TextAlign.center,
          ),
          const SizedBox(height: 12),
          FilledButton(
            onPressed: () => context.go(RoutePaths.home),
            child: const Text('হোমে ফিরুন'),
          ),
        ],
      ),
    ),
  );
}
