package dev.ghostkeys.receiver

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class ReceiverProtocolTest {
    @Test fun tokenAndSingleSenderAreEnforced() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        ReceiverRuntime.initialize(context)
        val old = ReceiverRuntime.token()
        val first = JSONObject().put("client_id", "android-test-sender-001")
        val second = JSONObject().put("client_id", "android-test-sender-002")
        assertFails { ReceiverRuntime.process("/connect", "Bearer invalid", first) }
        val reply = ReceiverRuntime.process("/connect", "Bearer $old", first)
        assertEquals(BuildConfig.VERSION_NAME, reply.getString("version"))
        assertTrue(reply.getJSONArray("features").toString().contains("persistent_arming_v2"))
        assertFails { ReceiverRuntime.process("/connect", "Bearer $old", second) }
        assertFalse(ReceiverRuntime.armed())
        ReceiverRuntime.process("/arm", "Bearer $old", first)
        assertTrue(ReceiverRuntime.armed())
        assertTrue(ReceiverRuntime.rotateToken(context))
        assertNotEquals(old, ReceiverRuntime.token())
        assertFails { ReceiverRuntime.process("/heartbeat", "Bearer $old", first) }
        assertFalse(ReceiverRuntime.connected())
        assertTrue(ReceiverRuntime.armed())
        ReceiverRuntime.disarm()
    }

    private fun assertFails(block: () -> Unit) {
        try { block(); fail("Expected request to fail") }
        catch (_: IllegalArgumentException) { }
        catch (_: IllegalStateException) { }
    }
}
