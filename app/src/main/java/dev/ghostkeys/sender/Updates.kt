package dev.ghostkeys.sender

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import androidx.core.content.FileProvider
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest
import android.os.Build
import java.util.concurrent.TimeUnit

data class Release(val version: String, val assetId: Long, val digest: String, val size: Long, val url: String = "")
class Updates(
    private val context: Context,
    private val api: String = "https://api.github.com/repos/indipranisha/GhostKeys",
    private val installedVersionCode: Long = BuildConfig.VERSION_CODE.toLong()
) {
    private val client = OkHttpClient.Builder().connectTimeout(8,TimeUnit.SECONDS).readTimeout(30,TimeUnit.SECONDS).build()
    private fun request(url: String, accept: String = "application/vnd.github+json") = Request.Builder().url(url)
        .header("Accept",accept).header("X-GitHub-Api-Version","2022-11-28").build()
    fun check(): Release? {
        client.newCall(request("$api/releases?per_page=20")).execute().use { response ->
            check(response.isSuccessful) {
                if(response.code==403 && response.header("X-RateLimit-Remaining")=="0")
                    "GitHub rate limit reached. Update check will retry later."
                else "Update check unavailable (${response.code}). Check internet and public GitHub access."
            }
            val releases = org.json.JSONArray(response.body?.string() ?: error("Empty release response"))
            var selected: Release? = null
            for (r in 0 until releases.length()) {
                val json = releases.getJSONObject(r)
                if (json.optBoolean("draft") || json.optBoolean("prerelease")) continue
                val version = json.getString("tag_name").removePrefix("v")
                val code = versionNumber(version) ?: continue
                if (code <= installedVersionCode) continue
                val assets = json.getJSONArray("assets")
                for (i in 0 until assets.length()) {
                    val asset = assets.getJSONObject(i)
                    if (asset.getString("name") != "GhostKeys-$version-android.apk") continue
                    val digest = asset.optString("digest")
                    if (!Regex("sha256:[0-9a-f]{64}").matches(digest)) continue
                    val size = asset.getLong("size")
                    if (size !in 1..100_000_000) continue
                    val url = asset.optString("browser_download_url")
                    if (!validAssetUrl(url)) continue
                    val release = Release(version,asset.getLong("id"),digest.removePrefix("sha256:"),size,url)
                    if (selected == null || code > (versionNumber(selected.version) ?: 0)) selected = release
                }
            }
            return selected
        }
    }
    /** Read-only older release history; each APK is checked before it is shown. */
    fun history():List<Release> {
        client.newCall(request("$api/releases?per_page=20")).execute().use { response ->
            check(response.isSuccessful) { "Release history unavailable (${response.code})" }
            val items=org.json.JSONArray(response.body?.string() ?: error("Empty history response"))
            val candidates=mutableListOf<Release>()
            for(i in 0 until items.length()) {
                val item=items.getJSONObject(i)
                if(item.optBoolean("draft") || item.optBoolean("prerelease"))continue
                val version=item.optString("tag_name").removePrefix("v")
                val code=versionNumber(version) ?: continue
                if(code>=installedVersionCode)continue
                val assets=item.optJSONArray("assets") ?: continue
                for(j in 0 until assets.length()) {
                    val asset=assets.getJSONObject(j)
                    val digest=asset.optString("digest")
                    val url=asset.optString("browser_download_url")
                    val size=asset.optLong("size")
                    if(asset.optString("name")=="GhostKeys-$version-android.apk" && Regex("sha256:[0-9a-f]{64}").matches(digest)
                        && size in 1..100_000_000 && validAssetUrl(url))
                        candidates.add(Release(version,asset.getLong("id"),digest.removePrefix("sha256:"),size,url))
                }
            }
            return candidates.sortedByDescending { versionNumber(it.version) }.take(3).filter { verifyHistoryAsset(it) }
        }
    }
    private fun verifyHistoryAsset(release:Release):Boolean {
        val file=File(context.cacheDir,"history-${release.version}.apk")
        try {
            client.newCall(request(release.url,"application/octet-stream")).execute().use { response ->
                if(!response.isSuccessful)return false
                val body=response.body ?: return false
                body.byteStream().use { source -> file.outputStream().use { target ->
                    val buffer=ByteArray(32768);var total=0L
                    while(true) { val n=source.read(buffer);if(n<0)break;total+=n;if(total>release.size)return false;target.write(buffer,0,n) }
                    if(total!=release.size)return false
                } }
            }
            val digest=MessageDigest.getInstance("SHA-256")
            file.inputStream().use { stream -> val buffer=ByteArray(32768);while(true){val n=stream.read(buffer);if(n<0)break;digest.update(buffer,0,n)} }
            if(digest.digest().joinToString("") { "%02x".format(it) }!=release.digest)return false
            val flags=PackageManager.GET_SIGNING_CERTIFICATES
            val archive=context.packageManager.getPackageArchiveInfo(file.absolutePath,flags) ?: return false
            val installed=context.packageManager.getPackageInfo(context.packageName,flags)
            val archiveSigners=archive.signingInfo?.apkContentsSigners?.map { it.toCharsString() }?.toSet() ?: return false
            val installedSigners=installed.signingInfo?.apkContentsSigners?.map { it.toCharsString() }?.toSet() ?: return false
            return archive.packageName==context.packageName && archive.longVersionCode==versionNumber(release.version)
                && (archive.applicationInfo?.minSdkVersion ?: Int.MAX_VALUE)<=Build.VERSION.SDK_INT
                && archiveSigners==installedSigners
        } catch (_:Exception) { return false }
        finally { file.delete() }
    }
    @Suppress("DEPRECATION")
    fun download(release: Release): File {
        val dir = File(context.cacheDir,"updates").apply { mkdirs() }
        val staged = File(dir,"download.tmp");val target = File(dir,"GhostKeys.apk")
        try {
            check(validAssetUrl(release.url)) { "Invalid release asset URL" }
            client.newCall(request(release.url,"application/octet-stream")).execute().use { response ->
                check(response.isSuccessful) { "APK download failed (${response.code})" }
                val body = response.body ?: error("Empty APK")
                body.byteStream().use { source -> staged.outputStream().use { out ->
                    val buffer = ByteArray(32768);var count = 0L
                    while (true) { val n = source.read(buffer);if(n < 0) break;count += n
                        check(count <= release.size) { "Unexpected APK size" };out.write(buffer,0,n) }
                    check(count == release.size) { "Incomplete APK download" }
                } }
            }
            val digest = MessageDigest.getInstance("SHA-256");staged.inputStream().use { stream ->
                val b=ByteArray(32768);while(true) { val n=stream.read(b);if(n<0)break;digest.update(b,0,n) }
            }
            check(digest.digest().joinToString("") { "%02x".format(it) } == release.digest) { "APK checksum did not match" }
            val flags = PackageManager.GET_SIGNING_CERTIFICATES
            val incoming = context.packageManager.getPackageArchiveInfo(staged.absolutePath,flags) ?: error("Invalid APK")
            val installed = context.packageManager.getPackageInfo(context.packageName,flags)
            check(incoming.packageName == context.packageName) { "Wrong APK package" }
            val incomingCode = incoming.longVersionCode
            check(incomingCode > installedVersionCode && incomingCode == versionNumber(release.version)) { "Wrong APK version" }
            val a = incoming.signingInfo?.apkContentsSigners
            val b = installed.signingInfo?.apkContentsSigners
            check(a != null && b != null && a.map { it.toCharsString() }.toSet() == b.map { it.toCharsString() }.toSet()) { "APK signing certificate does not match this installation" }
            check(staged.renameTo(target)) { "Could not stage update" };return target
        } catch(e:Exception) { staged.delete();throw e }
    }
    fun install(file: File): Intent {
        val uri = FileProvider.getUriForFile(context,"${context.packageName}.files",file)
        return Intent(Intent.ACTION_VIEW).setDataAndType(uri,"application/vnd.android.package-archive")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
    }
    private fun validAssetUrl(url:String):Boolean = url.startsWith("https://github.com/indipranisha/GhostKeys/releases/download/") ||
        (api.startsWith("http://127.0.0.1:") && url.startsWith("$api/"))
}
