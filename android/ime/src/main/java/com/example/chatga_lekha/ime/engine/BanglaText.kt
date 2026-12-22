package com.example.chatga_lekha.ime.engine

/** Small helpers for the direct Bangla layout. */
object BanglaText {
    /** Vowel sign (kar) → independent vowel, used when a kar is typed with no consonant before it. */
    val KAR_TO_INDEPENDENT: Map<String, String> = mapOf(
        "া" to "আ", "ি" to "ই", "ী" to "ঈ", "ু" to "উ", "ূ" to "ঊ",
        "ৃ" to "ঋ", "ে" to "এ", "ৈ" to "ঐ", "ো" to "ও", "ৌ" to "ঔ",
    )

    /**
     * True when the text before the cursor ends in a consonant that can take a kar:
     * ক..হ, ড় ঢ় য় (precomposed), or the nukta ় that ends them in decomposed text.
     * ৎ (khanda ta) never takes a kar, so it does not count.
     */
    fun endsWithConsonant(before: CharSequence?): Boolean {
        if (before.isNullOrEmpty()) return false
        val c = before[before.length - 1]
        return c in '\u0995'..'\u09B9' || c == '\u09BC' || c in '\u09DC'..'\u09DF'
    }

    /**
     * What to insert for a typed key in the direct Bangla layout: a kar after a
     * non-consonant becomes its independent vowel (া at word start → আ).
     */
    fun resolveDirect(output: String, before: CharSequence?): String {
        val ind = KAR_TO_INDEPENDENT[output] ?: return output
        return if (endsWithConsonant(before)) output else ind
    }
}
