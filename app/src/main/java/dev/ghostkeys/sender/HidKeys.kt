package dev.ghostkeys.sender

/** US keyboard HID usage. Bluetooth sends key events, not confirmed text or Unicode. */
data class HidKey(val usage: Int, val shift: Boolean = false) {
    fun report(): ByteArray = byteArrayOf(if(shift) 0x02 else 0, 0, usage.toByte(), 0, 0, 0, 0, 0)
}
fun hidKey(char: Char): HidKey? {
    if (char in 'a'..'z') return HidKey(4+(char-'a'))
    if (char in 'A'..'Z') return HidKey(4+(char-'A'),true)
    val plain="1234567890\n\b -=[]\\;',./"
    val plainCodes=listOf(30,31,32,33,34,35,36,37,38,39,40,42,44,45,46,47,48,49,51,52,54,55,56)
    val index=plain.indexOf(char)
    if(index>=0)return HidKey(plainCodes[index])
    val shifted="!@#$%^&*()_+{}|:\"<>?~"
    val shiftCodes=listOf(30,31,32,33,34,35,36,37,38,39,45,46,47,48,49,51,52,54,55,56,53)
    val shiftedIndex=shifted.indexOf(char)
    return if(shiftedIndex>=0)HidKey(shiftCodes[shiftedIndex],true) else null
}
fun validateHidText(text:String) {
    require(text.isNotEmpty()) { "Enter text first" }
    val bad=text.firstOrNull { hidKey(it)==null }
    require(bad==null) { "Bluetooth US-keyboard mode cannot type this character. Use Network mode for Unicode and other layouts." }
}
