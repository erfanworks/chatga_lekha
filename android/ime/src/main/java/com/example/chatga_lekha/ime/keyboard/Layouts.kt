package com.example.chatga_lekha.ime.keyboard

enum class Special { NONE, SHIFT, BACKSPACE, ENTER, SPACE, MODE, SYMBOLS, SYMBOLS2, LETTERS }

data class Key(
    val label: String,
    /** Text to type; for letter keys in Roman/English the shifted form is derived. */
    val output: String = label,
    val special: Special = Special.NONE,
    val width: Float = 1f,
    val longPress: List<String> = emptyList(),
)

data class KeyboardLayout(val id: String, val rows: List<List<Key>>)

/**
 * Phase 1 layouts (draft-1). The Bangla layout is our own Ridmik-style simple
 * layout (Md 2026-12-21): vowel signs on top, ten common consonants, the rest of
 * the consonants and marks; aspirated pairs on shift and on long-press.
 */
object Layouts {
    private fun sp(label: String, s: Special, w: Float = 1.5f) = Key(label, "", s, w)
    private fun k(label: String, vararg lp: String) = Key(label, label, longPress = lp.toList())

    /** Kar keys show a dotted circle so the sign is readable; they type only the sign. */
    private fun kar(sign: String, vararg lp: String) = Key("◌$sign", sign, longPress = lp.toList())

    private val BN_DIGITS = listOf("১", "২", "৩", "৪", "৫", "৬", "৭", "৮", "৯", "০")
    private val EN_DIGITS = listOf("1", "2", "3", "4", "5", "6", "7", "8", "9", "0")

    private fun bottomRow(comma: Key, period: Key, symLabel: String) = listOf(
        sp(symLabel, Special.SYMBOLS, 1.3f),
        sp("অ/A", Special.MODE, 1.1f),
        comma,
        Key(" ", " ", Special.SPACE, 4f),
        period,
        sp("⏎", Special.ENTER, 1.6f),
    )

    /** Roman phonetic and plain English share the QWERTY keys. */
    fun qwerty(bnDigitsOnLongPress: Boolean): KeyboardLayout {
        val digits = if (bnDigitsOnLongPress) BN_DIGITS else EN_DIGITS
        val r1 = "qwertyuiop".mapIndexed { i, c -> Key(c.toString(), longPress = listOf(digits[i])) }
        val r2 = "asdfghjkl".map { Key(it.toString()) }
        val r3 = listOf(sp("⇧", Special.SHIFT)) + "zxcvbnm".map { Key(it.toString()) } + sp("⌫", Special.BACKSPACE)
        val comma = Key(",", longPress = listOf("^", "?", "!", ";", ":", "'", "\""))
        val period = if (bnDigitsOnLongPress) Key("।", "।", longPress = listOf(".", "?", "!"))
        else Key(".", longPress = listOf("।", "?", "!"))
        return KeyboardLayout(
            if (bnDigitsOnLongPress) "roman" else "english",
            listOf(r1, r2, r3, bottomRow(comma, period, if (bnDigitsOnLongPress) "১২৩" else "123")),
        )
    }

    val BANGLA = KeyboardLayout(
        "bangla",
        listOf(
            listOf(
                kar("া", "১", "আ"), kar("ি", "২", "ই"), kar("ী", "৩", "ঈ"), kar("ু", "৪", "উ"),
                kar("ূ", "৫", "ঊ"), kar("ে", "৬", "এ"), kar("ৈ", "৭", "ঐ"), kar("ো", "৮", "ও"),
                kar("ৌ", "৯", "ঔ"), Key("◌্", "্", longPress = listOf("০", "্\u200C")),
            ),
            listOf(
                k("ক", "খ", "ক্ষ"), k("গ", "ঘ"), k("চ", "ছ"), k("জ", "ঝ", "য"), k("ট", "ঠ"),
                k("ড", "ঢ", "ড়"), k("ত", "থ", "ৎ"), k("দ", "ধ"), k("প", "ফ"), k("ব", "ভ"),
            ),
            listOf(
                k("ন", "ণ", "ঙ", "ঞ"), k("ম"), k("য", "য়", "্য"), k("র", "ড়", "ঢ়", "্র", "ৃ"), k("ল"),
                k("শ", "ষ", "স"), k("স", "শ", "ষ"), k("হ", "ঃ"), k("য়", "য"),
            ),
            listOf(
                sp("⇧", Special.SHIFT), k("ং", "ঃ", "ঁ"), k("ড়", "ঢ়"), k("ঁ"), k("ৎ"), k("ঃ"),
                sp("⌫", Special.BACKSPACE),
            ),
            bottomRow(Key(",", longPress = listOf("?", "!", ";", ":", "'", "\"")), Key("।", "।", longPress = listOf(".", "?", "!")), "১২৩"),
        ),
    )

    val BANGLA_SHIFT = KeyboardLayout(
        "bangla_shift",
        listOf(
            listOf(k("অ"), k("আ"), k("ই"), k("ঈ"), k("উ"), k("ঊ"), k("এ"), k("ঐ"), k("ও"), k("ঔ")),
            listOf(k("খ"), k("ঘ"), k("ছ"), k("ঝ"), k("ঠ"), k("ঢ"), k("থ"), k("ধ"), k("ফ"), k("ভ")),
            listOf(
                k("ণ"), k("ঙ"), k("ঞ"), k("ঋ"), k("ষ"), k("ঢ়"),
                Key("◌ৃ", "ৃ"), Key("◌্য", "্য"), Key("◌্র", "্র"),
            ),
            BANGLA.rows[3],
            BANGLA.rows[4],
        ),
    )

    fun symbols(bnDigits: Boolean): KeyboardLayout {
        val digits = if (bnDigits) BN_DIGITS else EN_DIGITS
        val other = if (bnDigits) EN_DIGITS else BN_DIGITS
        return KeyboardLayout(
            "symbols",
            listOf(
                digits.mapIndexed { i, d -> Key(d, longPress = listOf(other[i])) },
                listOf("@", "#", "৳", "_", "&", "-", "+", "(", ")", "/").map { Key(it) },
                listOf(sp("=\\<", Special.SYMBOLS2)) +
                    listOf("*", "\"", "'", ":", ";", "!", "?").map { Key(it) } +
                    sp("⌫", Special.BACKSPACE),
                listOf(
                    sp("কখগ", Special.LETTERS, 1.3f), sp("অ/A", Special.MODE, 1.1f), Key(","),
                    Key(" ", " ", Special.SPACE, 4f), Key(if (bnDigits) "।" else ".", longPress = listOf(".", "।")),
                    sp("⏎", Special.ENTER, 1.6f),
                ),
            ),
        )
    }

    val SYMBOLS2 = KeyboardLayout(
        "symbols2",
        listOf(
            listOf("~", "`", "|", "•", "√", "π", "÷", "×", "§", "∆").map { Key(it) },
            listOf("£", "€", "$", "¢", "^", "°", "=", "{", "}", "\\").map { Key(it) },
            listOf(sp("১২৩", Special.SYMBOLS)) +
                listOf("%", "©", "®", "™", "✓", "[", "]").map { Key(it) } +
                sp("⌫", Special.BACKSPACE),
            listOf(
                sp("কখগ", Special.LETTERS, 1.3f), sp("অ/A", Special.MODE, 1.1f), Key("<"),
                Key(" ", " ", Special.SPACE, 4f), Key(">"), sp("⏎", Special.ENTER, 1.6f),
            ),
        ),
    )
}
