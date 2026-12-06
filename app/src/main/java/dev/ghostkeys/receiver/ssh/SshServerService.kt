package dev.ghostkeys.receiver.ssh

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import dev.ghostkeys.receiver.MainActivity
import dev.ghostkeys.receiver.ReceiverRuntime
import java.net.BindException
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicLong

/** Explicit foreground-only start, visible notification, no boot or sticky restart. */
class SshServerService : Service() {
    private val owner = Any()
    private val generation = AtomicLong()
    private val worker = Executors.newSingleThreadExecutor { task -> Thread(task, "ghostkeys-ssh-lifecycle") }
    private val main = Handler(Looper.getMainLooper())
    @Volatile private var server: RestrictedSshServer? = null
    private var lease: AutoCloseable? = null // Accessed only by worker.
    override fun onBind(intent: Intent?): IBinder? = null
    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == STOP) { stopSelf(); return START_NOT_STICKY }
        if (intent?.action != START) { stopSelf(); return START_NOT_STICKY }
        if (!SshStatus.begin(owner)) return START_NOT_STICKY
        val epoch = generation.incrementAndGet()
        try {
            val manager = getSystemService(NotificationManager::class.java)
            manager.createNotificationChannel(NotificationChannel(CHANNEL, "GhostKeys SSH server", NotificationManager.IMPORTANCE_LOW))
            val open = PendingIntent.getActivity(this, 1, Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val stop = PendingIntent.getService(this, 2, Intent(this, SshServerService::class.java).setAction(STOP), PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)
            val notification = Notification.Builder(this, CHANNEL).setSmallIcon(android.R.drawable.ic_lock_lock)
                .setContentTitle("GhostKeys SSH server")
                .setContentText("SSH server enabled · Tap Stop to close")
                .setContentIntent(open).setOngoing(true)
                .addAction(Notification.Action.Builder(null, "Stop", stop).build()).build()
            startForeground(NOTIFICATION, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE)
        } catch (_: Exception) {
            SshStatus.finish(owner, "SSH server could not show its foreground notification. Check app permissions.")
            stopSelf(); return START_NOT_STICKY
        }
        worker.execute {
            try {
                val profile = SshSettings.load(this) ?: error("Configure SSH username and password first")
                profile.validate(ReceiverRuntime.port())
                val keys = AndroidHostKey.load(this)
                if (generation.get() != epoch) return@execute
                lease = ReceiverRuntime.acquireSshListener(this)
                val active = RestrictedSshServer(profile, ReceiverRuntime.port(), keys, { ReceiverRuntime.listening() })
                server = active
                active.start()
                if (generation.get() != epoch) { cleanup(); return@execute }
                SshStatus.running(owner, profile.port)
            } catch (error: Exception) { failStart(error, epoch) }
            catch (error: LinkageError) { failStart(error, epoch) }
        }

        return START_NOT_STICKY
    }
    private fun failStart(error: Throwable, epoch: Long) {
        try { cleanup() } catch (_: Exception) { } catch (_: LinkageError) { }
        val bind = generateSequence(error as Throwable?) { it.cause }.any { it is BindException }
        val message = if (bind) "SSH port is in use. Stop Termux SSH or choose a different SSH port."
            else "SSH server could not start (${error.javaClass.simpleName}). Check settings and permissions."
        SshStatus.finish(owner, message)
        main.post { if (generation.get() == epoch) stopSelf() }
    }
    private fun cleanup() {
        val active = server; server = null
        try { active?.close() } finally { lease?.close(); lease = null }
    }
    override fun onDestroy() {
        generation.incrementAndGet()
        SshStatus.stopping(owner)
        server?.denyNewConnections()
        worker.execute {
            try { cleanup() } catch (_: Exception) { } catch (_: LinkageError) { } finally { SshStatus.finish(owner) }
        }
        worker.shutdown()
        stopForeground(STOP_FOREGROUND_REMOVE)
        super.onDestroy()
    }
    companion object {
        const val START = "dev.ghostkeys.receiver.START_SSH"
        const val STOP = "dev.ghostkeys.receiver.STOP_SSH"
        private const val CHANNEL = "ghostkeys-ssh"
        private const val NOTIFICATION = 8022
    }
}
