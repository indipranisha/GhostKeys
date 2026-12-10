package dev.ghostkeys.receiver

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.view.KeyEvent
import android.view.inputmethod.EditorInfo
import android.inputmethodservice.InputMethodService
import android.widget.Button
import android.widget.LinearLayout
import org.json.JSONObject
import org.json.JSONArray
import java.io.BufferedInputStream
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.ServerSocket
import java.net.Socket
import java.nio.charset.StandardCharsets
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.UUID
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

private const val LEASE_MS = 5_000L
private val VERSION = BuildConfig.VERSION_NAME

/** A receiver is reachable only through a separately configured SSH loopback forward. */
object ReceiverRuntime {
    private val lock = Any()
    private val main = Handler(Looper.getMainLooper())
    private var keyboard: GhostKeyboard? = null
    private var listener: ServerSocket? = null
    private val sshOwners = HashSet<Any>()
    private var token = ""
    private var owner: String? = null
    private var lastSeen = 0L
    private var session: String? = null
    private var sessionFocusRevision: Long? = null
    private var armed = false
    private var stateRevision = 0L
    private var transmittedBytes = 0L
    private var characters = 0L
    private var words = 0L
    private var textBytes = 0L
    private var inWord = false
    private val jobs = BatchJobs(lock, { sid ->
        if(owner==null || System.currentTimeMillis()-lastSeen>=LEASE_MS) { disconnect();error("Sender expired; reconnect") }
        check(armed && session==sid && keyboard!=null) { "Session ended; start a new send" }
    }, { char,wrong,sid -> applyBatchInput(char,wrong,sid) }, { stats() })
    private var port = if (BuildConfig.IS_PREVIEW) 8766 else 8765
    private var status = "Select GhostKeys as the active keyboard to start the receiver."

    fun initialize(context: Context) = synchronized(lock) {
        val prefs = context.applicationContext.getSharedPreferences("receiver", Context.MODE_PRIVATE)
        token = prefs.getString("token", null).orEmpty()
        if (token.length < 32) {
            token = newToken()
            check(prefs.edit().putString("token", token).commit())
        }
        val defaultPort = if (BuildConfig.IS_PREVIEW) 8766 else 8765
        port = prefs.getInt("port", defaultPort).takeIf { it in 1024..65535 } ?: defaultPort
    }

    private fun newToken(): String {
        val bytes = ByteArray(32).also(SecureRandom()::nextBytes)
        return android.util.Base64.encodeToString(bytes, android.util.Base64.URL_SAFE or android.util.Base64.NO_PADDING or android.util.Base64.NO_WRAP)
    }

    fun token(): String = synchronized(lock) { token }
    fun port(): Int = synchronized(lock) { port }
    fun armed(): Boolean = synchronized(lock) { armed }
    fun connected(): Boolean = synchronized(lock) { owner != null && System.currentTimeMillis() - lastSeen < LEASE_MS }
    fun status(): String = synchronized(lock) { status }
    fun listening(): Boolean = synchronized(lock) { listener?.isClosed == false }
    fun keyboardAvailable(): Boolean = synchronized(lock) { keyboard != null }
    fun acquireSshListener(context: Context): AutoCloseable = synchronized(lock) {
        initialize(context)
        check(ensureListening()) { "Receiver port $port is unavailable" }
        val lease = Any(); sshOwners.add(lease)
        AutoCloseable {
            synchronized(lock) {
                if (sshOwners.remove(lease) && sshOwners.isEmpty() && keyboard == null) {
                    listener?.close(); listener = null; disconnect()
                    status = "Select GhostKeys keyboard or start SSH server to listen."
                }
            }
        }
    }
    internal fun transferSnapshot(): TransferSnapshot = synchronized(lock) { TransferSnapshot(words.toLong(), characters.toLong(), textBytes.toLong()) }
    fun transfer(): String = synchronized(lock) { "$words words · $characters characters · $textBytes B" }

    fun rotateToken(context: Context): Boolean = synchronized(lock) {
        val replacement = newToken()
        val saved = context.applicationContext.getSharedPreferences("receiver", Context.MODE_PRIVATE)
            .edit().putString("token", replacement).commit()
        if (saved) {
            token = replacement
            disconnect()
        }
        saved
    }

