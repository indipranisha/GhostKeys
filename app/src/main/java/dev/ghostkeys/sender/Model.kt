package dev.ghostkeys.sender

import kotlinx.coroutines.delay
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlin.random.Random

data class Config(
    val host: String = "", val sshPort: Int = 22, val username: String = "",
    val localPort: Int = 8765, val receiverPort: Int = 8765,
    val wpm: Int = 60, val countdown: Int = 5000, val frequency: Int = 40,
    val pauseMin: Int = 1000, val pauseMax: Int = 2000,
    val randomPauses: Boolean = false, val mistakes: Boolean = false, val mistakeRate: Int = 2, val batchMode: Boolean = false, val batchSize: Int = 16
) {
    fun validate(connection: Boolean = false) {
        require(wpm in 1..800 && countdown in 0..60000) { "WPM: 1–800; countdown: 0–60000 ms" }
        require(frequency in 0..10000 && pauseMin in 0..pauseMax && pauseMax <= 30000) { "Invalid pause settings" }
        require(batchSize in 2..128) { "Batch size: 2–128 characters" }
        require(mistakeRate in 0..100) { "Mistake rate: 0–100%" }
        require(listOf(sshPort, localPort, receiverPort).all { it in 1..65535 }) { "Ports: 1–65535" }
        if (connection) {
            require(host.split('.').size == 4 && host.split('.').all { (it.toIntOrNull() ?: -1) in 0..255 }) { "Enter the receiver IPv4 address" }
            require(username.isNotBlank()) { "SSH username is required" }
        }
    }
}
data class Secrets(val password: String = "", val token: String = "", val privateKey: String = "")
data class Totals(val words: Long = 0, val characters: Long = 0, val bytes: Long = 0)
fun normalize(text: String): String {
    val value = text.replace("\r\n", "\n").replace('\r', '\n')
    require(value.none { (it.code < 32 && it != '\n') || it.code == 127 }) { "Tabs/control characters are unsupported. Replace tabs with spaces." }
    return value
}
fun wordCount(text: String) = Regex("\\S+").findAll(text).count()
fun characterCount(text: String) = text.codePointCount(0, text.length)
fun spaceCount(text: String) = text.count { it == ' ' }
fun sentenceCount(text: String) = Regex("[.!?。！？]+(?=\\s|$)").findAll(text).count()
fun versionNumber(version: String): Long? {
    val m = Regex("v?(\\d+)\\.(\\d+)\\.(\\d+)").matchEntire(version) ?: return null
    val (a,b,c) = m.destructured
    return a.toLongOrNull()?.let { major -> b.toLongOrNull()?.let { minor -> c.toLongOrNull()?.let { patch ->
        if (major > 1000 || minor > 999 || patch > 999) null else major * 1000000 + minor * 1000 + patch
    } } }
}

