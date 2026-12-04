package dev.ghostkeys.sender

import org.json.JSONObject

data class Pairing(val ip: String, val username: String, val token: String)

/** The QR is a draft of three SSH fields, never an authentication or trust decision. */
fun parsePairing(raw: String): Pairing {
    require(raw.length in 1..1024) { "Invalid pairing QR size" }
    val json = JSONObject(raw)
    require(json.length() == 5 && json.optString("type") == "ghostkeys-ssh" && json.optInt("version") == 1) {
        "This is not a supported GhostKeys pairing QR"
    }
    val ip = json.getString("ip")
    val username = json.getString("username")
    val token = json.getString("token")
    require(ip.split('.').size == 4 && ip.split('.').all { (it.toIntOrNull() ?: -1) in 0..255 }) { "QR has no valid IPv4 address" }
    require(username.length in 1..128 && username.none { it.code<32 || it.code==127 }) { "QR has no valid SSH username" }
    require(token.length in 32..256 && token.all { it.isLetterOrDigit() || it in "-_" }) { "QR has no valid receiver token" }
    return Pairing(ip,username,token)
}