    internal fun applyProfile(context:Context,raw:JSONObject) = synchronized(dev.ghostkeys.receiver.ssh.SshStatus.lock) {
        synchronized(lock) {
            check(!dev.ghostkeys.receiver.ssh.SshStatus.active && !armed && !connected() && !listening()) { "Stop SSH and listener, disconnect and disarm first" }
            val newPort=raw.getString("receiverPort").toInt();val newToken=raw.getString("token")
            require(newPort in 1024..65535 && newToken.length in 32..256 && newToken.all{it.isLetterOrDigit() || it=='-' || it=='_'})
            val previous=dev.ghostkeys.receiver.ssh.SshSettings.snapshot(context)
            dev.ghostkeys.receiver.ssh.SshSettings.restore(context,raw,newPort)
            try {
                check(context.getSharedPreferences("receiver",Context.MODE_PRIVATE).edit().putInt("port",newPort).putString("token",newToken).commit())
            } catch(e:Exception) { dev.ghostkeys.receiver.ssh.SshSettings.restore(context,previous,port);throw e }
            port=newPort;token=newToken
        }
    }

    fun setPort(context: Context, value: Int): Boolean = synchronized(lock) {
        if (value !in 1024..65535 || listener?.isClosed == false) return false
        val saved = context.applicationContext.getSharedPreferences("receiver", Context.MODE_PRIVATE)
            .edit().putInt("port", value).commit()
        if (saved) port = value
        saved
    }

    fun attach(service: GhostKeyboard): Unit = synchronized(lock) {
        keyboard = service
        initialize(service)
        ensureListening()
        Unit
    }

    private fun ensureListening(): Boolean {
        if (listener?.isClosed == false) return true
        val socket = ServerSocket()
        try {
            socket.reuseAddress = true
            socket.bind(InetSocketAddress(InetAddress.getByName("127.0.0.1"), port), 8)
            listener = socket
            status = "Listening locally on port $port"
            thread(name = "ghostkeys-listener", isDaemon = true) {
                while (!socket.isClosed) {
                    try {
                        val client = socket.accept()
                        thread(name = "ghostkeys-client", isDaemon = true) { serve(client) }
                    } catch (_: Exception) {
                        if (!socket.isClosed) synchronized(lock) { status = "Receiver listener stopped unexpectedly" }
                    }
                }
            }
            return true
        } catch (error: Exception) {
            socket.close()
            status = "Port $port unavailable: ${error.message ?: "unknown error"}"
            return false
        }
    }

    fun detach(service: GhostKeyboard) = synchronized(lock) {
        if (keyboard !== service) return
        keyboard = null
        if (sshOwners.isEmpty()) { listener?.close(); listener = null }
        endSession()
        disconnect()
        status = "Select GhostKeys as the active keyboard to type."
    }

    fun arm() = synchronized(lock) {
        if (!armed) { armed = true; stateRevision++ }
    }

    fun disarm() = synchronized(lock) {
        if (armed) { armed = false; stateRevision++ }
        endSession()
    }

    fun disconnect() = synchronized(lock) {
        endSession()
        owner = null
    }

    private fun endSession() { jobs.cancel(); session = null; sessionFocusRevision = null }

    private fun stats() = JSONObject().put("characters", characters).put("words", words).put("bytes", textBytes)

    private fun touch(client: String?) {
        if (owner == null || client != owner || System.currentTimeMillis() - lastSeen >= LEASE_MS) {
            disconnect()
            throw IllegalArgumentException("Sender disconnected; reconnect to continue")
        }
        lastSeen = System.currentTimeMillis()
    }

    private fun info() = JSONObject()
        .put("port", port).put("bytes", transmittedBytes).put("armed", armed)
        .put("online", keyboard != null).put("state_revision", stateRevision)
        .put("version", VERSION).put("ip", "127.0.0.1")
        .put("features", JSONArray(listOf("persistent_arming_v2", "corrected_key", "remote_arm", "transfer_stats_v1", "humanised_batch_v2", "batch_128_v1")))

