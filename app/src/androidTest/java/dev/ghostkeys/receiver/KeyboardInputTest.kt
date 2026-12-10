package dev.ghostkeys.receiver

import android.content.Intent
import android.provider.Settings
import android.widget.EditText
import android.view.ViewGroup
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

/** Real selected IME + focused editor regression, restricted to disposable test devices. */
@RunWith(AndroidJUnit4::class)
class KeyboardInputTest {
    @Test fun mainScreenRespectsSystemBarInsets() {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val monitor = instrumentation.addMonitor(MainActivity::class.java.name, null, false)
        var activity: MainActivity? = null
        try {
            instrumentation.targetContext.startActivity(Intent(instrumentation.targetContext, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            activity = instrumentation.waitForMonitorWithTimeout(monitor, 10_000) as? MainActivity
            assertNotNull(activity)
            instrumentation.waitForIdleSync()
            instrumentation.runOnMainSync {
                val content = activity!!.findViewById<ViewGroup>(android.R.id.content)
                val scroll = content.getChildAt(0)
                val bars = scroll.rootWindowInsets.getInsets(android.view.WindowInsets.Type.systemBars())
                assertTrue("Top content must clear the status bar", scroll.paddingTop >= bars.top)
                assertTrue("Bottom content must clear navigation", scroll.paddingBottom >= bars.bottom)
            }
        } finally {
            instrumentation.runOnMainSync { activity?.finish() }
            instrumentation.removeMonitor(monitor)
        }
    }

    @Test fun spacesReturnCorrectionAndFocusInvalidation() {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val context = instrumentation.targetContext
        fun shell(command: String) {
            instrumentation.uiAutomation.executeShellCommand(command).use {
                android.os.ParcelFileDescriptor.AutoCloseInputStream(it).readBytes()
            }
        }
        val previous = Settings.Secure.getString(context.contentResolver, Settings.Secure.DEFAULT_INPUT_METHOD)
        val ime = android.content.ComponentName(context, GhostKeyboard::class.java).flattenToShortString()
        val monitor = instrumentation.addMonitor(TestTargetActivity::class.java.name, null, false)
        var activity: TestTargetActivity? = null
        var server: dev.ghostkeys.receiver.ssh.RestrictedSshServer? = null
        var ssh: com.jcraft.jsch.Session? = null
        try {
            shell("ime enable $ime"); shell("ime set $ime")
            context.startActivity(Intent(context, TestTargetActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            activity = instrumentation.waitForMonitorWithTimeout(monitor, 10_000) as? TestTargetActivity
            assertNotNull("Focused debug destination must launch", activity)
            val deadline = System.currentTimeMillis() + 10_000
            while (!ReceiverRuntime.listening() && System.currentTimeMillis() < deadline) Thread.sleep(100)
            assertTrue("Selected keyboard listener must start", ReceiverRuntime.listening())
            Thread.sleep(500)
            ReceiverRuntime.initialize(context); ReceiverRuntime.disconnect(); ReceiverRuntime.arm()
            val keys = dev.ghostkeys.receiver.ssh.AndroidHostKey.load(context)
            val sshPort = java.net.ServerSocket(0).use { it.localPort }
            val settings = dev.ghostkeys.receiver.ssh.SshSettings("fixture", sshPort, dev.ghostkeys.receiver.ssh.PasswordHash.create("fixture-long-password".toCharArray()))
            server = dev.ghostkeys.receiver.ssh.RestrictedSshServer(settings, ReceiverRuntime.port(), keys, { ReceiverRuntime.listening() }, "127.0.0.1").also { it.start() }
            ssh = com.jcraft.jsch.JSch().apply {
                setKnownHosts(("[127.0.0.1]:$sshPort " + org.apache.sshd.common.config.keys.PublicKeyEntry.toString(keys.public) + "\n").byteInputStream())
            }.getSession("fixture", "127.0.0.1", sshPort).apply {
                setPassword("fixture-long-password"); setConfig("StrictHostKeyChecking", "yes"); setConfig("PreferredAuthentications", "password"); connect(20_000)
            }
            val client = "android-ime-test-sender-001"
            val auth = "Bearer ${ReceiverRuntime.token()}"
            fun request(path: String, data: JSONObject = JSONObject()): JSONObject {
                val body = data.put("client_id", client).toString().toByteArray(Charsets.UTF_8)
                val channel = ssh!!.openChannel("direct-tcpip") as com.jcraft.jsch.ChannelDirectTCPIP
                return try {
                    channel.setHost("127.0.0.1"); channel.setPort(ReceiverRuntime.port())
                    val input = channel.inputStream; val output = channel.outputStream
                    channel.connect(10_000)
                    output.write(("POST $path HTTP/1.1\r\nHost: 127.0.0.1\r\nAuthorization: $auth\r\nContent-Length: ${body.size}\r\nConnection: close\r\n\r\n").toByteArray(Charsets.US_ASCII))
                    output.write(body); output.flush()
                    val response = input.bufferedReader().readText()
                    if (!response.startsWith("HTTP/1.1 200 ")) throw IllegalArgumentException("Receiver rejected operation")
                    JSONObject(response.substringAfter("\r\n\r\n"))
                } finally { channel.disconnect() }
            }
            request("/connect")
            var session = request("/begin").getString("session")
            for (char in "A  B\nC") request("/key", JSONObject().put("session", session).put("char", char.toString()))
            val result = request("/corrected_key", JSONObject().put("session", session).put("wrong", "x").put("char", "d"))
            var text = ""
            instrumentation.runOnMainSync {
                val content = activity!!.findViewById<ViewGroup>(android.R.id.content)
                text = (content.getChildAt(0) as EditText).text.toString()
            }
            assertEquals("A  B\nCd", text)
            val stats = result.getJSONObject("transfer")
            assertEquals(7, stats.getInt("characters")); assertEquals(3, stats.getInt("words"))
            request("/stop",JSONObject().put("session",session))
            instrumentation.runOnMainSync {
                val content=activity!!.findViewById<ViewGroup>(android.R.id.content)
                (content.getChildAt(0) as EditText).setText("")
            }
            Thread.sleep(250)
            session=request("/begin").getString("session")
            val intended="A  b\n😀".repeat(21)+"XY" // 128 Unicode scalars, including repeated spaces and Returns
            assertEquals(128,intended.codePointCount(0,intended.length))
            val options=JSONObject().put("wpm",800).put("frequency",4).put("pause_min",30).put("pause_max",50)
                .put("random_pauses",true).put("mistakes",true).put("mistake_rate",100)
            val job=request("/batch_submit",JSONObject().put("session",session).put("index",0).put("text",intended).put("options",options).put("final",true))
            var progress=job
            val batchDeadline=System.currentTimeMillis()+30000
            while(progress.getString("state")=="running" && System.currentTimeMillis()<batchDeadline) {
                Thread.sleep(70);progress=request("/batch_status",JSONObject().put("session",session).put("id",job.getString("id")))
            }
            assertEquals(progress.optString("error"),"done",progress.getString("state"))
            assertEquals(128,progress.getInt("applied"))
            instrumentation.runOnMainSync {
                val content=activity!!.findViewById<ViewGroup>(android.R.id.content)
                assertEquals(intended,(content.getChildAt(0) as EditText).text.toString())
            }
            instrumentation.runOnMainSync { activity!!.finish() }
            val closed = activity!!
            val closedDeadline = System.currentTimeMillis() + 5_000
            while (!closed.isDestroyed && System.currentTimeMillis() < closedDeadline) Thread.sleep(50)
            assertTrue("The destination must be destroyed before checking invalidation", closed.isDestroyed)
            activity = null
            instrumentation.waitForIdleSync()
            Thread.sleep(500)
            assertTrue("SSH must remain connected while the editor session is invalidated", ssh!!.isConnected)
            try {
                request("/key", JSONObject().put("session", session).put("char", "z"))
                fail("An ended editor session must reject further input")
            } catch (_: IllegalArgumentException) { } catch (_: IllegalStateException) { } catch (_: com.jcraft.jsch.JSchException) { }
        } finally {
            instrumentation.runOnMainSync { activity?.finish() }
            ssh?.disconnect(); server?.close()
            ReceiverRuntime.disconnect(); ReceiverRuntime.disarm()
            if (!previous.isNullOrBlank()) shell("ime set $previous")
            instrumentation.removeMonitor(monitor)
        }
    }
}
