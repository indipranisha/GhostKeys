package dev.ghostkeys.receiver

import com.jcraft.jsch.ChannelDirectTCPIP
import com.jcraft.jsch.JSch
import com.jcraft.jsch.JSchException
import dev.ghostkeys.receiver.ssh.PasswordHash
import dev.ghostkeys.receiver.ssh.RestrictedSshServer
import dev.ghostkeys.receiver.ssh.SshSettings
import java.net.ServerSocket
import java.security.KeyPairGenerator
import java.security.spec.ECGenParameterSpec
import org.apache.sshd.common.config.keys.PublicKeyEntry
import org.junit.Assert.*
import org.junit.Test
import kotlin.concurrent.thread

class SshForwardingTest {
    @Test fun realSshOnlyAllowsPinnedAuthenticatedReceiverForwarding() {
        val backend = ServerSocket(0)
        val fixture = thread(isDaemon = true) {
            while (!backend.isClosed) try {
                backend.accept().use { it.getOutputStream().write("fixture-backend".toByteArray()) }
            } catch (_: Exception) { }
        }
        val keys = KeyPairGenerator.getInstance("EC").apply { initialize(ECGenParameterSpec("secp256r1")) }.generateKeyPair()
        val port = ServerSocket(0).use { it.localPort }
        val settings = SshSettings("fixture", port, PasswordHash.create("fixture-long-password".toCharArray()))
        val server = RestrictedSshServer(settings, backend.localPort, keys, { true }, "127.0.0.1")
        fun session(password: String, username: String = "fixture", expected: java.security.PublicKey = keys.public) = JSch().apply {
            setKnownHosts(("[127.0.0.1]:$port " + PublicKeyEntry.toString(expected) + "\n").byteInputStream())
        }.getSession(username, "127.0.0.1", port).apply {
            setPassword(password); setConfig("StrictHostKeyChecking", "yes"); setConfig("PreferredAuthentications", "password"); connect(20_000)
        }
        try {
            server.start()
            try { session("wrong-password").disconnect(); fail("Wrong password accepted") } catch (_: JSchException) { }
            try { session("fixture-long-password", username = "other").disconnect(); fail("Wrong username accepted") } catch (_: JSchException) { }
            val other = KeyPairGenerator.getInstance("EC").apply { initialize(ECGenParameterSpec("secp256r1")) }.generateKeyPair()
            try { session("fixture-long-password", expected = other.public).disconnect(); fail("Changed host key accepted") } catch (_: JSchException) { }
            val client = session("fixture-long-password")
            try {
                val channel = client.openChannel("direct-tcpip") as ChannelDirectTCPIP
                channel.setHost("127.0.0.1"); channel.setPort(backend.localPort)
                val input = channel.inputStream
                channel.connect(10_000)
                assertEquals("fixture-backend", input.bufferedReader().readText())
                channel.disconnect()
                for (host in listOf("localhost", "192.168.1.1", "::1")) {
                    val denied = client.openChannel("direct-tcpip") as ChannelDirectTCPIP
                    denied.setHost(host); denied.setPort(backend.localPort)
                    try { denied.connect(5_000); fail("Unexpected forwarding host allowed") } catch (_: JSchException) { }
                    finally { denied.disconnect() }
                }
                val wrongPort = client.openChannel("direct-tcpip") as ChannelDirectTCPIP
                wrongPort.setHost("127.0.0.1"); wrongPort.setPort(backend.localPort + if (backend.localPort < 65535) 1 else -1)
                try { wrongPort.connect(5_000); fail("Wrong port allowed") } catch (_: JSchException) { }
                finally { wrongPort.disconnect() }
                try { client.openChannel("session").connect(5_000); fail("Terminal/session channel allowed") } catch (_: JSchException) { }
                try { client.setPortForwardingR(0, "127.0.0.1", backend.localPort); fail("Remote forwarding allowed") } catch (_: JSchException) { }
            } finally { client.disconnect() }
            // Closing and restarting with the same key preserves trust.
            server.close()
        } finally { server.close(); backend.close(); fixture.join(1_000) }
    }
}
