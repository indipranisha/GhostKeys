package dev.ghostkeys.sender

import android.view.accessibility.AccessibilityNodeInfo
import androidx.test.core.app.ActivityScenario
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
    @Test fun verifiedApkRequiresNativeInstallerConfirmation() {
        // The real updater opens from a visible app. Do not depend on a previous test's window.
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            instrumentation.waitForIdleSync()
            val foregroundDeadline=System.currentTimeMillis()+15000
            while(instrumentation.uiAutomation.rootInActiveWindow?.packageName?.toString()!=context.packageName && System.currentTimeMillis()<foregroundDeadline)Thread.sleep(100)
            Assert.assertEquals(context.packageName,instrumentation.uiAutomation.rootInActiveWindow?.packageName?.toString())
        val bytes=File(context.applicationInfo.sourceDir).readBytes()
        val update=Updates(context,api,BuildConfig.VERSION_CODE-1L)
        body(bytes)
        val staged=update.download(Release(BuildConfig.VERSION_NAME,123,sha(bytes),bytes.size.toLong()),"fixture-token")
        Assert.assertEquals(sha(bytes),sha(staged.readBytes()))
        val intent=update.install(staged)
        Assert.assertEquals("content",intent.data!!.scheme)
        Assert.assertTrue(intent.flags and android.content.Intent.FLAG_GRANT_READ_URI_PERMISSION != 0)
        context.startActivity(intent)
        var cancel:AccessibilityNodeInfo?=null
        val deadline=System.currentTimeMillis()+20000
        while(System.currentTimeMillis()<deadline) {
            val root=instrumentation.uiAutomation.rootInActiveWindow
            if(root!=null && root.packageName?.toString()!=context.packageName) {
                val nodes=mutableListOf<AccessibilityNodeInfo>()
                fun walk(n:AccessibilityNodeInfo) { nodes.add(n);for(i in 0 until n.childCount)n.getChild(i)?.let(::walk) }
                walk(root)
                val asksToInstall=nodes.any { it.text?.toString()?.lowercase() in setOf("install","update") }
                if(asksToInstall)cancel=nodes.firstOrNull { it.text?.toString()?.equals("cancel",true)==true }
                if(cancel!=null)break
            }
            Thread.sleep(200)
        }
        Assert.assertNotNull("Android must show Install/Cancel confirmation",cancel)
        val dir=File(context.getExternalFilesDir(null),"screenshots").apply { mkdirs() }
        val bitmap=checkNotNull(instrumentation.uiAutomation.takeScreenshot())
        File(dir,"update-installer.png").outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it) };bitmap.recycle()
        var button=cancel!!
        while(!button.isClickable && button.parent!=null)button=button.parent
        Assert.assertTrue(button.performAction(AccessibilityNodeInfo.ACTION_CLICK))
        }
    }
}
