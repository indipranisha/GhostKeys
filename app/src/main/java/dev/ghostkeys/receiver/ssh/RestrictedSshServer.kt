package dev.ghostkeys.receiver.ssh

import java.net.InetSocketAddress
import java.security.KeyPair
import java.security.MessageDigest
import java.time.Duration
import java.util.concurrent.Semaphore
import org.apache.sshd.server.SshServer
import org.apache.sshd.server.auth.password.UserAuthPasswordFactory
import org.apache.sshd.server.forward.DirectTcpipFactory
import org.apache.sshd.server.forward.ForwardingFilter
import org.apache.sshd.server.forward.TcpForwardingFilter
import org.apache.sshd.common.session.Session
import org.apache.sshd.common.session.SessionListener
import org.apache.sshd.common.util.net.SshdSocketAddress
import org.apache.sshd.common.io.nio2.Nio2ServiceFactoryFactory
import org.apache.sshd.common.keyprovider.KeyPairProvider
import org.apache.sshd.common.util.security.SecurityUtils
import org.apache.sshd.core.CoreModuleProperties

/** Only authenticated direct-tcpip to the current GhostKeys backend is supported. */
internal class RestrictedSshServer(
    private val settings: SshSettings,
    private val receiverPort: Int,
    private val hostKey: KeyPair,
    private val receiverReady: () -> Boolean,
    private val bindHost: String = "0.0.0.0"
) : AutoCloseable {
    private val server = run {
        System.setProperty(SecurityUtils.REGISTER_BOUNCY_CASTLE_PROP, "false")
        SecurityUtils.setAPrioriDisabledProvider(SecurityUtils.BOUNCY_CASTLE, true)
        SshServer.setUpDefaultServer()
    }
    private val sessions = HashSet<Session>()
    private val limiter = LoginLimiter()
    private val hashing = Semaphore(2)
    @Volatile private var accepting = false
    val port: Int get() = server.port
    fun start() {
        settings.validate(receiverPort)
        // Use Android's JCA providers; do not discover/replace Android's bundled BC provider.
        server.host = bindHost; server.port = settings.port
        server.ioServiceFactoryFactory = Nio2ServiceFactoryFactory()
        server.keyPairProvider = KeyPairProvider.wrap(hostKey)
        server.userAuthFactories = listOf(UserAuthPasswordFactory.INSTANCE)
        server.channelFactories = listOf(DirectTcpipFactory.INSTANCE)
        server.shellFactory = null; server.commandFactory = null; server.subsystemFactories = emptyList()
        server.agentFactory = null
        server.passwordAuthenticator = org.apache.sshd.server.auth.password.PasswordAuthenticator { username, password, session ->
            val peer = (session.remoteAddress as? InetSocketAddress)?.address?.hostAddress ?: "unknown"
            if (username.length !in 1..32 || password.length > 256) { limiter.failure(peer); false }
            else if (!accepting || !limiter.allowed(peer) || !hashing.tryAcquire()) false
            else try {
                val chars = password.toCharArray()
                val validPassword = try { settings.password.verify(chars) } finally { chars.fill('\u0000') }
                val validUser = MessageDigest.isEqual(username.toByteArray(Charsets.UTF_8), settings.username.toByteArray(Charsets.UTF_8))
                val valid = accepting && validPassword && validUser
                if (valid) limiter.success(peer) else limiter.failure(peer)
                valid
            } finally { hashing.release() }
        }
        server.forwardingFilter = object : ForwardingFilter {
            override fun canConnect(type: TcpForwardingFilter.Type, address: SshdSocketAddress, session: Session): Boolean =
                accepting && receiverReady() && type == TcpForwardingFilter.Type.Direct && address.hostName == "127.0.0.1" && address.port == receiverPort
            override fun canListen(address: SshdSocketAddress, session: Session) = false
            override fun canForwardAgent(session: Session, requestType: String) = false
            override fun canForwardX11(session: Session, requestType: String) = false
        }
        server.addSessionListener(object : SessionListener {
            override fun sessionCreated(session: Session) {
                val permitted = synchronized(sessions) { if (!accepting || sessions.size >= 16) false else sessions.add(session) }
                if (!permitted) session.close(true)
            }
            override fun sessionClosed(session: Session) { synchronized(sessions) { sessions.remove(session) } }
        })
        CoreModuleProperties.AUTH_TIMEOUT.set(server, Duration.ofSeconds(20))
        CoreModuleProperties.IDLE_TIMEOUT.set(server, Duration.ofMinutes(2))
        CoreModuleProperties.MAX_CONCURRENT_SESSIONS.set(server, 4)
        CoreModuleProperties.MAX_CONCURRENT_CHANNELS.set(server, 8)
        accepting = true
        try { server.start() } catch (error: Exception) { close(); throw error }
    }
    fun denyNewConnections() { accepting = false }
    override fun close() { accepting = false; server.stop(true) }
}
