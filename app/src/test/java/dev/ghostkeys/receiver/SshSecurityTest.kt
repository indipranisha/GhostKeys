package dev.ghostkeys.receiver

import dev.ghostkeys.receiver.ssh.LoginLimiter
import dev.ghostkeys.receiver.ssh.PasswordHash
import org.junit.Assert.*
import org.junit.Test

class SshSecurityTest {
    @Test fun passwordsAreSaltedVerifiedAndNotRendered() {
        val password = "fixture-long-password".toCharArray()
        val first = PasswordHash.create(password)
        val second = PasswordHash.create(password)
        assertNotEquals(first.salt, second.salt)
        assertNotEquals(first.digest, second.digest)
        assertTrue(first.verify(password))
        assertFalse(first.verify("incorrect-password".toCharArray()))
        assertFalse(first.verify(CharArray(257) { 'x' }))
        assertFalse(first.toString().contains(first.digest))
        assertFalse(first.copy(iterations = 1).verify(password))
        assertFalse(first.copy(salt = "invalid").verify(password))
    }
    @Test fun shortPasswordsCannotBeCreated() {
        try { PasswordHash.create("short".toCharArray()); fail("Short password accepted") }
        catch (_: IllegalArgumentException) { }
    }
    @Test fun failedLoginBudgetsAreBoundedAndExpire() {
        var now = 0L
        val limiter = LoginLimiter { now }
        repeat(5) { assertTrue(limiter.allowed("one")); limiter.failure("one") }
        assertFalse(limiter.allowed("one"))
        repeat(15) { limiter.failure("peer-$it") }
        assertFalse(limiter.allowed("another"))
        now = 60_001
        assertTrue(limiter.allowed("one"))
        limiter.failure("one"); limiter.success("one")
        assertTrue(limiter.allowed("one"))
    }
}
