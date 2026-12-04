package dev.ghostkeys.sender

import android.Manifest
import android.annotation.SuppressLint
import android.bluetooth.*
import android.content.Context
import android.content.pm.PackageManager
import androidx.core.content.ContextCompat
import kotlinx.coroutines.delay
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.withContext
import java.util.concurrent.Executor

/** Optional HID-device mode. A successful report submission is not a text acknowledgement. */
@SuppressLint("MissingPermission") // Every entry point checks permission; revoke races are handled below.
class BluetoothKeyboard(private val context:Context,private val status:(Boolean,String)->Unit):AutoCloseable {
    private val manager=context.getSystemService(BluetoothManager::class.java)
    private val adapter=manager?.adapter
    private var hid:BluetoothHidDevice?=null
    private var host:BluetoothDevice?=null
    @Volatile private var registered=false
    @Volatile private var registering=false
    @Volatile private var proxyRequested=false
    @Volatile private var generation=0L
    @Volatile var connected=false;private set
    private val descriptor=byteArrayOf(
        0x05,0x01,0x09,0x06,0xA1.toByte(),0x01,0x05,0x07,0x19,0xE0.toByte(),0x29,0xE7.toByte(),
        0x15,0x00,0x25,0x01,0x75,0x01,0x95.toByte(),0x08,0x81.toByte(),0x02,0x95.toByte(),0x01,
        0x75,0x08,0x81.toByte(),0x01,0x95.toByte(),0x06,0x75,0x08,0x15,0x00,0x25,0x65,
        0x05,0x07,0x19,0x00,0x29,0x65,0x81.toByte(),0x00,0xC0.toByte())
    private fun callback(epoch:Long)=object:BluetoothHidDevice.Callback() {
        override fun onAppStatusChanged(pluggedDevice:BluetoothDevice?,registered:Boolean) {
            if(epoch!=generation)return
            registering=false
            this@BluetoothKeyboard.registered=registered
            if(!registered) { connected=false;status(false,"Bluetooth HID registration failed or ended. Another keyboard app or phone firmware may be using this profile.") }
            else status(false,"Bluetooth keyboard registered. Choose the paired computer in Bluetooth Settings.")
        }
        override fun onConnectionStateChanged(device:BluetoothDevice?,state:Int) {
            if(epoch!=generation)return
            connected=state==BluetoothProfile.STATE_CONNECTED
            status(connected,if(connected)"Bluetooth keyboard connected" else "Bluetooth keyboard disconnected")
        }
    }
    private fun register(service:BluetoothHidDevice):Boolean {
        if(registered || registering)return true
        val epoch=generation
        val sdp=BluetoothHidDeviceAppSdpSettings("GhostKeys","GhostKeys Bluetooth keyboard","Progressive Prateek",BluetoothHidDevice.SUBCLASS1_KEYBOARD,descriptor)
        registering=true
        val accepted=try { permission() && service.registerApp(sdp,null,null,Executor { it.run() },callback(epoch)) }
            catch (_:SecurityException) { false }
        if(!accepted) { registering=false;status(false,"Bluetooth HID registration was rejected by this phone. Close other Bluetooth keyboard apps and retry.") }
        else status(false,"Registering Bluetooth keyboard…")
        return accepted
    }
    private val listener=object:BluetoothProfile.ServiceListener {
        override fun onServiceConnected(profile:Int,proxy:BluetoothProfile) {
            if(profile!=BluetoothProfile.HID_DEVICE)return
            if(!proxyRequested) { adapter?.closeProfileProxy(BluetoothProfile.HID_DEVICE,proxy);return }
            val service=proxy as BluetoothHidDevice
            hid=service
            register(service)
        }
        override fun onServiceDisconnected(profile:Int) { connected=false;registered=false;registering=false;proxyRequested=false;hid=null;status(false,"Bluetooth service disconnected") }
    }
    private fun permission()=ContextCompat.checkSelfPermission(context,Manifest.permission.BLUETOOTH_CONNECT)==PackageManager.PERMISSION_GRANTED
    fun start():Boolean {
        if(!permission()) { status(false,"Allow Nearby devices permission for Bluetooth keyboard mode");return false }
        if(adapter?.isEnabled!=true) { status(false,"Turn on Bluetooth and pair the target computer first");return false }
        hid?.let { return register(it) }
        if(proxyRequested)return true
        proxyRequested=true
        return try { adapter.getProfileProxy(context,listener,BluetoothProfile.HID_DEVICE).also { if(!it)proxyRequested=false } }
            catch (_:SecurityException) { proxyRequested=false;status(false,"Nearby devices permission was revoked");false }
    }
    fun paired():List<Pair<String,String>> {
        if(!permission())return emptyList()
        return try { adapter?.bondedDevices?.map { (it.name ?: "Paired device") to it.address }?.sortedBy { it.first } ?: emptyList() }
            catch (_:SecurityException) { emptyList() }
    }
    fun connect(address:String) {
        require(permission()) { "Nearby devices permission is required" }
        check(registered) { "Bluetooth HID is not registered. Keep GhostKeys open and retry after registration succeeds." }
        val device=adapter?.bondedDevices?.firstOrNull { it.address==address } ?: error("Pair this computer in Android Bluetooth settings first")
        host=device
        try { check(hid?.connect(device)==true) { "Bluetooth keyboard connection could not start" } }
        catch (_:SecurityException) { error("Nearby devices permission was revoked") }
    }
    fun disconnect() {
        val device=host
        connected=false;host=null
        try { if(device!=null && permission())hid?.disconnect(device) } catch (_:SecurityException) {}
        status(false,"Bluetooth keyboard disconnected. Choose the paired computer to reconnect.")
    }
    suspend fun send(char:Char) {
        val key=hidKey(char) ?: error("Unsupported Bluetooth key")
        val service=hid ?: error("Bluetooth keyboard is unavailable")
        val device=host ?: error("No paired computer selected")
        check(connected) { "Bluetooth keyboard disconnected" }
        require(permission()) { "Nearby devices permission was revoked" }
        try { check(service.sendReport(device,0,key.report())) { "Bluetooth key submission failed" } }
        catch (_:SecurityException) { error("Nearby devices permission was revoked") }
        try { delay(8) }
        finally {
            withContext(NonCancellable) {
                try { check(service.sendReport(device,0,ByteArray(8))) { "Bluetooth key release failed" } }
                catch (_:SecurityException) { error("Nearby devices permission was revoked") }
            }
        }
    }
    override fun close() {
        generation++;connected=false;registered=false;registering=false;proxyRequested=false
        try { host?.let { hid?.disconnect(it) };hid?.unregisterApp() } catch (_:Exception) {}
        if(hid!=null)adapter?.closeProfileProxy(BluetoothProfile.HID_DEVICE,hid)
        hid=null;host=null
    }
}
