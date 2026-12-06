package dev.ghostkeys.sender

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONObject
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

class Storage(context: Context) {
    private val prefs = context.getSharedPreferences("ghostkeys", Context.MODE_PRIVATE)
    private val alias = "ghostkeys.secrets.v1"
    private fun seal(value:JSONObject):String {
        val cipher=Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE,key()) }
        val data=cipher.doFinal(value.toString().toByteArray())
        return JSONObject().put("iv",Base64.encodeToString(cipher.iv,Base64.NO_WRAP))
            .put("data",Base64.encodeToString(data,Base64.NO_WRAP)).toString()
    }
    private fun unseal(raw:String):JSONObject {
        val envelope=JSONObject(raw)
        val cipher=Cipher.getInstance("AES/GCM/NoPadding")
        cipher.init(Cipher.DECRYPT_MODE,key(),GCMParameterSpec(128,Base64.decode(envelope.getString("iv"),Base64.NO_WRAP)))
        return JSONObject(String(cipher.doFinal(Base64.decode(envelope.getString("data"),Base64.NO_WRAP)),Charsets.UTF_8))
    }
    private fun key(): SecretKey {
        val store = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (store.getKey(alias, null) as? SecretKey)?.let { return it }
        return KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore").apply {
            init(KeyGenParameterSpec.Builder(alias, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE).build())
        }.generateKey()
    }
    fun config(): Config {
        val j = JSONObject(prefs.getString("config", "{}")!!)
        return Config(j.optString("host"), j.optInt("sshPort",22), j.optString("username"),j.optInt("localPort",8765),j.optInt("receiverPort",8765),
            j.optInt("wpm",60),j.optInt("countdown",5000),j.optInt("frequency",40),j.optInt("pauseMin",1000),j.optInt("pauseMax",2000),
            j.optBoolean("randomPauses"),j.optBoolean("mistakes"),j.optInt("mistakeRate",2),j.optBoolean("batchMode"),j.optInt("batchSize",16)).also { it.validate() }
    }
    fun secrets(): Secrets {
        val raw = prefs.getString("secrets", null) ?: return Secrets()
        val j = unseal(raw)
        val secrets = Secrets(j.optString("password"),j.optString("token"),j.optString("privateKey"))
        if (j.has("githubToken")) {
            // Re-encrypt only the remaining SSH secrets; keep profile and host trust intact.
            val clean=JSONObject().put("password",secrets.password).put("token",secrets.token).put("privateKey",secrets.privateKey)
            check(prefs.edit().putString("secrets",seal(clean)).commit()) { "Could not retire obsolete GitHub credential" }
        }
        return secrets
    }
    fun remembersSecrets(): Boolean = prefs.getBoolean("rememberSecrets",!prefs.contains("config") || prefs.contains("secrets"))
    private fun profileId(c:Config)=c.host+"|"+c.username
    fun savedCredentials(host:String,username:String):Secrets? {
        val profiles=prefs.getString("credentialProfiles",null)?.let(::unseal) ?: return null
        val old=profiles.optJSONObject(host+"|"+username) ?: return null
        return Secrets(old.optString("password"),"",old.optString("privateKey"))
    }
    fun mode(): String = if(prefs.getString("mode","SSH")=="Bluetooth") "Bluetooth" else "SSH"
    fun saveMode(mode:String) { require(mode=="SSH" || mode=="Bluetooth");check(prefs.edit().putString("mode",mode).commit()) { "Could not save mode" } }
    private fun configJson(c: Config): JSONObject {
        c.validate()
        return JSONObject().apply {
            put("host",c.host);put("sshPort",c.sshPort);put("username",c.username);put("localPort",c.localPort);put("receiverPort",c.receiverPort)
            put("wpm",c.wpm);put("countdown",c.countdown);put("frequency",c.frequency);put("pauseMin",c.pauseMin);put("pauseMax",c.pauseMax)
            put("randomPauses",c.randomPauses);put("mistakes",c.mistakes);put("mistakeRate",c.mistakeRate);put("batchMode",c.batchMode);put("batchSize",c.batchSize)
        }
    }
    fun saveConfig(c: Config) {
        // Ordinary typing preferences must never turn memory-only secrets into remembered secrets.
        prefs.edit().putString("config",configJson(c).toString()).apply()
    }
    fun save(c: Config, s: Secrets, remember: Boolean) {
        val edit = prefs.edit().putString("config",configJson(c).toString()).putBoolean("rememberSecrets",remember)
        if (remember && remembersSecrets() && prefs.contains("secrets")) {
            val previous=config()
            if(profileId(previous)!=profileId(c)) {
                val old=secrets()
                val profiles=prefs.getString("credentialProfiles",null)?.let(::unseal) ?: JSONObject()
                profiles.put(profileId(previous),JSONObject().put("password",old.password).put("privateKey",old.privateKey))
                edit.putString("credentialProfiles",seal(profiles))
            }
        }
        if (remember) {
            val plain = JSONObject().apply { put("password",s.password);put("token",s.token);put("privateKey",s.privateKey) }
            edit.putString("secrets",seal(plain))
        } else edit.remove("secrets").remove("credentialProfiles")
        check(edit.commit()) { "Could not save settings. Previous settings retained." }
    }
}
