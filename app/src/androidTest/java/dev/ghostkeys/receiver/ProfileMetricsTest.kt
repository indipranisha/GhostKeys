package dev.ghostkeys.receiver

import android.content.Context
import android.os.Build
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.json.JSONObject
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith

/** Only runs in a disposable emulator application sandbox. */
@RunWith(AndroidJUnit4::class)
class ProfileMetricsTest {
 private val context=InstrumentationRegistry.getInstrumentation().targetContext
 @Before fun prepare() {
  Assume.assumeTrue(Build.HARDWARE.contains("ranchu") || Build.FINGERPRINT.contains("generic"))
  clearFixtures()
 }
 @After fun cleanup() { if(Build.HARDWARE.contains("ranchu") || Build.FINGERPRINT.contains("generic"))clearFixtures() }
 private fun clearFixtures() { listOf("named-connections","usage-metrics").forEach{context.getSharedPreferences(it,Context.MODE_PRIVATE).edit().clear().commit()} }
 @Test fun encryptedProfileRoundTripAliasUpdateAndDelete() {
  val vault=ConnectionProfiles(context)
  val values=JSONObject().put("username","fixture-user").put("token","private-fixture-token").put("password","private-fixture-secret")
  val id=vault.save(null,"Office fixture",values)
  val raw=context.getSharedPreferences("named-connections",0).getString("vault","")!!
  assertFalse(raw.contains("fixture-user"));assertFalse(raw.contains("private-fixture"));assertFalse(raw.contains("Office fixture"))
  val item=ConnectionProfiles(context).read().getJSONObject(0)
  assertEquals(id,item.getString("id"));assertEquals("private-fixture-token",item.getJSONObject("values").getString("token"))
  try {vault.save(null,"office fixture",values);fail("Duplicate alias accepted")}catch(_:IllegalArgumentException){}
  vault.save(id,"Home fixture",values.put("username","changed-fixture"))
  assertEquals(1,vault.read().length());assertEquals("changed-fixture",vault.read().getJSONObject(0).getJSONObject("values").getString("username"))
  vault.delete(id);assertEquals(0,vault.read().length())
 }
 @Test fun tamperedCiphertextFailsClosedWithoutPlaintextFallback() {
  val vault=ConnectionProfiles(context);vault.save(null,"Fixture",JSONObject().put("token","private-fixture-token"))
  val prefs=context.getSharedPreferences("named-connections",0);val envelope=JSONObject(prefs.getString("vault",null)!!)
  val data=envelope.getString("data");envelope.put("data",(if(data[0]=='A')"B" else "A")+data.substring(1))
  prefs.edit().putString("vault",envelope.toString()).commit()
  try {vault.read();fail("Tampered profile decrypted")}catch(_:javax.crypto.AEADBadTagException){}
  assertFalse(prefs.getString("vault","")!!.contains("private-fixture-token"))
 }
 @Test fun metricsDefaultOffOptOutErasesIdentityAndOptInRotatesIt() {
  val prefs=context.getSharedPreferences("usage-metrics",0);val metrics=UsageMetrics(context)
  assertFalse(prefs.getBoolean("consent",false));assertNull(prefs.getString("id",null))
  metrics.event("connected");assertTrue(prefs.all.isEmpty())
  metrics.consent(true);val first=prefs.getString("id",null)!!;assertTrue(Regex("[a-f0-9]{32}").matches(first))
  metrics.event("coded_failure","raw-private-error")
  metrics.consent(false);assertFalse(prefs.getBoolean("consent",true));assertNull(prefs.getString("id",null))
  metrics.consent(true);assertNotEquals(first,prefs.getString("id",null))
  assertEquals(setOf("consent","id"),prefs.all.keys)
 }
}
