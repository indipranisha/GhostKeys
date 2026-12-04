package dev.ghostkeys.sender

import org.junit.Assert.*
import org.junit.Test

class HidKeysTest {
    @Test fun supportsAsciiUSKeyboardAndReturnSpace() {
        assertEquals(4,hidKey('a')!!.usage)
        assertTrue(hidKey('A')!!.shift)
        assertEquals(44,hidKey(' ')!!.usage)
        assertEquals(40,hidKey('\n')!!.usage)
        validateHidText("Hello, world!\n")
    }
    @Test fun rejectsUnicodeBeforeAnyKeyIsSent() {
        assertNull(hidKey('é'))
        try { validateHidText("aé");fail("accepted Unicode") } catch (_:IllegalArgumentException) { }
    }
}
