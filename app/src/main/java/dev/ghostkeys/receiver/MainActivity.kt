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
    private lateinit var networkTag: ReceiverStatusControl
    private lateinit var receiverTag: ReceiverStatusControl
    private lateinit var status: TextView
    private lateinit var transfer: TextView
    private lateinit var token: TextView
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
    private lateinit var aboutButton: android.widget.ImageButton
    private lateinit var updateDot: TextView
    private lateinit var eyeButton: android.widget.ImageButton
    private var settingsWindow: android.app.AlertDialog? = null
    private var aboutWindow: android.app.AlertDialog? = null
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
                    updateDot.visibility = if (update != null) android.view.View.VISIBLE else android.view.View.GONE
                    aboutButton.contentDescription = if (update != null) "About; update available" else "About"
                    if (manual) notify(result.exceptionOrNull()?.message ?: update?.let { "Version ${it.version} is available" } ?: "Up to date")
                }
            }
        }
    }
    private fun openLink(url: String) {
        try { startActivity(Intent(Intent.ACTION_VIEW, android.net.Uri.parse(url))) }
        catch (_: android.content.ActivityNotFoundException) { notify("Install a browser to open this link") }
    }
    private val teal = ReceiverDesign.teal
    private val ink = ReceiverDesign.ink
    private val muted = ReceiverDesign.muted
    private val page = ReceiverDesign.page
    private val refresh = object : Runnable {
        override fun run() {
            val connected = ReceiverRuntime.connected()
            networkTag.render(if (connected) "Connected" else "Disconnected", connected)
            val available = ReceiverRuntime.listening() && ReceiverRuntime.keyboardAvailable()
            receiverTag.render(if (available) { if (ReceiverRuntime.armed()) "Armed" else "Disarmed" } else "Unavailable", ReceiverRuntime.armed(), available)
            receiverTag.contentDescription = "Receiver: ${if (ReceiverRuntime.armed()) "Armed" else "Disarmed"}. ${if (!available) "Keyboard unavailable. " else ""}Tap to change arming."
            status.text = ReceiverRuntime.status()
            transfer.text = "${ReceiverRuntime.transfer()} acknowledged"
            sshStatus.text = SshStatus.message
            val login = SshSettings.load(this@MainActivity)
            sshSummary.text = "Receiver IP: ${wifiAddress ?: "Not available"}\n" +
                "SSH Port: ${login?.port ?: 8022}   ·   Receiver Port: ${ReceiverRuntime.port()}\n" +
                "Username: ${login?.username ?: "Set up in Settings"}"
            sshStart.isEnabled = !SshStatus.active
            sshStop.isEnabled = SshStatus.active
            sshStart.alpha = if (sshStart.isEnabled) 1f else .55f
            sshStop.alpha = if (sshStop.isEnabled) 1f else .55f
            if (::sshSettings.isInitialized) sshSettings.isEnabled = !SshStatus.active
            clock.postDelayed(this, 1_000)
        }
    }
    private val Int.dp: Int get() = ReceiverDesign.dp(this@MainActivity, this)
    private fun label(text: String, size: Float = 14f, color: Int = ink) = ReceiverDesign.text(this, text, size, color)
    private fun notify(message: String) = Toast.makeText(this, message, Toast.LENGTH_SHORT).show()
    private fun card(parent: LinearLayout): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.VERTICAL; setPadding(14.dp, 14.dp, 14.dp, 14.dp)
        background = ReceiverDesign.shape(this@MainActivity, Color.WHITE, 12, ReceiverDesign.border)
        parent.addView(this, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = 10.dp })
    }
    private fun row(parent: LinearLayout): LinearLayout = LinearLayout(this).apply {
        orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL
        parent.addView(this, LinearLayout.LayoutParams(-1, -2))
    }
    private fun addWeighted(row: LinearLayout, view: android.view.View, left: Int = 0, right: Int = 0) {
        row.addView(view, LinearLayout.LayoutParams(0, -2, 1f).apply { setMargins(left.dp, 0, right.dp, 0) })
    }
    private fun title(parent: LinearLayout, value: String) {
        parent.addView(label(value, 13f).apply { typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL) }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = 10.dp })
    }
    private fun hideToken() {
        tokenVisible = false
        if (::token.isInitialized) { token.text = "••••••••••••••••••••"; token.contentDescription = "Receiver token hidden" }
        if (::eyeButton.isInitialized) { eyeButton.setImageDrawable(ReceiverDesign.icon(this, R.drawable.ic_eye, teal, 22)); eyeButton.contentDescription = "Show token"; eyeButton.tooltipText = "Show token" }
    }
    private fun copyFingerprint() {
        kotlin.concurrent.thread(name = "ghostkeys-host-key", isDaemon = true) {
            val result = runCatching { AndroidHostKey.fingerprint(this) }
            runOnUiThread { if (!isDestroyed && !isFinishing) result.fold({ value ->
                (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("GhostKeys SSH host fingerprint", value))
                notify("Host-key fingerprint copied")
            }, { notify("Could not access the SSH host key") }) }
        }
    }
    private fun openSettings() {
        hideToken()
        if (settingsWindow?.isShowing == true || sshDialog?.isShowing == true) return
        val content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(20.dp, 16.dp, 20.dp, 16.dp) }
        val heading = row(content)
        heading.addView(label("Settings", 20f).apply { typeface = Typeface.DEFAULT_BOLD }, LinearLayout.LayoutParams(0, -2, 1f))
        heading.addView(ReceiverDesign.iconButton(this, "Close settings", R.drawable.ic_x, ReceiverDesign.red) { settingsWindow?.dismiss() }, LinearLayout.LayoutParams(48.dp, 48.dp))
        content.addView(label("Network", 13f).apply { setPadding(0, 12.dp, 0, 8.dp); typeface = Typeface.DEFAULT_BOLD })
        sshSettings = ReceiverDesign.button(this, "SSH account settings", R.drawable.ic_key_round) {
            settingsWindow?.dismiss()
            sshDialog = SshSettingsDialog.show(this, ReceiverRuntime.port())
        }.apply { isEnabled = !SshStatus.active }
        content.addView(sshSettings)
        content.addView(label("Stop SSH before editing its username, password or port.", 12f, muted).apply { setPadding(0, 8.dp, 0, 12.dp) })
        val portRow = row(content)
        portRow.addView(label("Receiver Port", 13f), LinearLayout.LayoutParams(0, -2, 1f))
        val port = EditText(this).apply {
            contentDescription = "Receiver Port"; inputType = InputType.TYPE_CLASS_NUMBER; setSingleLine(true)
            setText(ReceiverRuntime.port().toString()); textSize = 14f; setTextColor(ink)
            setPadding(12.dp, 10.dp, 12.dp, 10.dp)
            background = ReceiverDesign.shape(this@MainActivity, Color.parseColor("#F7F9FC"), 6, ReceiverDesign.border)
        }
        portRow.addView(port, LinearLayout.LayoutParams(96.dp, -2))
        content.addView(ReceiverDesign.button(this, "Save receiver port", R.drawable.ic_save) {
            val parsed = port.text.toString().toIntOrNull()
            if (parsed != null && ReceiverRuntime.setPort(this, parsed)) notify("Port saved. Reselect the keyboard to restart the listener.")
            else notify("Use port 1024–65535. Stop SSH and the keyboard listener before changing its port.")
        }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = 8.dp })
        content.addView(ReceiverDesign.button(this, "Copy host-key fingerprint", R.drawable.ic_key_round) { copyFingerprint() }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = 8.dp })
        content.addView(label("Keyboard", 13f).apply { setPadding(0, 18.dp, 0, 8.dp); typeface = Typeface.DEFAULT_BOLD })
        val keyboard = row(content)
        addWeighted(keyboard, ReceiverDesign.button(this, "Enable", R.drawable.ic_keyboard) { startActivity(Intent(Settings.ACTION_INPUT_METHOD_SETTINGS)) }, right = 4)
        addWeighted(keyboard, ReceiverDesign.button(this, "Choose", R.drawable.ic_keyboard, primary = true) { (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).showInputMethodPicker() }, left = 4)
        content.addView(label("Choose GhostKeys, then focus a supported text field. No Termux or Accessibility service is required.", 12f, muted).apply { setPadding(0, 10.dp, 0, 0) })
        settingsWindow = android.app.AlertDialog.Builder(this).setView(ScrollView(this).apply { addView(content) }).create().also { dialog ->
            dialog.setOnDismissListener { settingsWindow = null }; dialog.show()
            dialog.window?.setBackgroundDrawable(ReceiverDesign.shape(this, Color.WHITE, 16))
            dialog.window?.setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
        }
    }
    private fun openAbout() {
        hideToken()
        if (aboutWindow?.isShowing == true) return
        val content = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(20.dp, 16.dp, 20.dp, 20.dp) }
        val heading = row(content)
        heading.addView(ImageView(this).apply { setImageResource(R.drawable.ghostkeys_logo); scaleType = ImageView.ScaleType.FIT_CENTER; importantForAccessibility = android.view.View.IMPORTANT_FOR_ACCESSIBILITY_NO }, LinearLayout.LayoutParams(44.dp, 44.dp))
        heading.addView(label("GhostKeys", 22f).apply { setPadding(10.dp, 0, 0, 0); typeface = Typeface.DEFAULT_BOLD }, LinearLayout.LayoutParams(0, -2, 1f))
        heading.addView(ReceiverDesign.iconButton(this, "Close about", R.drawable.ic_x, ReceiverDesign.red) { aboutWindow?.dismiss() }, LinearLayout.LayoutParams(48.dp, 48.dp))
        content.addView(label("Receiver | v${BuildConfig.VERSION_NAME}", 12f, muted).apply { setPadding(0, 12.dp, 0, 8.dp) })
        content.addView(label("Sent text remotely. Effortlessly!", 14f))
        content.addView(label("Created with ❤️ by", 13f, muted).apply { setPadding(0, 18.dp, 0, 4.dp) })
        content.addView(ReceiverDesign.button(this, "Prateek Dubey", R.drawable.ic_external_link) { openLink("http://prateekdubey.in") })
        val links = row(content).apply { setPadding(0, 12.dp, 0, 0) }
        addWeighted(links, ReceiverDesign.button(this, "Update", R.drawable.ic_download, primary = true) { update?.let { openLink(it.url) } ?: checkUpdates(true) }, right = 4)
        addWeighted(links, ReceiverDesign.button(this, "Repository", R.drawable.ic_external_link) { openLink("https://github.com/indipranisha/GhostKeys") }, left = 4)
        content.addView(label("Open source · Apache 2.0\nAndroid confirms all APK updates.", 12f, muted).apply { setPadding(0, 12.dp, 0, 0) })
        aboutWindow = android.app.AlertDialog.Builder(this).setView(ScrollView(this).apply { addView(content) }).create().also { dialog ->
            dialog.setOnDismissListener { aboutWindow = null }; dialog.show()
            dialog.window?.setBackgroundDrawable(ReceiverDesign.shape(this, Color.WHITE, 16))
        }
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
        header.addView(ImageView(this).apply {
            setImageResource(R.drawable.ghostkeys_logo); scaleType = ImageView.ScaleType.FIT_CENTER; contentDescription = "GhostKeys logo"
        }, LinearLayout.LayoutParams(42.dp, 48.dp))
        val heading = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(10.dp, 0, 0, 0) }
        heading.addView(label("GhostKeys", 21f).apply { typeface = Typeface.DEFAULT_BOLD })
        heading.addView(label("Receiver${if (BuildConfig.IS_PREVIEW) " Preview" else ""} | v${BuildConfig.VERSION_NAME}", 11f, muted))
        header.addView(heading, LinearLayout.LayoutParams(0, -2, 1f))
        val compactHeader = resources.configuration.screenWidthDp < 360 || resources.configuration.fontScale > 1.15f
        val tools = if (compactHeader) row(column).apply { gravity = Gravity.END; setPadding(0, 8.dp, 0, 0) } else header
        tools.addView(ReceiverDesign.iconButton(this, "Settings", R.drawable.ic_settings, ReceiverDesign.gray) { openSettings() }, LinearLayout.LayoutParams(48.dp, 48.dp).apply { rightMargin = 4.dp })
        val aboutSlot = android.widget.FrameLayout(this)
        aboutButton = ReceiverDesign.iconButton(this, "About", R.drawable.ic_info, ReceiverDesign.violet) { openAbout() }
        aboutSlot.addView(aboutButton, android.widget.FrameLayout.LayoutParams(48.dp, 48.dp))
        updateDot = label("", 1f).apply { background = ReceiverDesign.shape(this@MainActivity, ReceiverDesign.red, 8); visibility = android.view.View.GONE; contentDescription = "Update available" }
        aboutSlot.addView(updateDot, android.widget.FrameLayout.LayoutParams(8.dp, 8.dp, Gravity.TOP or Gravity.END).apply { topMargin = 5.dp; rightMargin = 5.dp })
        tools.addView(aboutSlot, LinearLayout.LayoutParams(48.dp, 48.dp).apply { rightMargin = 4.dp })
        tools.addView(ReceiverDesign.iconButton(this, "Quit", R.drawable.ic_power, ReceiverDesign.red) {
            ReceiverRuntime.disconnect(); ReceiverRuntime.disarm(); stopService(Intent(this, SshServerService::class.java)); finishAndRemoveTask()
        }, LinearLayout.LayoutParams(48.dp, 48.dp))
        column.addView(label("", 1f), LinearLayout.LayoutParams(1, 16.dp))

        val stateCard = card(column)
        title(stateCard, "Connection")
        val chips = row(stateCard)
        networkTag = ReceiverStatusControl(this, "Network", R.drawable.ic_plug) {
            if (ReceiverRuntime.connected()) { ReceiverRuntime.disconnect(); notify("Sender disconnected") }
            else notify("Connect from your sender; start SSH below if needed")
        }
        receiverTag = ReceiverStatusControl(this, "Receiver", R.drawable.ic_shield_check) {
            try { if (ReceiverRuntime.armed()) ReceiverRuntime.disarm() else ReceiverRuntime.arm() }
            catch (error: Exception) { notify(error.message ?: "Could not change receiver state") }
        }
        if (resources.configuration.screenWidthDp < 340 || resources.configuration.fontScale > 1.3f) {
            chips.orientation = LinearLayout.VERTICAL
            chips.addView(networkTag, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = 8.dp })
            chips.addView(receiverTag, LinearLayout.LayoutParams(-1, -2))
        } else { addWeighted(chips, networkTag, right = 4); addWeighted(chips, receiverTag, left = 4) }
        status = label("", 12f, muted).apply { setPadding(0, 10.dp, 0, 0) }
        stateCard.addView(status)

        val tokenCard = card(column)
        title(tokenCard, "Receiver token · share privately")
        val tokenRow = row(tokenCard)
        token = label("••••••••••••••••••••", 13f).apply {
            typeface = Typeface.MONOSPACE; setSingleLine(true); ellipsize = android.text.TextUtils.TruncateAt.END
            contentDescription = "Receiver token hidden"; setPadding(10.dp, 12.dp, 8.dp, 12.dp)
            background = ReceiverDesign.shape(this@MainActivity, Color.parseColor("#F7F9FC"), 6, ReceiverDesign.border)
        }
        tokenRow.addView(token, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = 6.dp })
        eyeButton = ReceiverDesign.iconButton(this, "Show token", R.drawable.ic_eye) {
            tokenVisible = !tokenVisible
            token.text = if (tokenVisible) ReceiverRuntime.token() else "••••••••••••••••••••"
            token.contentDescription = if (tokenVisible) "Receiver token visible" else "Receiver token hidden"
            eyeButton.setImageDrawable(ReceiverDesign.icon(this, if (tokenVisible) R.drawable.ic_eye_off else R.drawable.ic_eye, teal, 22))
            eyeButton.contentDescription = if (tokenVisible) "Hide token" else "Show token"
            eyeButton.tooltipText = eyeButton.contentDescription
        }
        tokenRow.addView(eyeButton, LinearLayout.LayoutParams(48.dp, 48.dp).apply { rightMargin = 4.dp })
        tokenRow.addView(ReceiverDesign.iconButton(this, "Copy token", R.drawable.ic_copy) {
            val clip = ClipData.newPlainText("GhostKeys receiver token", ReceiverRuntime.token())
            clip.description.extras = android.os.PersistableBundle().apply { putBoolean("android.content.extra.IS_SENSITIVE", true) }
            (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(clip); notify("Token copied")
        }, LinearLayout.LayoutParams(48.dp, 48.dp).apply { rightMargin = 4.dp })
        tokenRow.addView(ReceiverDesign.iconButton(this, "Refresh token", R.drawable.ic_refresh_cw) {
            if (ReceiverRuntime.rotateToken(this)) { hideToken(); notify("Token refreshed; reconnect the sender") } else notify("Token could not be saved")
        }, LinearLayout.LayoutParams(48.dp, 48.dp))

        val sshCard = card(column)
        title(sshCard, "Built-in SSH")
        sshStatus = label(SshStatus.message, 12f, muted).apply { setPadding(0, 0, 0, 10.dp) }
        sshCard.addView(sshStatus)
        val sshActions = row(sshCard)
        sshStart = ReceiverDesign.button(this, "Start SSH", R.drawable.ic_plug, primary = true) { startSsh() }
        sshStop = ReceiverDesign.button(this, "Stop SSH", R.drawable.ic_unplug, danger = true) { stopService(Intent(this, SshServerService::class.java)) }
        addWeighted(sshActions, sshStart, right = 4); addWeighted(sshActions, sshStop, left = 4)

        val infoCard = card(column)
        title(infoCard, "Connection details")
        sshSummary = label("", 12f, muted).apply { setLineSpacing(4.dp.toFloat(), 1f); setTextIsSelectable(true) }
        infoCard.addView(sshSummary)
        transfer = label("", 12f, ink).apply { setPadding(0, 12.dp, 0, 0) }
        infoCard.addView(transfer)
        val setup = ReceiverDesign.button(this, "Keyboard setup", R.drawable.ic_keyboard) { openSettings() }
        column.addView(setup, LinearLayout.LayoutParams(-1, -2))
        column.addView(label("Arming stays on until you disarm or quit.\nKeep a text field focused while receiving.", 12f, muted).apply { setPadding(2.dp, 12.dp, 2.dp, 0) })
    }

    override fun onResume() {
        super.onResume(); clock.post(refresh); checkUpdates()
        kotlin.concurrent.thread(name = "ghostkeys-local-address", isDaemon = true) {
            val address = runCatching { dev.ghostkeys.receiver.ssh.LocalAddress.wifi(applicationContext) }.getOrNull()
            runOnUiThread { if (!isDestroyed) wifiAddress = address }
        }
    }
    override fun onPause() {
        super.onPause()
        clock.removeCallbacks(refresh)
        hideToken()
    }
    override fun onDestroy() {
        clock.removeCallbacks(refresh)
        settingsWindow?.dismiss(); aboutWindow?.dismiss(); sshDialog?.dismiss()
        super.onDestroy()
    }
}
