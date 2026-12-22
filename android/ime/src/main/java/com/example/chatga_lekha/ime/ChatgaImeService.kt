package com.example.chatga_lekha.ime

import android.content.Context
import android.inputmethodservice.InputMethodService
import android.os.SystemClock
import android.text.InputType
import android.util.Log
import android.view.KeyEvent
import android.view.View
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputMethodManager
import com.example.chatga_lekha.ime.engine.BanglaText
import com.example.chatga_lekha.ime.engine.Lexicon
import com.example.chatga_lekha.ime.engine.RomanEngine
import com.example.chatga_lekha.ime.engine.RomanRules
import com.example.chatga_lekha.ime.keyboard.Key
import com.example.chatga_lekha.ime.keyboard.KeyboardLayout
import com.example.chatga_lekha.ime.keyboard.KeyboardView
import com.example.chatga_lekha.ime.keyboard.KeyboardView.Shift
import com.example.chatga_lekha.ime.keyboard.Layouts
import com.example.chatga_lekha.ime.keyboard.Special

/**
 * Chittagonian keyboard (Phase 1 skeleton).
 *
 * Privacy (AGENT_PLAN §5): nothing typed leaves the device — this module makes no
 * network calls and the app ships without the INTERNET permission. In password
 * fields the keyboard types plain Latin with no candidates and no learning.
 */
class ChatgaImeService : InputMethodService(), KeyboardView.Listener {

    enum class Mode { ROMAN, BANGLA, ENGLISH }
    private enum class Page { LETTERS, SYMBOLS, SYMBOLS2 }

    private var view: KeyboardView? = null
    private var engine: RomanEngine? = null

    private var mode = Mode.ROMAN
    /** Mode forced by the field (password, email, URL, number); not saved. */
    private var forcedMode: Mode? = null
    private var page = Page.LETTERS
    private var shift = Shift.OFF
    private var lastShiftTap = 0L

    private var passwordField = false
    private var numericField = false
    /** Kept for Phase 2 (personal learning); false in password fields or when the app asks. */
    var personalizedLearningAllowed = true
        private set

    private val buffer = StringBuilder()
    private var cands: List<String> = emptyList()

    private val effectiveMode get() = forcedMode ?: mode

    override fun onCreate() {
        super.onCreate()
        mode = prefs().getString(PREF_MODE, null)?.let { runCatching { Mode.valueOf(it) }.getOrNull() } ?: Mode.ROMAN
        engine = try {
            val rules = RomanRules.parse(assets.open("roman_rules.json").bufferedReader().use { it.readText() })
            val lex = Lexicon.parse(assets.open("lexicon_seed.json").bufferedReader().use { it.readText() })
            RomanEngine(rules, lex)
        } catch (e: Exception) {
            Log.e(TAG, "roman engine failed to load; roman mode will type raw letters", e)
            null
        }
    }

    override fun onCreateInputView(): View = KeyboardView(this).also {
        it.listener = this
        view = it
    }

    override fun onEvaluateFullscreenMode(): Boolean = false

    override fun onStartInputView(info: EditorInfo, restarting: Boolean) {
        super.onStartInputView(info, restarting)
        resetComposing()
        passwordField = isPasswordField(info)
        val cls = info.inputType and InputType.TYPE_MASK_CLASS
        val variation = info.inputType and InputType.TYPE_MASK_VARIATION
        numericField = cls == InputType.TYPE_CLASS_NUMBER || cls == InputType.TYPE_CLASS_PHONE ||
            cls == InputType.TYPE_CLASS_DATETIME
        val latinField = cls == InputType.TYPE_CLASS_TEXT && variation in LATIN_VARIATIONS
        forcedMode = if (passwordField || latinField || numericField) Mode.ENGLISH else null
        personalizedLearningAllowed = !passwordField &&
            (info.imeOptions and EditorInfo.IME_FLAG_NO_PERSONALIZED_LEARNING) == 0
        page = if (numericField) Page.SYMBOLS else Page.LETTERS
        shift = Shift.OFF
        render()
    }

    override fun onFinishInputView(finishingInput: Boolean) {
        super.onFinishInputView(finishingInput)
        if (buffer.isNotEmpty()) currentInputConnection?.finishComposingText()
        buffer.clear(); cands = emptyList()
    }

