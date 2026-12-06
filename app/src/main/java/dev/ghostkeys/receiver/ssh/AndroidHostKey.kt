package dev.ghostkeys.receiver.ssh

import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import java.security.KeyPair
import java.security.KeyPairGenerator
import java.security.KeyStore
import java.security.PrivateKey
import java.security.spec.ECGenParameterSpec
import org.apache.sshd.common.config.keys.KeyUtils

/** The SSH private key is non-exportable and survives signed application updates. */
internal object AndroidHostKey {
    private const val ALIAS = "ghostkeys.receiver.ssh.host.ec.v1"
    @Synchronized fun load(context: android.content.Context): KeyPair {
        SshPlatform.initialize(context)
        val store = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        if (!store.containsAlias(ALIAS)) {
            KeyPairGenerator.getInstance(KeyProperties.KEY_ALGORITHM_EC, "AndroidKeyStore").apply {
                initialize(KeyGenParameterSpec.Builder(ALIAS, KeyProperties.PURPOSE_SIGN or KeyProperties.PURPOSE_VERIFY)
                    .setAlgorithmParameterSpec(ECGenParameterSpec("secp256r1"))
                    .setDigests(KeyProperties.DIGEST_SHA256).build())
            }.generateKeyPair()
        }
        return KeyPair(store.getCertificate(ALIAS).publicKey, store.getKey(ALIAS, null) as PrivateKey)
    }
    fun fingerprint(context: android.content.Context): String = KeyUtils.getFingerPrint(load(context).public)
}
