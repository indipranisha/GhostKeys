package dev.ghostkeys.sender

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import org.json.JSONObject
import java.io.File
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

 data class ScreenState(
    val config: Config = Config(), val secrets: Secrets = Secrets(), val text: String = "", val connected: Boolean = false,
    val busy: Boolean = false, val armed: Boolean? = null, val sending: Boolean = false, val paused: Boolean = false,
    val sentEnd: Int = 0, val currentStart: Int = 0, val currentEnd: Int = 0, val currentAcknowledged: Boolean = false,
    val status: String = "Ready. Connect to a receiver to begin.", val totals: Totals = Totals(),
    val speed: Long = 0, val senderIp: String = "—", val hostPrompt: String? = null,
    val update: Release? = null, val updateStatus: String = "Checking for updates…", val downloading: Boolean = false,
    val installFile: File? = null, val rememberSecrets: Boolean = true
 )
class SenderViewModel(application: Application): AndroidViewModel(application) {
    private val storage = Storage(application)
    private val updates = Updates(application)
    private val mutable = MutableStateFlow(ScreenState())
    val state = mutable.asStateFlow()
    @Volatile private var receiver: SshReceiver? = null
    private var connectJob: Job? = null
    private var heartbeat: Job? = null
    private var typing: Job? = null
    private var playback: Playback? = null
    private var revision = -1L
    private var disconnecting = false
    private var afterDisconnect: (() -> Unit)? = null
    private var lastSeen = 0L
    private var nextCheck = 0L
    private var checking = false
    private var approval: CountDownLatch? = null
    @Volatile private var approved = false
    init {
        try { mutable.update { it.copy(config=storage.config(),rememberSecrets=storage.remembersSecrets()) } }
        catch(e:Exception) { mutable.update { it.copy(status="Saved settings unavailable. Open Settings and enter them again.") } }
        try { mutable.update { it.copy(secrets=storage.secrets()) } }
        catch(e:Exception) { mutable.update { it.copy(status="Saved credentials unavailable. Open Settings and enter them again.") } }
        viewModelScope.launch { while(isActive) { checkUpdate();delay(60000) } }
    }
    fun text(value:String) { if(!state.value.sending) mutable.update { it.copy(text=value,sentEnd=0,currentEnd=0) } }
    fun config(value:Config) {
        if(state.value.sending)return
        mutable.update { it.copy(config=value) }
        // Incomplete numeric edits stay editable; only valid preferences are persisted.
        try { value.validate();storage.saveConfig(value) } catch(_:IllegalArgumentException) {}
    }
    fun save(c:Config,s:Secrets,remember:Boolean):Boolean {
        return try {
            c.validate(true);require(s.token.isNotBlank()) { "Receiver token is required" }
            storage.save(c,s,remember);mutable.update { it.copy(config=c,secrets=s,rememberSecrets=remember,status="Settings saved") };nextCheck=0;checkUpdate();true
        } catch(e:Exception) { message(e.message ?: "Could not save Settings");false }
    }
    fun message(value:String) { mutable.update { it.copy(status=value) } }
    fun hostAnswer(answer:Boolean) { approved=answer;approval?.countDown();mutable.update { it.copy(hostPrompt=null) } }
    fun connect() {
        if(state.value.connected || state.value.busy || state.value.downloading) return
        val snapshot=state.value
        try { snapshot.config.validate(true);require(snapshot.secrets.token.isNotBlank()) { "Receiver token is required" } }
        catch(e:Exception) { message(e.message!!);return }
        mutable.update { it.copy(busy=true,status="Connecting…") }
        connectJob=viewModelScope.launch {
            var candidate:SshReceiver?=null
            try {
                val c=SshReceiver(getApplication<Application>().filesDir,snapshot.config,snapshot.secrets) { prompt ->
                    val latch=CountDownLatch(1);approval=latch;approved=false
                    mutable.update { it.copy(hostPrompt=prompt) }
                    val accepted=latch.await(60,TimeUnit.SECONDS) && approved
                    mutable.update { it.copy(hostPrompt=null) };accepted
                };candidate=c;receiver=c
                val reply=withContext(Dispatchers.IO) { c.connect() }
                ensureActive();revision=-1
                mutable.update { it.copy(connected=true,busy=false,senderIp=c.senderIp,totals=Totals(),status="Connected") }
                accept(reply)
                heartbeat=viewModelScope.launch {
                    var previous=0L;var last=System.nanoTime()
                    while(isActive) {
                        delay(1000)
                        try {
                            val info=withContext(Dispatchers.IO) { c.request("heartbeat") }
                            if(receiver !== c)break
                            accept(info)
                            val now=System.nanoTime();val bytes=state.value.totals.bytes
                            mutable.update { it.copy(speed=((bytes-previous).coerceAtLeast(0)*1e9/(now-last)).toLong()) }
                            previous=bytes;last=now
                        } catch(e:CancellationException) { throw e }
                        catch(e:Exception) { if(receiver===c) disconnect("Connection lost. Review the last acknowledged character before restarting.");break }
                    }
                }
            } catch(e:Exception) {
                withContext(NonCancellable+Dispatchers.IO) { candidate?.close() }
                if(receiver===candidate)receiver=null
                mutable.update { it.copy(busy=disconnecting,connected=false,armed=null,hostPrompt=null,status=if(e is CancellationException) "Disconnected" else "Connection failed: ${e.message}") }
            }
        }
    }
    private fun accept(j:JSONObject) {
        lastSeen=android.os.SystemClock.elapsedRealtime()
        val rev=j.optLong("state_revision",-1)
        mutable.update { old ->
            var n=old
            if(j.has("armed") && rev>=revision) { revision=rev;n=n.copy(armed=j.getBoolean("armed")) }
            val t=j.optJSONObject("transfer")
            if(t!=null) { val totals=Totals(t.optLong("words",-1),t.optLong("characters",-1),t.optLong("bytes",-1))
                if(totals.words>=0 && totals.words<=totals.characters && totals.characters<=totals.bytes && totals.characters>=old.totals.characters) n=n.copy(totals=totals) }
            n
        }
    }
    fun control(action:String) {
        val c=receiver ?: return;if(state.value.busy)return
        if(action=="disarm")stop()
        mutable.update { it.copy(busy=true) }
        viewModelScope.launch {
            try { val reply=withContext(Dispatchers.IO) { c.request(action) };if(receiver===c)accept(reply) }
            catch(e:Exception) { message(e.message ?: "Receiver control failed") }
            finally { if(!disconnecting)mutable.update { it.copy(busy=false) } }
        }
    }
    fun send() {
        if(state.value.paused && typing?.isActive==true) { playback?.paused=false;mutable.update { it.copy(paused=false,status="Sending…") };return }
        if(state.value.downloading || state.value.sending || state.value.busy || !state.value.connected || state.value.armed!=true)return
        val c=receiver ?: return
        val snapshot=state.value
        val value=try { normalize(snapshot.text).also { require(it.isNotEmpty()) { "Enter text first" };snapshot.config.validate() } }
        catch(e:Exception) { message(e.message!!);return }
        val p=Playback(value,snapshot.config);playback=p
        mutable.update { it.copy(text=value,sending=true,paused=false,sentEnd=0,currentEnd=0) }
        typing=viewModelScope.launch {
            var session:String?=null
            try {
                p.run(send={ char,wrong ->
                    val data=JSONObject().put("session",session).put("char",char)
                    if(wrong!=null)data.put("wrong",wrong)
                    val reply=withContext(Dispatchers.IO) { c.request(if(wrong==null) "key" else "corrected_key",data) }
                    if(receiver===c)accept(reply)
                },progress={ start,end,sent -> mutable.update { it.copy(currentStart=start,currentEnd=end,currentAcknowledged=sent,sentEnd=if(sent)end else it.sentEnd) } },
                    report={ message(it) },begin={ withContext(NonCancellable+Dispatchers.IO) { session=c.request("begin").getString("session") } })
            } catch(e:CancellationException) { message("Stopped at the last acknowledged character") }
            catch(e:Exception) { message("Sending stopped: ${e.message}. Review the position before restarting.") }
            finally {
                // Keep final state restoration inside the non-cancellable scope.
                // Returning from an IO cleanup to an already cancelled job can
                // otherwise skip it and leave Stop showing a live sending state.
                withContext(NonCancellable) {
                    withContext(Dispatchers.IO) { try { if(session!=null)c.request("stop",JSONObject().put("session",session)) } catch(_:Exception) {} }
                    mutable.update { it.copy(sending=false,paused=false,currentEnd=0) };playback=null
                }
            }
        }
    }
    fun pause() { if(state.value.sending) { playback?.paused=true;mutable.update { it.copy(paused=true,status="Paused — Start / Resume continues here") } } }
    fun stop() { typing?.cancel() }
    fun disconnect(reason:String="Disconnected", done:(()->Unit)?=null) {
        if(done!=null)afterDisconnect=done
        if(disconnecting)return
        disconnecting=true
        hostAnswer(false);connectJob?.cancel();heartbeat?.cancel();typing?.cancel()
        val c=receiver;receiver=null
        mutable.update { it.copy(connected=false,armed=null,busy=true,speed=0,status=reason) }
        viewModelScope.launch {
            typing?.join()
            withContext(Dispatchers.IO) { try { c?.request("disconnect") } catch(_:Exception) {} finally { c?.close() } }
            disconnecting=false;mutable.update { it.copy(busy=false,status=reason) };afterDisconnect?.invoke();afterDisconnect=null
        }
    }
    fun foreground() {
        if(state.value.connected && android.os.SystemClock.elapsedRealtime()-lastSeen>=4000)disconnect("Connection expired while away. Reconnect and review the destination before restarting.")
        checkUpdate()
    }
    fun checkUpdate(force:Boolean=false) {
        if(checking || !force && System.currentTimeMillis()<nextCheck)return
        checking=true;nextCheck=System.currentTimeMillis()+60000
        viewModelScope.launch {
            try {
                val available=withContext(Dispatchers.IO) { updates.check(state.value.secrets.githubToken) }
                mutable.update { it.copy(update=available,updateStatus=if(available!=null) "Version ${available.version} is available" else "Up to date") }
                nextCheck=System.currentTimeMillis()+6*60*60*1000
            } catch(e:Exception) { mutable.update { it.copy(updateStatus=e.message ?: "Update check unavailable") } }
            finally { checking=false }
        }
    }
    fun installUpdate() {
        if(state.value.connected || state.value.sending || state.value.busy || state.value.downloading) { message("Stop and disconnect before updating");return }
        val release=state.value.update ?: run { checkUpdate(true);return }
        mutable.update { it.copy(downloading=true,updateStatus="Downloading and verifying APK…") }
        viewModelScope.launch {
            try { val file=withContext(Dispatchers.IO) { updates.download(release,state.value.secrets.githubToken) };mutable.update { it.copy(installFile=file,updateStatus="Ready for Android installation confirmation") } }
            catch(e:Exception) { mutable.update { it.copy(updateStatus=e.message ?: "Update failed") } }
            finally { mutable.update { it.copy(downloading=false) } }
        }
    }
    fun installerIntent(file:File)=updates.install(file)
    fun consumedInstall() { mutable.update { it.copy(installFile=null) } }
    override fun onCleared() { approval?.countDown();receiver?.close();super.onCleared() }
}
