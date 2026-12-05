package dev.ghostkeys.receiver

import android.app.Activity
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.text.InputType
import android.text.method.PasswordTransformationMethod
import android.view.Gravity
import android.view.ViewGroup
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import android.view.inputmethod.InputMethodManager

class MainActivity : Activity() {
    private val clock = Handler(Looper.getMainLooper())
    private lateinit var status: TextView
    private lateinit var transfer: TextView
    private lateinit var token: EditText
    private lateinit var arm: Button
    private val refresh = object : Runnable {
        override fun run() {
            status.text = "Network: ${if (ReceiverRuntime.connected()) "Connected" else "Disconnected"}  ·  Receiver: ${if (ReceiverRuntime.listening()) "Available" else "Unavailable"}\n${ReceiverRuntime.status()}"
            transfer.text = "Transferred: ${ReceiverRuntime.transfer()}"
            arm.text = if (ReceiverRuntime.armed()) "Disarm receiver" else "Arm receiver"
            arm.isEnabled = ReceiverRuntime.listening()
            clock.postDelayed(this, 1_000)
        }
    }

    private val Int.dp: Int get() = (this * resources.displayMetrics.density).toInt()
    private fun label(text: String, size: Float = 14f): TextView = TextView(this).apply {
        this.text = text
        textSize = size
        setPadding(0, 8.dp, 0, 8.dp)
    }
    private fun button(text: String, action: () -> Unit): Button = Button(this).apply {
        this.text = text
        setOnClickListener { action() }
    }
    private fun notify(message: String) = Toast.makeText(this, message, Toast.LENGTH_SHORT).show()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        ReceiverRuntime.initialize(this)
        val column = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(20.dp, 16.dp, 20.dp, 24.dp)
        }
        val scroll = ScrollView(this).apply { addView(column) }
        setContentView(scroll)
        column.addView(label("GhostKeys", 27f))
        column.addView(label("Receiver | v2.1.0", 15f))
        status = label("")
        column.addView(status)
        arm = button("Arm receiver") {
            try { if (ReceiverRuntime.armed()) ReceiverRuntime.disarm() else ReceiverRuntime.arm() }
            catch (error: Exception) { notify(error.message ?: "Could not change receiver state") }
        }
        column.addView(arm)
        column.addView(button("Disconnect sender") { ReceiverRuntime.disconnect(); notify("Sender disconnected") })
        transfer = label("")
        column.addView(transfer)
        column.addView(label("Private receiver token"))
        token = EditText(this).apply {
            setText(ReceiverRuntime.token())
            transformationMethod = PasswordTransformationMethod.getInstance()
            isSingleLine = true
            isFocusable = false
        }
        column.addView(token)
        val tokenButtons = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        tokenButtons.addView(button("Show") {
            token.transformationMethod = if (token.transformationMethod == null) PasswordTransformationMethod.getInstance() else null
        }, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        tokenButtons.addView(button("Copy") {
            (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("GhostKeys receiver token", ReceiverRuntime.token()))
            notify("Token copied")
        }, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        tokenButtons.addView(button("Refresh") {
            if (ReceiverRuntime.rotateToken(this)) {
                token.setText(ReceiverRuntime.token())
                notify("Token refreshed; reconnect the sender")
            } else notify("Token could not be saved")
        }, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        column.addView(tokenButtons)
        column.addView(label("Local receiver port"))
        val port = EditText(this).apply {
            inputType = InputType.TYPE_CLASS_NUMBER
            setText(ReceiverRuntime.port().toString())
        }
        column.addView(port)
        column.addView(button("Save port") {
            val parsed = port.text.toString().toIntOrNull()
            if (parsed != null && ReceiverRuntime.setPort(this, parsed)) notify("Port saved. Reselect GhostKeys keyboard to restart the listener.")
            else notify("Use port 1024–65535. Stop the keyboard before changing its port.")
        })
        column.addView(label("Enable GhostKeys in Android keyboard settings, select it as the active keyboard, then focus the destination text field. Install and configure a separate SSH server on this phone to forward to 127.0.0.1:${ReceiverRuntime.port()}."))
        column.addView(button("Enable keyboard") { startActivity(Intent(Settings.ACTION_INPUT_METHOD_SETTINGS)) })
        column.addView(button("Choose keyboard") {
            (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).showInputMethodPicker()
        })
    }

    override fun onResume() { super.onResume(); clock.post(refresh) }
    override fun onPause() { clock.removeCallbacks(refresh); super.onPause() }
}
