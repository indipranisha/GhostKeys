package dev.ghostkeys.sender

import android.net.TrafficStats
import android.os.SystemClock
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.semantics.SemanticsActions
import androidx.lifecycle.ViewModelProvider
import org.junit.*
import org.junit.Assert.*
import org.json.JSONObject
import java.io.File

/** Real UI → ViewModel → encrypted SSH → isolated recording receiver. Never OS keyboard input. */
class NetworkUiTest {
    @get:Rule val compose=createAndroidComposeRule<MainActivity>()

    @Test fun connectsArmsPausesResumesAndReconnectsWithoutLosingTrust() {
        lateinit var vm:SenderViewModel
        compose.runOnUiThread { vm=ViewModelProvider(compose.activity)[SenderViewModel::class.java] }
        compose.waitUntil(10000) { compose.onAllNodesWithContentDescription("About").fetchSemanticsNodes().isNotEmpty() }
        Thread.sleep(2200);compose.mainClock.advanceTimeBy(2500);compose.waitForIdle()
        val context=compose.activity.applicationContext
        File(context.filesDir,"known_hosts").delete()
        // Leave time for device UI synchronization to click Pause before completion.
        // The JVM cases independently cover the maximum 800 WPM value.
        val config=Config(host="10.0.2.2",sshPort=2222,username="gk-fixture",localPort=18775,wpm=100,countdown=0,frequency=0,batchMode=true,batchSize=64)
        val secrets=Secrets(password="ephemeral-fixture-password",token="fixture-"+"a".repeat(40))
        compose.runOnUiThread { assertTrue(vm.save(config,secrets,false)) }
        val uid=context.applicationInfo.uid
        val tx=TrafficStats.getUidTxBytes(uid);val rx=TrafficStats.getUidRxBytes(uid)
        var duration=0L
        try {
            for(cycle in 0..2) {
                compose.onNodeWithTag("status-ssh").performSemanticsAction(SemanticsActions.OnClick) {it()}
                compose.waitUntil(15000) { vm.state.value.hostPrompt!=null || vm.state.value.connected || !vm.state.value.busy }
                if(cycle==0) {
                    assertNotNull("First host must require explicit trust",vm.state.value.hostPrompt)
                    // The prompt's model state precedes the dialog's merged
                    // semantics tree on slower devices. Require the real trust
                    // button to be visible/enabled before explicitly accepting.
                    compose.waitUntil(10000) {
                        runCatching { compose.onNodeWithText("Trust host").assertIsDisplayed().assertIsEnabled() }.isSuccess
                    }
                    compose.onNodeWithText("Trust host").performSemanticsAction(SemanticsActions.OnClick) {it()}
                } else assertNull("Trusted reconnect must not ask again",vm.state.value.hostPrompt)
                compose.waitUntil(15000) {vm.state.value.connected&&!vm.state.value.busy}
                compose.onNodeWithContentDescription("Network: Connected").assertExists()
                compose.onNodeWithTag("status-receiver").performSemanticsAction(SemanticsActions.OnClick) {it()}
                compose.waitUntil(10000) {vm.state.value.armed==true&&!vm.state.value.busy}
                compose.onNodeWithContentDescription("Receiver: Armed").assertExists()
                if(cycle==2) {
                    val text="ab  cd\n😀"+" abcdefghijklmnopqrstuvwxyz".repeat(3)
                    compose.onNodeWithTag("sender-editor").performScrollTo().performTextReplacement(text)
                    val started=SystemClock.elapsedRealtime()
                    compose.onNodeWithText("Start / Resume").performSemanticsAction(SemanticsActions.OnClick) {it()}
                    compose.waitUntil(10000) {vm.state.value.sentEnd>0}
                    compose.onNodeWithText("Pause").performSemanticsAction(SemanticsActions.OnClick) {it()}
                    compose.waitUntil(5000) {vm.state.value.paused}
                    Thread.sleep(150)
                    val cursor=vm.state.value.sentEnd;Thread.sleep(200);assertEquals(cursor,vm.state.value.sentEnd)
                    compose.onNodeWithTag("sender-live-text").performScrollTo().assertExists()
                    compose.onNodeWithContentDescription("Cut").assertIsNotEnabled()
                    compose.onNodeWithContentDescription("Copy").assertIsEnabled()
                    compose.onNodeWithContentDescription("Paste").assertIsNotEnabled()
                    capture("connected-armed-live-paused")
                    compose.onNodeWithText("Start / Resume").performSemanticsAction(SemanticsActions.OnClick) {it()}
                    compose.activityRule.scenario.moveToState(androidx.lifecycle.Lifecycle.State.CREATED)
                    // Batch mode is paused only after the receiver acknowledges it.
                    // Poll wall time while the activity is stopped; do not assume a
                    // network round trip completes within 250ms on a loaded emulator.
                    val pauseDeadline=SystemClock.elapsedRealtime()+10000
                    while(!vm.state.value.paused && SystemClock.elapsedRealtime()<pauseDeadline)Thread.sleep(50)
                    assertTrue("Backgrounding must pause typing",vm.state.value.paused)
                    compose.activityRule.scenario.moveToState(androidx.lifecycle.Lifecycle.State.RESUMED)
                    compose.waitUntil(10000) {vm.state.value.paused}
                    compose.onNodeWithText("Start / Resume").performSemanticsAction(SemanticsActions.OnClick) {it()}
                    compose.waitUntil(20000) {!vm.state.value.sending}
                    duration=SystemClock.elapsedRealtime()-started
                    assertEquals(text.length,vm.state.value.sentEnd)
                    assertEquals(characterCount(text).toLong(),vm.state.value.totals.characters)
                    compose.onNodeWithTag("sender-counts").assertTextContains("Characters: ${characterCount(text)}",substring=true)
                    // Freeze frame auto-advance so test idle synchronization cannot
                    // consume the 20ms countdown while finding the enabled Stop button.
                    compose.mainClock.autoAdvance=false
                    compose.runOnUiThread {vm.config(config.copy(countdown=2000));vm.text("stopped before typing")}
                    compose.mainClock.advanceTimeBy(32)
                    compose.onNodeWithText("Start / Resume").performSemanticsAction(SemanticsActions.OnClick) {it()}
                    val deadline=SystemClock.elapsedRealtime()+5000
                    while(!vm.state.value.status.startsWith("Starts in")&&SystemClock.elapsedRealtime()<deadline)Thread.sleep(10)
                    assertTrue(vm.state.value.status.startsWith("Starts in"))
                    compose.mainClock.advanceTimeBy(32)
                    compose.onNodeWithText("Stop").assertIsEnabled().performSemanticsAction(SemanticsActions.OnClick) {it()}
                    compose.mainClock.autoAdvance=true
                    // Drain Android's looper after resuming the frame clock so the
                    // cancelled ViewModel job can finish its non-cancellable cleanup.
                    compose.runOnUiThread { }
                    Thread.sleep(100)
                    compose.waitUntil(5000) {!vm.state.value.sending}
                    assertEquals(0,vm.state.value.sentEnd)
                }
                compose.onNodeWithTag("status-receiver").performSemanticsAction(SemanticsActions.OnClick) {it()}
                compose.waitUntil(10000) {vm.state.value.armed==false&&!vm.state.value.busy}
                compose.onNodeWithContentDescription("Receiver: Disarmed").assertExists()
                if(cycle==2)capture("connected-disarmed")
                compose.onNodeWithTag("status-ssh").performSemanticsAction(SemanticsActions.OnClick) {it()}
                compose.waitUntil(15000) {!vm.state.value.connected&&!vm.state.value.busy}
                compose.onNodeWithContentDescription("Network: Disconnected").assertExists()
            }
            // A refused endpoint must return to an actionable disconnected UI, not freeze it.
            compose.runOnUiThread {assertTrue(vm.save(config.copy(sshPort=1),secrets,false))}
            compose.onNodeWithTag("status-ssh").performSemanticsAction(SemanticsActions.OnClick) {it()}
            compose.waitUntil(15000) {!vm.state.value.busy}
            assertFalse(vm.state.value.connected)
            compose.onNodeWithTag("status-ssh").assertIsEnabled()
            val endTx=TrafficStats.getUidTxBytes(uid);val endRx=TrafficStats.getUidRxBytes(uid)
            val metrics=JSONObject().put("completed_connection_cycles",3).put("send_elapsed_ms_including_test_pause",duration)
                .put("uid_tx_bytes",if(tx<0||endTx<0)JSONObject.NULL else endTx-tx)
                .put("uid_rx_bytes",if(rx<0||endRx<0)JSONObject.NULL else endRx-rx)
            File(context.getExternalFilesDir(null),"screenshots/network-ui-metrics.json").writeText(metrics.toString(2))
        } finally {
            compose.mainClock.autoAdvance=true
            if(vm.state.value.connected && vm.state.value.armed==true) {
                compose.waitUntil(10000) {!vm.state.value.busy}
                compose.runOnUiThread {vm.control("disarm")}
                compose.waitUntil(10000) {!vm.state.value.busy}
            }
            compose.runOnUiThread {vm.disconnect()}
            compose.waitUntil(15000) {!vm.state.value.busy}
            Storage(context).save(Config(),Secrets(),false)
        }
    }
    private fun capture(name:String) {
        compose.waitForIdle()
        val instrumentation=androidx.test.platform.app.InstrumentationRegistry.getInstrumentation()
        val dir=File(instrumentation.targetContext.getExternalFilesDir(null),"screenshots").apply {mkdirs()}
        instrumentation.uiAutomation.takeScreenshot()?.let { bitmap ->
            File(dir,"$name.png").outputStream().use {bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it)};bitmap.recycle()
        }
    }
}
