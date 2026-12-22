package com.example.chatga_lekha.ime.engine

import org.json.JSONObject

data class LexEntry(
    val word: String,
    val variants: List<String>,
    val roman: List<String>,
    val freq: Int,
)

/**
 * Read-only seed dictionary for Phase 1 (assets/lexicon_seed.json, built from
 * data/lexicon/lexicon.json). Phase 2 replaces this with the shared SQLite file.
 * All forms are NFC.
 */
class Lexicon(entries: List<LexEntry>) {
    private val byRoman: Map<String, List<LexEntry>> = buildMap<String, MutableList<LexEntry>> {
        for (e in entries) for (r in e.roman) getOrPut(r.lowercase()) { mutableListOf() }.add(e)
    }

    /** Canonical word → entry. */
    private val byWord: Map<String, LexEntry> = entries.associateBy { it.word }

    /** Variant form → canonical entry (only for forms that are not themselves canonical). */
    private val byVariant: Map<String, LexEntry> = buildMap {
        for (e in entries) for (v in e.variants) if (v !in byWord) put(v, e)
    }

    fun forRoman(roman: String): List<LexEntry> = byRoman[roman.lowercase()].orEmpty()
    fun canonical(word: String): LexEntry? = byWord[word]
    fun canonicalOfVariant(form: String): LexEntry? = byVariant[form]

    companion object {
        val EMPTY = Lexicon(emptyList())

        fun parse(json: String): Lexicon {
            val arr = JSONObject(json).getJSONArray("entries")
            val list = (0 until arr.length()).map { i ->
                val e = arr.getJSONObject(i)
                fun strs(key: String): List<String> = e.optJSONArray(key)?.let { a ->
                    (0 until a.length()).map { nfc(a.getString(it)) }
                } ?: emptyList()
                LexEntry(
                    word = nfc(e.getString("w")),
                    variants = strs("variants"),
                    roman = strs("roman").map { it.lowercase() },
                    freq = e.optInt("freq", 0),
                )
            }
            return Lexicon(list)
        }
    }
}
