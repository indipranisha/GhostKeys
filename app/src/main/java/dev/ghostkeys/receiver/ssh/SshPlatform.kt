package dev.ghostkeys.receiver.ssh

import android.content.Context
import org.apache.sshd.common.util.OsUtils
import org.apache.sshd.common.util.io.PathUtils
import org.apache.sshd.common.util.security.SecurityUtils

/** Configure Android paths before SSHD initializes its desktop defaults. */
internal object SshPlatform {
    @Synchronized fun initialize(context: Context) {
        val privateHome = context.applicationContext.noBackupFilesDir.toPath()
        OsUtils.setAndroid(true)
        PathUtils.setUserHomeFolderResolver { privateHome }
        OsUtils.setCurrentWorkingDirectoryResolver { privateHome }
        SecurityUtils.setAPrioriDisabledProvider(SecurityUtils.BOUNCY_CASTLE, true)
    }
}
