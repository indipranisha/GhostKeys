package dev.ghostkeys.receiver

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.os.Build
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.jcraft.jsch.ChannelDirectTCPIP
import com.jcraft.jsch.JSch
import com.jcraft.jsch.JSchException
import dev.ghostkeys.receiver.ssh.*
import org.apache.sshd.common.config.keys.PublicKeyEntry
import org.apache.sshd.common.config.keys.KeyUtils
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.net.ServerSocket
import java.security.KeyPair
import java.util.UUID

@RunWith(AndroidJUnit4::class)
class EmbeddedSshTest {
    private val instrumentation get() = InstrumentationRegistry.getInstrumentation()
    private val context get() = instrumentation.targetContext
    private fun freePort() = ServerSocket(0).use { it.localPort }
    private fun connect(port: Int, keys: KeyPair, password: String) = JSch().apply {
        setKnownHosts(("[127.0.0.1]:$port " + PublicKeyEntry.toString(keys.public) + "\n").byteInputStream())
    }.getSession("fixture", "127.0.0.1", port).apply {
        setPassword(password); setConfig("StrictHostKeyChecking", "yes"); setConfig("PreferredAuthentications", "password"); connect(20_000)
    }
    @Test fun keystoreHostAuthenticatesAndKeepsTokenAndForwardingRestrictions() {
        ReceiverRuntime.initialize(context)
        val lease = ReceiverRuntime.acquireSshListener(context)
        val before = ReceiverRuntime.armed()
        val keys = AndroidHostKey.load(context)
        assertNull("Private host key must not be exportable", keys.private.encoded)
        assertEquals(KeyUtils.getFingerPrint(keys.public), AndroidHostKey.fingerprint(context))
        val port = freePort()
        val settings = SshSettings("fixture", port, PasswordHash.create("fixture-long-password".toCharArray()))
        val server = RestrictedSshServer(settings, ReceiverRuntime.port(), keys, { ReceiverRuntime.listening() }, "127.0.0.1")
        val identity = UUID.randomUUID().toString()
        var owned = false
        fun request(client: com.jcraft.jsch.Session, token: String): String {
            val body = JSONObject().put("client_id", identity).toString().toByteArray()
            val channel = client.openChannel("direct-tcpip") as ChannelDirectTCPIP
            try {
                channel.setHost("127.0.0.1"); channel.setPort(ReceiverRuntime.port())
                val input = channel.inputStream; val output = channel.outputStream
                channel.connect(10_000)
                output.write(("POST /connect HTTP/1.1\r\nHost: localhost\r\nAuthorization: Bearer $token\r\nContent-Length: ${body.size}\r\nConnection: close\r\n\r\n").toByteArray())
                output.write(body); output.flush()
                return input.bufferedReader().readText()
            } finally { channel.disconnect() }
        }
        try {
            server.start()
            try { connect(port, keys, "incorrect-password").disconnect(); fail("Wrong SSH password accepted") } catch (_: JSchException) { }
            val client = connect(port, keys, "fixture-long-password")
            try {
                assertTrue(request(client, "invalid-token").startsWith("HTTP/1.1 400"))
                val response = request(client, ReceiverRuntime.token())
                assertTrue("Authenticated SSH forwarding must reach the receiver", response.startsWith("HTTP/1.1 200")); owned = true
                assertEquals(BuildConfig.VERSION_NAME, JSONObject(response.substringAfter("\r\n\r\n")).getString("version"))
                val denied = client.openChannel("direct-tcpip") as ChannelDirectTCPIP
                denied.setHost("127.0.0.1"); denied.setPort(port)
                try { denied.connect(5_000); fail("SSH listener must not be a forwarding destination") } catch (_: JSchException) { }
                finally { denied.disconnect() }
                try { client.openChannel("session").connect(5_000); fail("Shell/session channel accepted") } catch (_: JSchException) { }
                try { client.setPortForwardingR(0, "127.0.0.1", ReceiverRuntime.port()); fail("Remote forwarding accepted") } catch (_: JSchException) { }
            } finally { client.disconnect() }
        } finally {
            server.close()
            if (owned) ReceiverRuntime.disconnect()
            assertEquals("Stopping SSH must not disarm the receiver", before, ReceiverRuntime.armed())
            lease.close()
        }
        assertEquals("Host identity survives server restarts", KeyUtils.getFingerPrint(keys.public), AndroidHostKey.fingerprint(context))
    }

