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
        internal fun snapshot(context:Context):org.json.JSONObject {
            val value=load(context) ?: error("Set an SSH password first")
            return org.json.JSONObject().put("username",value.username).put("sshPort",value.port)
                .put("_salt",value.password.salt).put("_digest",value.password.digest).put("_iterations",value.password.iterations)
        }
        internal fun restore(context:Context,raw:org.json.JSONObject,receiverPort:Int) {
            val value=SshSettings(raw.getString("username"),raw.getString("sshPort").toInt(),PasswordHash(raw.getString("_salt"),raw.getString("_digest"),raw.getInt("_iterations")))
            value.validate(receiverPort)
            synchronized(SshStatus.lock) {
                check(!SshStatus.active){"Stop SSH before applying a profile"}
                check(prefs(context).edit().putString("username",value.username).putInt("port",value.port).putString("salt",value.password.salt).putString("digest",value.password.digest).putInt("iterations",value.password.iterations).commit())
            }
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
