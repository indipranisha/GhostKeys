package dev.ghostkeys.receiver

import android.content.Context
import android.widget.*
import android.app.AlertDialog
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.UUID
import java.util.concurrent.atomic.AtomicBoolean

/** No disk queue or retries; no network activity until consent AND deployment. */
internal class UsageMetrics(context:Context) {
    private val prefs=context.applicationContext.getSharedPreferences("usage-metrics",Context.MODE_PRIVATE)
    private companion object {
        val rateLock=Any()
        val inFlight=AtomicBoolean(false)
        var last=0L
    }
    private val endpoint="https://ghostkeys.prateekdubey.in/telemetry/index.php" // Hosted collector and all ten reporting routes verified; consent remains off by default.
    fun consent(enabled:Boolean) {
        val edit=prefs.edit().putBoolean("consent",enabled)
        if(enabled)edit.putString("id",UUID.randomUUID().toString().replace("-",""))else edit.remove("id")
        check(edit.commit())
    }
    fun event(name:String,code:String?=null) {
        if(endpoint.isEmpty() || !prefs.getBoolean("consent",false))return
        if(name !in setOf("app_open","connected","disconnected","armed","disarmed","typing_complete","coded_failure"))return
        if(name=="coded_failure" && (code==null || !Regex("GK-[A-Z]+-[0-9]{4}").matches(code)))return
        synchronized(rateLock){val now=android.os.SystemClock.elapsedRealtime();if(now-last<3000 || !inFlight.compareAndSet(false,true))return;last=now}
        val id=prefs.getString("id",null)
        Thread({
            var connection:HttpURLConnection?=null
            try {
                if(id==null || !prefs.getBoolean("consent",false) || id!=prefs.getString("id",null))return@Thread
                val json=JSONObject().put("branch","receiver-android").put("id",id).put("event",name)
                if(name=="coded_failure")json.put("code",code)
                val url=URL(endpoint);if(url.protocol!="https" || url.userInfo!=null)return@Thread
                connection=url.openConnection() as HttpURLConnection
                connection.instanceFollowRedirects=false;connection.connectTimeout=1000;connection.readTimeout=1000
                connection.requestMethod="POST";connection.doOutput=true;connection.setRequestProperty("Content-Type","application/json")
                connection.outputStream.use{it.write(json.toString().toByteArray(Charsets.UTF_8))};connection.responseCode
            }catch(_:Exception){}finally{connection?.disconnect();inFlight.set(false)}
        },"GhostKeys-metrics").start()
    }
    fun show(context:Context) {
        val panel=LinearLayout(context).apply{orientation=LinearLayout.VERTICAL;setPadding(24,16,24,16)}
        val control=Switch(context).apply{text="Share optional usage metrics";textOn="ON";textOff="OFF";showText=true;isChecked=prefs.getBoolean("consent",false)};panel.addView(control)
        panel.addView(TextView(context).apply{text="Optional random identifiers, usage events and error codes are processed by the GhostKeys hosted collector and Google Analytics. Hosting processes normal connection metadata. No editor text, clipboard contents, login credentials, receiver tokens or destination addresses are included in events. Off by default. Offline events are dropped without interrupting typing. Read the full notice at https://ghostkeys.prateekdubey.in/privacy-apps.html. Save applies your choice; Cancel keeps it unchanged."})
        AlertDialog.Builder(context).setTitle("Privacy and metrics").setView(ScrollView(context).apply{addView(panel)}).setNegativeButton("Cancel",null).setPositiveButton("Save"){_,_->try{consent(control.isChecked)}catch(_:Exception){Toast.makeText(context,"GK-STORE-1009 · Could not save preference",Toast.LENGTH_SHORT).show()}}.show()
    }
}
