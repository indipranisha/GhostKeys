package dev.ghostkeys.receiver

import android.app.Activity
import android.content.pm.PackageManager
import dev.ghostkeys.receiver.ssh.AndroidHostKey
import dev.ghostkeys.receiver.ssh.SshServerService
import dev.ghostkeys.receiver.ssh.SshSettings
import dev.ghostkeys.receiver.ssh.SshSettingsDialog
import dev.ghostkeys.receiver.ssh.SshStatus
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Intent
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.provider.Settings
import android.text.InputType
import android.view.Gravity
import android.view.ViewGroup
import android.view.inputmethod.InputMethodManager
import android.widget.Button
import android.widget.EditText
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast

class MainActivity : Activity() {
    private val clock = Handler(Looper.getMainLooper())
    private lateinit var networkTag: TextView
    private lateinit var receiverTag: TextView
    private lateinit var status: TextView
    private lateinit var transfer: TextView
    private lateinit var token: TextView
    private lateinit var arm: Button
    private lateinit var sshStatus: TextView
    private lateinit var sshSummary: TextView
    private var wifiAddress: String? = null
    private lateinit var sshStart: Button
    private lateinit var sshStop: Button
    private lateinit var sshSettings: Button
    private var pendingSshStart = false
    private var sshDialog: android.app.Dialog? = null
    private fun startSsh() {
        if (SshStatus.active) return
        if (SshSettings.load(this) == null) { notify("Set SSH username and password first"); return }
        val permissions = mutableListOf<String>()
        if (android.os.Build.VERSION.SDK_INT >= 33 && checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED)
            permissions.add(android.Manifest.permission.POST_NOTIFICATIONS)
        if (android.os.Build.VERSION.SDK_INT >= 37 && checkSelfPermission("android.permission.ACCESS_LOCAL_NETWORK") != PackageManager.PERMISSION_GRANTED)
            permissions.add("android.permission.ACCESS_LOCAL_NETWORK")
        if (permissions.isNotEmpty()) { pendingSshStart = true; requestPermissions(permissions.toTypedArray(), 8022); return }
        pendingSshStart = false
        try { startForegroundService(Intent(this, SshServerService::class.java).setAction(SshServerService.START)) }
        catch (_: Exception) { notify("Could not start SSH server. Open GhostKeys and check app permissions.") }
    }
    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == 8022 && pendingSshStart) {
            pendingSshStart = false
            if (grantResults.isNotEmpty() && grantResults.all { it == PackageManager.PERMISSION_GRANTED }) startSsh()
            else notify("Allow notifications and, on Android 17+, Local Network access before starting SSH.")
        }
    }
    private var tokenVisible = false
    private lateinit var aboutButton: Button
    private var update: ReceiverUpdates.Release? = null
    private var updateChecking = false
    private var lastUpdateCheck = -21_600_000L
    private fun checkUpdates(manual: Boolean = false) {
        val now = android.os.SystemClock.elapsedRealtime()
        if (updateChecking || (!manual && now - lastUpdateCheck < 21_600_000L)) return
        updateChecking = true; lastUpdateCheck = now
        kotlin.concurrent.thread(name = "ghostkeys-update-check", isDaemon = true) {
            val result = runCatching { ReceiverUpdates.check() }
            runOnUiThread {
                updateChecking = false
                if (!isDestroyed && !isFinishing) {
                    if (result.isSuccess) update = result.getOrNull()
                    else lastUpdateCheck = android.os.SystemClock.elapsedRealtime() - 21_540_000L
                    aboutButton.text = if (update != null) "About ●" else "About"
                    if (manual) notify(result.exceptionOrNull()?.message ?: update?.let { "Version ${it.version} is available" } ?: "Up to date")
                }
            }
        }
    }
    private fun openLink(url: String) {
        try { startActivity(Intent(Intent.ACTION_VIEW, android.net.Uri.parse(url))) }
        catch (_: android.content.ActivityNotFoundException) { notify("Install a browser to open this link") }
    }
    private val teal = Color.parseColor("#1A9E8F")
    private val ink = Color.parseColor("#253C3A")
    private val muted = Color.parseColor("#617571")
    private val page = Color.parseColor("#F0F4F3")
    private val green = Color.parseColor("#167451")
    private val red = Color.parseColor("#B53A36")
    private val gray = Color.parseColor("#737B80")
    private val refresh = object : Runnable {
        override fun run() {
            setTag(networkTag, "Network: ${if (ReceiverRuntime.connected()) "Connected" else "Disconnected"}", ReceiverRuntime.connected())
            val available = ReceiverRuntime.listening() && ReceiverRuntime.keyboardAvailable()
            setTag(receiverTag, "Receiver: ${if (available) { if (ReceiverRuntime.armed()) "Armed" else "Disarmed" } else "Unavailable"}", available && ReceiverRuntime.armed(), available)
            status.text = ReceiverRuntime.status()
            transfer.text = "${ReceiverRuntime.transfer()} acknowledged"
            arm.text = if (ReceiverRuntime.armed()) "Disarm receiver" else "Arm receiver"
            styleButton(arm, if (ReceiverRuntime.armed()) gray else teal)
            sshStatus.text = SshStatus.message
            val login = SshSettings.load(this@MainActivity)
            sshSummary.text = "Wi-Fi IP: ${wifiAddress ?: "check Wi-Fi settings"}\n" +
                (login?.let { "Username: ${it.username} · SSH Port: ${it.port}" } ?: "Set an SSH username and password in Settings")
            sshStart.isEnabled = !SshStatus.active
            sshStop.isEnabled = SshStatus.active
            sshSettings.isEnabled = !SshStatus.active
            clock.postDelayed(this, 1_000)
        }
    }

    private val Int.dp: Int get() = (this * resources.displayMetrics.density).toInt()
    private fun background(fill: Int, border: Int? = null, radius: Int = 12) = GradientDrawable().apply {
        setColor(fill)
        cornerRadius = radius.dp.toFloat()
        if (border != null) setStroke(1.dp, border)
    }
    private fun label(text: String, size: Float = 14f, color: Int = ink): TextView = TextView(this).apply {
        this.text = text
        textSize = size
        setTextColor(color)
        includeFontPadding = false
    }
    private fun button(text: String, fill: Int = teal, action: () -> Unit): Button = Button(this).apply {
        this.text = text
        setAllCaps(false)
        minHeight = 48.dp
        styleButton(this, fill)
        setOnClickListener { action() }
    }
    private fun styleButton(button: Button, fill: Int) {
        button.background = background(fill, radius = 8)
        button.setTextColor(Color.WHITE)
        button.textSize = 14f
        button.setTypeface(null, Typeface.BOLD)
    }
    private fun notify(message: String) = Toast.makeText(this, message, Toast.LENGTH_SHORT).show()
    private fun card(parent: LinearLayout): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL
        setPadding(14.dp, 14.dp, 14.dp, 14.dp)
        background = background(Color.WHITE, Color.parseColor("#E0E0E0"), 14)
        val margins = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
        margins.bottomMargin = 10.dp
        parent.addView(this, margins)
    }
    private fun row(parent: LinearLayout): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.HORIZONTAL
        parent.addView(this, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT))
    }
    private fun addWeighted(row: LinearLayout, view: android.view.View, left: Int = 0, right: Int = 0) {
        val params = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f)
        params.setMargins(left.dp, 0, right.dp, 0)
        row.addView(view, params)
    }
    private fun setTag(tag: TextView, text: String, active: Boolean, available: Boolean = true) {
        val foreground = if (!available) gray else if (active) green else red
        val fill = if (!available) Color.parseColor("#F5F5F5") else if (active) Color.parseColor("#EAF7F0") else Color.parseColor("#FFF1F0")
        tag.text = text
        tag.setTextColor(foreground)
        tag.background = background(fill, foreground, 20)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        ReceiverRuntime.initialize(this)
        window.setDecorFitsSystemWindows(false)
        window.statusBarColor = page
        window.navigationBarColor = page
        window.decorView.systemUiVisibility = android.view.View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or android.view.View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR
        val column = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(16.dp, 16.dp, 16.dp, 24.dp)
            setBackgroundColor(page)
        }
        setContentView(ScrollView(this).apply {
            setBackgroundColor(page)
            setOnApplyWindowInsetsListener { view, insets ->
                val safe = insets.getInsets(android.view.WindowInsets.Type.systemBars() or android.view.WindowInsets.Type.displayCutout() or android.view.WindowInsets.Type.ime())
                view.setPadding(safe.left, safe.top, safe.right, safe.bottom)
                insets
            }
            addView(column)
            requestApplyInsets()
        })

        val header = row(column)
        header.gravity = Gravity.CENTER_VERTICAL
        header.addView(ImageView(this).apply {
            setImageResource(R.drawable.ghostkeys_logo)
            scaleType = ImageView.ScaleType.FIT_CENTER
            contentDescription = "GhostKeys logo"
        }, LinearLayout.LayoutParams(54.dp, 54.dp))
        val heading = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(10.dp, 0, 0, 0) }
        heading.addView(label("GhostKeys", 24f, ink).apply { setTypeface(null, Typeface.BOLD) })
        heading.addView(label("Receiver${if (BuildConfig.IS_PREVIEW) " Preview" else ""} | v${BuildConfig.VERSION_NAME}", 12f, muted))
        header.addView(heading, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
        aboutButton = button("About") {
            val content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(24.dp, 16.dp, 24.dp, 16.dp) }
            content.addView(label("Version ${BuildConfig.VERSION_NAME}", 12f))
            content.addView(label("Sent text remotely. Effortlessly!", 12f))
            content.addView(label("Created with ❤️ by", 14f))
            content.addView(button(update?.let { "Download ${it.version}" } ?: "Check updates") {
                update?.let { openLink(it.url) } ?: checkUpdates(true)
            })
            content.addView(label("Updates open in your browser. Android verifies the package signature before installation.", 12f, muted))
            content.addView(button("Prateek Dubey") { openLink("http://prateekdubey.in") })
            android.app.AlertDialog.Builder(this).setTitle("GhostKeys").setView(content).setPositiveButton("Close", null).show()
        }
        header.addView(aboutButton)
        column.addView(label("", 1f), LinearLayout.LayoutParams(1, 10.dp))

        val stateCard = card(column)
        val chips = row(stateCard)
        networkTag = label("Network: Disconnected", 12f).apply { gravity = Gravity.CENTER; setPadding(8.dp, 10.dp, 8.dp, 10.dp) }
        receiverTag = label("Receiver: Unavailable", 12f).apply { gravity = Gravity.CENTER; setPadding(8.dp, 10.dp, 8.dp, 10.dp) }
        addWeighted(chips, networkTag, right = 4)
        addWeighted(chips, receiverTag, left = 4)
        status = label("", 12f, muted)
        stateCard.addView(status, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { topMargin = 10.dp })
        val actions = row(stateCard)
        arm = button("Arm receiver") {
            try { if (ReceiverRuntime.armed()) ReceiverRuntime.disarm() else ReceiverRuntime.arm() }
            catch (error: Exception) { notify(error.message ?: "Could not change receiver state") }
        }
        addWeighted(actions, arm, right = 4)
        addWeighted(actions, button("Disconnect", gray) { ReceiverRuntime.disconnect(); notify("Sender disconnected") }, left = 4)
        transfer = label("", 12f, muted)
        stateCard.addView(transfer, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { topMargin = 10.dp })

        val sshCard = card(column)
        sshCard.addView(label("Built-in SSH server", 14f).apply { setTypeface(null, Typeface.BOLD) })
        sshStatus = label(SshStatus.message, 12f, muted).apply { setPadding(0, 8.dp, 0, 8.dp) }
        sshCard.addView(sshStatus)
        sshSummary = label("", 12f, muted).apply { setTextIsSelectable(true); setPadding(0, 0, 0, 8.dp) }
        sshCard.addView(sshSummary)
        val sshActions = row(sshCard)
        sshSettings = button("Settings", gray) {
            if (sshDialog?.isShowing != true) {
                // Dialog helper owns password drafts; no password is loaded into the UI.
                sshDialog = SshSettingsDialog.show(this, ReceiverRuntime.port())
            }
        }
        sshStart = button("Start SSH", teal) { startSsh() }
        sshStop = button("Stop SSH", gray) { stopService(Intent(this, SshServerService::class.java)) }
        addWeighted(sshActions, sshSettings, right = 3)
        addWeighted(sshActions, sshStart, left = 3, right = 3)
        addWeighted(sshActions, sshStop, left = 3)
        sshCard.addView(button("Copy host-key fingerprint", gray) {
            kotlin.concurrent.thread(name = "ghostkeys-host-key", isDaemon = true) {
                val result = runCatching { AndroidHostKey.fingerprint(this) }
                runOnUiThread {
                    if (!isDestroyed && !isFinishing) result.fold({ fingerprint ->
                        (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("GhostKeys SSH host fingerprint", fingerprint))
                        notify("Host-key fingerprint copied")
                    }, { notify("Could not access the SSH host key") })
                }
            }
        })
        sshCard.addView(label("No Termux needed. Set an SSH login, start the server, then enter this phone’s Wi-Fi IP and SSH port in your sender. Verify its host key; keep the receiver token separate. A persistent notification lets you stop SSH.", 12f, muted).apply { setPadding(0, 8.dp, 0, 0) })

        val tokenCard = card(column)
        tokenCard.addView(label("Receiver token · share privately", 14f).apply { setTypeface(null, Typeface.BOLD) })
        token = label("••••••••••••••••••••••••••••••••", 16f, ink).apply {
            contentDescription = "Receiver token hidden"
            setPadding(0, 12.dp, 0, 10.dp)
        }
        tokenCard.addView(token)
        val tokenButtons = row(tokenCard)
        addWeighted(tokenButtons, button("Show", gray) {
            tokenVisible = !tokenVisible
            token.text = if (tokenVisible) ReceiverRuntime.token() else "••••••••••••••••••••••••••••••••"
            token.contentDescription = if (tokenVisible) "Receiver token visible" else "Receiver token hidden"
        }, right = 3)
        addWeighted(tokenButtons, button("Copy", teal) {
            (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("GhostKeys receiver token", ReceiverRuntime.token()))
            notify("Token copied")
        }, left = 3, right = 3)
        addWeighted(tokenButtons, button("Refresh", gray) {
            if (ReceiverRuntime.rotateToken(this)) {
                tokenVisible = false
                token.text = "••••••••••••••••••••••••••••••••"
                token.contentDescription = "Receiver token hidden"
                notify("Token refreshed; reconnect the sender")
            } else notify("Token could not be saved")
        }, left = 3)

        val settingsCard = card(column)
        settingsCard.addView(label("Local receiver port", 14f).apply { setTypeface(null, Typeface.BOLD) })
        val port = EditText(this).apply {
            inputType = InputType.TYPE_CLASS_NUMBER
            setText(ReceiverRuntime.port().toString())
            textSize = 15f
            setSingleLine(true)
        }
        settingsCard.addView(port)
        settingsCard.addView(button("Save port") {
            val parsed = port.text.toString().toIntOrNull()
            if (parsed != null && ReceiverRuntime.setPort(this, parsed)) notify("Port saved. Reselect the keyboard to restart the listener.")
            else notify("Use port 1024–65535. Stop the keyboard before changing its port.")
        })

        val guideCard = card(column)
        guideCard.addView(label("Set up keyboard", 14f).apply { setTypeface(null, Typeface.BOLD) })
        guideCard.addView(label("Enable GhostKeys, choose it as the active keyboard, then focus a text field. The built-in SSH server forwards only to GhostKeys on 127.0.0.1:${ReceiverRuntime.port()}.", 12f, muted).apply { setPadding(0, 8.dp, 0, 10.dp) })
        val setup = row(guideCard)
        addWeighted(setup, button("Enable", gray) { startActivity(Intent(Settings.ACTION_INPUT_METHOD_SETTINGS)) }, right = 4)
        addWeighted(setup, button("Choose", teal) { (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).showInputMethodPicker() }, left = 4)
    }

    override fun onResume() {
        super.onResume(); clock.post(refresh); checkUpdates()
        kotlin.concurrent.thread(name = "ghostkeys-local-address", isDaemon = true) {
            val address = runCatching { dev.ghostkeys.receiver.ssh.LocalAddress.wifi(applicationContext) }.getOrNull()
            runOnUiThread { if (!isDestroyed) wifiAddress = address }
        }
    }
    override fun onPause() {
        clock.removeCallbacks(refresh)
        tokenVisible = false
        if (::token.isInitialized) {
            token.text = "••••••••••••••••••••••••••••••••"
            token.contentDescription = "Receiver token hidden"
        }
        super.onPause()
    }
}
