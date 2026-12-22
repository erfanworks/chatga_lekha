import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../providers/ime_status_provider.dart';

class SetupGuideScreen extends ConsumerStatefulWidget {
  const SetupGuideScreen({super.key});

  @override
  ConsumerState<SetupGuideScreen> createState() => _SetupGuideScreenState();
}

class _SetupGuideScreenState extends ConsumerState<SetupGuideScreen>
    with WidgetsBindingObserver {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    // Back from system Settings or the picker: re-check.
    if (state == AppLifecycleState.resumed) {
      ref.read(imeStatusProvider.notifier).refresh();
    }
  }

  @override
  Widget build(BuildContext context) {
    final status = ref.watch(imeStatusProvider);
    final n = ref.read(imeStatusProvider.notifier);
    final enabled = status.value?.enabled ?? false;
    final selected = status.value?.selected ?? false;

    return Scaffold(
      appBar: AppBar(title: const Text('কিবোর্ড চালু করা')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (status.hasError)
            Card(
              child: ListTile(
                leading: const Icon(Icons.error_outline),
                title: Text('${status.error}'),
              ),
            ),
          _Step(
            number: '১',
            title: 'Settings-এ কিবোর্ডটা চালু করুন',
            body:
                'তালিকায় "চাটগাঁইয়া কিবোর্ড" খুঁজে সুইচ অন করুন। Android একটা সতর্কবার্তা দেখাবে — '
                'সব কিবোর্ডের ক্ষেত্রেই দেখায়। এই কিবোর্ড আপনার লেখা কোথাও পাঠায় না; অ্যাপের ইন্টারনেট অনুমতিই নেই।',
            done: enabled,
            action: FilledButton(
              onPressed: n.openSettings,
              child: const Text('Settings খুলুন'),
            ),
          ),
          _Step(
            number: '২',
            title: 'কিবোর্ডটা বাছাই করুন',
            body: 'তালিকা থেকে "চাটগাঁইয়া কিবোর্ড" বেছে নিন।',
            done: selected,
            action: FilledButton(
              onPressed: enabled ? n.showPicker : null,
              child: const Text('কিবোর্ড বাছাই'),
            ),
          ),
          _Step(
            number: '৩',
            title: 'লিখে দেখুন',
            body:
                'প্রথমে রোমান মোড খোলে: "bat" লিখলে ভাত, "haiyyune" লিখলে হাইয়্যুনে। '
                '"অ/A" বোতামে রোমান → বাংলা → English বদলায়; শেষ ব্যবহার করা মোড মনে থাকে। '
                'স্পেস চেপে ধরলে অন্য কিবোর্ডে যাওয়া যায়।',
            done: false,
            action: const TextField(
              decoration: InputDecoration(
                border: OutlineInputBorder(),
                hintText: 'এখানে লিখুন…',
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Step extends StatelessWidget {
  const _Step({
    required this.number,
    required this.title,
    required this.body,
    required this.done,
    required this.action,
  });
  final String number;
  final String title;
  final String body;
  final bool done;
  final Widget action;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                CircleAvatar(
                  radius: 14,
                  backgroundColor: done
                      ? scheme.primary
                      : scheme.surfaceContainerHighest,
                  child: done
                      ? Icon(Icons.check, size: 16, color: scheme.onPrimary)
                      : Text(number),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    title,
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(body),
            const SizedBox(height: 12),
            action,
          ],
        ),
      ),
    );
  }
}
