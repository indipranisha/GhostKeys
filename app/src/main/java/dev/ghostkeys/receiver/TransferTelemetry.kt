package dev.ghostkeys.receiver

internal data class TransferSnapshot(val words: Long, val characters: Long, val bytes: Long)
internal class TransferRateSampler {
    private var previous: TransferSnapshot? = null
    private var at: Long = 0
    fun sample(value: TransferSnapshot, now: Long): String {
        val old = previous
        val seconds = (now - at) / 1000.0
        val valid = old != null && seconds > 0 && value.words >= old.words && value.characters >= old.characters && value.bytes >= old.bytes
        val words = if (valid) (value.words - old!!.words) / seconds else 0.0
        val chars = if (valid) (value.characters - old!!.characters) / seconds else 0.0
        val bytes = if (valid) (value.bytes - old!!.bytes) / seconds else 0.0
        previous = value; at = now
        return String.format(java.util.Locale.ROOT, "%.0f B/s · %.1f char/s · %.1f words/s\n%.0f char/min · %.0f words/min", bytes, chars, words, chars * 60, words * 60)
    }
}
