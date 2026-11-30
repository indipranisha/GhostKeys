package dev.ghostkeys.sender
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.*
import org.junit.*
import org.junit.runner.RunWith
import java.security.Security
import org.bouncycastle.jce.provider.BouncyCastleProvider
import com.jcraft.jsch.JSch

@RunWith(AndroidJUnit4::class)
class DeviceTest {
    @get:Rule val compose=createAndroidComposeRule<MainActivity>()
    @Test fun launchSettingsAboutAndKeystore() {
        compose.waitUntil(10000) { compose.onAllNodesWithText("About").fetchSemanticsNodes().isNotEmpty() }
        Thread.sleep(2200)
        compose.onNodeWithText("About").performClick()
        compose.onNodeWithText("Version 1.3.0").assertExists()
        compose.onNodeWithText("Close").performClick()
        compose.onNodeWithText("Settings").performClick()
        compose.onNodeWithText("Connection settings").assertExists()
        compose.onNodeWithText("Cancel").performScrollTo().performClick()
        val ctx=InstrumentationRegistry.getInstrumentation().targetContext
        val storage=Storage(ctx)
        storage.save(Config(host="192.0.2.10",username="fixture"),Secrets("secret","token","","github"),true)
        Assert.assertEquals("secret",storage.secrets().password)
        val raw=ctx.getSharedPreferences("ghostkeys",0).getString("secrets","")!!
        Assert.assertFalse(raw.contains("secret\""));Assert.assertFalse(raw.contains("token"))
        storage.save(Config(),Secrets(),false)
        // Ensure packaged Android crypto supports the SSH algorithms without external runtime packages.
        Security.removeProvider("BC");Security.addProvider(BouncyCastleProvider())
        Assert.assertNotNull(Class.forName(JSch.getConfig("signature.ed25519")))
        Assert.assertNotNull(Class.forName(JSch.getConfig("curve25519-sha256")))
    }
}