    override fun onUpdateSelection(
        oldSelStart: Int, oldSelEnd: Int, newSelStart: Int, newSelEnd: Int,
        candidatesStart: Int, candidatesEnd: Int,
    ) {
        super.onUpdateSelection(oldSelStart, oldSelEnd, newSelStart, newSelEnd, candidatesStart, candidatesEnd)
        // The user moved the cursor away from the word being composed: keep the text, drop the buffer.
        if (buffer.isNotEmpty() && (candidatesStart < 0 || newSelStart != candidatesEnd || newSelEnd != candidatesEnd)) {
            buffer.clear(); cands = emptyList()
            currentInputConnection?.finishComposingText()
            view?.candidates = emptyList()
        }
    }

    // ---------- KeyboardView.Listener ----------

    override fun onKey(key: Key) {
        when (key.special) {
            Special.SHIFT -> onShift()
            Special.BACKSPACE -> onBackspace()
            Special.ENTER -> { commitComposing(); onEnter() }
            Special.SPACE -> { commitComposing(); currentInputConnection?.commitText(" ", 1) }
            Special.MODE -> onModeKey()
            Special.SYMBOLS -> { commitComposing(); page = Page.SYMBOLS; render() }
            Special.SYMBOLS2 -> { page = Page.SYMBOLS2; render() }
            Special.LETTERS -> { page = Page.LETTERS; render() }
            Special.NONE -> onChar(key.output)
        }
    }

    override fun onText(text: String) = onChar(text)

    override fun onCandidate(index: Int) {
        if (index !in cands.indices) return
        commitComposing(index)
        currentInputConnection?.commitText(" ", 1)
    }

    override fun onSpaceLongPress() {
        (getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager).showInputMethodPicker()
    }

    // ---------- typing ----------

    private fun onChar(s: String) {
        val ic = currentInputConnection ?: return
        val isLetter = s.length == 1 && (s[0] in 'a'..'z' || s[0] in 'A'..'Z')
        when {
            page != Page.LETTERS -> { commitComposing(); ic.commitText(s, 1) }
            effectiveMode == Mode.ROMAN && engine != null && (isLetter || (s == "^" && buffer.isNotEmpty())) -> {
                buffer.append(if (shift != Shift.OFF) s.uppercase() else s)
                consumeShiftOnce()
                refreshComposing()
            }
            effectiveMode == Mode.BANGLA -> {
                ic.commitText(BanglaText.resolveDirect(s, ic.getTextBeforeCursor(1, 0)), 1)
                consumeShiftOnce()
            }
            else -> {
                commitComposing()
                ic.commitText(if (isLetter && shift != Shift.OFF) s.uppercase() else s, 1)
                if (isLetter) consumeShiftOnce()
            }
        }
    }

    private fun onBackspace() {
        val ic = currentInputConnection ?: return
        if (buffer.isNotEmpty()) {
            buffer.deleteCharAt(buffer.length - 1)
            refreshComposing()
        } else {
            sendDownUpKeyEvents(KeyEvent.KEYCODE_DEL)
        }
    }

    private fun onEnter() {
        val ic = currentInputConnection ?: return
        val ei = currentInputEditorInfo
        val action = ei.imeOptions and EditorInfo.IME_MASK_ACTION
        if ((ei.imeOptions and EditorInfo.IME_FLAG_NO_ENTER_ACTION) != 0 ||
            action == EditorInfo.IME_ACTION_NONE || action == EditorInfo.IME_ACTION_UNSPECIFIED
        ) sendDownUpKeyEvents(KeyEvent.KEYCODE_ENTER) else ic.performEditorAction(action)
    }

    private fun onShift() {
        val now = SystemClock.uptimeMillis()
        shift = when {
            shift == Shift.OFF -> Shift.ONCE
            shift == Shift.ONCE && now - lastShiftTap < 350 -> Shift.LOCK
            else -> Shift.OFF
        }
        lastShiftTap = now
        render()
    }

    private fun consumeShiftOnce() {
        if (shift == Shift.ONCE) { shift = Shift.OFF; render() }
    }

    private fun onModeKey() {
        commitComposing()
        if (forcedMode != null) return // password / email / number field: stay on the forced layout
        mode = when (mode) { Mode.ROMAN -> Mode.BANGLA; Mode.BANGLA -> Mode.ENGLISH; Mode.ENGLISH -> Mode.ROMAN }
        prefs().edit().putString(PREF_MODE, mode.name).apply()
        page = Page.LETTERS; shift = Shift.OFF
        render()
    }

