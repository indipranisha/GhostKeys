package dev.ghostkeys.sender
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.*
import androidx.compose.ui.graphics.asAndroidBitmap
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
        capture("sender")
        compose.onNodeWithText("Paste text here…").performScrollTo().performTextInput("a  b\nc")
        compose.onNodeWithText("Words: 3  ·  Characters: 6").assertExists()
        compose.onNodeWithText("Select all").performScrollTo().performClick()
        compose.onNodeWithText("Copy").performClick()
        compose.onNodeWithText("Clear").performClick()
        compose.onNodeWithText("Paste").performClick()
        compose.onNodeWithText("Words: 3  ·  Characters: 6").assertExists()
        compose.onNodeWithText("About").performScrollTo()
        compose.onNodeWithText("About").performClick()
        compose.onNodeWithText("Version 1.3.0").assertExists()
        capture("about")
        compose.onNodeWithText("Close").performClick()
        compose.waitUntil(5000) { compose.onAllNodes(isDialog()).fetchSemanticsNodes().isEmpty() && compose.activity.hasWindowFocus() }
        compose.onNodeWithText("Settings").performScrollTo().assertIsDisplayed().performClick()
        compose.waitUntil(5000) { compose.onAllNodesWithText("Connection settings").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithText("Connection settings").assertExists()
        capture("settings")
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
        val pair=java.security.KeyPairGenerator.getInstance("Ed25519","BC").generateKeyPair()
        val signature=java.security.Signature.getInstance("Ed25519","BC")
        signature.initSign(pair.private);signature.update("fixture".toByteArray());val signed=signature.sign()
        signature.initVerify(pair.public);signature.update("fixture".toByteArray());Assert.assertTrue(signature.verify(signed))
    }
    private fun capture(name:String) {
        val ctx=InstrumentationRegistry.getInstrumentation().targetContext
        val dir=java.io.File(ctx.getExternalFilesDir(null),"screenshots").apply { mkdirs() }
        java.io.File(dir,"$name.png").outputStream().use { stream ->
            compose.onAllNodes(isRoot()).onLast().captureToImage().asAndroidBitmap().compress(android.graphics.Bitmap.CompressFormat.PNG,100,stream)
        }
    }

}
