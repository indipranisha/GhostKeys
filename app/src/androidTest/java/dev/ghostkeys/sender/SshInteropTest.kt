package dev.ghostkeys.sender

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.*
import org.junit.runner.RunWith
import org.json.JSONObject
import java.io.File
import java.util.Base64

/** Real OpenSSH tunnel and real Python receiver protocol, with an isolated fake input backend. */
@RunWith(AndroidJUnit4::class)
class SshInteropTest {
    @Test fun packagedSshCryptoProtocolAndTrust() {
        val instrumentation=InstrumentationRegistry.getInstrumentation()
        val dir=File(instrumentation.targetContext.cacheDir,"ssh-integration").apply { mkdirs() }
        File(dir,"known_hosts").delete()
        val config=Config(host="10.0.2.2",sshPort=2222,username="gk-fixture",localPort=18765)
        val token="fixture-"+"a".repeat(40)
        var approvals=0
        val c=SshReceiver(dir,config,Secrets(password="ephemeral-fixture-password",token=token)) { approvals++;true }
        try {
            Assert.assertFalse(c.connect().getBoolean("armed"));Assert.assertEquals(1,approvals)
            Assert.assertTrue(c.request("arm").getBoolean("armed"))
            val session=c.request("begin").getString("session")
            c.request("corrected_key",JSONObject().put("session",session).put("char","a").put("wrong","x"))
            var reply=JSONObject()
            for(char in listOf(" "," ","b","\n","😀")) reply=c.request("key",JSONObject().put("session",session).put("char",char))
            Assert.assertEquals(6,reply.getJSONObject("transfer").getInt("characters"))
            Assert.assertEquals(3,reply.getJSONObject("transfer").getInt("words"))
            c.request("stop",JSONObject().put("session",session))
            Assert.assertTrue(c.request("heartbeat").getBoolean("armed"))
            c.request("disconnect")
        } finally { c.close() }
        val key=File(instrumentation.targetContext.filesDir,"ssh-fixture-key").readText()
        val authenticated=SshReceiver(dir,config,Secrets(password="fixture-passphrase",token=token,privateKey=key)) { error("Known host must not ask again") }
        try { Assert.assertTrue(authenticated.connect().getBoolean("armed"));authenticated.request("disarm");authenticated.request("disconnect") }
        finally { authenticated.close() }
        val file=File(dir,"known_hosts");val entry=file.readText().trim().split(' ')
        val blob=Base64.getDecoder().decode(entry[2]);blob[blob.lastIndex]=(blob.last().toInt() xor 1).toByte()
        file.writeText(entry[0]+" "+entry[1]+" "+Base64.getEncoder().encodeToString(blob)+"\n")
        val changed=SshReceiver(dir,config,Secrets(password="ephemeral-fixture-password",token=token)) { error("Changed key must be rejected") }
        try { changed.connect();Assert.fail("Changed host key accepted") }catch(e:IllegalStateException){ Assert.assertTrue(e.cause is com.jcraft.jsch.JSchException) }
        finally { changed.close();dir.deleteRecursively() }
    }
}
