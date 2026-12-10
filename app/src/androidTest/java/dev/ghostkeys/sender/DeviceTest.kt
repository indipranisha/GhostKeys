package dev.ghostkeys.sender
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.*
import androidx.compose.ui.semantics.SemanticsActions
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import org.junit.*
import org.junit.runner.RunWith
import java.security.Security
import org.bouncycastle.jce.provider.BouncyCastleProvider
import com.jcraft.jsch.JSch

@RunWith(AndroidJUnit4::class)
class DeviceTest {
    @get:Rule val compose=createAndroidComposeRule<MainActivity>()
    @Test fun launchSettingsAboutAndKeystore() {
        compose.waitUntil(10000) { compose.onAllNodesWithContentDescription("About").fetchSemanticsNodes().isNotEmpty() }
        // The real app uses wall time; Compose tests drive animations with a virtual clock.
        Thread.sleep(2200)
        compose.mainClock.advanceTimeBy(2500)
        compose.waitForIdle()
        compose.waitUntil(10000) { runCatching { compose.onNodeWithText("Sender${if(BuildConfig.IS_PREVIEW) " Preview" else ""} | v${BuildConfig.VERSION_NAME}").assertExists() }.isSuccess }
        compose.onAllNodesWithContentDescription("GhostKeys",useUnmergedTree=true).assertCountEquals(0)
        compose.onNodeWithText("Sender${if(BuildConfig.IS_PREVIEW) " Preview" else ""} | v${BuildConfig.VERSION_NAME}").assertExists()
        Assert.assertTrue("System navigation must use dark controls on the light background",WindowCompat.getInsetsController(compose.activity.window,compose.activity.window.decorView).isAppearanceLightNavigationBars)
        Assert.assertTrue("Status controls must contrast with the light background",WindowCompat.getInsetsController(compose.activity.window,compose.activity.window.decorView).isAppearanceLightStatusBars)
        capture("sender")
        // Both connection controls remain visible and usable on the narrow CI phone.
        val bounds=listOf("status-ssh","status-receiver").map {
            compose.onNodeWithTag(it).assertIsDisplayed().fetchSemanticsNode().boundsInRoot
        }
        Assert.assertEquals(bounds.first().top,bounds.last().top,1f)
        Assert.assertEquals(bounds.first().bottom,bounds.last().bottom,1f)
        Assert.assertTrue(bounds.first().right<=bounds.last().left)
        compose.onNodeWithTag("sender-editor").performScrollTo().performTextInput("a  b\nc")
        assertCounts("Words: 3  ·  Characters: 6  ·  Spaces: 2  ·  Sentences: 0")
        hideKeyboard()
        compose.onNodeWithContentDescription("Select all").performScrollTo().performClick()
        compose.onNodeWithContentDescription("Copy").performScrollTo().performClick()
        compose.onNodeWithContentDescription("Clear").performScrollTo().performClick()
        compose.onNodeWithContentDescription("Paste").performScrollTo().performClick()
        assertCounts("Words: 3  ·  Characters: 6  ·  Spaces: 2  ·  Sentences: 0")
        compose.onNodeWithContentDescription("Select all").performScrollTo().performClick()
        compose.onNodeWithContentDescription("Cut").performScrollTo().performClick()
        assertCounts("Words: 0  ·  Characters: 0  ·  Spaces: 0  ·  Sentences: 0")
        compose.onNodeWithContentDescription("Undo").performScrollTo().performClick()
        assertCounts("Words: 3  ·  Characters: 6  ·  Spaces: 2  ·  Sentences: 0")
        hideKeyboard()
        compose.onNodeWithTag("preference-Words per minute").performScrollTo().performTextReplacement("100")
        compose.onNodeWithTag("preference-Start countdown (ms)").performScrollTo().performTextReplacement("1000")
        hideKeyboard()
        compose.onNodeWithText("Humanise").performScrollTo()
        compose.onNodeWithText("Humanise").performSemanticsAction(SemanticsActions.OnClick) { it() }
        compose.waitUntil(10000) { compose.onAllNodesWithTag("preference-N chars (0 = off)").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithTag("preference-N chars (0 = off)").performScrollTo().performTextReplacement("17")
        compose.onNodeWithTag("preference-Min (ms)").performScrollTo().performTextReplacement("500")
        compose.onNodeWithTag("preference-Max (ms)").performScrollTo().performTextReplacement("1500")
        compose.onNodeWithTag("preference-Rate %").performScrollTo().performTextReplacement("8")
        hideKeyboard()
        compose.onNodeWithText("Typing preferences").performScrollTo()
        capture("humanise")
        compose.onNodeWithText("Timing").performScrollTo()
        compose.onNodeWithText("Timing").performSemanticsAction(SemanticsActions.OnClick) { it() }
        compose.onNodeWithTag("preference-Words per minute").assertTextContains("100")
        compose.onNodeWithTag("preference-Start countdown (ms)").assertTextContains("1000")
        compose.onNodeWithContentDescription("About").performScrollTo().assertIsDisplayed()
        compose.onNodeWithContentDescription("About").performClick()
        compose.onNode(hasText("Sender | v${BuildConfig.VERSION_NAME}") and hasAnyAncestor(isDialog())).assertExists()
        compose.onNodeWithText("Developer on LinkedIn").assertHasClickAction()
        capture("about")
        compose.onNodeWithContentDescription("Close About").performClick()
        compose.waitUntil(10000) { compose.onAllNodes(isDialog()).fetchSemanticsNodes().isEmpty() }
        hideKeyboard()
        compose.waitUntil(10000) { compose.activity.hasWindowFocus() }
        compose.onNodeWithContentDescription("Settings").performScrollTo().assertIsDisplayed()
        compose.waitUntil(5000) { runCatching { compose.onNodeWithContentDescription("Settings").performScrollTo().assertIsDisplayed() }.isSuccess }
        compose.onNodeWithContentDescription("Settings").performClick()
        compose.waitUntil(5000) { compose.onAllNodesWithText("Settings").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithText("Settings").assertExists()
        compose.onNodeWithTag("mode-ssh").assertIsSelected()
        compose.onNodeWithTag("mode-bluetooth").assertIsNotSelected()
        compose.onNodeWithContentDescription("Scan receiver QR").assertIsEnabled()
        capture("settings")
        compose.onNodeWithTag("settings-Receiver IP").performScrollTo().performTextInput("192.0.2.10")
        compose.onNodeWithTag("settings-SSH username").performScrollTo().performTextInput("fixture")
        compose.onNodeWithTag("settings-Password / passphrase").performScrollTo().performTextInput("memory-only")
        compose.activity.getSystemService(android.content.ClipboardManager::class.java)
            .setPrimaryClip(android.content.ClipData.newPlainText("receiver token","fixture-token"))
        compose.onNodeWithContentDescription("Paste receiver token").performScrollTo().performClick()
        compose.onNodeWithTag("settings-Receiver token").assertTextContains("fixture-token")
        hideKeyboard()
        val rememberToggle=compose.onNode(isToggleable()).performScrollTo()
        // Assert the visible setting: a brand-new ViewModel's default can precede
        // the first persisted ordinary typing preferences.
        if(compose.onAllNodes(isToggleable() and isOn()).fetchSemanticsNodes().isNotEmpty())rememberToggle.performClick()
        rememberToggle.assertIsOff()
        hideKeyboard()
        compose.onNodeWithText("Save").performScrollTo()
        capture("settings-actions")
        compose.onNodeWithText("Save").performClick()
        compose.waitUntil(5000) { compose.onAllNodes(isDialog()).fetchSemanticsNodes().isEmpty() }
        hideKeyboard()
        compose.onNodeWithContentDescription("Settings").performScrollTo().assertIsDisplayed().performClick()
        compose.onNode(isToggleable()).performScrollTo().assertIsOff()
        compose.onNodeWithContentDescription("Close settings").performClick()
        compose.activityRule.scenario.recreate()
        compose.waitUntil(10000) { compose.onAllNodesWithText("Words: 3  ·  Characters: 6  ·  Spaces: 2  ·  Sentences: 0").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithTag("sender-editor").assertTextContains("a  b\nc")
        val ctx=InstrumentationRegistry.getInstrumentation().targetContext
        val storage=Storage(ctx)
        Assert.assertEquals(100,storage.config().wpm)
        Assert.assertEquals(1000,storage.config().countdown)
        Assert.assertEquals(17,storage.config().frequency)
        Assert.assertFalse(storage.remembersSecrets())
        Assert.assertEquals(Secrets(),storage.secrets())
        storage.save(Config(host="192.0.2.10",username="fixture"),Secrets("secret","token",""),true)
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
    private fun assertCounts(expected:String) {
        // Native IME window attachment on API 31 can briefly detach the
        // semantics root. Wait for the real updated count, without skipping
        // the assertion or replacing the app's event-driven count logic.
        compose.waitUntil(10000) {
            runCatching { compose.onNodeWithText(expected).assertExists() }.isSuccess
        }
        compose.onNodeWithText(expected).assertExists()
    }
    private fun hideKeyboard() {
        // A settings Dialog owns a different Window from activity.window.
        // Dismiss the actual system IME, using synchronous native input dispatch.
        val automation=InstrumentationRegistry.getInstrumentation().uiAutomation
        val flags=automation.serviceInfo.flags
        automation.serviceInfo=automation.serviceInfo.apply {
            this.flags=this.flags or android.accessibilityservice.AccessibilityServiceInfo.FLAG_RETRIEVE_INTERACTIVE_WINDOWS
        }
        try {
            fun imeVisible()=automation.windows.any { it.type==android.view.accessibility.AccessibilityWindowInfo.TYPE_INPUT_METHOD }
            if(imeVisible()) {
                val now=android.os.SystemClock.uptimeMillis()
                Assert.assertTrue(automation.injectInputEvent(android.view.KeyEvent(now,now,android.view.KeyEvent.ACTION_DOWN,android.view.KeyEvent.KEYCODE_BACK,0),true))
                Assert.assertTrue(automation.injectInputEvent(android.view.KeyEvent(now,now,android.view.KeyEvent.ACTION_UP,android.view.KeyEvent.KEYCODE_BACK,0),true))
                val deadline=System.currentTimeMillis()+10000
                while(imeVisible() && System.currentTimeMillis()<deadline)Thread.sleep(100)
                Assert.assertFalse("The focused window's system keyboard must close",imeVisible())
            }
        } finally {
            automation.serviceInfo=automation.serviceInfo.apply { this.flags=flags }
        }
        compose.waitForIdle()
    }
    private fun capture(name:String) {
        compose.mainClock.advanceTimeBy(500)
        compose.waitForIdle()
        val instrumentation=InstrumentationRegistry.getInstrumentation()
        instrumentation.waitForIdleSync()
        // Native dialog/window redraws are outside Compose's virtual frame clock.
        Thread.sleep(500)
        val ctx=instrumentation.targetContext
        val dir=java.io.File(ctx.getExternalFilesDir(null),"screenshots").apply { mkdirs() }
        val bitmap=checkNotNull(instrumentation.uiAutomation.takeScreenshot()) { "Native screenshot unavailable" }
        java.io.File(dir,"$name.png").outputStream().use { stream ->
            check(bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,stream))
        }
        bitmap.recycle()
    }

}
