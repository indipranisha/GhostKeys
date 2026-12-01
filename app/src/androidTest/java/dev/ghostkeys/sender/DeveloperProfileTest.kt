package dev.ghostkeys.sender

import android.content.ActivityNotFoundException
import android.content.Context
import android.content.ContextWrapper
import android.content.Intent
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test

class DeveloperProfileTest {
    @Test fun opensOwnerSuppliedHttpsProfileAndHandlesMissingOrBlockedBrowser() {
        val instrumentation=InstrumentationRegistry.getInstrumentation()
        var captured:Intent?=null
        var result=false
        val capture=object:ContextWrapper(instrumentation.targetContext) {
            override fun startActivity(intent:Intent) {captured=intent}
        }
        instrumentation.runOnMainSync {result=openDeveloperLinkedIn(capture)}
        assertTrue(result)
        assertEquals(Intent.ACTION_VIEW,captured!!.action)
        assertNull(captured!!.extras)
        assertEquals("https://www.linkedin.com/in/progressiveprateek/",captured!!.data.toString())
        assertTrue(captured!!.hasCategory(Intent.CATEGORY_BROWSABLE))
        assertTrue(captured!!.flags and Intent.FLAG_ACTIVITY_NEW_TASK!=0)
        for(blocked in listOf(false,true)) {
            val unavailable=object:ContextWrapper(instrumentation.targetContext) {
                override fun startActivity(intent:Intent) {
                    if(blocked)throw SecurityException("fixture policy") else throw ActivityNotFoundException("fixture browser missing")
                }
            }
            instrumentation.runOnMainSync {result=openDeveloperLinkedIn(unavailable)}
            assertFalse(result)
        }
    }
}
