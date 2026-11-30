package dev.ghostkeys.sender

import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.content.FileProvider
import okhttp3.OkHttpClient
import okhttp3.Request
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest
import java.util.concurrent.TimeUnit

data class Release(val version: String, val assetId: Long, val digest: String, val size: Long)
class Updates(
    private val context: Context,
    private val api: String = "https://api.github.com/repos/indipranisha/GhostKeys",
    private val installedVersionCode: Long = BuildConfig.VERSION_CODE.toLong()
) {
    private val client = OkHttpClient.Builder().connectTimeout(8,TimeUnit.SECONDS).readTimeout(30,TimeUnit.SECONDS).build()
    private fun request(url: String, token: String, accept: String = "application/vnd.github+json") = Request.Builder().url(url)
        .header("Authorization","Bearer $token").header("Accept",accept).header("X-GitHub-Api-Version","2022-11-28").build()
    fun check(token: String): Release? {
        check(token.isNotBlank()) { "Add a GitHub token with read-only Contents access to the private GhostKeys repository in Settings." }
        client.newCall(request("$api/releases/latest",token)).execute().use { response ->
            check(response.isSuccessful) { "Update check unavailable (${response.code}). Check internet and repository access." }
            val json = JSONObject(response.body?.string() ?: error("Empty release response"))
            if (json.optBoolean("draft") || json.optBoolean("prerelease")) return null
            val version = json.getString("tag_name").removePrefix("v")
            if ((versionNumber(version) ?: return null) <= installedVersionCode) return null
            val assets = json.getJSONArray("assets")
            for (i in 0 until assets.length()) {
                val asset = assets.getJSONObject(i)
                if (asset.getString("name") != "GhostKeys-$version-android.apk") continue
                val digest = asset.optString("digest")
                check(Regex("sha256:[0-9a-f]{64}").matches(digest)) { "Release has no verified APK digest" }
                val size = asset.getLong("size");check(size in 1..100_000_000) { "APK size is invalid" }
                return Release(version,asset.getLong("id"),digest.removePrefix("sha256:"),size)
            }
            return null // A desktop-only release isn't an Android update.
        }
    }
    @Suppress("DEPRECATION")
    fun download(release: Release, token: String): File {
        val dir = File(context.cacheDir,"updates").apply { mkdirs() }
        val staged = File(dir,"download.tmp");val target = File(dir,"GhostKeys.apk")
        try {
            client.newCall(request("$api/releases/assets/${release.assetId}",token,"application/octet-stream")).execute().use { response ->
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
            val flags = if(Build.VERSION.SDK_INT >= 28) PackageManager.GET_SIGNING_CERTIFICATES else PackageManager.GET_SIGNATURES
            val incoming = context.packageManager.getPackageArchiveInfo(staged.absolutePath,flags) ?: error("Invalid APK")
            val installed = context.packageManager.getPackageInfo(context.packageName,flags)
            check(incoming.packageName == context.packageName) { "Wrong APK package" }
            val incomingCode = if(Build.VERSION.SDK_INT>=28) incoming.longVersionCode else incoming.versionCode.toLong()
            check(incomingCode > installedVersionCode && incomingCode == versionNumber(release.version)) { "Wrong APK version" }
            val a = if(Build.VERSION.SDK_INT>=28) incoming.signingInfo?.apkContentsSigners else incoming.signatures
            val b = if(Build.VERSION.SDK_INT>=28) installed.signingInfo?.apkContentsSigners else installed.signatures
            check(a != null && b != null && a.map { it.toCharsString() }.toSet() == b.map { it.toCharsString() }.toSet()) { "APK signing certificate does not match this installation" }
            check(staged.renameTo(target)) { "Could not stage update" };return target
        } catch(e:Exception) { staged.delete();throw e }
    }
    fun install(file: File): Intent {
        val uri = FileProvider.getUriForFile(context,"${context.packageName}.files",file)
        return Intent(Intent.ACTION_VIEW).setDataAndType(uri,"application/vnd.android.package-archive")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK)
    }
}
