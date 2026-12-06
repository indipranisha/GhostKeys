package dev.ghostkeys.receiver.ssh

import android.content.Context

internal data class SshSettings(val username: String, val port: Int, val password: PasswordHash) {
    fun validate(receiverPort: Int) {
        require(password.isValid()) { "Set a new SSH password; the saved password verifier is invalid" }
        require(Regex("[A-Za-z][A-Za-z0-9_.-]{0,31}").matches(username)) { "Use a username starting with a letter, followed by letters, numbers, dot, dash or underscore (32 characters maximum)" }
        require(port in 1024..65535 && port != receiverPort) { "Use an SSH port from 1024–65535 different from Receiver Port" }
    }
    companion object {
        private fun prefs(context: Context) = context.applicationContext.getSharedPreferences("embedded-ssh", Context.MODE_PRIVATE)
        fun load(context: Context): SshSettings? {
            val p = prefs(context)
            val salt = p.getString("salt", null) ?: return null
            val digest = p.getString("digest", null) ?: return null
            return SshSettings(p.getString("username", "ghostkeys") ?: "ghostkeys", p.getInt("port", 8022), PasswordHash(salt, digest, p.getInt("iterations", 0)))
        }
        /** Hash on a worker, then atomically replace the profile only while stopped. */
        fun save(context: Context, username: String, port: Int, password: CharArray, receiverPort: Int) {
            synchronized(SshStatus.lock) { check(!SshStatus.active) { "Stop the SSH server before changing settings" } }
            val hash = if (password.isNotEmpty()) PasswordHash.create(password) else load(context)?.password
                ?: throw IllegalArgumentException("Set an SSH password before starting the server")
            val settings = SshSettings(username, port, hash).also { it.validate(receiverPort) }
            synchronized(SshStatus.lock) {
                check(!SshStatus.active) { "Stop the SSH server before changing settings" }
                check(prefs(context).edit().putString("username", settings.username).putInt("port", port)
                    .putString("salt", hash.salt).putString("digest", hash.digest).putInt("iterations", hash.iterations).commit()) { "SSH settings could not be saved" }
            }
        }
    }
}
