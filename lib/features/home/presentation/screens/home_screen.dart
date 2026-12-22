import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/router/route_names.dart';
import '../../../data_donation/presentation/providers/donation_providers.dart';
import '../../../setup_guide/presentation/providers/ime_status_provider.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final ime = ref.watch(imeStatusProvider).value;
    final consent = ref.watch(consentProvider).value;
    final ready = (ime?.enabled ?? false) && (ime?.selected ?? false);
    return Scaffold(
      appBar: AppBar(title: const Text('চাটগাঁইয়া কিবোর্ড')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: ListTile(
              leading: Icon(ready ? Icons.check_circle : Icons.keyboard),
              title: const Text('কিবোর্ড চালু করুন'),
              subtitle: Text(ready ? 'চালু আছে' : 'কয়েকটা ধাপে চালু করুন'),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => context.push(RoutePaths.setup),
            ),
          ),
          Card(
            child: ListTile(
              leading: const Icon(Icons.mic_none),
              title: const Text('বাক্য পড়ে রেকর্ড করুন'),
              subtitle: const Text(
                'স্বেচ্ছায় — চাটগাঁইয়া ভয়েস টাইপিং উন্নত করতে',
              ),
              trailing: const Icon(Icons.chevron_right),
              onTap: () => context.push(
                consent == null ? RoutePaths.consent : RoutePaths.record,
              ),
            ),
          ),
          const SizedBox(height: 24),
          Text(
            'এই অ্যাপ সম্পূর্ণ অফলাইন: ইন্টারনেট অনুমতি নেই, আপনার লেখা বা রেকর্ড কোথাও যায় না।\n'
            // CC BY 4.0 attribution (final, Md 2026-12-21 with consent-1).
            'রেকর্ডের বাক্যের উৎস: ChatgaiyyaAlap ডেটাসেট (CC BY 4.0, DOI: 10.17632/wtms9xbkkw.1)।',
            style: Theme.of(context).textTheme.bodySmall,
          ),
        ],
      ),
    );
  }
}
