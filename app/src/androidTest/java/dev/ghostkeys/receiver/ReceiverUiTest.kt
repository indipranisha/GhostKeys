package dev.ghostkeys.receiver

import android.app.AlertDialog
import android.content.Intent
import android.view.View
import android.view.ViewGroup
import android.widget.ImageButton
import android.widget.EditText
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test

/** UI-only checks; never run against a user's active receiver or credentials. */
class ReceiverUiTest {
    private fun descendants(view: View): List<View> = listOf(view) + if (view is ViewGroup) (0 until view.childCount).flatMap { descendants(view.getChildAt(it)) } else emptyList()
    @Test fun compactActionsAreAccessibleAndDialogsDoNotMultiply() {
        assumeTrue(BuildConfig.IS_PREVIEW || android.os.Build.HARDWARE.contains("ranchu") || android.os.Build.FINGERPRINT.contains("generic"))
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val context = instrumentation.targetContext
        val monitor = instrumentation.addMonitor(MainActivity::class.java.name, null, false)
        var activity: MainActivity? = null
        var about: AlertDialog? = null
        var settings: AlertDialog? = null
        try {
            context.startActivity(Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            activity = instrumentation.waitForMonitorWithTimeout(monitor, 10000) as MainActivity
            instrumentation.waitForIdleSync()
            // ActivityMonitor can return before onResume on physical devices.
            val ready = java.util.concurrent.atomic.AtomicBoolean(false)
            val deadline = android.os.SystemClock.uptimeMillis() + 10000
            while (!ready.get() && android.os.SystemClock.uptimeMillis() < deadline) {
                instrumentation.runOnMainSync {
                    val controls = descendants(activity!!.findViewById<ViewGroup>(android.R.id.content)).filterIsInstance<ReceiverStatusControl>()
                    ready.set(controls.size == 3 && controls.all { it.contentDescription != null })
                }
                if (!ready.get()) Thread.sleep(50)
            }
            assertTrue("Receiver must finish its initial status render", ready.get())
            instrumentation.runOnMainSync {
                val root = activity!!.findViewById<ViewGroup>(android.R.id.content)
                val icons = descendants(root).filterIsInstance<ImageButton>()
                for (name in listOf("Settings", "About", "Quit", "Show token", "Copy token", "Refresh token", "Pairing QR")) {
                    val action = icons.single { it.contentDescription == name }
                    val minimum = (48 * context.resources.displayMetrics.density).toInt()
                    assertTrue("$name touch width", action.width >= minimum)
                    assertTrue("$name touch height", action.height >= minimum)
                    assertNotNull("$name uses a drawable", action.drawable)
                    assertEquals(name, action.tooltipText.toString())
                }
                assertTrue("No nested switch widgets", descendants(root).none { it is android.widget.Switch })
                assertEquals("One whole-oval SSH action", 1, descendants(root).filterIsInstance<ReceiverStatusControl>().count { it.contentDescription.toString().startsWith("SSH:") })
                assertTrue("Account editing must be outside the dashboard", descendants(root).filterIsInstance<EditText>().isEmpty())
                val aboutAction = icons.single { it.contentDescription == "About" }
                aboutAction.performClick()
                val aboutField = MainActivity::class.java.getDeclaredField("aboutWindow").apply { isAccessible = true }
                about = aboutField.get(activity) as AlertDialog
                repeat(5) { aboutAction.performClick() }
                assertSame("Only one About dialog", about, aboutField.get(activity))
                assertTrue(about!!.isShowing)
                val aboutViews = descendants(about!!.window!!.decorView)
                assertFalse("Creator is a link, not a button", aboutViews.filterIsInstance<android.widget.Button>().any { it.text.toString().contains("Prateek Dubey") })
                val credit = aboutViews.filterIsInstance<android.widget.TextView>().single { it.text.toString().contains("Created with") }
                assertTrue(credit.text is android.text.Spanned)
                assertEquals(1, (credit.text as android.text.Spanned).getSpans(0, credit.text.length, android.text.style.ClickableSpan::class.java).size)
                descendants(about!!.window!!.decorView).single { it.contentDescription == "Close about" }.performClick()
                val settingsAction = icons.single { it.contentDescription == "Settings" }
                settingsAction.performClick()
                val settingsField = MainActivity::class.java.getDeclaredField("settingsWindow").apply { isAccessible = true }
                settings = settingsField.get(activity) as AlertDialog
                repeat(5) { settingsAction.performClick() }
                assertSame("Only one Settings dialog", settings, settingsField.get(activity))
                val fields = descendants(settings!!.window!!.decorView).filterIsInstance<EditText>()
                assertEquals(1, fields.size)
                assertEquals("Receiver Port", fields[0].contentDescription.toString())
                descendants(settings!!.window!!.decorView).single { it.contentDescription == "Close settings" }.performClick()
                val receiver = descendants(root).filterIsInstance<ReceiverStatusControl>().single { it.contentDescription.toString().startsWith("Receiver:") }
                val armedBefore = ReceiverRuntime.armed()
                receiver.performClick(); assertEquals(!armedBefore, ReceiverRuntime.armed())
                receiver.performClick(); assertEquals(armedBefore, ReceiverRuntime.armed())
                icons.single { it.contentDescription == "Quit" }.performClick()
                assertTrue("Quit closes the activity", activity!!.isFinishing)
                assertFalse("Quit disarms input", ReceiverRuntime.armed())
            }
        } finally {
            instrumentation.runOnMainSync { about?.dismiss(); settings?.dismiss(); activity?.finish() }
            instrumentation.removeMonitor(monitor)
        }
    }
}
