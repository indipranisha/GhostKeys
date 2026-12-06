package dev.ghostkeys.receiver
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Bitmap
import android.view.View
import android.view.ViewGroup
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Test
import org.junit.Assume.assumeTrue
import org.junit.Assert.*
/** Optional emulator review artifacts; never captures a user's phone or credentials. */
class UiSnapshotTest {
 @Test fun captureReviewScreens() {
  val i=InstrumentationRegistry.getInstrumentation()
  assumeTrue(InstrumentationRegistry.getArguments().getString("captureUi")=="true" && android.os.Build.HARDWARE.contains("ranchu"))
  val prefix=InstrumentationRegistry.getArguments().getString("snapshotPrefix")?:"default"
  val monitor=i.addMonitor(MainActivity::class.java.name,null,false)
  var activity:MainActivity?=null
  fun views(v:View):List<View> = listOf(v)+if(v is ViewGroup)(0 until v.childCount).flatMap{views(v.getChildAt(it))}else emptyList()
  fun capture(name:String){i.waitForIdleSync();Thread.sleep(600);val dir=java.io.File(i.targetContext.getExternalFilesDir(null),"ui-review").apply{mkdirs()};java.io.File(dir,"$prefix-$name.png").outputStream().use{i.uiAutomation.takeScreenshot().compress(Bitmap.CompressFormat.PNG,100,it)}}
  try{
   i.targetContext.startActivity(Intent(i.targetContext,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
   activity=i.waitForMonitorWithTimeout(monitor,10000) as MainActivity
   capture("main")
   for((action,field,close) in listOf(Triple("Settings","settingsWindow","Close settings"),Triple("About","aboutWindow","Close about"))){
    var dialog:AlertDialog?=null
    i.runOnMainSync{views(activity!!.window.decorView).single{it.contentDescription==action}.performClick();dialog=MainActivity::class.java.getDeclaredField(field).apply{isAccessible=true}.get(activity) as AlertDialog}
    capture(action.lowercase())
    i.runOnMainSync{views(dialog!!.window!!.decorView).single{it.contentDescription==close}.performClick()}
   }
  }finally{i.runOnMainSync{activity?.finish()};i.removeMonitor(monitor)}
 }
}
