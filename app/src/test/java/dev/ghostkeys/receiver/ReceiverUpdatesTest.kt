package dev.ghostkeys.receiver
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
class ReceiverUpdatesTest {
    private fun release(version: String = "2.1.3", preview: Boolean = false, role: String = "receiver", url: String = "https://github.com/indipranisha/GhostKeys/releases/download/v$version/test.apk", digest: String = "sha256:" + "a".repeat(64)) =
        JSONObject().put("tag_name", "v$version").put("prerelease", preview).put("assets", JSONArray().put(JSONObject().put("name", "GhostKeys-$version-android-$role.apk").put("digest", digest).put("browser_download_url", url)))
    @Test fun selectsOnlyNewStableReceiverFromOfficialRepository() {
        val data = JSONArray().put(release("9.0.0", preview = true)).put(release("8.0.0", role = "sender")).put(release("2.1.3")).put(release("2.1.4"))
        assertEquals("2.1.4", ReceiverUpdates.select(data.toString(), "2.1.2")!!.version)
        assertNull(ReceiverUpdates.select(JSONArray().put(release("2.1.2")).toString(), "2.1.2"))
    }
    @Test fun rejectsUntrustedAssetsMissingDigestsAndInvalidVersions() {
        val data = JSONArray().put(release("9.0.0", url = "https://evil.example/test.apk")).put(release("8.0.0", digest = "")).put(release("999999999999.1.1"))
        assertNull(ReceiverUpdates.select(data.toString(), "2.1.2"))
    }
}
