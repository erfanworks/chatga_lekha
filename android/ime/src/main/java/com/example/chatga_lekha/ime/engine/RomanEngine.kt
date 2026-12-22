package com.example.chatga_lekha.ime.engine

/**
 * Roman phonetic → Bengali candidates (Avro-style idea, own implementation).
 *
 * 1. Tokenize the roman buffer by longest match against the rules.
 * 2. Beam search over each token's renderings (b → ব/ভ, t → ত/ট, …),
 *    with vowel kar/independent forms chosen by context and consonant
 *    clusters either joined with hasanta or split by the inherent vowel.
 * 3. Rank: dictionary roman match first, then generated forms that are
 *    dictionary words (canonical before variant), then the rest by rule weight;
 *    dictionary ties broken by frequency.
 */
class RomanEngine(private val rules: RomanRules, private val lexicon: Lexicon) {

    private enum class Prev { START, CONS, VOWEL, MARK, OTHER }

    private sealed interface Tok {
        data class Cons(val key: String, val opts: List<Opt>) : Tok
        object Y : Tok
        data class Vowel(val rule: VowelRule) : Tok
        data class Mark(val text: String) : Tok
        data class Literal(val text: String) : Tok
    }

    private data class State(val text: String, val prev: Prev, val prevConsKey: String?, val score: Double)

    fun candidates(input: String, max: Int = 5): List<String> {
        if (input.isEmpty()) return emptyList()
        val generated = generate(input)

        val scored = LinkedHashMap<String, Double>()
        fun offer(text: String, score: Double) {
            if (text.isEmpty()) return
            val cur = scored[text]
            if (cur == null || score > cur) scored[text] = score
        }

        // Exact dictionary roman match (e.g. "bat" and "bhat" → ভাত, Md 2026-12-21).
        for (e in lexicon.forRoman(input)) {
            offer(e.word, 1000.0 + e.freq)
            // Approved spoken variants right after their canonical form (তুঁই → তোই).
            for (v in e.variants) offer(v, 900.0 + e.freq)
        }

        for ((text, s) in generated) {
            val canon = lexicon.canonical(text)
            val ofVariant = lexicon.canonicalOfVariant(text)
            when {
                canon != null -> offer(text, 500.0 + canon.freq + s)
                ofVariant != null -> {
                    // Canonical spelling first, the approved variant right after it.
                    offer(ofVariant.word, 450.0 + ofVariant.freq + s)
                    offer(text, 400.0 + ofVariant.freq + s)
                }
                else -> offer(text, s)
            }
        }
        return scored.entries.sortedByDescending { it.value }.take(max).map { it.key }
    }

    /** All beam outputs with their rule score (product of weights). */
    internal fun generate(input: String, beamWidth: Int = 48): Map<String, Double> {
        var beam = listOf(State("", Prev.START, null, 1.0))
        for (tok in tokenize(input)) {
            val next = ArrayList<State>()
            for (st in beam) expand(st, tok, next)
            beam = next
                .groupBy { it.text to it.prev }
                .map { (_, v) -> v.maxBy { it.score } }
                .sortedByDescending { it.score }
                .take(beamWidth)
        }
        val out = LinkedHashMap<String, Double>()
        for (st in beam) {
            val t = nfc(st.text)
            if ((out[t] ?: -1.0) < st.score) out[t] = st.score
        }
        return out
    }

    private fun expand(st: State, tok: Tok, out: MutableList<State>) {
        val c = rules.conjunct
        when (tok) {
            is Tok.Cons -> for (o in tok.opts) {
                val newPrev = if (o.text == "ং") Prev.MARK else Prev.CONS
                if (st.prev == Prev.CONS && newPrev == Prev.CONS) {
                    val (wj, ws) = when {
                        tok.key == "r" && o.text == "র" -> c.rPhola to (1 - c.rPhola)
                        tok.key.lowercase() == st.prevConsKey?.lowercase() -> c.joinDouble to c.splitDouble
                        else -> c.join to c.split
                    }
                    out += State(st.text + "্" + o.text, newPrev, tok.key, st.score * o.w * wj)
                    out += State(st.text + o.text, newPrev, tok.key, st.score * o.w * ws)
                } else {
                    out += State(st.text + o.text, newPrev, tok.key, st.score * o.w)
                }
            }
            Tok.Y -> {
                val opts = if (st.prev == Prev.CONS) rules.yAfterConsonant else rules.yElsewhere
                for (o in opts) out += State(st.text + o.text, Prev.CONS, "y", st.score * o.w)
            }
            is Tok.Vowel -> {
                val r = tok.rule
                val afterCons = st.prev == Prev.CONS
                val forms = listOf(Triple(r.independent, r.kar, r.w)) + r.alt
                for ((ind, kar, w) in forms) {
                    val add = if (afterCons) kar else ind
                    out += State(st.text + add, Prev.VOWEL, null, st.score * w)
                }
            }
            is Tok.Mark -> out += State(st.text + tok.text, st.prev, st.prevConsKey, st.score)
            is Tok.Literal -> out += State(st.text + tok.text, Prev.OTHER, null, st.score)
        }
    }

    private fun tokenize(s: String): List<Tok> {
        val toks = ArrayList<Tok>()
        var i = 0
        while (i < s.length) {
            var matched: Tok? = null
            var len = minOf(rules.maxKeyLength, s.length - i)
            while (len > 0 && matched == null) {
                val sub = s.substring(i, i + len)
                matched = lookup(sub) ?: if (sub != sub.lowercase()) lookup(sub.lowercase()) else null
                if (matched == null) len--
            }
            if (matched == null) {
                matched = Tok.Literal(s.substring(i, i + 1)); len = 1
            }
            toks += matched
            i += len
        }
        return toks
    }

    private fun lookup(key: String): Tok? {
        rules.consonants[key]?.let { return Tok.Cons(key, it) }
        rules.vowels[key]?.let { return Tok.Vowel(it) }
        rules.marks[key]?.let { return Tok.Mark(it) }
        if (key == "y") return Tok.Y
        return null
    }
}
