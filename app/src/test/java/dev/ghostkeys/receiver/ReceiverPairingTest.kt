package dev.ghostkeys.receiver
import com.google.zxing.BinaryBitmap
import com.google.zxing.RGBLuminanceSource
import com.google.zxing.common.HybridBinarizer
import com.google.zxing.qrcode.QRCodeReader
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
class ReceiverPairingTest {
 @Test fun generatedQrRoundTripsTheExistingSenderSchemaWithoutPassword() {
  val token="a".repeat(43)
  val payload=ReceiverPairing.payload("192.168.1.5","ghostkeys",token)
  val json=JSONObject(payload)
  assertEquals(setOf("type","version","ip","username","token"),json.keys().asSequence().toSet())
  assertEquals("ghostkeys-ssh",json.getString("type"));assertEquals(1,json.getInt("version"))
  val matrix=ReceiverPairing.matrix(payload,768)
  val pixels=IntArray(matrix.width*matrix.height){i->if(matrix[i%matrix.width,i/matrix.width])0xff000000.toInt() else 0xffffffff.toInt()}
  val decoded=QRCodeReader().decode(BinaryBitmap(HybridBinarizer(RGBLuminanceSource(matrix.width,matrix.height,pixels))))
  assertEquals(payload,decoded.text)
 }
 @Test fun unconfiguredOrInvalidPairingIsRejected() {
  for(ip in listOf("","hostname","127.0.0.999","::1")) {
   try{ReceiverPairing.payload(ip,"ghostkeys","a".repeat(43));fail("Invalid IP accepted")}catch(_:IllegalArgumentException){}
  }
  try{ReceiverPairing.payload("192.168.1.5","","a".repeat(43));fail()}catch(_:IllegalArgumentException){}
 }
}
