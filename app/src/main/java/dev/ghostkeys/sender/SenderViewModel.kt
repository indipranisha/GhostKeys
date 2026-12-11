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
    val speed: Long = 0, val characterSpeed: Double = 0.0, val wordSpeed: Double = 0.0,
    val senderIp: String = "—", val hostPrompt: String? = null,
    val update: Release? = null, val updateStatus: String = "Checking for updates…", val downloading: Boolean = false,
    val installFile: File? = null, val rememberSecrets: Boolean = true,
    val mode:String = "SSH", val bluetoothConnected:Boolean = false, val pairedDevices:List<Pair<String,String>> = emptyList(),
    val bluetoothKeysSubmitted:Long = 0
 )
class SenderViewModel(application: Application): AndroidViewModel(application) {
    private val storage = Storage(application)
    private val updates = Updates(application)
    private val bluetooth=BluetoothKeyboard(application) { connected,message ->
        mutable.update { it.copy(bluetoothConnected=connected,status=message) }
        if(!connected && state.value.mode=="Bluetooth") typing?.cancel()
    }
    private val mutable = MutableStateFlow(ScreenState())
    val state = mutable.asStateFlow()
    @Volatile private var receiver: SshReceiver? = null
    private var connectJob: Job? = null
    private var heartbeat: Job? = null
    private var typing: Job? = null
    private var testJob: Job? = null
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
        try { mutable.update { it.copy(config=storage.config(),rememberSecrets=storage.remembersSecrets(),mode=storage.mode()) } }
        catch(e:Exception) { mutable.update { it.copy(status=DiagnosticCodes.describe("Saved settings storage unavailable")) } }
        try { mutable.update { it.copy(secrets=storage.secrets()) } }
        catch(e:Exception) { mutable.update { it.copy(status=DiagnosticCodes.describe("Saved credentials storage unavailable")) } }
        viewModelScope.launch { while(isActive) { checkUpdate();delay(60000) } }
    }
    fun text(value:String) { if(!state.value.sending) mutable.update { it.copy(text=value,sentEnd=0,currentEnd=0) } }
    fun mode(value:String) {
        if(value==state.value.mode)return
        stop()
        val apply={
            bluetooth.close()
            mutable.update { it.copy(mode=value,connected=false,armed=null,bluetoothConnected=false,speed=0,characterSpeed=0.0,wordSpeed=0.0,
                status=if(value=="Bluetooth")"Pair your computer in Android settings, then choose it here. Keep GhostKeys open." else "Network mode ready") }
            storage.saveMode(value)
            if(value=="Bluetooth") { bluetooth.start();refreshPaired() }
        }
        if(state.value.connected)disconnect("Switching mode",apply) else apply()
    }
    fun refreshPaired() { mutable.update { it.copy(pairedDevices=bluetooth.paired()) } }
    fun retryBluetooth() { bluetooth.start();refreshPaired() }
    fun savedCredentials(host:String,username:String):Secrets? = storage.savedCredentials(host,username)
    fun connectBluetooth(address:String) { try { bluetooth.connect(address) } catch(e:Exception) { message("Bluetooth connection failed: ${e.message}") } }
    fun disconnectBluetooth() { stop();bluetooth.disconnect();mutable.update { it.copy(bluetoothConnected=false,status="Bluetooth disconnected") } }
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
    fun message(value:String) {
        val error=Regex("failed|failure|error|invalid|could not|unavailable|connection lost|sending stopped|test stopped",RegexOption.IGNORE_CASE).containsMatchIn(value)
        val display=if(error)DiagnosticCodes.describe(value) else value
        mutable.update { it.copy(status=display) }
        if(error)UsageMetrics(getApplication()).event("coded_failure",display.substringBefore(" ·"))
    }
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
                    // SSH invokes this callback on IO. Dialog lifecycle changes must stay on Main.
                    viewModelScope.launch(Dispatchers.Main.immediate) { mutable.update { it.copy(hostPrompt=prompt) } }
                    val accepted=latch.await(60,TimeUnit.SECONDS) && approved
                    viewModelScope.launch(Dispatchers.Main.immediate) { mutable.update { it.copy(hostPrompt=null) } };accepted
                };candidate=c;receiver=c
                val reply=withContext(Dispatchers.IO) { c.connect() }
                ensureActive();revision=-1
                mutable.update { it.copy(connected=true,busy=false,senderIp=c.senderIp,totals=Totals(),status="Connected") };UsageMetrics(getApplication()).event("connected")
                accept(reply)
                heartbeat=viewModelScope.launch {
                    var previous=Totals();var last=System.nanoTime()
                    while(isActive) {
                        delay(1000)
                        try {
                            val info=withContext(Dispatchers.IO) { c.request("heartbeat") }
                            if(receiver !== c)break
                            accept(info)
                            val now=System.nanoTime();val totals=state.value.totals
                            val seconds=((now-last)/1e9).coerceAtLeast(0.001)
                            mutable.update { it.copy(speed=((totals.bytes-previous.bytes).coerceAtLeast(0)/seconds).toLong(),
                                characterSpeed=(totals.characters-previous.characters).coerceAtLeast(0)/seconds,
                                wordSpeed=(totals.words-previous.words).coerceAtLeast(0)/seconds) }
                            previous=totals;last=now
                        } catch(e:CancellationException) { throw e }
                        catch(e:Exception) { if(receiver===c) disconnect("Connection lost at receiver heartbeat: ${e.message ?: "check SSH and receiver"}. Review the last acknowledged character before restarting.");break }
                    }
                }
            } catch(e:Exception) {
                withContext(NonCancellable+Dispatchers.IO) { candidate?.close() }
                if(receiver===candidate)receiver=null
                mutable.update { it.copy(busy=disconnecting,connected=false,armed=null,hostPrompt=null,status=if(e is CancellationException) "Disconnected" else DiagnosticCodes.describe("Connection failed: ${e.message}")) }
            }
        }
    }
    private fun accept(j:JSONObject) {
        val previousArm=state.value.armed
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
        val currentArm=state.value.armed
        if(currentArm!=null && currentArm!=previousArm)UsageMetrics(getApplication()).event(if(currentArm) "armed" else "disarmed")
    }
    fun control(action:String) {
        val c=receiver ?: return;if(state.value.busy)return
        if(action=="disarm")stop()
        mutable.update { it.copy(busy=true) }
        viewModelScope.launch {
            try { val reply=withContext(Dispatchers.IO) { c.request(action) };if(receiver===c)accept(reply) }
            catch(e:Exception) { message("Receiver control failed: ${e.message ?: "check receiver status"}") }
            finally { if(!disconnecting)mutable.update { it.copy(busy=false) } }
        }
    }
    @Volatile private var activeBatchSession:String?=null
    fun send() {
        if(state.value.mode=="Bluetooth") { sendBluetooth();return }
        if(state.value.paused && typing?.isActive==true) { playback?.paused=false;mutable.update { it.copy(paused=if(it.config.batchMode)it.paused else false,status="Resuming…") };return }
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
                if(snapshot.config.batchMode) {
                    p.runBatch(c.features,request={ path,data ->
                        val reply=withContext(Dispatchers.IO){c.request(path,data)}
                        if(receiver===c)accept(reply)
                        reply
                    },progress={start,end,sent->mutable.update {it.copy(currentStart=start,currentEnd=end,currentAcknowledged=sent,sentEnd=if(sent)end else it.sentEnd)}},
                        report={message(it)},begin={withContext(NonCancellable+Dispatchers.IO){session=c.request("begin").getString("session");activeBatchSession=session;session!!}},
                        pauseConfirmed={paused->mutable.update{it.copy(paused=paused)}})
                } else p.run(send={ char,wrong ->
                    val data=JSONObject().put("session",session).put("char",char)
                    if(wrong!=null)data.put("wrong",wrong)
                    val reply=withContext(Dispatchers.IO) { c.request(if(wrong==null) "key" else "corrected_key",data) }
                    if(receiver===c)accept(reply)
                },progress={ start,end,sent -> mutable.update { it.copy(currentStart=start,currentEnd=end,currentAcknowledged=sent,sentEnd=if(sent)end else it.sentEnd) } },
                    report={ message(it) },begin={ withContext(NonCancellable+Dispatchers.IO) { session=c.request("begin").getString("session") } })
                UsageMetrics(getApplication()).event("typing_complete")
            } catch(e:CancellationException) { message("Stopped at the last acknowledged character") }
            catch(e:Exception) { message("Sending stopped: ${e.message}. Review the position before restarting.") }
            finally {
                // Keep final state restoration inside the non-cancellable scope.
                // Returning from an IO cleanup to an already cancelled job can
                // otherwise skip it and leave Stop showing a live sending state.
                withContext(NonCancellable) {
                    withContext(Dispatchers.IO) { try { if(session!=null)c.request("stop",JSONObject().put("session",session)) } catch(_:Exception) {} }
                    mutable.update { it.copy(sending=false,paused=false,currentEnd=0) };playback=null;activeBatchSession=null
                }
            }
        }
    }
    fun sendTestText() {
        if(state.value.mode!="SSH" || !state.value.connected || state.value.armed!=true || state.value.sending || state.value.busy)return
        val c=receiver ?: return
        mutable.update { it.copy(busy=true,status="Sending two-line test to the focused receiver editor…") }
        testJob=viewModelScope.launch {
            var session:String?=null
            try {
                session=withContext(Dispatchers.IO) { c.request("begin").getString("session") }
                for(char in "GhostKeys test\nSecond line") {
                    ensureActive()
                    check(receiver===c) { "Connection changed during test" }
                    withContext(Dispatchers.IO) { c.request("key",JSONObject().put("session",session).put("char",char.toString())) }
                }
                message("Test sent. Verify both lines in the destination editor.")
            } catch(e:Exception) { message("Test stopped: ${e.message}. Inspect the destination before retrying.") }
            finally { withContext(NonCancellable) { withContext(Dispatchers.IO) { try { session?.let { c.request("stop",JSONObject().put("session",it)) } } catch(_:Exception) {} };mutable.update { it.copy(busy=false) } } }
        }
    }
    private fun sendBluetooth() {
        if(state.value.sending || !state.value.bluetoothConnected)return
        val value=try { normalize(state.value.text).also { validateHidText(it);state.value.config.validate() } }
            catch(e:Exception) { message(e.message ?: "Unsupported Bluetooth text");return }
        val p=Playback(value,state.value.config);playback=p
        mutable.update { it.copy(sending=true,paused=false,sentEnd=0,currentEnd=0,bluetoothKeysSubmitted=0) }
        typing=viewModelScope.launch {
            try { p.run(send={char,wrong ->
                if(wrong!=null) { bluetooth.send(wrong[0]);mutable.update { it.copy(bluetoothKeysSubmitted=it.bluetoothKeysSubmitted+1) }
                    bluetooth.send('\b');mutable.update { it.copy(bluetoothKeysSubmitted=it.bluetoothKeysSubmitted+1) } }
                bluetooth.send(char[0]);mutable.update { it.copy(bluetoothKeysSubmitted=it.bluetoothKeysSubmitted+1) }
            },progress={start,end,sent -> mutable.update { it.copy(currentStart=start,currentEnd=end,currentAcknowledged=false,sentEnd=if(sent)end else it.sentEnd) } },
                report={message(it)}) }
            catch(e:CancellationException) { message("Bluetooth stopped; submitted keys are not text acknowledgements") }
            catch(e:Exception) { message("Bluetooth stopped: ${e.message}. Check the destination before restarting.") }
            finally { mutable.update { it.copy(sending=false,paused=false,currentEnd=0) };playback=null }
        }
    }
    fun pause() { if(state.value.sending) {
        playback?.paused=true
        mutable.update { it.copy(paused=if(it.mode=="SSH" && it.config.batchMode)it.paused else true,status=if(it.mode=="SSH" && it.config.batchMode)"Pausing receiver…" else "Paused — Start / Resume continues here") }
    } }
    fun stop() {
        val c=receiver;val sid=activeBatchSession
        if(c!=null && sid!=null)viewModelScope.launch(Dispatchers.IO) { try{c.request("stop",JSONObject().put("session",sid))}catch(_:Exception){} }
        typing?.cancel();testJob?.cancel()
    }
    fun disconnect(reason:String="Disconnected", done:(()->Unit)?=null) {
        if(done!=null)afterDisconnect=done
        if(disconnecting)return
        disconnecting=true
        if(state.value.connected)UsageMetrics(getApplication()).event("disconnected")
        hostAnswer(false);connectJob?.cancel();heartbeat?.cancel();typing?.cancel();testJob?.cancel()
        val c=receiver;receiver=null
        mutable.update { it.copy(connected=false,armed=null,busy=true,speed=0,characterSpeed=0.0,wordSpeed=0.0,status=reason) }
        viewModelScope.launch {
            typing?.join()
            testJob?.join()
            withContext(Dispatchers.IO) { try { c?.request("disconnect") } catch(_:Exception) {} finally { c?.close() } }
            disconnecting=false;mutable.update { it.copy(busy=false,status=reason) };afterDisconnect?.invoke();afterDisconnect=null
        }
    }
    fun foreground() {
        if(state.value.mode=="Bluetooth") { bluetooth.start();refreshPaired() }
        if(state.value.connected && android.os.SystemClock.elapsedRealtime()-lastSeen>=4000)disconnect("Connection expired while away. Reconnect and review the destination before restarting.")
        checkUpdate()
    }
    fun checkUpdate(force:Boolean=false) {
        if(BuildConfig.IS_PREVIEW) {
            mutable.update { it.copy(update=null,updateStatus="Preview build. Install newer previews manually.") }
            return
        }
        if(checking || !force && System.currentTimeMillis()<nextCheck)return
        checking=true;nextCheck=System.currentTimeMillis()+60000
        viewModelScope.launch {
            try {
                val available=withContext(Dispatchers.IO) { updates.check() }
                mutable.update { it.copy(update=available,updateStatus=if(available!=null) "Version ${available.version} is available" else "Up to date") }
                nextCheck=System.currentTimeMillis()+6*60*60*1000
            } catch(e:Exception) { mutable.update { it.copy(updateStatus=DiagnosticCodes.describe("Update check unavailable")) } }
            finally { checking=false }
        }
    }
    fun installUpdate() {
        if(state.value.connected || state.value.sending || state.value.busy || state.value.downloading) { message("Stop and disconnect before updating");return }
        val release=state.value.update ?: run { checkUpdate(true);return }
        mutable.update { it.copy(downloading=true,updateStatus="Downloading and verifying APK…") }
        viewModelScope.launch {
            try { val file=withContext(Dispatchers.IO) { updates.download(release) };mutable.update { it.copy(installFile=file,updateStatus="Ready for Android installation confirmation") } }
            catch(e:Exception) { mutable.update { it.copy(updateStatus=e.message ?: "Update failed") } }
            finally { mutable.update { it.copy(downloading=false) } }
        }
    }
    fun installerIntent(file:File)=updates.install(file)
    fun consumedInstall() { mutable.update { it.copy(installFile=null) } }
    fun background() { if(state.value.mode=="Bluetooth") { stop();message("Typing stopped while GhostKeys was in the background. Verify the target text before restarting.") } else pause() }
    override fun onCleared() { approval?.countDown();receiver?.close();bluetooth.close();super.onCleared() }
}
