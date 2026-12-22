class Prompt {
  const Prompt({required this.id, required this.text, this.sourceText});
  final String id;

  /// Shown and stored label: canonical spelling, NFC.
  final String text;

  /// Original ChatgaiyyaAlap sentence, kept for traceability.
  final String? sourceText;
}

class PromptSet {
  const PromptSet({
    required this.version,
    required this.status,
    required this.prompts,
  });
  final String version;
  final String status;
  final List<Prompt> prompts;

  bool get isDraft => status != 'md_approved';
}
