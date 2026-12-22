package com.example.chatga_lekha

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.provider.Settings
import android.view.inputmethod.InputMethodManager
import com.example.chatga_lekha.ime.ChatgaImeService
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel

/** Hosts the companion app; the "chatga/ime" channel lets the setup guide see the keyboard's state. */
class MainActivity : FlutterActivity() {

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "chatga/ime").setMethodCallHandler { call, result ->
            when (call.method) {
                "status" -> result.success(mapOf("enabled" to isEnabled(), "selected" to isSelected()))
                "openSettings" -> {
                    startActivity(Intent(Settings.ACTION_INPUT_METHOD_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                    result.success(null)
                }
                "showPicker" -> {
                    imm().showInputMethodPicker()
                    result.success(null)
                }
                else -> result.notImplemented()
            }
        }
    }

    private fun imm() = getSystemService(Context.INPUT_METHOD_SERVICE) as InputMethodManager

    private fun ourId(): String = ComponentName(this, ChatgaImeService::class.java).flattenToShortString()

    private fun isEnabled(): Boolean {
        val us = ComponentName(this, ChatgaImeService::class.java)
        return imm().enabledInputMethodList.any { it.component == us }
    }

    private fun isSelected(): Boolean {
        val current = Settings.Secure.getString(contentResolver, Settings.Secure.DEFAULT_INPUT_METHOD) ?: return false
        val us = ComponentName(this, ChatgaImeService::class.java)
        return ComponentName.unflattenFromString(current) == us || current == ourId()
    }
}