    private fun applyKey(char: String) {
        if (char.codePointCount(0, char.length) != 1 || char.any { it.code < 32 && it != '\n' || it.code == 127 })
            throw IllegalArgumentException("Expected one supported character")
        val service = keyboard ?: throw IllegalStateException("Receiver keyboard unavailable")
        val expected = sessionFocusRevision ?: throw IllegalArgumentException("Session ended; start a new send")
        val finished = CountDownLatch(1)
        var failure: String? = null
        main.post {
            try {
                val current = service.currentInputConnection
                if (current == null || service.focusRevision != expected) {
                    failure = "Destination focus changed; start a new send"
                } else {
                    val keycode = when (char) { "\n" -> KeyEvent.KEYCODE_ENTER; " " -> KeyEvent.KEYCODE_SPACE; else -> null }
                    val accepted = if (keycode != null) {
                        current.sendKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, keycode)) &&
                            current.sendKeyEvent(KeyEvent(KeyEvent.ACTION_UP, keycode))
                    } else current.commitText(char, 1)
                    if (!accepted) failure = "Destination rejected keyboard input"
                }
            } catch (error: Exception) { failure = error.message ?: "Keyboard input failed" }
            finally { finished.countDown() }
        }
        if (!finished.await(2, TimeUnit.SECONDS)) throw IllegalStateException("Keyboard input timed out")
        failure?.let { endSession(); throw IllegalStateException(it) }
    }

    private fun applyBatchInput(char:String,wrong:String?,sid:String) {
        fun input(value:String,backspace:Boolean=false,intended:Boolean=false) {
            val finished=CountDownLatch(1)
            val cancelled=java.util.concurrent.atomic.AtomicBoolean(false)
            var failure:Exception?=null
            main.post {
                try {
                    synchronized(lock) {
                        if(cancelled.get())return@synchronized
                        if(owner==null || System.currentTimeMillis()-lastSeen>=LEASE_MS) { disconnect();error("Sender expired") }
                        check(armed && session==sid) { "Session ended" }
                        val service=keyboard ?: error("Keyboard unavailable")
                        check(service.focusRevision==sessionFocusRevision) { "Destination focus changed" }
                        val current=service.currentInputConnection ?: error("Focus a supported text field")
                        val accepted=if(backspace)current.deleteSurroundingText(1,0) else {
                            val code=when(value){" "->KeyEvent.KEYCODE_SPACE;"\n"->KeyEvent.KEYCODE_ENTER;else->null}
                            if(code==null)current.commitText(value,1) else current.sendKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN,code)) && current.sendKeyEvent(KeyEvent(KeyEvent.ACTION_UP,code))
                        }
                        check(accepted) { "Destination rejected input" }
                        transmittedBytes+=if(backspace)1 else value.toByteArray(StandardCharsets.UTF_8).size
                        if(intended)record(value)
                    }
                } catch(e:Exception) { failure=e }
                finally { finished.countDown() }
            }
            if(!finished.await(2,TimeUnit.SECONDS)) { cancelled.set(true);synchronized(lock){endSession()};error("Keyboard input timed out; inspect destination") }
            failure?.let { synchronized(lock){endSession()};throw it }
        }
        if(wrong!=null) { input(wrong);Thread.sleep(80);input("",backspace=true);Thread.sleep(60) }
        input(char,intended=true)
    }

    private fun record(char: String) {
        characters++
        textBytes += char.toByteArray(StandardCharsets.UTF_8).size
        if (char.first().isWhitespace()) inWord = false
        else if (!inWord) { words++; inWord = true }
    }

    private fun beginOnMain(auth:String,data:JSONObject):JSONObject {
        val done=CountDownLatch(1);val cancelled=java.util.concurrent.atomic.AtomicBoolean(false)
        var reply:JSONObject?=null;var failure:Exception?=null
        main.post {
            try { synchronized(lock) {
                if(cancelled.get())return@synchronized
                require(MessageDigest.isEqual(auth.toByteArray(StandardCharsets.UTF_8),("Bearer "+token).toByteArray(StandardCharsets.UTF_8))) { "Invalid token" }
                touch(data.optString("client_id",""))
                check(armed && session==null) { "Arm receiver and stop any previous session" }
                val service=keyboard ?: error("Receiver keyboard unavailable")
                check(service.currentInputConnection!=null) { "Focus a supported field with GhostKeys selected" }
                sessionFocusRevision=service.focusRevision;jobs.begin();session=UUID.randomUUID().toString().replace("-","")
                reply=JSONObject().put("session",session).put("transfer",stats())
            } } catch(e:Exception){failure=e}finally{done.countDown()}
        }
        if(!done.await(2,TimeUnit.SECONDS)){cancelled.set(true);error("Keyboard did not start; no automatic retry")}
        failure?.let{throw it};return reply ?: error("Keyboard session cancelled")
    }

    fun process(path:String,auth:String,data:JSONObject):JSONObject {
      if(path=="/begin")return beginOnMain(auth,data)
      return synchronized(lock) {

        if (!MessageDigest.isEqual(auth.toByteArray(StandardCharsets.UTF_8),
                "Bearer $token".toByteArray(StandardCharsets.UTF_8))) throw IllegalArgumentException("Invalid token")
        val client = data.optString("client_id", "")
        val reply = JSONObject()
        if (path == "/connect") {
            if (client.length !in 16..128) throw IllegalArgumentException("Invalid sender identity")
            if (connected() && owner != client) throw IllegalArgumentException("Another sender is connected")
            if (owner != client) { characters = 0; words = 0; textBytes = 0; inWord = false }
            owner = client
            lastSeen = System.currentTimeMillis()
        } else {
            touch(client)
            when (path) {
                "/batch_submit" -> return@synchronized jobs.submit(data).put("transfer",stats())
                "/batch_status" -> return@synchronized jobs.snapshot(data.getString("session"),data.getString("id"))
                "/batch_control" -> { require(data.get("paused") is Boolean);return@synchronized jobs.control(data.getString("session"),data.getBoolean("paused")) }
                "/heartbeat" -> Unit
                "/arm" -> { arm(); reply.put("armed", armed).put("state_revision", stateRevision) }
                "/disarm" -> { disarm(); reply.put("armed", armed).put("state_revision", stateRevision) }
                "/key", "/corrected_key" -> {
                    check(!jobs.busy) { "Batch already active" }
                    if (!armed || session == null || data.optString("session") != session)
                        throw IllegalArgumentException("Session ended; start a new send")
                    val char = data.optString("char", "")
                    if (path == "/corrected_key") {
                        val wrong = data.optString("wrong", "")
                        if (char.length != 1 || wrong.length != 1 || !char[0].isLetter() || !wrong[0].isLetter() || wrong == char ||
                            char[0].code > 127 || wrong[0].code > 127)
                            throw IllegalArgumentException("Correction requires two different ASCII letters")
                        applyKey(wrong)
                        val service = keyboard ?: throw IllegalStateException("Receiver keyboard unavailable")
                        val latch = CountDownLatch(1)
                        var removed = false
                        main.post { removed = service.currentInputConnection?.deleteSurroundingText(1, 0) == true; latch.countDown() }
                        if (!latch.await(2, TimeUnit.SECONDS) || !removed) throw IllegalStateException("Correction backspace failed")
                        transmittedBytes += wrong.toByteArray().size + 1
                    }
                    applyKey(char)
                    transmittedBytes += char.toByteArray(StandardCharsets.UTF_8).size
                    record(char)
                }
                "/stop" -> {
                    if (data.optString("session", "") != session) throw IllegalArgumentException("Invalid session")
                    endSession()
                }
                "/disconnect" -> disconnect()
                else -> throw IllegalArgumentException("Unknown operation")
            }
        }
        if (path == "/connect" || path == "/heartbeat") {
            val info = info()
            for (key in info.keys()) reply.put(key, info.get(key))
        }
        reply.put("transfer", stats())
      }
    }

    private fun readLine(input: BufferedInputStream): String {
        val bytes = ArrayList<Byte>()
        while (bytes.size <= 2048) {
            val next = input.read()
            if (next < 0) throw IllegalArgumentException("Incomplete request")
            if (next == 10) return bytes.dropLast(if (bytes.lastOrNull() == 13.toByte()) 1 else 0)
                .toByteArray().toString(StandardCharsets.US_ASCII)
            bytes.add(next.toByte())
        }
        throw IllegalArgumentException("Request header too long")
    }

    private fun serve(socket: Socket) {
        socket.use { client ->
            try {
                client.soTimeout = 3_000
                val input = BufferedInputStream(client.getInputStream())
                val request = readLine(input).split(" ")
                if (request.size != 3 || request[0] != "POST" || !request[2].startsWith("HTTP/1."))
                    throw IllegalArgumentException("Invalid request")
                var auth = ""
                var size = -1
                var headerCount = 0
                while (true) {
                    if (++headerCount > 32) throw IllegalArgumentException("Too many headers")
                    val line = readLine(input)
                    if (line.isEmpty()) break
                    val separator = line.indexOf(':')
                    if (separator < 1) throw IllegalArgumentException("Invalid header")
                    when (line.substring(0, separator).lowercase()) {
                        "authorization" -> auth = line.substring(separator + 1).trim()
                        "content-length" -> size = line.substring(separator + 1).trim().toIntOrNull() ?: -1
                    }
                    if (size > 4096) throw IllegalArgumentException("Invalid request size")
                }
                if (size !in 1..4096) throw IllegalArgumentException("Invalid request size")
                val body = ByteArray(size)
                var position = 0
                while (position < size) {
                    val count = input.read(body, position, size - position)
                    if (count < 0) throw IllegalArgumentException("Incomplete request")
                    position += count
                }
                val response = process(request[1], auth, JSONObject(String(body, StandardCharsets.UTF_8)))
                write(client, 200, response)
            } catch (error: Exception) {
                try { write(client, 400, JSONObject().put("error", DiagnosticCodes.describe(error.message ?: "Request failed")).put("code",DiagnosticCodes.describe(error.message ?: "Request failed").substringBefore(" ·"))) }
                catch (_: Exception) { /* The sender has already closed the connection. */ }
            }
        }
    }

    private fun write(client: Socket, code: Int, json: JSONObject) {
        val bytes = json.toString().toByteArray(StandardCharsets.UTF_8)
        val header = "HTTP/1.1 $code ${if (code == 200) "OK" else "Bad Request"}\r\nContent-Type: application/json\r\nContent-Length: ${bytes.size}\r\nConnection: close\r\n\r\n"
        client.getOutputStream().write(header.toByteArray(StandardCharsets.US_ASCII))
        client.getOutputStream().write(bytes)
        client.getOutputStream().flush()
    }
}

