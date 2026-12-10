package dev.ghostkeys.sender

import android.content.Intent
import android.net.ConnectivityManager
import android.net.Network
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextLayoutResult
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.splashscreen.SplashScreen.Companion.installSplashScreen
import androidx.core.view.WindowCompat
import androidx.compose.ui.window.DialogWindowProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

private val Teal=Color(0xff087e74)
private val Ink=Color(0xff1c3260)
private val Muted=Color(0xff697d8a)
private val Backdrop=Color(0xfff0f5f5)
private val Pale=Color(0xffe8f1f1)
private val Red=Color(0xff9d2434)
class MainActivity:ComponentActivity() {
    private val vm:SenderViewModel by viewModels()
    private lateinit var connectivity:ConnectivityManager
    private val callback=object:ConnectivityManager.NetworkCallback() { override fun onAvailable(network:Network) { runOnUiThread { vm.checkUpdate() } } }
    override fun onCreate(savedInstanceState:Bundle?) {
        installSplashScreen();super.onCreate(savedInstanceState);UsageMetrics(this).event("app_open")
        WindowCompat.getInsetsController(window,window.decorView).isAppearanceLightNavigationBars=true
        WindowCompat.getInsetsController(window,window.decorView).isAppearanceLightStatusBars=true
        connectivity=getSystemService(ConnectivityManager::class.java)
        connectivity.registerDefaultNetworkCallback(callback)
        setContent { MaterialTheme(colorScheme=lightColorScheme(primary=Teal,onPrimary=Color.White,surface=Color.White,background=Backdrop,onSurface=Ink,onBackground=Ink)) {
            val state by vm.state.collectAsStateWithLifecycle()
            SideEffect { runOnUiThread {
                if(state.sending)window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                else window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
            } }
            LaunchedEffect(state.installFile) { state.installFile?.let { file ->
                try {
                    if(!packageManager.canRequestPackageInstalls()) {
                        startActivity(Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,Uri.parse("package:$packageName")))
                        vm.message("Allow installation from GhostKeys, then use About → Update again.")
                    } else startActivity(vm.installerIntent(file))
                } catch(e:Exception) { vm.message("Could not open the Android installer: ${e.message}") }
                vm.consumedInstall()
            } }
            var launching by rememberSaveable { mutableStateOf(savedInstanceState==null) }
            Box(Modifier.fillMaxSize().background(Backdrop)) {
                GhostKeysScreen(state,vm,onQuit={vm.disconnect(done={finish()})})
                if(launching) LogoLaunch { launching=false }
            }
        } }
    }
    override fun onStart() { super.onStart();vm.foreground() }
    override fun onStop() { vm.background();super.onStop() }
    override fun onDestroy() { connectivity.unregisterNetworkCallback(callback);super.onDestroy() }
}
@Composable private fun LogoLaunch(done:()->Unit) {
    val zoom=remember { Animatable(1f) };val fade=remember { Animatable(1f) }
    LaunchedEffect(Unit) { delay(1500);launch { zoom.animateTo(1.25f,tween(500)) };fade.animateTo(0f,tween(500));done() }
    val height=with(LocalDensity.current) { 300f.toDp() }
    Box(Modifier.fillMaxSize().alpha(fade.value).background(Backdrop),contentAlignment=Alignment.Center) {
        Image(painterResource(R.drawable.ghostkeys_logo),"GhostKeys",Modifier.height(height).aspectRatio(1f).scale(zoom.value))
    }
}
// Padding is 2% of the visible control width on each side, rounded to device pixels.
@Composable private fun TightPadding(content:@Composable ()->Unit) {
    Layout(content={Box(Modifier.padding(vertical=3.dp)) { content() }}) { items,constraints ->
        val limit=if(constraints.hasBoundedWidth)(constraints.maxWidth*0.96f).toInt() else constraints.maxWidth
        val child=items.single().measure(constraints.copy(minWidth=0,minHeight=0,maxWidth=limit))
        val width=kotlin.math.ceil(child.width/0.96).toInt().coerceIn(constraints.minWidth,constraints.maxWidth)
        layout(width,child.height) { child.placeRelative((width-child.width)/2,0) }
    }
}
@Composable private fun LightNavigationBar() {
    val view=LocalView.current
    SideEffect {
        view.post {
            (view.parent as? DialogWindowProvider)?.window?.let { window ->
                WindowCompat.getInsetsController(window,window.decorView).isAppearanceLightNavigationBars=true
            }
        }
    }
}
@Composable private fun GButton(label:String,onClick:()->Unit,enabled:Boolean=true,primary:Boolean=false,danger:Boolean=false,
    modifier:Modifier=Modifier,compact:Boolean=false,stacked:Boolean=false,reduced:Boolean=false) {
    val icon=when(label) {
        "Settings"->R.drawable.action_settings;"About"->R.drawable.action_about;"Quit"->R.drawable.action_quit
        "Connect"->R.drawable.action_connect;"Disconnect"->R.drawable.action_disconnect;"Arm"->R.drawable.action_arm;"Disarm"->R.drawable.action_disarm
        "Start / Resume"->R.drawable.action_start;"Pause"->R.drawable.action_pause;"Stop"->R.drawable.action_stop
        "Cut"->R.drawable.action_cut;"Select all"->R.drawable.action_select_all;"Undo"->R.drawable.action_undo;"Copy"->R.drawable.action_copy;"Paste"->R.drawable.action_paste;"Clear"->R.drawable.action_clear;"Save"->R.drawable.action_save
        "Repository"->R.drawable.action_repository;"Update","Check updates"->R.drawable.action_update
        else->null
    }
    val background=if(!enabled)Color(0xffe2e8ec)else if(primary)Teal else if(danger)Color(0xfffff0ef)else Pale
    val foreground=if(!enabled)Color(0xff52616b)else if(primary)Color.White else if(danger)Red else Ink
    if(compact||reduced) {
        val font=if(compact){if(stacked)8.8.sp else 9.6.sp}else 10.4.sp
        val imageSize=if(compact)10.5.dp else 13.5.dp
        Surface(onClick=onClick,enabled=enabled,modifier=modifier.semantics { role=Role.Button },shape=RoundedCornerShape(4.dp),color=background,contentColor=foreground) {
            TightPadding {
                if(stacked) {
                    Column(horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(2.dp)) {
                        if(icon!=null)Image(painterResource(icon),null,Modifier.size(imageSize),colorFilter=if(label=="Save"&&primary)androidx.compose.ui.graphics.ColorFilter.tint(Color.White)else null)
                        Text(label,Modifier.width(IntrinsicSize.Max),style=MaterialTheme.typography.labelLarge,fontSize=font,lineHeight=12.sp,maxLines=1)
                    }
                } else Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(3.dp)) {
                    if(icon!=null)Image(painterResource(icon),null,Modifier.size(imageSize),colorFilter=if(label=="Save"&&primary)androidx.compose.ui.graphics.ColorFilter.tint(Color.White)else null)
                    Text(label,Modifier.width(IntrinsicSize.Max),style=MaterialTheme.typography.labelLarge,fontSize=font,lineHeight=14.sp,maxLines=1)
                }
            }
        }
    } else Button(onClick=onClick,enabled=enabled,modifier=modifier,shape=RoundedCornerShape(4.dp),contentPadding=PaddingValues(horizontal=10.dp,vertical=6.dp),
        colors=ButtonDefaults.buttonColors(containerColor=if(primary)Teal else if(danger)Color(0xfffff0ef)else Pale,
            contentColor=if(primary)Color.White else if(danger)Red else Ink,disabledContainerColor=Color(0xffe2e8ec),disabledContentColor=Color(0xff52616b))) {
        if(icon!=null) { Image(painterResource(icon),null,Modifier.size(18.dp));Spacer(Modifier.width(5.dp)) }
        Text(label,fontSize=13.sp)
    }
}
@Composable private fun Panel(title:String?=null,content:@Composable ColumnScope.()->Unit) {
    Column(Modifier.fillMaxWidth().background(Color.White,RoundedCornerShape(14.dp))
        .border(.5.dp,SenderDesign.Border,RoundedCornerShape(14.dp)).padding(start=14.dp,end=14.dp,top=7.dp,bottom=14.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
        if(title!=null)Text(title,color=Ink,style=MaterialTheme.typography.titleSmall)
        content()
    }
}
@OptIn(ExperimentalLayoutApi::class)
@Composable fun GhostKeysScreen(s:ScreenState,vm:SenderViewModel,onQuit:()->Unit) {
    var settings by rememberSaveable { mutableStateOf(false) }
    var about by rememberSaveable { mutableStateOf(false) }
    var preferencePage by rememberSaveable { mutableStateOf(0) }
    var transientError by remember { mutableStateOf<String?>(null) }
    LaunchedEffect(s.status) {
        transientError=null
        if (transientErrorStatus(s.status)) {
            transientError=s.status
            delay(2000)
            transientError=null
        }
    }
    val clipboard=LocalClipboardManager.current
    val focusManager=LocalFocusManager.current
    val context=androidx.compose.ui.platform.LocalContext.current
    val bluetoothPermission=rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        if(granted)vm.mode("Bluetooth") else vm.message("Nearby devices permission is required for Bluetooth keyboard mode")
    }
    var editorValue by remember { mutableStateOf(TextFieldValue(s.text)) }
    val history=remember { mutableStateListOf<TextFieldValue>() }
    val redoHistory=remember { mutableStateListOf<TextFieldValue>() }
    val words=remember(s.text) { wordCount(s.text) }
    val characters=remember(s.text) { characterCount(s.text) }
    val spaces=remember(s.text) { spaceCount(s.text) }
    val sentences=remember(s.text) { sentenceCount(s.text) }
    fun edit(next:TextFieldValue) {
        if(next.text!=editorValue.text) {
            history.add(editorValue)
            redoHistory.clear()
            while(history.size>20 || history.sumOf { it.text.length }>2_000_000)history.removeAt(0)
        }
        editorValue=next;vm.text(next.text)
    }
    LaunchedEffect(s.text) {
        if(editorValue.text!=s.text)editorValue=TextFieldValue(s.text,TextRange(s.sentEnd.coerceIn(0,s.text.length)))
    }
    Box(Modifier.fillMaxSize().background(SenderDesign.Page).safeDrawingPadding().imePadding()) {
      Column(Modifier.align(Alignment.TopCenter).widthIn(max=840.dp).fillMaxSize().verticalScroll(rememberScrollState()).padding(12.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
        SenderHeader(updateAvailable=s.update!=null,downloading=s.downloading,
            onSettings={focusManager.clearFocus();settings=true},onAbout={focusManager.clearFocus();about=true},onQuit=onQuit)
        Panel("Connection") {
            if(s.mode=="SSH") {
                SenderConnectionCard(s,vm::connect,{vm.control("arm")},{vm.control("disarm")},{vm.disconnect()})
            }
            else {
                var chooseDevice by remember { mutableStateOf(false) }
                BluetoothConnectionCard(s,{vm.refreshPaired();chooseDevice=true},vm::disconnectBluetooth)
                Text("Pair the target computer in Android Bluetooth settings. Choose it here and keep GhostKeys open. US keyboard characters only; submitted keys are not confirmed text.",fontSize=11.sp,color=SenderDesign.Secondary)
                    DropdownMenu(expanded=chooseDevice,onDismissRequest={chooseDevice=false}) {
                        s.pairedDevices.forEach { (name,address) -> DropdownMenuItem(text={Text(name)},onClick={chooseDevice=false;vm.connectBluetooth(address)}) }
                        if(s.pairedDevices.isEmpty())DropdownMenuItem(text={Text("No paired devices")},onClick={chooseDevice=false})
                    }
            }
        }
        Panel("Text to send") {
            Column(Modifier.fillMaxWidth().border(.5.dp,SenderDesign.Border,RoundedCornerShape(8.dp))
                .background(Color.White,RoundedCornerShape(8.dp)).clip(RoundedCornerShape(8.dp))) {
              EditorToolbar(
                cut={EditorAction("Cut",R.drawable.sender_cut,!s.sending&&!editorValue.selection.collapsed) {
                    val range=editorValue.selection
                    clipboard.setText(AnnotatedString(editorValue.text.substring(range.min,range.max)))
                    edit(TextFieldValue(editorValue.text.removeRange(range.min,range.max),TextRange(range.min)))
                }},
                copy={EditorAction("Copy",R.drawable.sender_copy,s.text.isNotEmpty()) {
                    val range=editorValue.selection
                    clipboard.setText(AnnotatedString(if(!s.sending&&!range.collapsed)editorValue.text.substring(range.min,range.max)else s.text))
                }},
                paste={EditorAction("Paste",R.drawable.sender_clipboard,!s.sending) { clipboard.getText()?.let { value ->
                    val range=editorValue.selection
                    edit(TextFieldValue(editorValue.text.replaceRange(range.min,range.max,value.text),TextRange(range.min+value.length)))
                }}},
                selectAll={EditorAction("Select all",R.drawable.sender_select_all,!s.sending) {
                    // Keep the custom toolbar clear of the IME's floating selection menu.
                    focusManager.clearFocus()
                    editorValue=editorValue.copy(selection=TextRange(0,editorValue.text.length))
                }},
                undo={EditorAction("Undo",R.drawable.sender_arrow_back_up,!s.sending&&history.isNotEmpty()) {if(history.isNotEmpty()){redoHistory.add(editorValue);editorValue=history.removeAt(history.lastIndex);vm.text(editorValue.text)}}},
                redo={EditorAction("Redo",R.drawable.sender_arrow_forward_up,!s.sending&&redoHistory.isNotEmpty()) {if(redoHistory.isNotEmpty()){history.add(editorValue);editorValue=redoHistory.removeAt(redoHistory.lastIndex);vm.text(editorValue.text)}}},
                clear={EditorAction("Clear",R.drawable.sender_trash,!s.sending) {edit(TextFieldValue(""))}}
              )
            if(s.sending) {
                val scroll=rememberScrollState()
                var layout by remember { mutableStateOf<TextLayoutResult?>(null) }
                val heightPx=with(LocalDensity.current) { 180.dp.toPx() }
                LaunchedEffect(s.currentEnd) {
                    layout?.let { result ->
                        val top=result.getLineTop(result.getLineForOffset(s.currentStart.coerceIn(0,s.text.length)))
                        if(top < scroll.value || top > scroll.value+heightPx-40)scroll.scrollTo((top-30).toInt().coerceAtLeast(0))
                    }
                }
                val highlighted=remember(s.text,s.sentEnd,s.currentEnd,s.currentAcknowledged) { buildAnnotatedString {
                    append(s.text)
                    if(s.sentEnd>0)addStyle(SpanStyle(background=if(s.mode=="SSH")Color(0xffdff4ec) else Color(0xffffe4a3)),0,s.sentEnd.coerceAtMost(s.text.length))
                    if(s.currentEnd>s.currentStart)addStyle(SpanStyle(background=if(s.currentAcknowledged)Teal else Color(0xffffe4a3),color=if(s.currentAcknowledged)Color.White else Ink),s.currentStart,s.currentEnd.coerceAtMost(s.text.length))
                } }
                Box(Modifier.fillMaxWidth().height(180.dp).testTag("sender-live-text").background(Color.White).verticalScroll(scroll).padding(12.dp)) {
                    SelectionContainer { Text(highlighted,onTextLayout={layout=it}) }
                }
            } else BasicTextField(editorValue,{edit(it)},Modifier.fillMaxWidth().height(180.dp).clipToBounds().testTag("sender-editor")
                .semantics { contentDescription="Text to send" }.padding(12.dp),
                textStyle=MaterialTheme.typography.bodyLarge.copy(color=SenderDesign.Ink,lineHeight=24.sp),cursorBrush=SolidColor(SenderDesign.AccessiblePrimary),
                decorationBox={inner -> Box {
                    if(editorValue.text.isEmpty())Text("Paste text here…",color=SenderDesign.Secondary)
                    inner()
                }})
            Text("Words: $words  ·  Characters: $characters  ·  Spaces: $spaces  ·  Sentences: $sentences",fontSize=11.sp,lineHeight=16.sp,color=SenderDesign.Count,
                modifier=Modifier.fillMaxWidth().testTag("sender-counts").padding(start=10.dp,end=10.dp,bottom=8.dp,top=4.dp),textAlign=TextAlign.End)
            }
        }
        Panel("Typing preferences") {
            SenderPreferenceSegments(preferencePage) { focusManager.clearFocus();preferencePage=it }
            val c=s.config
            if(preferencePage==0) {
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    Box(Modifier.weight(1f)) { NumberField("Words per minute",c.wpm,!s.sending) { vm.config(c.copy(wpm=it)) } }
                    Box(Modifier.weight(1f)) { NumberField("Start countdown (ms)",c.countdown,!s.sending) { vm.config(c.copy(countdown=it)) } }
                }
            } else if(preferencePage==2) {
                Row(verticalAlignment=Alignment.CenterVertically) {
                    Text("Character",Modifier.weight(1f));LabeledSlider(checked=c.batchMode,onCheckedChange={vm.config(c.copy(batchMode=it))},enabled=!s.sending && s.mode=="SSH");Text("Batch",Modifier.padding(start=8.dp))
                }
                NumberField("Batch size · 2–128 chars",c.batchSize,!s.sending && c.batchMode && s.mode=="SSH") {vm.config(c.copy(batchSize=it))}
                Text(if(s.mode=="Bluetooth")"Bluetooth is paced locally; batching applies to Network." else "The receiver applies saved Humanise values. Switch to Character to edit them.",fontSize=11.sp,color=SenderDesign.Secondary)
            } else {
                val editable=!s.sending && (!c.batchMode || s.mode=="Bluetooth")
                Column(verticalArrangement=Arrangement.spacedBy(0.dp)) {
                    Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.spacedBy(4.dp)) {
                        Box(Modifier.weight(1.3f)) { NumberField("N chars (0 = off)",c.frequency,editable) { vm.config(c.copy(frequency=it)) } }
                        Box(Modifier.weight(1f)) { NumberField("Min (ms)",c.pauseMin,editable) { vm.config(c.copy(pauseMin=it)) } }
                        Box(Modifier.weight(1f)) { NumberField("Max (ms)",c.pauseMax,editable) { vm.config(c.copy(pauseMax=it)) } }
                    }
                    Column(verticalArrangement=Arrangement.spacedBy(0.dp)) {
                        Toggle("Random pause interval (1–N chars)",c.randomPauses,editable) { vm.config(c.copy(randomPauses=it)) }
                        Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                            Box(Modifier.weight(1f)) { Toggle("Introduce typing mistakes",c.mistakes,editable,textSize=11.sp) { vm.config(c.copy(mistakes=it)) } }
                            Box(Modifier.width(88.dp)) { NumberField("Rate %",c.mistakeRate,editable) { vm.config(c.copy(mistakeRate=it)) } }
                        }
                    }
                }
            }
        }
        FlowRow(horizontalArrangement=Arrangement.spacedBy(6.dp)) {
            GButton("Start / Resume",vm::send,(if(s.mode=="SSH")s.connected&&s.armed==true else s.bluetoothConnected)&&!s.busy&&!s.downloading&&(!s.sending||s.paused),primary=true)
            GButton("Pause",vm::pause,s.sending&&!s.paused)
            GButton("Stop",vm::stop,s.sending,danger=true)
        }
        Row(verticalAlignment=Alignment.CenterVertically) {
            Box(Modifier.weight(1f)) { SelectionContainer { Text(if(transientErrorStatus(s.status))connectionSummary(s) else s.status,color=SenderDesign.Secondary,fontSize=12.sp) } }
            CopyStatusIcon(s.status)
        }
        if(s.mode=="SSH")Panel { SelectionContainer { Column {
            Text("Sender IP: ${s.senderIp}  ·  Receiver IP: ${s.config.host.ifBlank { "—" }}\nLocal Port: ${s.config.localPort}  ·  Receiver Port: ${s.config.receiverPort}  ·  SSH Port: ${s.config.sshPort}",fontSize=12.sp,color=SenderDesign.Secondary)
            Text("Transferred: ${s.totals.words} words · ${s.totals.characters} characters · ${s.totals.bytes} bytes | ${s.speed} B/s · ${"%.1f".format(s.characterSpeed)} chars/s · ${"%.1f".format(s.wordSpeed)} words/s · ${"%.0f".format(s.characterSpeed*60)} char/min · ${"%.0f".format(s.wordSpeed*60)} words/min",fontSize=12.sp,color=SenderDesign.Secondary)
        } } }
        else Panel { Text("Bluetooth keys submitted: ${s.bluetoothKeysSubmitted}. Key events have no receiver text acknowledgement. Verify the target text before restarting after an interruption.",fontSize=12.sp,color=SenderDesign.Secondary) }
      }
      transientError?.let { message ->
          Surface(Modifier.align(Alignment.TopCenter).padding(12.dp).semantics { contentDescription="Error: $message" },
              shape=RoundedCornerShape(24.dp),color=Color(0xffffe8e6),shadowElevation=4.dp) {
              Row(verticalAlignment=Alignment.CenterVertically) { Text(message,Modifier.weight(1f).padding(start=16.dp,top=10.dp,bottom=10.dp),color=Red,fontSize=12.sp); CopyStatusIcon(message) }
          }
      }
    }
    if(settings)SettingsDialog(s,vm,onClose={settings=false},onModeChange={ mode ->
        if(mode=="Bluetooth" && androidx.core.content.ContextCompat.checkSelfPermission(context,android.Manifest.permission.BLUETOOTH_CONNECT)!=android.content.pm.PackageManager.PERMISSION_GRANTED)
            bluetoothPermission.launch(android.Manifest.permission.BLUETOOTH_CONNECT)
        else vm.mode(mode)
    })
    if(about)AboutDialog(s,vm,onClose={about=false})
    s.hostPrompt?.let { prompt -> AlertDialog(onDismissRequest={vm.hostAnswer(false)},title={LightNavigationBar();Text("Trust SSH host?")},text={SelectionContainer { Text(prompt) }},
        confirmButton={GButton("Trust host",{vm.hostAnswer(true)},primary=true)},dismissButton={GButton("Cancel",{vm.hostAnswer(false)})}) }
}
@Composable private fun CompactField(label:String,value:String,change:(String)->Unit,modifier:Modifier=Modifier,
    enabled:Boolean=true,secret:Boolean=false,numeric:Boolean=false,tag:String) {
    var focused by remember { mutableStateOf(false) }
    Column(modifier.fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(2.dp)) {
        Text(label,fontSize=12.sp,lineHeight=14.sp,color=if(enabled)Muted else Color(0xff89969e))
        BasicTextField(value,change,Modifier.fillMaxWidth().testTag(tag).semantics { contentDescription=label }
            .onFocusChanged { focused=it.isFocused }
            .border(1.dp,if(focused)Teal else Color(0xffa9b6c0),RoundedCornerShape(4.dp))
            .background(if(enabled)Color.White else Pale,RoundedCornerShape(4.dp)).padding(horizontal=8.dp,vertical=4.dp),
            enabled=enabled,singleLine=true,textStyle=MaterialTheme.typography.bodyLarge.copy(color=if(enabled)Ink else Muted),cursorBrush=SolidColor(Teal),
            visualTransformation=if(secret)PasswordVisualTransformation()else VisualTransformation.None,
            keyboardOptions=KeyboardOptions(keyboardType=if(secret)KeyboardType.Password else if(numeric)KeyboardType.Number else KeyboardType.Text),
            decorationBox={inner -> Box(Modifier.fillMaxWidth().heightIn(min=25.6.dp),contentAlignment=Alignment.CenterStart) { inner() }})
    }
}
@Composable private fun NumberField(label:String,value:Int,enabled:Boolean=true,onChange:(Int)->Unit) {
    SenderNumericField(label,value,enabled,"preference-$label",onChange)
}
@Composable private fun Toggle(label:String,value:Boolean,enabled:Boolean=true,textSize:androidx.compose.ui.unit.TextUnit=13.sp,onChange:(Boolean)->Unit) {
    Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) { LabeledSlider(checked=value,onCheckedChange=onChange,enabled=enabled);Text(label,Modifier.offset(x=(-6).dp),fontSize=textSize) }
}
@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun SettingsDialog(s:ScreenState,vm:SenderViewModel,onClose:()->Unit,onModeChange:(String)->Unit) {
    var host by remember { mutableStateOf(s.config.host) };var username by remember { mutableStateOf(s.config.username) }
    var ssh by remember { mutableStateOf(s.config.sshPort.toString()) };var local by remember { mutableStateOf(s.config.localPort.toString()) }
    var port by remember { mutableStateOf(s.config.receiverPort.toString()) };var password by remember { mutableStateOf(s.secrets.password) }
    var token by remember { mutableStateOf(s.secrets.token) }
    var key by remember { mutableStateOf(s.secrets.privateKey) };var rememberSecrets by remember { mutableStateOf(s.rememberSecrets) }
    var credentialDestination by remember { mutableStateOf<CredentialDestination?>(null) }
    fun currentCredentialDestination()=CredentialDestination(host.trim(),username.trim(),ssh.toIntOrNull() ?: -1)
    var error by remember { mutableStateOf("") }
    val tab=s.mode
    val context=androidx.compose.ui.platform.LocalContext.current
    val clipboard=LocalClipboardManager.current
    fun importPairing(raw:String) {
        try {
            val pairing=parsePairing(raw)
            if (pairing.ip != host || pairing.username != username) {
                password="";key="";credentialDestination=null
                error="New destination: enter its SSH password or import its key before saving. Existing saved settings are unchanged until Save."
            } else error=""
            host=pairing.ip;username=pairing.username;token=pairing.token
        } catch(e:Exception) { error=e.message ?: "Invalid GhostKeys pairing QR" }
    }
    val scanQr={
        com.google.mlkit.vision.codescanner.GmsBarcodeScanning.getClient(context).startScan()
            .addOnSuccessListener { result -> result.rawValue?.let(::importPairing) }
            .addOnFailureListener { error=DiagnosticCodes.describe("Scanner unavailable") }
        Unit
    }
    val importKey=rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> if(uri!=null)try {
        context.contentResolver.openInputStream(uri)?.use { input ->
            val buffer=java.io.ByteArrayOutputStream();val chunk=ByteArray(4096);while(buffer.size()<=65536) { val n=input.read(chunk);if(n<0)break;buffer.write(chunk,0,n) };val bytes=buffer.toByteArray();require(bytes.size<=65536) { "Private key must be under 64 KB" };key=String(bytes,Charsets.UTF_8);credentialDestination=currentCredentialDestination()
        }
    }catch(e:Exception){error=e.message ?: "Could not import key"} }
    BasicAlertDialog(onDismissRequest=onClose) {
        LightNavigationBar()
        Surface(shape=RoundedCornerShape(12.dp),color=Backdrop) {
            Column(Modifier.heightIn(max=660.dp).verticalScroll(rememberScrollState()).padding(16.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) {
                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                    Text("Settings",fontSize=16.sp,maxLines=1,modifier=Modifier.weight(1f))
                    Row(Modifier.background(Color(0xffe2e8ec),RoundedCornerShape(10.dp)).padding(2.dp),verticalAlignment=Alignment.CenterVertically) {
                        listOf(Triple("SSH",R.drawable.mode_wifi_vector,"Network mode"),Triple("Bluetooth",R.drawable.mode_bluetooth_vector,"Bluetooth mode")).forEach { (mode,icon,label) ->
                            val selected=tab==mode
                            Box(Modifier.size(44.dp).clip(RoundedCornerShape(8.dp))
                                .background(if(selected)Teal else Color.Transparent)
                                .clickable(enabled=!s.busy&&!s.downloading,onClick={onModeChange(mode)})
                                .semantics { contentDescription="$label";this.selected=selected;role=Role.RadioButton }
                                .testTag("mode-${mode.lowercase()}"),contentAlignment=Alignment.Center) {
                                Icon(painterResource(icon),null,Modifier.size(21.dp),tint=if(selected)Color.White else Muted)
                            }
                        }
                    }
                    IconButton(onClick=scanQr,enabled=tab=="SSH") {
                        Icon(painterResource(R.drawable.action_qr),"Scan receiver QR",Modifier.size(25.dp),tint=if(tab=="SSH")Teal else Muted)
                    }
                    IconButton(onClick=onClose) { Icon(painterResource(R.drawable.action_close),"Close settings",Modifier.size(28.dp),tint=Red) }
                }
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    GButton("Help",{ApplicationHelp.show(context)},reduced=true)
                    GButton("Privacy",{UsageMetrics(context).show(context)},reduced=true)
                }
                if(s.connected || s.sending)Text("Disconnect and stop typing before saving connection changes.",fontSize=12.sp,color=Muted)
                if(tab=="Bluetooth") {
                    Text("Pair the Mac in Android Bluetooth settings, then choose it below. GhostKeys must remain open while sending. Network settings are retained.",fontSize=12.sp,color=Muted)
                    Text(if(transientErrorStatus(s.status))connectionSummary(s) else s.status,fontSize=11.sp,color=Muted)
                    GButton("Retry keyboard registration",vm::retryBluetooth,reduced=true)
                    GButton("Paired devices",{vm.refreshPaired()},reduced=true)
                    s.pairedDevices.forEach { (name,address) -> GButton(name,{vm.connectBluetooth(address)},reduced=true) }
                    if(s.bluetoothConnected)GButton("Disconnect Bluetooth",vm::disconnectBluetooth,danger=true,reduced=true)
                } else {
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    Field("Receiver IP",host,{host=it},Modifier.weight(2f));Field("SSH Port",ssh,{ssh=it},Modifier.weight(1f),numeric=true)
                }
                GButton("Connection profiles",{
                    ConnectionProfiles(context).show({ org.json.JSONObject().put("host",host).put("username",username).put("sshPort",ssh).put("localPort",local).put("receiverPort",port).put("password",password).put("token",token).put("privateKey",key) },{v ->
                        host=v.optString("host");username=v.optString("username");ssh=v.optString("sshPort","22");local=v.optString("localPort","8765");port=v.optString("receiverPort","8765")
                        password=v.optString("password");token=v.optString("token");key=v.optString("privateKey");credentialDestination=currentCredentialDestination();error=""
                    })
                },enabled=!s.connected&&!s.sending&&!s.busy,reduced=true)
                Field("SSH username",username,{username=it})
                val savedProfile=remember(host,username) { vm.savedCredentials(host.trim(),username.trim()) }
                if(savedProfile!=null)GButton("Use saved credentials for this destination",{password=savedProfile.password;key=savedProfile.privateKey;credentialDestination=currentCredentialDestination();error=""},reduced=true)
                Field("Password / passphrase",password,{password=it;credentialDestination=currentCredentialDestination();error=""},secret=true)
                Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(6.dp)) {
                    Text(if(key.isBlank())"Private key: none" else "Private key: imported",fontSize=12.sp,modifier=Modifier.weight(1f))
                    GButton("Import key",{importKey.launch(arrayOf("*/*"))});if(key.isNotBlank())GButton("Remove",{key=""})
                }
                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(2.dp)) {
                    Field("Receiver token",token,{token=it},Modifier.weight(1f),secret=true)
                    IconButton(onClick={
                        val pasted=clipboard.getText()?.text
                        if(pasted.isNullOrEmpty())error="Clipboard is empty" else { token=pasted;error="" }
                    },modifier=Modifier.size(48.dp)) {
                        Icon(painterResource(R.drawable.sender_clipboard),"Paste receiver token",Modifier.size(20.dp),tint=Teal)
                    }
                }
                Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) {
                    Field("Local Port",local,{local=it},Modifier.weight(1f),numeric=true);Field("Receiver Port",port,{port=it},Modifier.weight(1f),numeric=true)
                }
                if(error.isNotBlank())Text(error,color=Red,fontSize=12.sp)
                Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.SpaceBetween,verticalAlignment=Alignment.CenterVertically) {
                    Box(Modifier.weight(1f)) { Toggle("Remember secrets in Android Keystore",rememberSecrets,textSize=7.8.sp,onChange={rememberSecrets=it}) }
                    GButton("Save",{
                        try {
                            val c=s.config.copy(host=host.trim(),username=username.trim(),sshPort=ssh.toInt(),localPort=local.toInt(),receiverPort=port.toInt())
                            c.validate(true)
                            validateCredentialDestination(s.config,c,Secrets(password,token,key),credentialDestination)
                            if(vm.save(c,Secrets(password,token,key),rememberSecrets))onClose()else error=vm.state.value.status
                        }catch(e:Exception){error=e.message ?: "Check settings"}
                    },enabled=!s.connected&&!s.sending&&!s.busy&&!s.downloading,primary=true,reduced=true,modifier=Modifier.widthIn(min=72.dp))
                }
                }
            }
        }
    }
}
@Composable private fun Field(label:String,value:String,change:(String)->Unit,modifier:Modifier=Modifier,secret:Boolean=false,numeric:Boolean=false) {
    CompactField(label,value,change,modifier,secret=secret,numeric=numeric,tag="settings-$label")
}
@OptIn(ExperimentalLayoutApi::class)
@Composable private fun AboutDialog(s:ScreenState,vm:SenderViewModel,onClose:()->Unit) {
    val context=androidx.compose.ui.platform.LocalContext.current
    AlertDialog(onDismissRequest=onClose,title={LightNavigationBar();Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
        Image(painterResource(R.drawable.ghostkeys_logo),"GhostKeys logo",Modifier.size(56.dp).shadow(3.dp,RoundedCornerShape(12.dp)).background(Color.White,RoundedCornerShape(12.dp)).padding(5.dp));Column(Modifier.weight(1f).padding(start=10.dp)) {Text("GhostKeys");Text("Sender | v${BuildConfig.VERSION_NAME}",fontSize=13.sp)}
        IconButton(onClick=onClose) { Icon(painterResource(R.drawable.action_close),"Close About",Modifier.size(28.dp),tint=Red) }
    }},text={Column(Modifier.verticalScroll(rememberScrollState()),verticalArrangement=Arrangement.spacedBy(10.dp)) {
        Text("Sent text remotely. Effortlessly!")
        Row { Text("Created with ❤️ by ",fontSize=12.sp,color=Muted);TextButton(onClick={context.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse("http://prateekdubey.in")))}) { Text("Prateek Dubey",fontSize=12.sp) } }
        TextButton(onClick={openDeveloperLinkedIn(context)},modifier=Modifier.fillMaxWidth()) {
            Icon(painterResource(R.drawable.sender_brand_linkedin),null,Modifier.size(18.dp))
            Spacer(Modifier.width(6.dp));Text("Developer on LinkedIn",fontSize=12.sp)
        }
        Text(s.updateStatus,fontSize=12.sp,color=Muted)
        FlowRow(horizontalArrangement=Arrangement.spacedBy(6.dp),verticalArrangement=Arrangement.spacedBy(6.dp)) {
            GButton("Repository",{context.startActivity(Intent(Intent.ACTION_VIEW,Uri.parse("https://github.com/indipranisha/GhostKeys")))})
            if(!BuildConfig.IS_PREVIEW) GButton(if(s.update!=null)"Update" else "Check updates",{if(s.update!=null)vm.installUpdate() else vm.checkUpdate(true)},!s.downloading)
        }
    }},confirmButton={})
}

@Composable private fun CopyStatusIcon(value:String) {
    val clipboard=androidx.compose.ui.platform.LocalClipboardManager.current
    IconButton(onClick={clipboard.setText(androidx.compose.ui.text.AnnotatedString(value))}) {
        Icon(painterResource(R.drawable.sender_copy),"Copy complete status or error",Modifier.size(20.dp),tint=Muted)
    }
}
