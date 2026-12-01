package dev.ghostkeys.sender

import android.view.accessibility.AccessibilityNodeInfo
import android.accessibilityservice.AccessibilityServiceInfo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import okio.Buffer
import org.json.JSONArray
import org.json.JSONObject
import org.junit.*
import org.junit.runner.RunWith
import java.io.File
import java.net.InetAddress
import java.security.MessageDigest

/** Real HTTP, APK parsing/signature inspection and the native installer; no owner credentials. */
@RunWith(AndroidJUnit4::class)
class UpdateTest {
    private val instrumentation get()=InstrumentationRegistry.getInstrumentation()
    private val context get()=instrumentation.targetContext
    private lateinit var server:MockWebServer
    private val api get()="http://127.0.0.1:${server.port}"
    @Before fun setup() { server=MockWebServer();server.start(InetAddress.getByName("127.0.0.1"),0) }
    @After fun cleanup() { server.shutdown();File(context.cacheDir,"updates").deleteRecursively() }
    private fun sha(bytes:ByteArray)=MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
    private fun metadata(version:String,bytes:ByteArray)=JSONObject().put("tag_name","v$version").put("draft",false).put("prerelease",false)
        .put("assets",JSONArray().put(JSONObject().put("id",123).put("name","GhostKeys-$version-android.apk").put("digest","sha256:"+sha(bytes)).put("size",bytes.size)))
    private fun body(bytes:ByteArray) { server.enqueue(MockResponse().setBody(Buffer().write(bytes))) }
    private fun fails(expected:String,action:()->Unit) {
        try { action();Assert.fail("Expected: $expected") } catch(e:IllegalStateException) { Assert.assertTrue(e.message,e.message?.contains(expected)==true) }
        Assert.assertFalse(File(context.cacheDir,"updates/download.tmp").exists())
    }
    @Test fun discoversOnlyCompatibleStableApksAndUsesPrivateApiAuth() {
        val bytes="fixture".toByteArray();val updates=Updates(context,api,BuildConfig.VERSION_CODE-1L)
        server.enqueue(MockResponse().setBody(metadata(BuildConfig.VERSION_NAME,bytes).toString()))
        Assert.assertEquals(BuildConfig.VERSION_NAME,updates.check("fixture-token")!!.version)
        val request=server.takeRequest()
        Assert.assertEquals("/releases/latest",request.path)
        Assert.assertEquals("Bearer fixture-token",request.getHeader("Authorization"))
        for(json in listOf(metadata(BuildConfig.VERSION_NAME,bytes).put("draft",true),metadata(BuildConfig.VERSION_NAME,bytes).put("prerelease",true),
                metadata(BuildConfig.VERSION_NAME,bytes).put("assets",JSONArray()),metadata(BuildConfig.VERSION_NAME,bytes).put("tag_name","v9.0.0-beta"))) {
            server.enqueue(MockResponse().setBody(json.toString()));Assert.assertNull(updates.check("fixture-token"))
        }
        server.enqueue(MockResponse().setBody(metadata(BuildConfig.VERSION_NAME,bytes).toString()))
        Assert.assertNull(Updates(context,api).check("fixture-token"))
        server.enqueue(MockResponse().setResponseCode(401));fails("401") { updates.check("invalid-fixture-token") }
        val missing=metadata(BuildConfig.VERSION_NAME,bytes);missing.getJSONArray("assets").getJSONObject(0).remove("digest")
        server.enqueue(MockResponse().setBody(missing.toString()));fails("digest") { updates.check("fixture-token") }
    }
    @Test fun rejectsCorruptTruncatedWrongVersionPackageAndSigningIdentity() {
        val bytes=File(context.applicationInfo.sourceDir).readBytes()
        val update=Updates(context,api,BuildConfig.VERSION_CODE-1L)
        val release=Release(BuildConfig.VERSION_NAME,123,sha(bytes),bytes.size.toLong())
        body(bytes);fails("checksum") { update.download(release.copy(digest="0".repeat(64)),"fixture-token") }
        body(bytes.copyOf(100));fails("Incomplete") { update.download(release,"fixture-token") }
        body(bytes);fails("version") { update.download(release.copy(version="9.0.0"),"fixture-token") }
        val other=File(instrumentation.context.applicationInfo.sourceDir).readBytes()
        body(other);fails("package") { update.download(release.copy(digest=sha(other),size=other.size.toLong()),"fixture-token") }
        val production=File(context.filesDir,"previous-release.apk").readBytes()
        body(production);fails("certificate") {
            Updates(context,api,1002000).download(Release("1.3.0",123,sha(production),production.size.toLong()),"fixture-token")
        }
    }
    private fun focusedRoots():List<AccessibilityNodeInfo> {
        val automation=instrumentation.uiAutomation
        return automation.windows.filter { it.isFocused }.mapNotNull { it.root }
            .ifEmpty { listOfNotNull(automation.rootInActiveWindow) }
    }
    private fun descendants(root:AccessibilityNodeInfo):List<AccessibilityNodeInfo> {
        val nodes=mutableListOf<AccessibilityNodeInfo>()
        fun walk(n:AccessibilityNodeInfo) { nodes.add(n);for(i in 0 until n.childCount)n.getChild(i)?.let(::walk) }
        root.refresh();walk(root);return nodes
    }
    private fun labels(node:AccessibilityNodeInfo)=listOfNotNull(node.text,node.contentDescription)
        .map { it.toString().trim().lowercase(java.util.Locale.ROOT) }
    private fun clickNative(node:AccessibilityNodeInfo) {
        val packageName=node.packageName?.toString()
        val viewId=node.viewIdResourceName
        val expectedLabels=labels(node).toSet()
        val className=node.className?.toString()
        val checkable=node.isCheckable
        val checked=node.isChecked
        val deadline=System.currentTimeMillis()+10000
        // Native task transitions invalidate cached accessibility nodes, including during screenshots.
        while(System.currentTimeMillis()<deadline) {
            val candidates=focusedRoots().filter { it.packageName?.toString()==packageName }
                .flatMap(::descendants).filter { current ->
                    (viewId!=null && current.viewIdResourceName==viewId) ||
                        (expectedLabels.isNotEmpty() && labels(current).any { it in expectedLabels }) ||
                        (viewId==null && expectedLabels.isEmpty() && checkable && current.isCheckable &&
                            current.className?.toString()==className && current.isChecked==checked)
                }
            for(current in candidates) {
                var target=current
                while(!target.isClickable && target.parent!=null)target=target.parent
                if(target.isEnabled && target.isClickable && target.isVisibleToUser) {
                    target.refresh()
                    val bounds=android.graphics.Rect();target.getBoundsInScreen(bounds)
                    if(bounds.isEmpty)continue
                    // Framework Settings/installer actions do not consistently report ACTION_CLICK.
                    // Dispatch one real touch, then let the caller verify the resulting OS state.
                    val downTime=android.os.SystemClock.uptimeMillis()
                    val down=android.view.MotionEvent.obtain(downTime,downTime,android.view.MotionEvent.ACTION_DOWN,bounds.exactCenterX(),bounds.exactCenterY(),0)
                    down.source=android.view.InputDevice.SOURCE_TOUCHSCREEN
                    try { Assert.assertTrue(instrumentation.uiAutomation.injectInputEvent(down,true)) } finally { down.recycle() }
                    Thread.sleep(60)
                    val up=android.view.MotionEvent.obtain(downTime,android.os.SystemClock.uptimeMillis(),android.view.MotionEvent.ACTION_UP,bounds.exactCenterX(),bounds.exactCenterY(),0)
                    up.source=android.view.InputDevice.SOURCE_TOUCHSCREEN
                    try { Assert.assertTrue(instrumentation.uiAutomation.injectInputEvent(up,true)) } finally { up.recycle() }
                    return
                }
            }
            Thread.sleep(150)
        }
        Assert.fail("Native control did not accept its action: $packageName $viewId $expectedLabels")
    }
    private fun grantInstallSourceThroughSettings(settings:AccessibilityNodeInfo) {
        clickNative(settings)
        fun findSwitch(expected:Boolean?=null):AccessibilityNodeInfo {
            val deadline=System.currentTimeMillis()+20000
            while(System.currentTimeMillis()<deadline) {
                val root=focusedRoots().firstOrNull { it.packageName?.toString()=="com.android.settings" }
                if(root!=null) {
                    val nodes=descendants(root)
                    val toggle=nodes.firstOrNull { it.isCheckable && it.isEnabled && (expected==null || it.isChecked==expected) }
                    if(toggle!=null)return toggle
                }
                Thread.sleep(150)
            }
            error("Android's Allow from this source setting was unavailable; permission="+context.packageManager.canRequestPackageInstalls()+"; "+focusedRoots().joinToString { root -> "package="+root.packageName+"; "+descendants(root).joinToString { n -> "${n.className}:${labels(n)} checkable=${n.isCheckable} checked=${n.isChecked} enabled=${n.isEnabled}" } })
        }
        val initial=findSwitch()
        // Use the documented OS UI approval, not only a shell app-op override.
        if(initial.isChecked) { clickNative(initial);findSwitch(false) }
        clickNative(findSwitch(false))
        // Some releases immediately return to PackageInstaller after granting permission.
        // The OS permission is authoritative even when its Settings switch has disappeared.
        val permissionDeadline=System.currentTimeMillis()+20000
        while(!context.packageManager.canRequestPackageInstalls() && System.currentTimeMillis()<permissionDeadline)Thread.sleep(150)
        Assert.assertTrue("GhostKeys must have the documented install-source permission",context.packageManager.canRequestPackageInstalls())
        val dir=File(context.getExternalFilesDir(null),"screenshots").apply { mkdirs() }
        instrumentation.uiAutomation.takeScreenshot()?.let { bitmap ->
            File(dir,"update-permission.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };bitmap.recycle()
        }
        val settingsRoots=focusedRoots().filter { it.packageName?.toString()=="com.android.settings" }
        if(settingsRoots.isNotEmpty()) {
            // Android 15 Settings exposes a non-clickable Compose Up label whose parent
            // bounds cover the toolbar. Use synchronous system Back instead of guessing a tap.
            val now=android.os.SystemClock.uptimeMillis()
            Assert.assertTrue(instrumentation.uiAutomation.injectInputEvent(android.view.KeyEvent(now,now,android.view.KeyEvent.ACTION_DOWN,android.view.KeyEvent.KEYCODE_BACK,0),true))
            Assert.assertTrue(instrumentation.uiAutomation.injectInputEvent(android.view.KeyEvent(now,now,android.view.KeyEvent.ACTION_UP,android.view.KeyEvent.KEYCODE_BACK,0),true))
            val deadline=System.currentTimeMillis()+15000
            while(focusedRoots().any { it.packageName?.toString()=="com.android.settings" } && System.currentTimeMillis()<deadline)Thread.sleep(150)
            Assert.assertFalse("Settings must return to the installer/app",focusedRoots().any { it.packageName?.toString()=="com.android.settings" })
        }
    }
    @Test fun verifiedApkRequiresNativeInstallerConfirmation() {
        // Open from the foreground Activity, as the production About updater does.
        val automation=instrumentation.uiAutomation
        val originalFlags=automation.serviceInfo.flags
        automation.serviceInfo=automation.serviceInfo.apply {
            flags=flags or AccessibilityServiceInfo.FLAG_RETRIEVE_INTERACTIVE_WINDOWS or AccessibilityServiceInfo.FLAG_REPORT_VIEW_IDS
        }
        val activity=instrumentation.startActivitySync(android.content.Intent(context,MainActivity::class.java)
            .addFlags(android.content.Intent.FLAG_ACTIVITY_NEW_TASK or android.content.Intent.FLAG_ACTIVITY_CLEAR_TASK))
        try {
                instrumentation.waitForIdleSync()
                val foregroundDeadline=System.currentTimeMillis()+15000
                while(automation.rootInActiveWindow?.packageName?.toString()!=context.packageName && System.currentTimeMillis()<foregroundDeadline)Thread.sleep(100)
                Assert.assertEquals(context.packageName,automation.rootInActiveWindow?.packageName?.toString())
                val bytes=File(context.applicationInfo.sourceDir).readBytes()
                val update=Updates(context,api,BuildConfig.VERSION_CODE-1L)
                body(bytes)
                val staged=update.download(Release(BuildConfig.VERSION_NAME,123,sha(bytes),bytes.size.toLong()),"fixture-token")
                Assert.assertEquals(sha(bytes),sha(staged.readBytes()))
                val intent=update.install(staged)
                Assert.assertEquals("content",intent.data!!.scheme)
                Assert.assertTrue(intent.flags and android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION != 0)
                instrumentation.runOnMainSync { activity.startActivity(intent) }
                var cancel:AccessibilityNodeInfo?=null
                val visible=mutableListOf<String>()
                val deadline=System.currentTimeMillis()+60000
                var grantedThroughSettings=false
                while(System.currentTimeMillis()<deadline && cancel==null) {
                    // Accessibility's active root can lag focus during a native task transition.
                    val roots=focusedRoots()
                    visible.clear()
                    for(root in roots) {
                        val nodes=descendants(root)
                        visible.add("package="+root.packageName+"; "+nodes.joinToString(" | ") { labels(it).joinToString(" / ") })
                        if(root.packageName?.toString()?.contains("packageinstaller")!=true)continue
                        val asksToInstall=nodes.any { n -> labels(n).any { it in setOf("install","update","reinstall") } }
                        if(asksToInstall)cancel=nodes.firstOrNull { "cancel" in labels(it) }
                        else if(!grantedThroughSettings && nodes.any { n -> labels(n).any { it.contains("unknown apps from this source") } }) {
                            val settings=nodes.firstOrNull { "settings" in labels(it) }
                            Assert.assertNotNull("Unknown-source warning must offer Settings",settings)
                            grantInstallSourceThroughSettings(settings!!)
                            grantedThroughSettings=true
                            if(focusedRoots().any { it.packageName?.toString()==context.packageName })instrumentation.runOnMainSync { activity.startActivity(intent) }
                        }
                    }
                    if(cancel==null)Thread.sleep(200)
                }
                val dir=File(context.getExternalFilesDir(null),"screenshots").apply { mkdirs() }
                File(dir,"update-installer-window.txt").writeText(visible.joinToString("\n"))
                automation.takeScreenshot()?.let { bitmap ->
                    File(dir,"update-installer.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };bitmap.recycle()
                }
                Assert.assertNotNull("Android must show explicit Install/Update/Reinstall and Cancel confirmation. "+visible.joinToString("; "),cancel)
                clickNative(cancel!!)
        } finally {
            val diagnostics=File(context.getExternalFilesDir(null),"screenshots").apply { mkdirs() }
            File(diagnostics,"update-final-window.txt").writeText(focusedRoots().joinToString("\n") { root ->
                "package="+root.packageName+"; permission="+context.packageManager.canRequestPackageInstalls()+"; "+descendants(root).joinToString(" | ") { node ->
                    "${node.className}:${labels(node)} id=${node.viewIdResourceName} checkable=${node.isCheckable} checked=${node.isChecked} clickable=${node.isClickable} enabled=${node.isEnabled}"
                }
            })
            automation.takeScreenshot()?.let { bitmap ->
                File(diagnostics,"update-final-window.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };bitmap.recycle()
            }
            if(focusedRoots().any { it.packageName?.toString()?.contains("packageinstaller")==true })automation.executeShellCommand("input keyevent 4").close()
            automation.serviceInfo=automation.serviceInfo.apply { flags=originalFlags }
            // Native installer/Settings tasks can invalidate ActivityScenario's lifecycle tracker.
            // finish() is idempotent for an Activity the OS has already finished.
            instrumentation.runOnMainSync { if(!activity.isFinishing && !activity.isDestroyed)activity.finish() }
        }
    }
}
