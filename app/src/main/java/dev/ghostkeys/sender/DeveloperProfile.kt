package dev.ghostkeys.sender

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import androidx.core.net.toUri
import android.widget.Toast

/** Owner-supplied profile, never a guessed URL or a configurable remote command. */
internal const val DEVELOPER_LINKEDIN_URL="https://www.linkedin.com/in/progressiveprateek/"

internal fun openDeveloperLinkedIn(context:Context):Boolean {
    return try {
        context.startActivity(Intent(Intent.ACTION_VIEW,DEVELOPER_LINKEDIN_URL.toUri())
            .addCategory(Intent.CATEGORY_BROWSABLE).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        true
    } catch(_:ActivityNotFoundException) {
        Toast.makeText(context,"No application is available to open LinkedIn. Install a browser and try again.",Toast.LENGTH_LONG).show();false
    } catch(_:SecurityException) {
        Toast.makeText(context,"Your device policy prevented opening LinkedIn.",Toast.LENGTH_LONG).show();false
    }
}
