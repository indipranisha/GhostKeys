package dev.ghostkeys.receiver.ssh

import java.security.MessageDigest
import java.security.SecureRandom
import java.util.Base64
import javax.crypto.SecretKeyFactory
import javax.crypto.spec.PBEKeySpec

/** Versioned, salted verifier; plaintext passwords are never persisted. */
internal data class PasswordHash(val salt: String, val digest: String, val iterations: Int = ITERATIONS) {
    override fun toString(): String = "PasswordHash([redacted])"
    fun isValid(): Boolean = try {
        iterations == ITERATIONS && salt.length == 44 && digest.length == 44 &&
            Base64.getDecoder().decode(salt).size == 32 && Base64.getDecoder().decode(digest).size == 32
    } catch (_: IllegalArgumentException) { false }
    fun verify(password: CharArray): Boolean {
        if (!isValid() || password.size > 256) return false
        return try {
            val expected = Base64.getDecoder().decode(digest)
            val decodedSalt = Base64.getDecoder().decode(salt)
            if (expected.size != 32 || decodedSalt.size != 32) false
            else MessageDigest.isEqual(expected, derive(password, decodedSalt, iterations))
        } catch (_: IllegalArgumentException) { false }
    }
    companion object {
        const val ITERATIONS = 600_000
        fun create(password: CharArray): PasswordHash {
            require(password.size in 12..256) { "Use a password of 12–256 characters" }
            val salt = ByteArray(32).also { SecureRandom().nextBytes(it) }
            return PasswordHash(Base64.getEncoder().encodeToString(salt), Base64.getEncoder().encodeToString(derive(password, salt, ITERATIONS)))
        }
        private fun derive(password: CharArray, salt: ByteArray, iterations: Int): ByteArray {
            val spec = PBEKeySpec(password, salt, iterations, 256)
            return try { SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).encoded }
            finally { spec.clearPassword() }
        }
    }
}
