package dev.ghostkeys.receiver.ssh

/** Bounded process-wide failed-login budget. No addresses, usernames or passwords logged. */
internal class LoginLimiter(private val clock: () -> Long = { System.nanoTime() / 1_000_000 }) {
    private data class Window(val since: Long, var failures: Int = 0)
    private var total = Window(clock())
    private val peers = LinkedHashMap<String, Window>()
    @Synchronized fun allowed(peer: String): Boolean {
        val now = clock()
        if (now - total.since >= 60_000) total = Window(now)
        peers.entries.removeAll { now - it.value.since >= 60_000 }
        if (!peers.containsKey(peer) && peers.size >= 128) return false
        return total.failures < 20 && (peers[peer]?.failures ?: 0) < 5
    }
    @Synchronized fun failure(peer: String) {
        if (!allowed(peer)) return
        peers.getOrPut(peer) { Window(clock()) }.failures++
        total.failures++
    }
    @Synchronized fun success(peer: String) { peers.remove(peer) }
}