    // ---------- composing ----------

    private fun refreshComposing() {
        val ic = currentInputConnection ?: return
        if (buffer.isEmpty()) { resetComposing(); return }
        val raw = buffer.toString()
        val bn = engine?.candidates(raw, 4).orEmpty()
        cands = (bn + raw).distinct()
        ic.setComposingText(cands[0], 1)
        view?.candidates = cands
    }

    private fun commitComposing(index: Int = 0) {
        if (buffer.isEmpty()) return
        currentInputConnection?.commitText(cands.getOrElse(index) { buffer.toString() }, 1)
        buffer.clear(); cands = emptyList()
        view?.candidates = emptyList()
    }

    private fun resetComposing() {
        if (buffer.isNotEmpty()) {
            currentInputConnection?.setComposingText("", 1)
            currentInputConnection?.finishComposingText()
        }
        buffer.clear(); cands = emptyList()
        view?.candidates = emptyList()
    }

    // ---------- rendering ----------

    private fun render() {
        val v = view ?: return
        val m = effectiveMode
        val bnDigits = m != Mode.ENGLISH
        v.layout = currentLayout(m, bnDigits)
        v.shift = shift
        v.spaceLabel = when {
            passwordField -> "English · পাসওয়ার্ড"
            m == Mode.ROMAN -> "চাটগাঁইয়া · রোমান"
            m == Mode.BANGLA -> "চাটগাঁইয়া · বাংলা"
            else -> "English"
        }
        v.stripHint = if (passwordField) "🔒 পাসওয়ার্ড — সাজেশন ও শেখা বন্ধ" else ""
        v.candidates = if (passwordField) emptyList() else cands
        v.enterLabel = enterLabel(currentInputEditorInfo)
    }

    private fun currentLayout(m: Mode, bnDigits: Boolean): KeyboardLayout = when (page) {
        Page.SYMBOLS -> Layouts.symbols(bnDigits && !numericField)
        Page.SYMBOLS2 -> Layouts.SYMBOLS2
        Page.LETTERS -> when (m) {
            Mode.ROMAN -> Layouts.qwerty(true)
            Mode.ENGLISH -> Layouts.qwerty(false)
            Mode.BANGLA -> if (shift != Shift.OFF) Layouts.BANGLA_SHIFT else Layouts.BANGLA
        }
    }

    private fun enterLabel(ei: EditorInfo?): String {
        if (ei == null || (ei.imeOptions and EditorInfo.IME_FLAG_NO_ENTER_ACTION) != 0) return "⏎"
        return when (ei.imeOptions and EditorInfo.IME_MASK_ACTION) {
            EditorInfo.IME_ACTION_GO -> "➜"
            EditorInfo.IME_ACTION_SEARCH -> "🔍"
            EditorInfo.IME_ACTION_SEND -> "➤"
            EditorInfo.IME_ACTION_NEXT -> "⇥"
            EditorInfo.IME_ACTION_DONE -> "✓"
            EditorInfo.IME_ACTION_PREVIOUS -> "⇤"
            else -> "⏎"
        }
    }

    private fun prefs() = getSharedPreferences("chatga_ime", Context.MODE_PRIVATE)

    companion object {
        private const val TAG = "ChatgaIme"
        private const val PREF_MODE = "last_mode"

        private val LATIN_VARIATIONS = setOf(
            InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS,
            InputType.TYPE_TEXT_VARIATION_WEB_EMAIL_ADDRESS,
            InputType.TYPE_TEXT_VARIATION_URI,
        )

        fun isPasswordField(info: EditorInfo): Boolean {
            val cls = info.inputType and InputType.TYPE_MASK_CLASS
            val v = info.inputType and InputType.TYPE_MASK_VARIATION
            return (cls == InputType.TYPE_CLASS_TEXT && (
                v == InputType.TYPE_TEXT_VARIATION_PASSWORD ||
                    v == InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD ||
                    v == InputType.TYPE_TEXT_VARIATION_WEB_PASSWORD
                )) || (cls == InputType.TYPE_CLASS_NUMBER && v == InputType.TYPE_NUMBER_VARIATION_PASSWORD)
        }
    }
}
