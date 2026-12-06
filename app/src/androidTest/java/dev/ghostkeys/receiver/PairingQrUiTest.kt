package dev.ghostkeys.receiver
import android.app.AlertDialog
import android.content.Intent
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.widget.ImageView
import androidx.test.platform.app.InstrumentationRegistry
import com.google.zxing.BinaryBitmap
import com.google.zxing.RGBLuminanceSource
import com.google.zxing.common.HybridBinarizer
import com.google.zxing.qrcode.QRCodeReader
import dev.ghostkeys.receiver.ssh.SshSettings
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Assume.assumeTrue
import org.junit.Test
class PairingQrUiTest {
 @Test fun privateQrDecodesToTheCompatibleSenderDraft() {
  assumeTrue(android.os.Build.HARDWARE.contains("ranchu") || android.os.Build.FINGERPRINT.contains("generic"))
  val i=InstrumentationRegistry.getInstrumentation();val c=i.targetContext
  val prefs=c.getSharedPreferences("embedded-ssh",0);val backup=HashMap(prefs.all)
  val monitor=i.addMonitor(MainActivity::class.java.name,null,false)
  var activity:MainActivity?=null;var qr:AlertDialog?=null
  fun views(v:View):List<View> = listOf(v)+if(v is ViewGroup)(0 until v.childCount).flatMap{views(v.getChildAt(it))}else emptyList()
  try {
   ReceiverRuntime.initialize(c)
   SshSettings.save(c,"qr-fixture",18022,"fixture-long-password".toCharArray(),ReceiverRuntime.port())
   c.startActivity(Intent(c,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
   activity=i.waitForMonitorWithTimeout(monitor,10000) as MainActivity
   val address=MainActivity::class.java.getDeclaredField("wifiAddress").apply{isAccessible=true}
   val deadline=System.currentTimeMillis()+7000
   while(address.get(activity)==null && System.currentTimeMillis()<deadline)Thread.sleep(100)
   assertNotNull("Emulator Wi-Fi address",address.get(activity))
   i.runOnMainSync {
    views(activity!!.window.decorView).single{it.contentDescription=="Pairing QR"}.performClick()
    qr=MainActivity::class.java.getDeclaredField("qrWindow").apply{isAccessible=true}.get(activity) as AlertDialog
    assertTrue(qr!!.window!!.attributes.flags and WindowManager.LayoutParams.FLAG_SECURE !=0)
   }
   var bitmap:android.graphics.Bitmap?=null
   val imageDeadline=System.currentTimeMillis()+7000
   while(bitmap==null && System.currentTimeMillis()<imageDeadline){
    i.runOnMainSync { val image=views(qr!!.window!!.decorView).filterIsInstance<ImageView>().single{it.contentDescription=="Private GhostKeys pairing QR"};bitmap=(image.drawable as? android.graphics.drawable.BitmapDrawable)?.bitmap };Thread.sleep(50)
   }
   assertNotNull(bitmap)
   val pixels=IntArray(bitmap!!.width*bitmap!!.height);bitmap!!.getPixels(pixels,0,bitmap!!.width,0,0,bitmap!!.width,bitmap!!.height)
   val payload=JSONObject(QRCodeReader().decode(BinaryBitmap(HybridBinarizer(RGBLuminanceSource(bitmap!!.width,bitmap!!.height,pixels)))).text)
   assertEquals(5,payload.length());assertEquals("ghostkeys-ssh",payload.getString("type"));assertEquals(1,payload.getInt("version"))
   assertEquals("qr-fixture",payload.getString("username"));assertEquals(ReceiverRuntime.token(),payload.getString("token"));assertFalse(payload.has("password"))
   i.runOnMainSync { views(qr!!.window!!.decorView).single{it.contentDescription=="Close pairing QR"}.performClick() }
   i.waitForIdleSync()
   assertTrue("Decoded QR bitmap must be discarded when closed",bitmap!!.isRecycled)
  } finally {
   i.runOnMainSync{qr?.dismiss();activity?.finish()};i.removeMonitor(monitor)
   val edit=prefs.edit().clear();backup.forEach{(key,value)->when(value){is String->edit.putString(key,value);is Int->edit.putInt(key,value)}};check(edit.commit())
  }
 }
}
