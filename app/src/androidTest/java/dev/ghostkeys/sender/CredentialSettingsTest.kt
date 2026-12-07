package dev.ghostkeys.sender

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.lifecycle.ViewModelProvider
import org.junit.Assert.*
import org.junit.After
import org.junit.Rule
import org.junit.Test

class CredentialSettingsTest {
    @get:Rule val compose=createAndroidComposeRule<MainActivity>()
    @After fun clearFixtureCredentials() {
        // Do not leak this test's destination into the next UI test.
        Storage(compose.activity.applicationContext).save(Config(),Secrets(),false)
    }
    @Test fun identicalReenteredPasswordCanBeSavedForHidButDoesNotFollowAnotherHost() {
        lateinit var vm:SenderViewModel
        compose.runOnUiThread { vm=ViewModelProvider(compose.activity)[SenderViewModel::class.java] }
        compose.waitUntil(10000) {compose.onAllNodesWithContentDescription("Settings").fetchSemanticsNodes().isNotEmpty()}
        Thread.sleep(2200);compose.waitForIdle()
        val original=Config(host="192.0.2.1",username="previous")
        val secrets=Secrets(password="fixture-password",token="t".repeat(43))
        compose.runOnUiThread {assertTrue(vm.save(original,secrets,false))}
        compose.onNodeWithContentDescription("Settings").performClick()
        compose.onNodeWithTag("settings-Receiver IP").performScrollTo().performTextReplacement("192.0.2.2")
        compose.onNodeWithTag("settings-SSH username").performScrollTo().performTextReplacement("hid")
        compose.onNodeWithTag("settings-Password / passphrase").performScrollTo().performTextClearance()
        compose.onNodeWithTag("settings-Password / passphrase").performTextInput("fixture-password")
        compose.onNodeWithText("Save").performScrollTo().performClick()
        compose.waitUntil(5000) {vm.state.value.config.username=="hid"}
        compose.runOnIdle {
            assertEquals("192.0.2.2",vm.state.value.config.host)
            assertEquals("fixture-password",vm.state.value.secrets.password)
        }
        compose.onNodeWithContentDescription("Settings").performClick()
        compose.onNodeWithTag("settings-Receiver IP").performScrollTo().performTextReplacement("192.0.2.3")
        compose.onNodeWithText("Save").performScrollTo().performClick()
        compose.onNodeWithText("Enter credentials for this destination before saving").assertExists()
        compose.runOnIdle {assertEquals("192.0.2.2",vm.state.value.config.host)}
        compose.onNodeWithContentDescription("Close settings").performClick()
    }
}
