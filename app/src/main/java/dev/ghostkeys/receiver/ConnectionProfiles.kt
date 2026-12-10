package dev.ghostkeys.receiver

import android.app.AlertDialog
import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import android.widget.*
import org.json.JSONArray
import org.json.JSONObject
import java.security.KeyStore
import java.util.UUID
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** All named profile data is AES-GCM encrypted with a non-exportable device key. */
internal class ConnectionProfiles(private val context:Context) {
    private val prefs=context.getSharedPreferences("named-connections",Context.MODE_PRIVATE)
    private val alias="ghostkeys.named-connections.v1"
    private fun key():SecretKey {
        val store=KeyStore.getInstance("AndroidKeyStore").apply{load(null)}
        (store.getKey(alias,null) as? SecretKey)?.let{return it}
        return KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES,"AndroidKeyStore").apply {
            init(KeyGenParameterSpec.Builder(alias,KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT).setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
        }.generateKey()
    }
    fun read():JSONArray {
        val raw=prefs.getString("vault",null) ?: return JSONArray()
        val env=JSONObject(raw);val cipher=Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE,key(),GCMParameterSpec(128,Base64.decode(env.getString("iv"),Base64.NO_WRAP)))
        return JSONArray(String(cipher.doFinal(Base64.decode(env.getString("data"),Base64.NO_WRAP)),Charsets.UTF_8))
    }
    private fun write(items:JSONArray) {
        val cipher=Cipher.getInstance("AES/GCM/NoPadding").apply{init(Cipher.ENCRYPT_MODE,key())}
        val env=JSONObject().put("iv",Base64.encodeToString(cipher.iv,Base64.NO_WRAP)).put("data",Base64.encodeToString(cipher.doFinal(items.toString().toByteArray(Charsets.UTF_8)),Base64.NO_WRAP))
        check(prefs.edit().putString("vault",env.toString()).commit()){"Protected profile save failed"}
    }
    fun save(id:String?,name:String,values:JSONObject):String {
        val clean=name.trim();require(clean.length in 1..60 && clean.none{it.code<32}){"Use an alias of 1–60 printable characters"}
        val items=read();val updated=JSONArray()
        for(i in 0 until items.length()) {
            val old=items.getJSONObject(i)
            require(old.getString("id")==id || !old.getString("alias").equals(clean,true)){"Alias already exists"}
            if(old.getString("id")!=id)updated.put(old)
        }
        require(updated.length()<50){"Maximum 50 profiles"}
        val identifier=id ?: UUID.randomUUID().toString();UUID.fromString(identifier)
        updated.put(JSONObject().put("id",identifier).put("alias",clean).put("values",values));write(updated);return identifier
    }
    fun delete(id:String) {
        val items=read();val updated=JSONArray()
        for(i in 0 until items.length())if(items.getJSONObject(i).getString("id")!=id)updated.put(items.getJSONObject(i))
        write(updated)
    }
    fun show(capture:()->JSONObject,applyDraft:(JSONObject)->Unit) {
        val items=try{read()}catch(e:Exception){AlertDialog.Builder(context).setMessage("GK-STORE-1009 · Unlock Android protected storage and retry.").setPositiveButton("Close",null).show();return}
        val rows=(0 until items.length()).map{items.getJSONObject(it)}
        val names=arrayOf("New profile")+rows.map{it.getString("alias")}.toTypedArray()
        val content=LinearLayout(context).apply{orientation=LinearLayout.VERTICAL;setPadding(24,16,24,16)}
        val picker=Spinner(context).apply{adapter=ArrayAdapter(context,android.R.layout.simple_spinner_dropdown_item,names)};content.addView(picker)
        val name=EditText(context).apply{hint="Profile alias";setSingleLine()};content.addView(name)
        val form=LinearLayout(context).apply{orientation=LinearLayout.VERTICAL};content.addView(form)
        val feedback=TextView(context);content.addView(feedback)
        var selected:String?=null;var draft=capture();val fields=linkedMapOf<String,EditText>()
        fun render() {
            form.removeAllViews();fields.clear()
            for(key in draft.keys().asSequence().filter{!it.startsWith("_")}.toList()) {
                form.addView(TextView(context).apply{text=mapOf("host" to "Receiver IP","username" to "SSH Username","sshPort" to "SSH Port","localPort" to "Local Port","receiverPort" to "Receiver Port","password" to "SSH Password / passphrase","token" to "Receiver Token","privateKey" to "Private key")[key] ?: key})
                val secret=key=="password" || key=="token" || key=="privateKey"
                val field=EditText(context).apply {setSingleLine();setText(draft.optString(key));inputType=android.text.InputType.TYPE_CLASS_TEXT or if(secret)android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD else 0;contentDescription=key}
                form.addView(field);fields[key]=field
            }
            form.addView(Switch(context).apply {
                text="Show protected app secrets";textOn="ON";textOff="OFF";showText=true
                setOnCheckedChangeListener {_,checked->fields.filterKeys{it=="password" || it=="token" || it=="privateKey"}.values.forEach{it.transformationMethod=if(checked)null else android.text.method.PasswordTransformationMethod.getInstance()}}
            })
        }
        picker.onItemSelectedListener=object:android.widget.AdapterView.OnItemSelectedListener {
            override fun onNothingSelected(parent:android.widget.AdapterView<*>?){}
            override fun onItemSelected(parent:android.widget.AdapterView<*>?,view:android.view.View?,position:Int,id:Long){
                if(position==0){selected=null;name.setText("");draft=capture()}else{val p=rows[position-1];selected=p.getString("id");name.setText(p.getString("alias"));draft=JSONObject(p.getJSONObject("values").toString())};render()
            }
        }
        render()
        content.addView(Button(context).apply{text="Use current settings";setOnClickListener{draft=capture();render()}})
        content.addView(TextView(context).apply{text="Choose asks you to confirm Apply. Stop SSH and the receiver listener, disconnect and disarm first. Password verifiers cannot be revealed. Delete never removes a server account."})
        val actions=LinearLayout(context);content.addView(actions)
        val dialog=AlertDialog.Builder(context).setTitle("Connection profiles").setView(ScrollView(context).apply{addView(content)}).setNegativeButton("Cancel",null).create()
        fun edited():JSONObject { val result=JSONObject(draft.toString());fields.forEach{(k,v)->result.put(k,v.text.toString())};return result }
        actions.addView(Button(context).apply{text="Save profile";setOnClickListener{try{selected=save(selected,name.text.toString(),edited());feedback.text="Profile saved"}catch(e:Exception){feedback.text="GK-PROFILE-1011 · Check alias and unlock protected storage."}}})
        actions.addView(Button(context).apply{text="Choose";setOnClickListener{try{applyDraft(edited());dialog.dismiss()}catch(e:Exception){feedback.text="GK-PROFILE-1011 · Stop SSH, disconnect and disarm before applying. Check the saved values."}}})
        actions.addView(Button(context).apply{text="Delete";setOnClickListener{selected?.let{id->AlertDialog.Builder(context).setMessage("Delete this saved profile and its secrets?").setNegativeButton("Cancel",null).setPositiveButton("Delete"){_,_->try{delete(id);dialog.dismiss()}catch(e:Exception){feedback.text="GK-STORE-1009 · Could not delete profile"}}.show()}}})
        dialog.show()
    }
}
