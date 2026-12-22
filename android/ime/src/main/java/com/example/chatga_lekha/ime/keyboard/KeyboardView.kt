package com.example.chatga_lekha.ime.keyboard

import android.annotation.SuppressLint
import android.content.Context
import android.content.res.Configuration
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.text.TextPaint
import android.text.TextUtils
import android.util.TypedValue
import android.view.HapticFeedbackConstants
import android.view.MotionEvent
import android.view.View
import android.view.WindowInsets

/**
 * One self-drawn view: a candidate strip on top and the key grid below.
 * Views + Canvas (no Compose, no deprecated android.inputmethodservice.KeyboardView)
 * to keep the IME light.
 */
class KeyboardView(context: Context) : View(context) {

    interface Listener {
        fun onKey(key: Key)
        fun onText(text: String)
        fun onCandidate(index: Int)
        fun onSpaceLongPress()
    }

    enum class Shift { OFF, ONCE, LOCK }

    var listener: Listener? = null

    var layout: KeyboardLayout = Layouts.qwerty(true)
        set(value) { field = value; dismissPopup(); requestLayout(); computeKeys(); invalidate() }
    var shift: Shift = Shift.OFF
        set(value) { field = value; invalidate() }
    var candidates: List<String> = emptyList()
        set(value) { field = value; invalidate() }
    var stripHint: String = ""
        set(value) { field = value; invalidate() }
    var enterLabel: String = "⏎"
        set(value) { field = value; invalidate() }
    var spaceLabel: String = ""
        set(value) { field = value; invalidate() }

