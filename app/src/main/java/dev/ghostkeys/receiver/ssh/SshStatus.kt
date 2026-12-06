package dev.ghostkeys.receiver.ssh

/** Owner tokens prevent a late service callback from overwriting a newer service's state. */
internal object SshStatus {
    val lock = Any()
    @Volatile private var owner: Any? = null
    @Volatile var active = false; private set
    @Volatile var message = "SSH server stopped"; private set
    @Volatile var running = false; private set
    fun begin(token: Any): Boolean = synchronized(lock) {
        if (active) false else { owner = token; active = true; running = false; message = "Starting SSH server…"; true }
    }
    fun running(token: Any, port: Int) = synchronized(lock) {
        if (owner === token) { running = true; message = "SSH server running · Port: $port" }
    }
    fun stopping(token: Any) = synchronized(lock) {
        if (owner === token) { running = false; message = "Stopping SSH server…" }
    }
    fun finish(token: Any, error: String? = null) = synchronized(lock) {
        if (owner === token) { running = false; active = false; owner = null; message = error ?: "SSH server stopped" }
    }
}
