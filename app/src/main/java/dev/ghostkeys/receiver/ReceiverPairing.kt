package dev.ghostkeys.receiver

import com.google.zxing.BarcodeFormat
import com.google.zxing.EncodeHintType
import com.google.zxing.qrcode.QRCodeWriter
import com.google.zxing.common.BitMatrix
import org.json.JSONObject

/** Exact v1 three-field schema accepted by existing sender parsers. No password or ports. */
internal object ReceiverPairing {
    fun payload(ip: String, username: String, token: String): String {
        require(ip.split('.').size == 4 && ip.split('.').all { it.isNotEmpty() && it.all(Char::isDigit) && (it.toIntOrNull() ?: -1) in 0..255 }) { "Connect to Wi-Fi before showing a pairing QR" }
        require(username.length in 1..128 && username.none { it.code < 32 || it.code == 127 }) { "Configure an SSH username first" }
        require(token.length in 32..256 && token.all { it.isLetterOrDigit() || it in "-_" }) { "Receiver token is invalid" }
        return JSONObject().put("type", "ghostkeys-ssh").put("version", 1).put("ip", ip).put("username", username).put("token", token).toString()
    }
    fun matrix(payload: String, size: Int): BitMatrix = QRCodeWriter().encode(payload, BarcodeFormat.QR_CODE, size, size, mapOf(EncodeHintType.MARGIN to 4, EncodeHintType.ERROR_CORRECTION to com.google.zxing.qrcode.decoder.ErrorCorrectionLevel.M))
}
