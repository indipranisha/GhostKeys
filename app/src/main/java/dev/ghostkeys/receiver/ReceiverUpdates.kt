package dev.ghostkeys.receiver

import org.json.JSONArray
import java.net.URL
import javax.net.ssl.HttpsURLConnection

/** Public metadata only: no credentials, receiver tokens or silent APK installation. */
internal object ReceiverUpdates {
    data class Release(val version: String, val url: String)
    private fun version(value: String): List<Int>? {
        if (!Regex("[0-9]+\\.[0-9]+\\.[0-9]+").matches(value)) return null
        return value.split('.').map { it.toIntOrNull() ?: return null }
    }
    fun select(json: String, installed: String): Release? {
        val current = version(installed) ?: return null
        val releases = JSONArray(json)
        var selected: Release? = null
        var selectedVersion = current
        for (i in 0 until releases.length()) {
            val release = releases.getJSONObject(i)
            if (release.optBoolean("draft") || release.optBoolean("prerelease")) continue
            val name = release.optString("tag_name").removePrefix("v")
            val candidate = version(name) ?: continue
            val comparison = candidate.zip(selectedVersion).firstOrNull { it.first != it.second }
            if (comparison == null || comparison.first <= comparison.second) continue
            val assets = release.optJSONArray("assets") ?: continue
            for (j in 0 until assets.length()) {
                val asset = assets.getJSONObject(j)
                val url = asset.optString("browser_download_url")
                if (asset.optString("name") != "GhostKeys-$name-android-receiver.apk" ||
                    !url.startsWith("https://github.com/indipranisha/GhostKeys/releases/download/") ||
                    !Regex("sha256:[0-9a-f]{64}").matches(asset.optString("digest"))) continue
                selected = Release(name, url); selectedVersion = candidate
            }
        }
        return selected
    }
    fun check(): Release? {
        if (BuildConfig.IS_PREVIEW) return null
        val connection = URL("https://api.github.com/repos/indipranisha/GhostKeys/releases?per_page=20").openConnection() as HttpsURLConnection
        try {
            connection.connectTimeout = 8_000; connection.readTimeout = 8_000
            connection.instanceFollowRedirects = false
            connection.setRequestProperty("Accept", "application/vnd.github+json")
            connection.setRequestProperty("User-Agent", "GhostKeys-Receiver/${BuildConfig.VERSION_NAME}")
            check(connection.responseCode == 200) { "Update check unavailable; retry when online" }
            val text = connection.inputStream.bufferedReader().use { reader ->
                val buffer = CharArray(1_000_001)
                var length = 0
                while (length < buffer.size) {
                    val count = reader.read(buffer, length, buffer.size - length)
                    if (count < 0) break
                    length += count
                }
                check(length <= 1_000_000) { "Update response too large" }
                String(buffer, 0, length)
            }
            return select(text, BuildConfig.VERSION_NAME)
        } finally { connection.disconnect() }
    }
}
