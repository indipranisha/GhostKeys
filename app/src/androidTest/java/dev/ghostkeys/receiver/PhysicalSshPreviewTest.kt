package dev.ghostkeys.receiver

import android.content.Intent
import android.os.Bundle
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import dev.ghostkeys.receiver.ssh.*
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

/** Opt-in, isolated preview endpoint for a real external SSH client. Never selects an IME or types. */
@RunWith(AndroidJUnit4::class)
class PhysicalSshPreviewTest {
    @Test fun externalClientReachesRestrictedPreviewReceiver() {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val args = InstrumentationRegistry.getArguments()
        assumeTrue(BuildConfig.IS_PREVIEW && args.getString("ghostkeysPhysicalPreview") == "true")
        val context = instrumentation.targetContext
        check(context.packageName == "dev.ghostkeys.receiver.preview")
        val password = requireNotNull(args.getString("fixturePassword")).toCharArray()
        val token = requireNotNull(args.getString("fixtureToken"))
        val port = requireNotNull(args.getString("fixturePort")).toInt()
        val sshPrefs = context.getSharedPreferences("embedded-ssh", 0)
        val receiverPrefs = context.getSharedPreferences("receiver", 0)
        val oldSsh = HashMap(sshPrefs.all); val oldReceiver = HashMap(receiverPrefs.all)
        val monitor = instrumentation.addMonitor(MainActivity::class.java.name, null, false)
        var activity: MainActivity? = null
        var observed = false
        var ownsService = false
        var changedSettings = false
        try {
            check(!SshStatus.active && !ReceiverRuntime.connected())
            changedSettings = true
            check(receiverPrefs.edit().putString("token", token).putInt("port", 8766).commit())
            ReceiverRuntime.initialize(context)
            SshSettings.save(context, "ghostkeys-test", port, password, 8766)
            password.fill('\u0000')
            context.startActivity(Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            activity = instrumentation.waitForMonitorWithTimeout(monitor, 10_000) as? MainActivity
            assertNotNull(activity)
            ownsService = true
            context.startForegroundService(Intent(context, SshServerService::class.java).setAction(SshServerService.START))
            var deadline = System.currentTimeMillis() + 20_000
            while (!SshStatus.running && System.currentTimeMillis() < deadline) Thread.sleep(100)
            assertTrue(SshStatus.message, SshStatus.running)
            instrumentation.sendStatus(1, Bundle().apply { putString("ssh_fingerprint", AndroidHostKey.fingerprint(context)); putString("ssh_ready", "true") })
            deadline = System.currentTimeMillis() + 45_000
            while (System.currentTimeMillis() < deadline) {
                if (ReceiverRuntime.connected()) observed = true
                if (observed && !ReceiverRuntime.connected()) break
                Thread.sleep(50)
            }
            assertTrue("External client must authenticate to the receiver", observed)
        } finally {
            password.fill('\u0000')
            if (ownsService) context.stopService(Intent(context, SshServerService::class.java))
            val deadline = System.currentTimeMillis() + 10_000
            while (ownsService && SshStatus.active && System.currentTimeMillis() < deadline) Thread.sleep(50)
            if (changedSettings) ReceiverRuntime.disconnect()
            fun restore(prefs: android.content.SharedPreferences, values: Map<String, *>) {
                val editor = prefs.edit().clear()
                values.forEach { (key, value) -> when (value) { is String -> editor.putString(key, value); is Int -> editor.putInt(key, value) } }
                check(editor.commit())
            }
            if (changedSettings) {
                restore(sshPrefs, oldSsh); restore(receiverPrefs, oldReceiver)
                ReceiverRuntime.initialize(context)
            }
            instrumentation.runOnMainSync { activity?.finish() }
            instrumentation.removeMonitor(monitor)
        }
    }
}
