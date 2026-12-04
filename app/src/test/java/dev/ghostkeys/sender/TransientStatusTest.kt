package dev.ghostkeys.sender

import org.junit.Assert.*
import org.junit.Test

class TransientStatusTest {
    @Test fun errorsUseTemporaryNoticeAndStableConnectionSummary() {
        for(status in listOf("Connection failed: refused","Connection lost","Receiver control failed","Bluetooth connection failed","Nearby devices permission is required","Sending stopped: interrupted")) {
            assertTrue(status,transientErrorStatus(status))
        }
        for(status in listOf("Connected","Network mode ready","Bluetooth keyboard connected","Paused — Start / Resume continues here")) {
            assertFalse(status,transientErrorStatus(status))
        }
        assertEquals("Network disconnected",connectionSummary(ScreenState()))
        assertEquals("Network connected",connectionSummary(ScreenState(connected=true)))
        assertEquals("Bluetooth disconnected",connectionSummary(ScreenState(mode="Bluetooth")))
        assertEquals("Bluetooth connected",connectionSummary(ScreenState(mode="Bluetooth",bluetoothConnected=true)))
    }
}
