package dev.ghostkeys.upgradecheck

import android.os.Bundle
import android.content.Intent
import android.view.accessibility.AccessibilityNodeInfo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** Cross-app accessibility testing: the production APK stays non-debuggable and unmodified. */
@RunWith(AndroidJUnit4::class)
class SignedUpgradeTest {
    private val instrumentation get()=InstrumentationRegistry.getInstrumentation()
    private val args get()=InstrumentationRegistry.getArguments()
    private val app="dev.ghostkeys.sender"
    private fun shell(command:String):String = instrumentation.uiAutomation.executeShellCommand(command).use {
        android.os.ParcelFileDescriptor.AutoCloseInputStream(it).bufferedReader().readText()
    }
    private fun nodes():List<AccessibilityNodeInfo> {
        val list=mutableListOf<AccessibilityNodeInfo>()
        fun visit(node:AccessibilityNodeInfo) { list.add(node);for(i in 0 until node.childCount)node.getChild(i)?.let(::visit) }
        instrumentation.uiAutomation.rootInActiveWindow?.let(::visit)
        return list
    }
    private fun text(node:AccessibilityNodeInfo)=listOf(node.text,node.hintText,node.contentDescription).filterNotNull().joinToString(" ")
    private fun waitNode(timeout:Long=15000,predicate:(AccessibilityNodeInfo)->Boolean):AccessibilityNodeInfo {
        val deadline=System.currentTimeMillis()+timeout
        while(System.currentTimeMillis()<deadline) {
            nodes().firstOrNull(predicate)?.let { return it }
            Thread.sleep(150)
        }
        throw AssertionError("UI target unavailable. Visible labels: "+nodes().joinToString(" | ") { if(it.isPassword)"[password]" else text(it) } + " Runtime failures: " + shell("logcat -d -t 100 -s AndroidRuntime:E"))
    }
    private fun matches(node:AccessibilityNodeInfo,label:String):Boolean =
        node.text?.toString()?.equals(label,true)==true || node.contentDescription?.toString()?.equals(label,true)==true ||
        (label=="Connect" && node.contentDescription?.toString()=="Network: Disconnected") ||
        (label=="Disconnect" && node.contentDescription?.toString()=="Network: Connected") ||
        (label=="Close" && node.contentDescription?.toString()=="Close About")
    private fun click(label:String,scroll:Boolean=false) {
        var found:AccessibilityNodeInfo?=null
        repeat(if(scroll)8 else 1) {
            found=nodes().firstOrNull { matches(it,label) }
            if(found==null && scroll) {
                nodes().firstOrNull { it.isScrollable && it.actionList.any { action->action.id==AccessibilityNodeInfo.ACTION_SCROLL_FORWARD } }
                    ?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD)
                Thread.sleep(250)
            }
        }
        var node=found ?: waitNode { matches(it,label) }
        while(!node.isClickable && node.parent!=null)node=node.parent
        assertTrue("Cannot click $label",node.performAction(AccessibilityNodeInfo.ACTION_CLICK));Thread.sleep(250)
    }
    private fun edit(label:String,value:String) {
        // 1.3.0 has no test resource IDs. Some Android versions expose its label as a
        // hint, while others expose only the editable value. Its fixed form order is
        // the compatibility fallback, guarded by the installed-version assertion.
        val order=listOf("Receiver IP","SSH Port","SSH username","Password / passphrase","Receiver token","Local Port","Receiver Port")
        val node=waitNode { candidate ->
            if(candidate.className?.toString()!="android.widget.EditText")false
            else if(text(candidate).contains(label,true))true
            else {
                val fields=nodes().filter { it.className?.toString()=="android.widget.EditText" }
                fields.size>=7 && fields[order.indexOf(label)].boundsInScreen()==candidate.boundsInScreen()
            }
        }
        assertTrue("Cannot set $label",node.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT,Bundle().apply {
            putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE,value)
        }))
    }
    private fun AccessibilityNodeInfo.boundsInScreen()=android.graphics.Rect().also { getBoundsInScreen(it) }
    private fun launch() {
        val launched=shell("am start -W -n $app/.MainActivity")
        assertFalse("Could not launch signed GhostKeys: $launched",launched.contains("Error:"))
        waitNode(30000) { matches(it,"Settings") };Thread.sleep(2500)
    }
    private fun connected() { waitNode(20000) { text(it) in listOf("SSH: Connected","Network: Connected") } }
    private fun capture(name:String) {
        val dir=File(instrumentation.targetContext.getExternalFilesDir(null),"screenshots").apply { mkdirs() }
        val bitmap=checkNotNull(instrumentation.uiAutomation.takeScreenshot())
        File(dir,"$name.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };bitmap.recycle()
    }
    @Test fun retainsEncryptedProfileAndTrustedHostAcrossSignedUpgrade() {
        val oldCode=args.getString("oldCode")!!.toLong();val newCode=args.getString("newCode")!!.toLong()
        val context=instrumentation.targetContext
        @Suppress("DEPRECATION")
        fun version():Long { val info=context.packageManager.getPackageInfo(app,0);return if(android.os.Build.VERSION.SDK_INT>=28)info.longVersionCode else info.versionCode.toLong() }
        assertEquals(oldCode,version())
        launch();click("Settings")
        edit("Receiver IP","10.0.2.2");edit("SSH Port","2222");edit("SSH username","gk-fixture")
        edit("Password / passphrase","ephemeral-fixture-password");edit("Receiver token","fixture-"+"a".repeat(40));edit("Local Port","18765")
        click("Save",true)
        click("Connect")
        waitNode { text(it).contains(args.getString("fingerprint")!!) }
        click("Trust host");connected()
        capture("upgrade-before")
        click("Disconnect");waitNode { text(it) in listOf("SSH: Disconnected","Network: Disconnected") }
        shell("am force-stop $app")
        val replaced=java.util.concurrent.CountDownLatch(1)
        val replacement=object:android.content.BroadcastReceiver() {
            override fun onReceive(context:android.content.Context?,intent:android.content.Intent?) {
                if(intent?.data?.schemeSpecificPart==app)replaced.countDown()
            }
        }
        val filter=android.content.IntentFilter(Intent.ACTION_PACKAGE_REPLACED).apply { addDataScheme("package") }
        if(android.os.Build.VERSION.SDK_INT>=33)context.registerReceiver(replacement,filter,android.content.Context.RECEIVER_EXPORTED)
        else @Suppress("DEPRECATION") context.registerReceiver(replacement,filter)
        try {
            val installed=shell("pm install -r /data/local/tmp/ghostkeys-candidate.apk")
            assertTrue("Signed package upgrade failed: $installed",installed.contains("Success"))
            assertTrue("Wait for package replacement before launching the updated app",replaced.await(15,java.util.concurrent.TimeUnit.SECONDS))
            assertEquals(newCode,version())
        } finally { context.unregisterReceiver(replacement) }
        launch();click("Connect");connected() // No new trust prompt or credential entry is allowed here.
        capture("upgrade-after")
        click("Disconnect");waitNode { text(it) in listOf("SSH: Disconnected","Network: Disconnected") }
        click("About")
        val expectedVersion=args.getString("version")!!
        // Package version was verified above; inspect the exact current About label
        // while retaining the old layout for a supported previous UI generation.
        waitNode { it.text?.toString() in setOf("Version $expectedVersion","Sender | v$expectedVersion") }
        capture("upgrade-about")
        click("Close");click("Quit")
    }
}
