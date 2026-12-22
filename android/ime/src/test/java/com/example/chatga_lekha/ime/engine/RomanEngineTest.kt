package com.example.chatga_lekha.ime.engine

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.BeforeClass
import org.junit.Test

class RomanEngineTest {

    companion object {
        private lateinit var engine: RomanEngine

        private fun res(name: String): String =
            RomanEngineTest::class.java.classLoader!!.getResource(name)!!.readText()

        @BeforeClass @JvmStatic
        fun load() {
            engine = RomanEngine(RomanRules.parse(res("roman_rules.json")), Lexicon.parse(res("lexicon_seed.json")))
        }

        /** Printed so the report can show real candidate rows. */
        private fun row(input: String): List<String> =
            engine.candidates(input, 5).also { println("CANDIDATES $input -> ${it.joinToString(" | ")}") }
    }

    @Test fun batGivesBhatFirst() {
        // Md 2026-12-21: "bat" and "bhat" both give ভাত as the top candidate, alternatives after it.
        val c = row("bat")
        assertEquals("ভাত", c[0])
        assertTrue("alternative বাত should also be offered", "বাত" in c)
    }

    @Test fun bhatGivesBhatFirst() = assertEquals("ভাত", row("bhat")[0])

    @Test fun dictionaryRomanForms() {
        assertEquals("হাইয়্যুনে", row("haiyyune")[0])
        assertEquals("আঁই", row("ai")[0])
        assertEquals("অনে", row("one")[0])
        assertEquals("খইলজা", row("khoilja")[0])
        assertEquals("খইলজা", row("koilja")[0])
    }

    @Test fun pronounsOrderedByFrequency() {
        // "tui" is the roman of both তুই (freq 100) and তুঁই (freq 90).
        val c = row("tui")
        assertEquals("তুই", c[0]); assertEquals("তুঁই", c[1])
        val toi = row("toi")
        assertEquals("তুঁই", toi[0]); assertEquals("তোই", toi[1]) // Md's own spoken form, approved variant
    }

    @Test fun variantComesAfterCanonical() {
        // হাইয়ুনে is an approved variant of হাইয়্যুনে: the canonical form must rank above it.
        val c = row("haiyune")
        val canon = c.indexOf("হাইয়্যুনে"); val variant = c.indexOf("হাইয়ুনে")
        assertTrue(canon >= 0); assertTrue(variant < 0 || canon < variant)
    }

    @Test fun rulesWithoutDictionary() {
        assertEquals("আমি", row("ami")[0])
        assertEquals("বাংলা", row("bangla")[0])
        assertTrue("কথা" in row("kotha"))
        assertTrue("সাম্পান" in row("sampan"))
        assertEquals("চাটগাঁ", row("chaTga^")[0])
    }

    @Test fun outputIsNfc() {
        for (w in listOf("haiyyune", "bari", "paRa", "ai")) for (c in row(w)) {
            assertEquals(c, java.text.Normalizer.normalize(c, java.text.Normalizer.Form.NFC))
        }
    }

    @Test fun noEmptyOrLatinCandidatesFromEngine() {
        val c = row("dhonnobad")
        assertFalse(c.any { it.isEmpty() || it.any { ch -> ch in 'a'..'z' } })
    }

    @Test fun smartKar() {
        assertEquals("আ", BanglaText.resolveDirect("া", ""))
        assertEquals("আ", BanglaText.resolveDirect("া", "তুই "))
        assertEquals("া", BanglaText.resolveDirect("া", "ক"))
        assertEquals("ি", BanglaText.resolveDirect("ি", "য়"))
        assertEquals("ক", BanglaText.resolveDirect("ক", ""))
    }
}
