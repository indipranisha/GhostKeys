package dev.ghostkeys.sender

import com.jcraft.jsch.*
import org.bouncycastle.jce.provider.BouncyCastleProvider
import org.json.JSONObject
import java.io.File
import java.net.Inet4Address
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.Socket
import java.security.MessageDigest
import java.security.Security
import java.util.Base64
import java.util.UUID
import java.util.concurrent.TimeUnit
import okhttp3.OkHttpClient
import okhttp3.ConnectionPool
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.MediaType.Companion.toMediaType

interface ReceiverApi { val features:Set<String> get()=emptySet(); fun request(path: String, data: JSONObject = JSONObject()): JSONObject }
class SshReceiver(private val dir: File, private val config: Config, private val secrets: Secrets,
                  private val confirm: (String) -> Boolean) : ReceiverApi, AutoCloseable {
    @Volatile private var session: Session? = null
    @Volatile private var networkSocket: Socket? = null
    private val http = OkHttpClient.Builder().connectTimeout(3,TimeUnit.SECONDS).readTimeout(3,TimeUnit.SECONDS)
        .callTimeout(4,TimeUnit.SECONDS).connectionPool(ConnectionPool(4,1,TimeUnit.SECONDS)).retryOnConnectionFailure(false).proxy(java.net.Proxy.NO_PROXY).build()
    private val identity = UUID.randomUUID().toString()
    override var features:Set<String> = emptySet();private set
    var senderIp = "—"; private set
    fun connect(): JSONObject {
        var stage="SSH setup"
        try {
        config.validate(true);require(secrets.token.isNotBlank()) { "Receiver token is required" }
        synchronized(SshReceiver::class.java) {
            if (Security.getProvider("BC") !is BouncyCastleProvider) {
                Security.removeProvider("BC");Security.addProvider(BouncyCastleProvider())
            }
        }
        val known = File(dir,"known_hosts").apply { if(!exists()) writeText("") }
        val jsch = JSch();jsch.setKnownHosts(known.absolutePath)
        if (secrets.privateKey.isNotBlank()) jsch.addIdentity("ghostkeys",secrets.privateKey.toByteArray(),null,secrets.password.toByteArray())
        val s = jsch.getSession(config.username,config.host,config.sshPort);session = s
        s.setPassword(secrets.password);s.timeout = 4000;s.serverAliveInterval = 1000;s.serverAliveCountMax = 3
        s.setConfig("StrictHostKeyChecking","ask")
        s.setConfig("PreferredAuthentications","publickey,keyboard-interactive,password")
        s.userInfo = object : UserInfo, UIKeyboardInteractive {
            override fun getPassword() = secrets.password
            override fun getPassphrase() = secrets.password
            override fun promptPassword(message: String?) = secrets.password.isNotEmpty()
            override fun promptPassphrase(message: String?) = secrets.password.isNotEmpty()
            override fun showMessage(message: String?) {}
            override fun promptYesNo(message: String?): Boolean {
                val key = s.hostKey ?: return false
                // Changed keys are rejected instead of replacing a previously trusted host.
                if (message?.contains("changed",ignoreCase=true) == true) return false
                val fingerprint = "SHA256:"+Base64.getEncoder().withoutPadding().encodeToString(MessageDigest.getInstance("SHA-256").digest(Base64.getDecoder().decode(key.key)))
                return confirm("${config.host}:${config.sshPort}\n$fingerprint\nVerify this fingerprint on the receiver before trusting it.")
            }
            override fun promptKeyboardInteractive(destination:String?, name:String?, instruction:String?, prompt:Array<out String>?, echo:BooleanArray?):Array<String>? {
                if (prompt == null || prompt.size != 1 || echo?.any { it } == true) return null
                return arrayOf(secrets.password)
            }
        }
        val address = InetAddress.getByName(config.host);require(address is Inet4Address) { "IPv4 is required" }
        val socket = Socket();networkSocket=socket;stage="SSH network";socket.connect(InetSocketAddress(address,config.sshPort),5000);senderIp = socket.localAddress.hostAddress ?: "—"
        // JSch's socket factory preserves the selected IPv4 connection.
        s.setSocketFactory(object : SocketFactory {
            override fun createSocket(host:String?,port:Int) = socket
            override fun getInputStream(sock:Socket) = sock.getInputStream()
            override fun getOutputStream(sock:Socket) = sock.getOutputStream()
        })
        try {
            stage="SSH authentication";s.connect(8000)
            stage="SSH forwarding"
            s.setPortForwardingL("127.0.0.1",config.localPort,"127.0.0.1",config.receiverPort)
            stage="Receiver authentication"
            val reply = request("connect",JSONObject().put("peer",JSONObject().put("ip",senderIp).put("receiver_host",config.host)
                .put("ssh_port",config.sshPort).put("local_port",config.localPort)
                .put("sender_os","Android").put("sender_version",BuildConfig.VERSION_NAME)
                .put("sender_device",android.os.Build.MANUFACTURER+" "+android.os.Build.MODEL)))
            features = reply.optJSONArray("features")?.let { a -> (0 until a.length()).map { a.getString(it) }.toSet() } ?: emptySet()
            require(features.containsAll(setOf("persistent_arming_v2","remote_arm","transfer_stats_v1","corrected_key"))) { "Update the receiver before connecting" }
            return reply
        } catch (e:Exception) { socket.close();close();throw e }
        } catch (e:Exception) { close();throw IllegalStateException("$stage failed: ${e.message ?: "check connection and settings"}",e) }
    }
    override fun request(path:String,data:JSONObject):JSONObject {
        check(session?.isConnected == true) { "SSH disconnected" }
        val body = JSONObject(data.toString()).put("client_id",identity).toString().toRequestBody("application/json".toMediaType())
        val req = Request.Builder().url("http://127.0.0.1:${config.localPort}/$path").header("Authorization","Bearer ${secrets.token}").post(body).build()
        http.newCall(req).execute().use { response ->
            val raw = response.body?.string() ?: error("Empty receiver response")
            require(raw.length <= 65536) { "Invalid receiver response" }
            val reply = JSONObject(raw)
            check(response.isSuccessful) { reply.optString("error","Receiver rejected request") }
            if(path=="connect" || path=="heartbeat") features=reply.optJSONArray("features")?.let { a->(0 until a.length()).map { a.getString(it) }.toSet() } ?: emptySet()
            return reply
        }
    }
    override fun close() { session?.disconnect();session=null;networkSocket?.close();networkSocket=null;http.dispatcher.cancelAll();http.connectionPool.evictAll() }
}
