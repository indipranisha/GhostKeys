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

    @Test fun narrowHeaderKeepsBrandReadableAndControlsAccessibleAtDoubleFontScale() {
        val actions=mutableListOf<String>()
        compose.setContent {
            val base=LocalDensity.current
            CompositionLocalProvider(LocalDensity provides Density(base.density,2f)) {
                MaterialTheme { Box(Modifier.width(320.dp).padding(12.dp)) {
                    SenderHeader(false,false,{actions.add("settings")},{actions.add("about")},{actions.add("quit")})
                } }
            }
        }
        val layouts=mutableListOf<androidx.compose.ui.text.TextLayoutResult>()
        compose.onNodeWithTag("brand-name").performSemanticsAction(androidx.compose.ui.semantics.SemanticsActions.GetTextLayoutResult) {it(layouts)}
        compose.runOnIdle {assertEquals(1,layouts.single().lineCount);assertFalse("Brand width overflow: ${layouts.single().size} / ${layouts.single().multiParagraph.width}",layouts.single().didOverflowWidth);assertFalse("Brand height overflow: ${layouts.single().size} / ${layouts.single().multiParagraph.height}",layouts.single().didOverflowHeight)}
        for(label in listOf("Settings","About","Quit"))compose.onNodeWithContentDescription(label).assertIsDisplayed().assertIsEnabled().performClick()
        compose.runOnIdle {assertEquals(listOf("settings","about","quit"),actions)}
    }

    @Test fun connectionOvalsFollowConfirmedStateAndInvokeHandlers() {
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
        compose.onNodeWithContentDescription("Network: Disconnected").assertExists()
        compose.onNodeWithContentDescription("Receiver: Unavailable").assertExists()
        compose.onNodeWithTag("status-ssh").assertIsEnabled().performClick()
        compose.onNodeWithTag("status-receiver").assertIsEnabled().performClick()
        compose.onNodeWithContentDescription("Receiver: Armed").assertExists()
        compose.onNodeWithTag("status-receiver").assertIsEnabled().performClick()
        compose.onNodeWithContentDescription("Receiver: Disarmed").assertExists()
        compose.onNodeWithTag("status-ssh").performClick()
        compose.onNodeWithTag("status-receiver").assertIsNotEnabled()
        compose.runOnIdle { assertEquals(listOf("connect","arm","disarm","disconnect"),actions) }
        compose.runOnIdle { state=ScreenState(busy=true,status="Connecting…") }
        compose.onNodeWithContentDescription("Network: Connecting").assertExists()
        compose.onNodeWithTag("status-ssh").assertIsNotEnabled()
        compose.runOnIdle { state=ScreenState(downloading=true) }
        compose.onNodeWithTag("status-ssh").assertIsNotEnabled()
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
        val labels=listOf("ssh","receiver")
        val bounds=labels.map { label ->
            compose.onNodeWithTag("status-$label").assertWidthIsAtLeast(48.dp).assertHeightIsAtLeast(48.dp).fetchSemanticsNode().boundsInRoot
        }
        for(bound in bounds)assertEquals(bounds.first().width,bound.width,.5f)
        bounds.zipWithNext().forEach { (a,b) -> assertTrue(a.right<=b.left) }
        compose.onNodeWithContentDescription("Network: Disconnected").assertExists()
    }

    @Test fun preferenceSegmentsExposeSelectionAndKeepConfiguredValues() {
        var selected by mutableStateOf(0)
        var wpm by mutableStateOf(80)
        var countdown by mutableStateOf(3000)
        compose.setContent { MaterialTheme {
            Column(Modifier.fillMaxWidth().padding(14.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
                SenderPreferenceSegments(selected) {selected=it}
                if(selected==0)Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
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
        compose.onNodeWithText("Batch").performClick().assertIsSelected()
        compose.onNodeWithText("Timing").performClick().assertIsSelected()
        compose.onNodeWithTag("wpm").assertTextContains("400")
        compose.onNodeWithTag("countdown").assertTextContains("1000")
    }
}