class GhostKeyboard : InputMethodService() {
    var focusRevision: Long = 0
        private set
    override fun onCreate() { super.onCreate(); ReceiverRuntime.attach(this) }
    override fun onDestroy() { ReceiverRuntime.detach(this); super.onDestroy() }
    override fun onStartInput(attribute: EditorInfo?, restarting: Boolean) {
        super.onStartInput(attribute, restarting)
        focusRevision++
    }
    override fun onFinishInput() {
        focusRevision++
        super.onFinishInput()
    }
    override fun onFinishInputView(finishingInput: Boolean) {
        focusRevision++
        super.onFinishInputView(finishingInput)
    }
    override fun onUnbindInput() {
        focusRevision++
        super.onUnbindInput()
    }
    override fun onWindowHidden() {
        focusRevision++
        super.onWindowHidden()
    }
    override fun onCreateInputView(): android.view.View {
        val row = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        row.addView(Button(this).apply {
            text = "GhostKeys · Space"
            setOnClickListener { currentInputConnection?.sendKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_SPACE)); currentInputConnection?.sendKeyEvent(KeyEvent(KeyEvent.ACTION_UP, KeyEvent.KEYCODE_SPACE)) }
        }, LinearLayout.LayoutParams(0, 56.dp, 1f))
        row.addView(Button(this).apply {
            text = "Return"
            setOnClickListener { currentInputConnection?.sendKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_ENTER)); currentInputConnection?.sendKeyEvent(KeyEvent(KeyEvent.ACTION_UP, KeyEvent.KEYCODE_ENTER)) }
        }, LinearLayout.LayoutParams(0, 56.dp, 1f))
        return row
    }
    private val Int.dp: Int get() = (this * resources.displayMetrics.density).toInt()
}
