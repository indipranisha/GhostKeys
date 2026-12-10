package dev.ghostkeys.receiver

import android.app.AlertDialog
import android.content.Context
import android.widget.*
import android.text.Editable
import android.text.TextWatcher
import org.json.JSONArray

internal object ApplicationHelp {
    fun show(context:Context) {
        val data=JSONArray(context.assets.open("help-topics.json").bufferedReader().use{it.readText()})
        val topics=(0 until data.length()).map{data.getJSONObject(it)}
        val layout=LinearLayout(context).apply{orientation=LinearLayout.VERTICAL;setPadding(24,16,24,16)}
        val search=EditText(context).apply{hint="Search help or error code";setSingleLine();contentDescription="Search help"};layout.addView(search)
        val rows=LinearLayout(context).apply{orientation=LinearLayout.VERTICAL};layout.addView(rows)
        fun render(query:String){
            rows.removeAllViews()
            val matching=topics.filter{(it.getString("title")+it.getString("body")).contains(query,true)}
            matching.forEach{topic->
                rows.addView(TextView(context).apply{text=topic.getString("title");textSize=18f;setTypeface(null,android.graphics.Typeface.BOLD);setPadding(0,20,0,8)})
                rows.addView(TextView(context).apply{text=topic.getString("body");textSize=14f;setTextIsSelectable(true)})
            }
            if(matching.isEmpty())rows.addView(TextView(context).apply{text="No matching topic"})
        }
        search.addTextChangedListener(object:TextWatcher{
            override fun beforeTextChanged(s:CharSequence?,start:Int,count:Int,after:Int){}
            override fun onTextChanged(s:CharSequence?,start:Int,before:Int,count:Int){render(s.toString())}
            override fun afterTextChanged(s:Editable?){}
        });render("")
        AlertDialog.Builder(context).setTitle("GhostKeys Help").setView(ScrollView(context).apply{addView(layout)}).setPositiveButton("Close",null).show()
    }
}

internal object DiagnosticCodes {
    private val known=mapOf(
"GK-SESSION-1012" to "Typing session already active. Stop or disconnect before starting again.",
"GK-SESSION-1013" to "Typing session ended. Inspect acknowledged text before reconnecting and starting again.",
"GK-NET-1001" to "Check the receiver address, Wi-Fi, VPN local-network rules and SSH port. Test SSH separately before changing credentials.",
"GK-AUTH-1002" to "Verify the SSH username and password or key for this destination. Do not share secrets in screenshots.",
"GK-NET-1003" to "Start the receiver on its configured port. The SSH service must allow forwarding to that loopback port. Do not enable unrestricted forwarding.",
"GK-PORT-1004" to "Stop the other sender or select an unused Local Port. The Receiver Port is a separate destination setting.",
"GK-TOKEN-1005" to "Copy the current receiver token privately, save the sender settings, and reconnect. Refreshing a token invalidates old clients.",
"GK-FOCUS-1006" to "Select a disposable editable field. Grant the platform typing permission and check focus before resuming.",
"GK-BATCH-1007" to "Stop and compare the destination with the acknowledged highlight. Never automatically resend an uncertain batch.",
"GK-UPDATE-1008" to "Disconnect and stop typing. Preserve local edits and verify the checkout role. Never discard local changes to force an update.",
"GK-STORE-1009" to "Unlock the OS credential store or install its supported backend. GhostKeys will not save secrets as plaintext.",
"GK-INPUT-1010" to "Check whole-number limits: WPM 1\u2013800, batch 2\u2013128, ports 1\u201365535. Saved preferences are not replaced until Save.",
"GK-PROFILE-1011" to "Use a unique alias. Unlock protected storage, then retry. Removing a profile removes its saved secrets, not an operating-system account.",
"GK-INTERNAL-1099" to "Stop typing, copy the redacted diagnostic code, and report the platform and reproduction steps. Do not include tokens or text to send."
    )
    fun describe(message:String):String {
        Regex("GK-[A-Z]+-[0-9]{4}").find(message)?.value?.let{code->known[code]?.let{return "$code · $it"}}
        val s=message.lowercase()
        val (code,action)=when {
            "already active" in s || "another sender" in s->"GK-SESSION-1012" to "Typing session already active. Stop or disconnect before starting again."
            "session ended" in s || "sender expired" in s->"GK-SESSION-1013" to "Typing session ended. Inspect acknowledged text before reconnecting and starting again."
            "address already in use" in s->"GK-PORT-1004" to "Choose a free Local Port or stop the duplicate sender."
            "forward" in s || "administratively prohibited" in s->"GK-NET-1003" to "Check the receiver port and loopback SSH forwarding permission."
            "authenticat" in s || "password" in s->"GK-AUTH-1002" to "Check this destination's SSH login privately."
            "token" in s || "unauthorized" in s->"GK-TOKEN-1005" to "Copy the current receiver token privately and reconnect."
            "acknowledg" in s || "ambiguous" in s->"GK-BATCH-1007" to "Inspect the acknowledged destination before restarting. Never replay blindly."
            "focus" in s || "accessibility" in s->"GK-FOCUS-1006" to "Check typing permissions and the focused destination."
            "keychain" in s || "keystore" in s || "storage" in s->"GK-STORE-1009" to "Unlock protected storage and retry."
            "checkout" in s || "update" in s->"GK-UPDATE-1008" to "Stop and disconnect; preserve local changes and verify the installation role."
            "timeout" in s || "timed out" in s || "connection" in s || "no route" in s->"GK-NET-1001" to "Check address, port, local-network access, VPN and receiver availability."
            "invalid" in s || "must" in s || "required" in s || "check settings" in s->"GK-INPUT-1010" to "Check numeric ranges and required settings; Save applies a valid draft."
            else->"GK-INTERNAL-1099" to "Stop typing and report the reproduction steps with this code."
        }
        return "$code · $action"
    }
}
