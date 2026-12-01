package dev.ghostkeys.sender

import androidx.compose.foundation.layout.*
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test

class SenderUiTest {
    @get:Rule val compose=createComposeRule()

    @Test fun connectionActionsFollowStateAndInvokeTheirOwnHandlers() {
        val actions=mutableListOf<String>()
        var state by mutableStateOf(ScreenState())
        compose.setContent { MaterialTheme {
            Column(Modifier.fillMaxWidth().padding(14.dp)) {
                SenderConnectionCard(state,
                    {actions.add("connect");state=state.copy(connected=true,armed=false)},
                    {actions.add("arm");state=state.copy(armed=true)},
                    {actions.add("disarm");state=state.copy(armed=false)},
                    {actions.add("disconnect");state=ScreenState()})
            }
        } }
        compose.onNodeWithContentDescription("SSH: Disconnected").assertExists()
        compose.onNodeWithContentDescription("Receiver: Unavailable").assertExists()
        compose.onNodeWithTag("connection-connect").assertIsEnabled().performClick()
        compose.onNodeWithTag("connection-connect").assertIsNotEnabled()
        compose.onNodeWithTag("connection-arm").assertIsEnabled().performClick()
        compose.onNodeWithContentDescription("Receiver: Armed").assertExists()
        compose.onNodeWithTag("connection-arm").assertIsNotEnabled()
        compose.onNodeWithTag("connection-disarm").assertIsEnabled().performClick()
        compose.onNodeWithContentDescription("Receiver: Disarmed").assertExists()
        compose.onNodeWithTag("connection-disconnect").performClick()
        compose.onNodeWithTag("connection-arm").assertIsNotEnabled()
        compose.onNodeWithTag("connection-disarm").assertIsNotEnabled()
        compose.onNodeWithTag("connection-disconnect").assertIsNotEnabled()
        compose.runOnIdle { assertEquals(listOf("connect","arm","disarm","disconnect"),actions) }
        compose.runOnIdle { state=ScreenState(busy=true,status="Connecting…") }
        compose.onNodeWithContentDescription("SSH: Connecting").assertExists()
        compose.onNodeWithTag("connection-connect").assertIsNotEnabled()
        compose.onNodeWithTag("connection-disconnect").assertIsEnabled()
        compose.runOnIdle { state=ScreenState(downloading=true) }
        compose.onNodeWithTag("connection-connect").assertIsNotEnabled()
    }

    @Test fun equalConnectionTargetsRemainUsableAtDoubleFontScale() {
        compose.setContent {
            val density=LocalDensity.current
            CompositionLocalProvider(LocalDensity provides Density(density.density,2f)) {
                MaterialTheme { Column(Modifier.fillMaxWidth().padding(14.dp)) {
                    SenderConnectionCard(ScreenState(),{},{},{},{})
                } }
            }
        }
        val labels=listOf("connect","arm","disarm","disconnect")
        val bounds=labels.map { label ->
            compose.onNodeWithTag("connection-$label").assertWidthIsAtLeast(48.dp).assertHeightIsAtLeast(48.dp).fetchSemanticsNode().boundsInRoot
        }
        for(bound in bounds)assertEquals(bounds.first().width,bound.width,.5f)
        bounds.zipWithNext().forEach { (a,b) -> assertTrue(a.right<=b.left) }
        compose.onNodeWithContentDescription("SSH: Disconnected").assertExists()
    }

    @Test fun preferenceSegmentsExposeSelectionAndKeepConfiguredValues() {
        var humanise by mutableStateOf(false)
        var wpm by mutableStateOf(80)
        var countdown by mutableStateOf(3000)
        compose.setContent { MaterialTheme {
            Column(Modifier.fillMaxWidth().padding(14.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
                SenderPreferenceSegments(humanise) {humanise=it}
                if(!humanise)Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    Box(Modifier.weight(1f)) { SenderNumericField("Words per minute",wpm,true,"wpm") {wpm=it} }
                    Box(Modifier.weight(1f)) { SenderNumericField("Start countdown (ms)",countdown,true,"countdown") {countdown=it} }
                }
            }
        } }
        compose.onNodeWithText("Timing").assertIsSelected().assertHeightIsAtLeast(48.dp)
        compose.runOnIdle {wpm=200;countdown=500}
        compose.onNodeWithTag("wpm").assertTextContains("200")
        compose.onNodeWithTag("countdown").assertTextContains("500")
        compose.onNodeWithTag("wpm").performTextReplacement("")
        compose.onNodeWithTag("wpm").assert(SemanticsMatcher.expectValue(SemanticsProperties.EditableText,AnnotatedString("")))
        compose.runOnIdle {assertEquals(-1,wpm)}
        compose.onNodeWithTag("wpm").performTextReplacement("400")
        compose.onNodeWithTag("countdown").assertTextContains("500").performTextReplacement("1000")
        compose.onNodeWithText("Humanise").performClick().assertIsSelected()
        compose.onNodeWithText("Timing").performClick().assertIsSelected()
        compose.onNodeWithTag("wpm").assertTextContains("400")
        compose.onNodeWithTag("countdown").assertTextContains("1000")
    }
}