/** Independent pause and mistake random streams. Cursor advances only after acknowledgement. */
class Playback(
    val text: String, val config: Config,
    private val pauseRandom: Random = Random(System.nanoTime()),
    private val mistakeRandom: Random = Random(System.nanoTime()),
    private val sleep: suspend (Long) -> Unit = { delay(it) }
) {
    @Volatile var paused = false
    var cursor = 0; private set
    var remaining = 0L; private set
    private suspend fun waitMs(ms: Long, report: (Long) -> Unit = {}) {
        remaining = ms
        while (remaining > 0 || paused) {
            currentCoroutineContext().ensureActive()
            if (paused) { sleep(20); continue }
            report(remaining)
            val step = minOf(20L, remaining)
            sleep(step); remaining -= step
        }
    }
    suspend fun runBatch(features:Set<String>,request:suspend(String,org.json.JSONObject)->org.json.JSONObject,
                         progress:(Int,Int,Boolean)->Unit,report:(String)->Unit,begin:suspend()->String,pauseConfirmed:(Boolean)->Unit={}) {
        config.validate();require("humanised_batch_v2" in features) { "Update and restart the receiver for Batch mode" }
        waitMs(config.countdown.toLong()) { report("Starts in $it ms — focus destination") }
        val session=begin()
        val options=org.json.JSONObject().put("wpm",config.wpm).put("frequency",config.frequency)
            .put("pause_min",config.pauseMin).put("pause_max",config.pauseMax).put("random_pauses",config.randomPauses)
            .put("mistakes",config.mistakes).put("mistake_rate",config.mistakeRate)
        var sourceIndex=0;var job:String?=null;var chunkStart=0;var chunkEnd=0;var chunkCount=0;var acknowledged=0;var remotePaused=false
        while(cursor<text.length || job!=null) {
            currentCoroutineContext().ensureActive()
            if(paused!=remotePaused) {
                val target=paused
                require(request("batch_control",org.json.JSONObject().put("session",session).put("paused",target)).getBoolean("paused")==target)
                remotePaused=target
            }
            val reply=if(job==null) {
                if(paused) { pauseConfirmed(remotePaused);request("heartbeat",org.json.JSONObject());sleep(100);continue }
                chunkStart=cursor;chunkCount=minOf(minOf(config.batchSize,if("batch_128_v1" in features)128 else 64),text.codePointCount(cursor,text.length));chunkEnd=text.offsetByCodePoints(cursor,chunkCount)
                progress(chunkStart,chunkEnd,false)
                request("batch_submit",org.json.JSONObject().put("session",session).put("index",sourceIndex).put("text",text.substring(chunkStart,chunkEnd))
                    .put("options",options).put("final",chunkEnd==text.length)).also { job=it.getString("id");acknowledged=0 }
            } else request("batch_status",org.json.JSONObject().put("session",session).put("id",job))
            val applied=reply.getInt("applied");val state=reply.getString("state")
            require(reply.getString("id")==job && reply.getInt("index")==sourceIndex && applied in acknowledged..chunkCount && reply.getInt("next_index")==sourceIndex+applied && state in setOf("running","done","error","cancelled") && reply.getBoolean("complete")== (state=="done") && (state!="done" || applied==chunkCount)) { "Ambiguous batch acknowledgement; inspect destination" }
            if(applied>acknowledged) { val end=text.offsetByCodePoints(chunkStart,applied);progress(cursor,end,true);cursor=end;acknowledged=applied }
            pauseConfirmed(remotePaused)
            report("Sent ${sourceIndex+applied}/${characterCount(text)} characters")
            check(state!="error" && state!="cancelled") { reply.optString("error","Session ended; inspect destination") }
            if(state=="done") { sourceIndex+=applied;job=null } else sleep(100)
        }
        report("Completed")
    }
    suspend fun run(send: suspend (String, String?) -> Unit, progress: (Int, Int, Boolean) -> Unit,
                    report: (String) -> Unit, begin: suspend () -> Unit = {}) {
        config.validate()
        waitMs(config.countdown.toLong()) { report("Starts in $it ms — focus destination") }
        begin()
        fun interval() = if (config.randomPauses) pauseRandom.nextInt(1, config.frequency + 1) else config.frequency
        var nextPause = if (config.frequency == 0) Int.MAX_VALUE else interval()
        var sent = 0
        val totalCharacters = characterCount(text)
        while (cursor < text.length) {
            waitMs(0)
            val char = String(Character.toChars(text.codePointAt(cursor)))
            val end = cursor + char.length
            progress(cursor, end, false)
            var wrong: String? = null
            if (config.mistakes && char.length == 1 && char[0] in ('a'..'z') + ('A'..'Z') && mistakeRandom.nextInt(100) < config.mistakeRate) {
                val alphabet = (if (char[0].isUpperCase()) 'A'..'Z' else 'a'..'z').filter { it != char[0] }
                wrong = alphabet[mistakeRandom.nextInt(alphabet.size)].toString()
            }
            send(char, wrong) // Never retry uncertain input.
            progress(cursor, end, true); cursor = end; sent++
            report("Sent $sent/${totalCharacters} characters")
            if (cursor < text.length) {
                waitMs(60000L / (5 * config.wpm))
                if (sent == nextPause) {
                    val ms = if (config.pauseMin == config.pauseMax) config.pauseMin else pauseRandom.nextInt(config.pauseMin, config.pauseMax + 1)
                    waitMs(ms.toLong()) { report("Pause · $it ms remaining") }
                    nextPause += interval()
                }
            }
        }
        report("Completed")
    }
}
