import 'dart:convert';
import 'dart:io';

import 'package:chatga_lekha/features/data_donation/domain/entities/consent_text.dart';
import 'package:chatga_lekha/features/data_donation/domain/entities/regions.dart';
import 'package:flutter_test/flutter_test.dart';

/// Guards for the recording page data (run from the project root: flutter test).
void main() {
  final prompts =
      jsonDecode(File('assets/prompts/record_prompts.json').readAsStringSync())
          as Map<String, dynamic>;
  final testSet =
      jsonDecode(File('data/sentences/test_set.json').readAsStringSync())
          as Map<String, dynamic>;

  String words(String s) => RegExp(
    r'[\u0980-\u09FF]+',
  ).allMatches(s).map((m) => m.group(0)).join(' ');

  test(
    'no prompt is a locked-1 test sentence (test data never goes into training)',
    () {
      final held = <String>{
        for (final s in testSet['sentences'] as List<dynamic>)
          for (final k in ['spoken', 'expected', 'md_spoken_form'])
            if ((s as Map<String, dynamic>)[k] != null) words(s[k] as String),
      };
      for (final p in prompts['prompts'] as List<dynamic>) {
        expect(
          held.contains(words((p as Map<String, dynamic>)['text'] as String)),
          isFalse,
          reason: p['id'] as String,
        );
      }
    },
  );

  test(
    'prompts are the Md-approved list prompts-1 (30 sentences, NFC, canonical আঁরার)',
    () {
      expect(prompts['version'], 'prompts-1');
      expect(prompts['status'], 'md_approved');
      final list = prompts['prompts'] as List<dynamic>;
      expect(list.length, 30);
      final all = list
          .map((p) => (p as Map<String, dynamic>)['text'] as String)
          .join(' ');
      expect(
        all.contains('অ্যাঁ'),
        isFalse,
        reason: 'canonical spelling only (আঁই/আঁর/আঁরার…)',
      );
      expect(all.contains('আঁরার'), isTrue);
    },
  );

  test(
    'consent is the approved consent-1 and the region list is the approved one',
    () {
      expect(ConsentText.isDraft, isFalse);
      expect(ConsentText.version, 'consent-1');
      expect(
        ConsentText.points.map((p) => p.$2).join(),
        contains('যাচাই করতে রেকর্ড শোনা হতে পারে'),
      );
      expect(kRegions, [
        'চট্টগ্রাম শহর',
        'উত্তর চট্টগ্রাম',
        'দক্ষিণ চট্টগ্রাম',
        'কক্সবাজার',
        'অন্যান্য',
      ]);
    },
  );
}