    private fun dp(v: Float) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, resources.displayMetrics)
    private fun sp(v: Float) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_SP, v, resources.displayMetrics)

    private val stripH = dp(44f)
    private val rowH = dp(54f)
    private val pad = dp(4f)
    private val gap = dp(3f)
    private val radius = dp(6f)
    private var bottomInset = 0

    private val night = (resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK) ==
        Configuration.UI_MODE_NIGHT_YES
    private val cBg = if (night) Color.rgb(0x1F, 0x21, 0x24) else Color.rgb(0xE8, 0xEA, 0xED)
    private val cKey = if (night) Color.rgb(0x3C, 0x40, 0x43) else Color.WHITE
    private val cSpecial = if (night) Color.rgb(0x2A, 0x2D, 0x30) else Color.rgb(0xC8, 0xCC, 0xD1)
    private val cPressed = if (night) Color.rgb(0x5F, 0x63, 0x68) else Color.rgb(0xBD, 0xC1, 0xC6)
    private val cAccent = Color.rgb(0x00, 0x7A, 0x5E)
    private val cText = if (night) Color.rgb(0xE8, 0xEA, 0xED) else Color.rgb(0x20, 0x21, 0x24)
    private val cHint = if (night) Color.rgb(0x9A, 0xA0, 0xA6) else Color.rgb(0x5F, 0x63, 0x68)

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG)
    private val text = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.CENTER; color = cText }
    private val small = TextPaint(Paint.ANTI_ALIAS_FLAG).apply { textAlign = Paint.Align.RIGHT; color = cHint; textSize = sp(10f) }

    private data class KeyRect(val key: Key, val rect: RectF)
    private var keys: List<KeyRect> = emptyList()
    private var candRects: List<RectF> = emptyList()

    // Touch state (one active key; a second finger commits the first key).
    private var activeId = -1
    private var activeKey: KeyRect? = null
    private var activeCand = -1
    private var longPressFired = false
    private var popup: List<String> = emptyList()
    private var popupRect: RectF? = null
    private var popupSel = 0

    private val handler = Handler(Looper.getMainLooper())
    private val longPressRunnable = Runnable { onLongPress() }
    private val repeatRunnable = object : Runnable {
        override fun run() {
            activeKey?.let { if (it.key.special == Special.BACKSPACE) { listener?.onKey(it.key); handler.postDelayed(this, 50) } }
        }
    }

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        val w = MeasureSpec.getSize(widthMeasureSpec)
        val h = stripH + pad * 2 + rowH * layout.rows.size + bottomInset
        setMeasuredDimension(w, h.toInt())
    }

    override fun onSizeChanged(w: Int, h: Int, oldw: Int, oldh: Int) = computeKeys()

    override fun onApplyWindowInsets(insets: WindowInsets): WindowInsets {
        val b = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R)
            insets.getInsets(WindowInsets.Type.navigationBars()).bottom
        else @Suppress("DEPRECATION") insets.systemWindowInsetBottom
        if (b != bottomInset) { bottomInset = b; requestLayout() }
        return insets
    }

    private fun computeKeys() {
        val w = width.toFloat()
        if (w <= 0f) return
        val maxUnits = maxOf(10f, layout.rows.maxOf { r -> r.sumOf { it.width.toDouble() }.toFloat() })
        val unit = (w - pad * 2) / maxUnits
        val out = ArrayList<KeyRect>()
        layout.rows.forEachIndexed { ri, row ->
            val rowUnits = row.sumOf { it.width.toDouble() }.toFloat()
            var x = pad + (maxUnits - rowUnits) * unit / 2
            val top = stripH + pad + ri * rowH
            for (key in row) {
                val kw = key.width * unit
                out += KeyRect(key, RectF(x + gap, top + gap, x + kw - gap, top + rowH - gap))
                x += kw
            }
        }
        keys = out
    }

    // ---------- drawing ----------

    override fun onDraw(canvas: Canvas) {
        canvas.drawColor(cBg)
        drawStrip(canvas)
        for (kr in keys) drawKey(canvas, kr)
        drawPopup(canvas)
    }

    private fun drawStrip(canvas: Canvas) {
        val w = width.toFloat()
        val rects = ArrayList<RectF>()
        if (candidates.isEmpty()) {
            if (stripHint.isNotEmpty()) {
                text.textSize = sp(14f); text.color = cHint
                canvas.drawText(stripHint, w / 2, stripH / 2 - (text.descent() + text.ascent()) / 2, text)
            }
        } else {
            val n = candidates.size
            val cw = w / n
            for (i in 0 until n) {
                val r = RectF(i * cw, 0f, (i + 1) * cw, stripH)
                rects += r
                if (i == activeCand) { fill.color = cPressed; canvas.drawRect(r, fill) }
                text.textSize = sp(if (i == 0) 19f else 17f)
                text.color = if (i == 0) cAccent else cText
                text.isFakeBoldText = i == 0
                val label = TextUtils.ellipsize(candidates[i], text, cw - dp(8f), TextUtils.TruncateAt.END).toString()
                canvas.drawText(label, r.centerX(), r.centerY() - (text.descent() + text.ascent()) / 2, text)
                text.isFakeBoldText = false
                if (i > 0) { fill.color = cHint; canvas.drawRect(r.left, dp(10f), r.left + dp(1f), stripH - dp(10f), fill) }
            }
        }
        candRects = rects
        text.color = cText
    }

    private fun labelFor(key: Key): String = when (key.special) {
        Special.ENTER -> enterLabel
        Special.SPACE -> spaceLabel
        Special.SHIFT -> if (shift == Shift.LOCK) "⇪" else "⇧"
        else -> if (shift != Shift.OFF && key.label.length == 1 && key.label[0] in 'a'..'z') key.label.uppercase() else key.label
    }

    private fun drawKey(canvas: Canvas, kr: KeyRect) {
        val key = kr.key
        val pressed = activeKey === kr
        fill.color = when {
            pressed -> cPressed
            key.special == Special.ENTER -> cAccent
            key.special == Special.SHIFT && shift != Shift.OFF -> cPressed
            key.special != Special.NONE && key.special != Special.SPACE -> cSpecial
            else -> cKey
        }
        canvas.drawRoundRect(kr.rect, radius, radius, fill)
        val label = labelFor(key)
        text.color = if (key.special == Special.ENTER && !pressed) Color.WHITE else if (key.special == Special.SPACE) cHint else cText
        text.textSize = when {
            key.special == Special.SPACE -> sp(13f)
            key.special != Special.NONE && label.length > 2 -> sp(14f)
            label.length > 2 -> sp(18f)
            else -> sp(21f)
        }
        canvas.drawText(label, kr.rect.centerX(), kr.rect.centerY() - (text.descent() + text.ascent()) / 2, text)
        if (key.longPress.isNotEmpty() && key.special == Special.NONE) {
            canvas.drawText(key.longPress[0], kr.rect.right - dp(4f), kr.rect.top + dp(12f), small)
        }
        text.color = cText
    }

    private fun drawPopup(canvas: Canvas) {
        val r = popupRect ?: return
        fill.color = cSpecial
        canvas.drawRoundRect(r, radius, radius, fill)
        val cw = r.width() / popup.size
        popup.forEachIndexed { i, s ->
            val cell = RectF(r.left + i * cw, r.top, r.left + (i + 1) * cw, r.bottom)
            if (i == popupSel) { fill.color = cAccent; canvas.drawRoundRect(cell, radius, radius, fill) }
            text.color = if (i == popupSel) Color.WHITE else cText
            text.textSize = sp(21f)
            canvas.drawText(s, cell.centerX(), cell.centerY() - (text.descent() + text.ascent()) / 2, text)
        }
        text.color = cText
    }

    // ---------- touch ----------

    private fun keyAt(x: Float, y: Float): KeyRect? {
        keys.firstOrNull { it.rect.contains(x, y) }?.let { return it }
        // Gaps between keys: nearest key in the same row band.
        return keys.filter { y >= it.rect.top - gap && y <= it.rect.bottom + gap }
            .minByOrNull { kotlin.math.abs(it.rect.centerX() - x) }
    }

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> {
                val i = e.actionIndex
                val x = e.getX(i); val y = e.getY(i)
                if (popup.isNotEmpty()) return true // finish the long-press choice first
                if (activeKey != null) releaseActive(commit = true)
                if (y < stripH) {
                    activeCand = candRects.indexOfFirst { it.contains(x, y) }
                    activeId = e.getPointerId(i)
                    invalidate(); return true
                }
                val kr = keyAt(x, y) ?: return true
                activeId = e.getPointerId(i)
                activeKey = kr
                longPressFired = false
                performHapticFeedback(HapticFeedbackConstants.KEYBOARD_TAP)
                if (kr.key.special == Special.BACKSPACE) {
                    listener?.onKey(kr.key)
                    handler.postDelayed(repeatRunnable, 400)
                } else if (kr.key.longPress.isNotEmpty() || kr.key.special == Special.SPACE) {
                    handler.postDelayed(longPressRunnable, 350)
                }
                invalidate()
            }
            MotionEvent.ACTION_MOVE -> {
                val i = e.findPointerIndex(activeId)
                if (i < 0) return true
                val x = e.getX(i); val y = e.getY(i)
                val pr = popupRect
                if (pr != null) {
                    val cw = pr.width() / popup.size
                    popupSel = ((x - pr.left) / cw).toInt().coerceIn(0, popup.size - 1)
                    invalidate()
                } else if (activeKey != null && activeKey?.key?.special != Special.BACKSPACE) {
                    val kr = keyAt(x, y)
                    if (kr != null && kr !== activeKey) {
                        handler.removeCallbacks(longPressRunnable)
                        activeKey = kr
                        if (kr.key.longPress.isNotEmpty()) handler.postDelayed(longPressRunnable, 350)
                        invalidate()
                    }
                }
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP -> {
                if (e.getPointerId(e.actionIndex) != activeId) return true
                if (activeCand >= 0) {
                    val x = e.getX(e.actionIndex); val y = e.getY(e.actionIndex)
                    if (candRects.getOrNull(activeCand)?.contains(x, y) == true) listener?.onCandidate(activeCand)
                    activeCand = -1; activeId = -1; invalidate(); return true
                }
                releaseActive(commit = true)
            }
            MotionEvent.ACTION_CANCEL -> { activeCand = -1; releaseActive(commit = false) }
        }
        return true
    }

    private fun releaseActive(commit: Boolean) {
        handler.removeCallbacks(longPressRunnable)
        handler.removeCallbacks(repeatRunnable)
        val kr = activeKey
        if (commit && kr != null) {
            when {
                popup.isNotEmpty() -> listener?.onText(popup[popupSel])
                kr.key.special == Special.BACKSPACE -> Unit // already sent on down
                longPressFired -> Unit // space long-press opened the picker
                else -> listener?.onKey(kr.key)
            }
        }
        activeKey = null; activeId = -1; longPressFired = false
        dismissPopup()
        invalidate()
    }

    private fun onLongPress() {
        val kr = activeKey ?: return
        longPressFired = true
        if (kr.key.special == Special.SPACE) { listener?.onSpaceLongPress(); return }
        popup = kr.key.longPress
        val cw = kr.rect.width().coerceAtLeast(dp(36f))
        val pw = cw * popup.size
        var left = kr.rect.centerX() - cw / 2
        if (left + pw > width - pad) left = width - pad - pw
        if (left < pad) left = pad
        val top = (kr.rect.top - rowH).coerceAtLeast(0f)
        popupRect = RectF(left, top, left + pw, top + rowH - gap)
        popupSel = 0
        performHapticFeedback(HapticFeedbackConstants.LONG_PRESS)
        invalidate()
    }

    private fun dismissPopup() { popup = emptyList(); popupRect = null }
}
