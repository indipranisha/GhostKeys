package dev.ghostkeys.sender

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.lifecycle.ViewModelStore
import androidx.lifecycle.ViewModelProvider
import org.junit.*
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class PreferenceTest {
    private val context get()=InstrumentationRegistry.getInstrumentation().targetContext
    @After fun clean() { context.getSharedPreferences("ghostkeys",0).edit().clear().commit() }

    @Test fun typingPreferencesDoNotPersistMemoryOnlySecrets() {
        val storage=Storage(context)
        storage.save(Config(host="192.0.2.9",username="fixture"),Secrets(password="temporary"),false)
        storage.saveConfig(storage.config().copy(wpm=400,countdown=1234,frequency=7,randomPauses=true,mistakes=true))
        val reopened=Storage(context)
        Assert.assertFalse(reopened.remembersSecrets())
        Assert.assertEquals(Secrets(),reopened.secrets())
        Assert.assertEquals(400,reopened.config().wpm)
        Assert.assertEquals(1234,reopened.config().countdown)
        Assert.assertTrue(reopened.config().randomPauses && reopened.config().mistakes)
        Assert.assertEquals("192.0.2.9",reopened.config().host)
    }

    @Test fun legacyRememberChoiceMigratesWithoutOptingIn() {
        val prefs=context.getSharedPreferences("ghostkeys",0)
        prefs.edit().clear().commit()
        Assert.assertTrue(Storage(context).remembersSecrets())
        prefs.edit().putString("config","{}").commit()
        Assert.assertFalse(Storage(context).remembersSecrets())
        Storage(context).save(Config(),Secrets(password="retained"),true)
        prefs.edit().remove("rememberSecrets").commit()
        Assert.assertTrue(Storage(context).remembersSecrets())
        Assert.assertEquals("retained",Storage(context).secrets().password)
    }
    @Test fun unreadableCredentialsRetainOrdinaryConnectionSettings() {
        val config=Config(host="192.0.2.18",username="fixture",wpm=275)
        Storage(context).save(config,Secrets(password="encrypted-fixture"),true)
        java.security.KeyStore.getInstance("AndroidKeyStore").apply { load(null);deleteEntry("ghostkeys.secrets.v1") }
        val store=ViewModelStore()
        val instrumentation=InstrumentationRegistry.getInstrumentation()
        try {
            instrumentation.runOnMainSync {
                val app=context.applicationContext as android.app.Application
                val vm=ViewModelProvider(store,ViewModelProvider.AndroidViewModelFactory(app))[SenderViewModel::class.java]
                Assert.assertEquals(config,vm.state.value.config)
                Assert.assertEquals(Secrets(),vm.state.value.secrets)
                Assert.assertTrue(vm.state.value.status.startsWith("GK-STORE-1009"))
                Assert.assertFalse(vm.state.value.status.contains("encrypted-fixture"))
            }
        } finally { instrumentation.runOnMainSync { store.clear() } }
    }
}
