package dev.ghostkeys.receiver.ssh

import android.app.AlertDialog
import android.content.Context
import android.content.ClipData
import android.content.ClipboardManager
import android.text.InputType
import android.view.WindowManager
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import java.util.concurrent.Executors
import android.os.Handler
import android.os.Looper
import dev.ghostkeys.receiver.ReceiverDesign
import android.graphics.Color

/** A draft is committed only on Save. Blank password preserves the existing verifier. */
internal object SshSettingsDialog {
    fun show(context: Context, receiverPort: Int): AlertDialog {
        val saved = SshSettings.load(context)
        val density = context.resources.displayMetrics.density
        val content = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            val pad = (20 * density).toInt(); setPadding(pad, pad / 2, pad, pad / 2)
        }
        fun field(label: String, value: String = "", type: Int = InputType.TYPE_CLASS_TEXT): EditText {
            content.addView(TextView(context).apply { text = label; textSize = 12f; setTextColor(ReceiverDesign.muted); setPadding(0, (10 * density).toInt(), 0, (5 * density).toInt()) })
            return EditText(context).apply {
                setSingleLine(true); inputType = type; setText(value); isSaveEnabled = false
                textSize = 14f; setTextColor(ReceiverDesign.ink); minHeight = (48 * density).toInt()
                setPadding((12 * density).toInt(), (10 * density).toInt(), (12 * density).toInt(), (10 * density).toInt())
                background = ReceiverDesign.shape(context, Color.parseColor("#F7F9FC"), 6, ReceiverDesign.border)
                contentDescription = label
                content.addView(this)
            }
        }
        val username = field("SSH username", saved?.username ?: "ghostkeys", InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS)
        val port = field("SSH port", (saved?.port ?: 8022).toString(), InputType.TYPE_CLASS_NUMBER)
        val password = field(if (saved == null) "Set password (12–256 characters)" else "New password (blank keeps current)", type = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD)
        val confirm = field("Confirm new password", type = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD)
        content.addView(TextView(context).apply {
            text = "App-specific SSH login. Use your phone keyboard or paste to enter a password; then select GhostKeys again. No terminal, commands or file access. Only forwarding to GhostKeys Receiver Port: $receiverPort. Stop SSH before editing. Settings take effect only on Save."
            textSize = 12f; setTextColor(ReceiverDesign.muted); setPadding(0, (12 * density).toInt(), 0, 0)
        })
        val error = TextView(context).apply { setTextColor(android.graphics.Color.rgb(181, 58, 54)); textSize = 12f }
        content.addView(error)
        val dialog = AlertDialog.Builder(context).setTitle("SSH account").setView(android.widget.ScrollView(context).apply { addView(content) })
            .setNegativeButton("Cancel", null).setPositiveButton("Save", null).create()
        dialog.setOnShowListener {
            dialog.window?.addFlags(WindowManager.LayoutParams.FLAG_SECURE)
            dialog.window?.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
            dialog.window?.setBackgroundDrawable(ReceiverDesign.shape(context, Color.WHITE, 16))
            dialog.getButton(AlertDialog.BUTTON_NEGATIVE).setTextColor(ReceiverDesign.ink)
            val save = dialog.getButton(AlertDialog.BUTTON_POSITIVE)
            save.setTextColor(ReceiverDesign.teal)
            save.isEnabled = !SshStatus.active
            if (SshStatus.active) error.text = "Stop the SSH server before changing settings."
            save.setOnClickListener {
                val nextUser = username.text.toString().trim()
                val nextPort = port.text.toString().toIntOrNull()
                val chars = password.text.toString().toCharArray()
                val confirmation = confirm.text.toString().toCharArray()
                if (nextPort == null || !chars.contentEquals(confirmation)) {
                    chars.fill('\u0000'); confirmation.fill('\u0000')
                    error.text = if (nextPort == null) "Enter a valid SSH port" else "Passwords do not match"
                    return@setOnClickListener
                }
                confirmation.fill('\u0000')
                save.isEnabled = false
                dialog.setCancelable(false)
                dialog.getButton(AlertDialog.BUTTON_NEGATIVE).isEnabled = false
                listOf(username, port, password, confirm).forEach { it.isEnabled = false }
                val application = context.applicationContext
                val executor = Executors.newSingleThreadExecutor()
                executor.execute {
                    val result = runCatching { SshSettings.save(application, nextUser, nextPort, chars, receiverPort) }
                    chars.fill('\u0000')
                    Handler(Looper.getMainLooper()).post {
                        if (dialog.isShowing) {
                            if (result.isSuccess) { password.text.clear(); confirm.text.clear(); dialog.dismiss() }
                            else { error.text = result.exceptionOrNull()?.message ?: "SSH settings could not be saved"; save.isEnabled = !SshStatus.active
                                dialog.setCancelable(true)
                                dialog.getButton(AlertDialog.BUTTON_NEGATIVE).isEnabled = true
                                listOf(username, port, password, confirm).forEach { it.isEnabled = true }
                            }
                        }
                    }
                    executor.shutdown()
                }
            }
        }
        dialog.setOnDismissListener { password.text.clear(); confirm.text.clear() }
        dialog.show()
        return dialog
    }
}