    @Test fun foregroundServerStopsRestartsAndSurvivesActivityClosure() {
        // Never grant permissions, replace real settings or manipulate a user's keyboard in this test.
        assumeTrue(Build.HARDWARE.contains("ranchu") || Build.FINGERPRINT.contains("generic"))
        val prefs = context.getSharedPreferences("embedded-ssh", Context.MODE_PRIVATE)
        val original = HashMap(prefs.all)
        val previousArm = ReceiverRuntime.armed()
        var activity: MainActivity? = null
        fun waitFor(label: String, condition: () -> Boolean) {
            val deadline = System.currentTimeMillis() + 20_000
            while (!condition() && System.currentTimeMillis() < deadline) Thread.sleep(50)
            assertTrue(label + ": " + SshStatus.message, condition())
        }
        fun openActivity() {
            val monitor = instrumentation.addMonitor(MainActivity::class.java.name, null, false)
            try {
                context.startActivity(Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                activity = instrumentation.waitForMonitorWithTimeout(monitor, 10_000) as? MainActivity
                assertNotNull(activity); instrumentation.waitForIdleSync()
            } finally { instrumentation.removeMonitor(monitor) }
        }
        try {
            if (Build.VERSION.SDK_INT >= 33) instrumentation.uiAutomation.grantRuntimePermission(context.packageName, android.Manifest.permission.POST_NOTIFICATIONS)
            ReceiverRuntime.initialize(context)
            SshSettings.save(context, "fixture", freePort(), "fixture-long-password".toCharArray(), ReceiverRuntime.port())
            val stored = SshSettings.load(context)!!
            assertFalse("Plaintext SSH password must not be stored", prefs.all.toString().contains("fixture-long-password"))
            SshSettings.save(context, stored.username, stored.port, charArrayOf(), ReceiverRuntime.port())
            assertEquals("Blank password preserves the existing verifier", stored.password, SshSettings.load(context)!!.password)
            openActivity()
            val host = AndroidHostKey.fingerprint(context)
            ReceiverRuntime.arm()
            repeat(2) {
                context.startForegroundService(Intent(context, SshServerService::class.java).setAction(SshServerService.START))
                waitFor("Foreground SSH server must start") { SshStatus.running }
                // Notification publication is asynchronous on Android 12. Keep the
                // assertion, but wait for the actual system-visible notification.
                waitFor("Foreground notification must become visible") {
                    context.getSystemService(android.app.NotificationManager::class.java).activeNotifications.any { n -> n.id == 8022 }
                }
                try { SshSettings.save(context, "changed", freePort(), charArrayOf(), ReceiverRuntime.port()); fail("Live settings changed") }
                catch (_: IllegalStateException) { }
                assertEquals("fixture", SshSettings.load(context)!!.username)
                instrumentation.runOnMainSync { activity?.finish() }; activity = null
                connect(SshSettings.load(context)!!.port, AndroidHostKey.load(context), "fixture-long-password").disconnect()
                assertTrue("Closing the UI must not stop the requested foreground server", SshStatus.running)
                if (it == 0) {
                    val notification = context.getSystemService(android.app.NotificationManager::class.java).activeNotifications.first { n -> n.id == 8022 }
                    notification.notification.actions.first { action -> action.title.toString() == "Stop" }.actionIntent.send()
                } else context.stopService(Intent(context, SshServerService::class.java))
                waitFor("SSH listener must stop") { !SshStatus.active }
                assertTrue(ReceiverRuntime.armed())
                ServerSocket(SshSettings.load(context)!!.port).close()
                assertEquals(host, AndroidHostKey.fingerprint(context))
                if (it == 0) openActivity()
            }
        } finally {
            context.stopService(Intent(context, SshServerService::class.java))
            val deadline = System.currentTimeMillis() + 10_000
            while (SshStatus.active && System.currentTimeMillis() < deadline) Thread.sleep(50)
            instrumentation.runOnMainSync { activity?.finish() }
            if (!previousArm) ReceiverRuntime.disarm()
            val editor = prefs.edit().clear()
            original.forEach { (key, value) -> when (value) { is String -> editor.putString(key, value); is Int -> editor.putInt(key, value) } }
            editor.commit()
        }
    }
}
