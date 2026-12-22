package com.example.chatga_lekha.ime.engine

import org.json.JSONArray
import org.json.JSONObject
import java.text.Normalizer

/** One Bengali rendering of a roman token, with a rule weight in 0..1. */
data class Opt(val text: String, val w: Double)

data class VowelRule(
    val independent: String,
    val kar: String,
    val w: Double,
    /** Alternative (independent, kar, weight) renderings, e.g. i → ঈ/ী. */
    val alt: List<Triple<String, String, Double>> = emptyList(),
)

data class ConjunctWeights(
    val join: Double,
    val split: Double,
    val joinDouble: Double,
    val splitDouble: Double,
    val rPhola: Double,
)

/**
 * Roman phonetic rules, loaded from assets/roman_rules.json
 * (source of truth: data/ime/roman_rules.json, built by tools/build_ime_assets.py).
 */
class RomanRules(
    val version: String,
    val consonants: Map<String, List<Opt>>,
    val vowels: Map<String, VowelRule>,
    val yAfterConsonant: List<Opt>,
    val yElsewhere: List<Opt>,
    val marks: Map<String, String>,
    val conjunct: ConjunctWeights,
    val punctuation: Map<String, String>,
) {
    /** Longest token key length, used by the tokenizer. */
    val maxKeyLength: Int = (consonants.keys + vowels.keys + marks.keys + "y")
        .maxOf { it.length }

    companion object {
        fun parse(json: String): RomanRules {
            val o = JSONObject(json)
            fun opts(a: JSONArray): List<Opt> = (0 until a.length()).map {
                val p = a.getJSONArray(it)
                Opt(nfc(p.getString(0)), p.getDouble(1))
            }

            val cons = o.getJSONObject("consonants").let { c ->
                c.keys().asSequence().associateWith { opts(c.getJSONArray(it)) }
            }
            val vowels = o.getJSONObject("vowels").let { v ->
                v.keys().asSequence().associateWith { k ->
                    val r = v.getJSONObject(k)
                    val alt = r.optJSONArray("alt")?.let { a ->
                        (0 until a.length()).map {
                            val t = a.getJSONArray(it)
                            Triple(nfc(t.getString(0)), nfc(t.getString(1)), t.getDouble(2))
                        }
                    } ?: emptyList()
                    VowelRule(nfc(r.getString("independent")), nfc(r.getString("kar")), r.getDouble("w"), alt)
                }
            }
            val y = o.getJSONObject("semivowel_y")
            val marks = o.optJSONObject("marks")?.let { m ->
                m.keys().asSequence().associateWith { nfc(m.getString(it)) }
            } ?: emptyMap()
            val c = o.getJSONObject("conjunct")
            val punct = o.optJSONObject("punctuation")?.let { p ->
                p.keys().asSequence().associateWith { nfc(p.getString(it)) }
            } ?: emptyMap()
            return RomanRules(
                version = o.getString("version"),
                consonants = cons,
                vowels = vowels,
                yAfterConsonant = opts(y.getJSONArray("after_consonant")),
                yElsewhere = opts(y.getJSONArray("after_vowel_or_start")),
                marks = marks,
                conjunct = ConjunctWeights(
                    c.getDouble("w_join"), c.getDouble("w_split"),
                    c.getDouble("w_join_double"), c.getDouble("w_split_double"),
                    c.getDouble("r_phola"),
                ),
                punctuation = punct,
            )
        }
    }
}

fun nfc(s: String): String = Normalizer.normalize(s.replace('\u00A0', ' '), Normalizer.Form.NFC)
