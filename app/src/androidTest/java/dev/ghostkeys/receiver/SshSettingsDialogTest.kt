package dev.ghostkeys.receiver

import android.content.Intent
import android.widget.EditText
import android.view.View
import android.view.ViewGroup
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import dev.ghostkeys.receiver.ssh.SshSettings
import dev.ghostkeys.receiver.ssh.SshSettingsDialog
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class SshSettingsDialogTest {
    @Test fun cancellingDraftPreservesProfileAndBlankPasswordIsNotExposed() {
        assumeTrue(android.os.Build.HARDWARE.contains("ranchu") || android.os.Build.FINGERPRINT.contains("generic"))
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val context = instrumentation.targetContext
        val prefs = context.getSharedPreferences("embedded-ssh", 0)
        val backup = HashMap(prefs.all)
        val monitor = instrumentation.addMonitor(MainActivity::class.java.name, null, false)
        var activity: MainActivity? = null
        var dialog: android.app.AlertDialog? = null
        try {
            ReceiverRuntime.initialize(context)
            SshSettings.save(context, "fixture", 18022, "fixture-long-password".toCharArray(), ReceiverRuntime.port())
            val saved = SshSettings.load(context)
            context.startActivity(Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            activity = instrumentation.waitForMonitorWithTimeout(monitor, 10_000) as? MainActivity
            assertNotNull(activity)
            instrumentation.runOnMainSync {
                dialog = SshSettingsDialog.show(activity!!, ReceiverRuntime.port())
                fun descendants(view: View): List<View> = listOf(view) + if (view is ViewGroup) (0 until view.childCount).flatMap { descendants(view.getChildAt(it)) } else emptyList()
                val fields = descendants(dialog!!.window!!.decorView).filterIsInstance<EditText>()
                assertEquals(4, fields.size)
                fields[0].setText("unsaved-user")
                assertEquals("", fields[2].text.toString())
                assertEquals("", fields[3].text.toString())
                assertFalse(fields[2].isSaveEnabled)
                dialog!!.getButton(android.app.AlertDialog.BUTTON_NEGATIVE).performClick()
            }
            assertEquals("Cancel must preserve the complete saved profile", saved, SshSettings.load(context))
        } finally {
            instrumentation.runOnMainSync { dialog?.dismiss(); activity?.finish() }
            instrumentation.removeMonitor(monitor)
            val edit = prefs.edit().clear()
            backup.forEach { (key, value) -> when (value) { is String -> edit.putString(key, value); is Int -> edit.putInt(key, value) } }
            edit.commit()
        }
    }
}
