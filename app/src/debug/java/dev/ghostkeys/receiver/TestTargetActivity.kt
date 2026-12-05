package dev.ghostkeys.receiver

import android.app.Activity
import android.os.Bundle
import android.view.inputmethod.InputMethodManager
import android.widget.EditText

/** A focused, multiline destination used only by local debug builds. */
class TestTargetActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val field = EditText(this).apply {
            hint = "GhostKeys typing test"
            isSingleLine = false
            minLines = 5
        }
        setContentView(field)
        field.requestFocus()
        field.post { (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).showSoftInput(field, InputMethodManager.SHOW_IMPLICIT) }
    }
}
