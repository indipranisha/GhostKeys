package dev.ghostkeys.sender

import org.junit.Assert.*
import org.junit.Test

class PairingTest {
    private val token="a".repeat(43)
    @Test fun parsesOnlyThreeConnectionValues() {
        val result=parsePairing("""{"type":"ghostkeys-ssh","version":1,"ip":"192.0.2.4","username":"prateek","token":"$token"}""")
        assertEquals("192.0.2.4",result.ip)
        assertEquals("prateek",result.username)
        assertEquals(token,result.token)
    }
    @Test fun rejectsExtraSecretAndInvalidHost() {
        for (raw in listOf(
            """{"type":"ghostkeys-ssh","version":1,"ip":"192.0.2.4","username":"prateek","token":"$token","password":"secret"}""",
            """{"type":"ghostkeys-ssh","version":1,"ip":"example.com","username":"prateek","token":"$token"}"""
        )) {
            try { parsePairing(raw);fail("Accepted invalid QR") } catch (_: IllegalArgumentException) { }
        }
    }
}
