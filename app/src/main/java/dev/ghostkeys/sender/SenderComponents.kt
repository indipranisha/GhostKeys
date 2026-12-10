package dev.ghostkeys.sender

import androidx.annotation.DrawableRes
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.*
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Sender-only tokens. Settings/About retain their existing shared styles. */
internal object SenderDesign {
    val Primary=Color(0xff1a9e8f)
    // White 10–12sp captions require 4.5:1; the requested brand teal is 3.32:1.
    val AccessiblePrimary=Color(0xff148476)
    val Page=Color(0xfff0f4f3)
    val Ink=Color(0xff1c3260)
    val Secondary=Color(0xff5f6e73)
    val Count=Color(0xff767676)
    val Border=Color(0xffe0e0e0)
    val FieldBorder=Color(0xffdddddd)
}

private val transientErrorWords=Regex("\\b(failed|failure|error|unavailable|rejected|denied|invalid|missing|cannot|could not|unsupported|required)\\b",RegexOption.IGNORE_CASE)
internal fun transientErrorStatus(status:String):Boolean =
    status.startsWith("GK-") || transientErrorWords.containsMatchIn(status) ||
    status.startsWith("Connection lost",true) ||
    status.startsWith("Sending stopped:",true) ||
    status.startsWith("Test stopped:",true) ||
    status.startsWith("Bluetooth stopped:",true)

internal fun connectionSummary(state:ScreenState):String =
    if(state.mode=="Bluetooth") "Bluetooth " + (if(state.bluetoothConnected)"connected" else "disconnected")
    else "Network " + (if(state.connected)"connected" else "disconnected")

@Composable internal fun SenderConnectionCard(
    state:ScreenState,onConnect:()->Unit,onArm:()->Unit,onDisarm:()->Unit,onDisconnect:()->Unit
) {
    val connecting=state.busy&&!state.connected&&state.status.startsWith("Connecting")
    Row(Modifier.fillMaxWidth().height(IntrinsicSize.Min),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        SenderStatusChip("Network",if(state.connected)"Connected" else if(connecting)"Connecting" else "Disconnected",
            if(state.connected)R.drawable.network_connected else R.drawable.sender_plug_x,
            if(state.connected)true else if(connecting)null else false,Modifier.weight(1f).fillMaxHeight(),"ssh",!state.busy&&!state.downloading) {
                if(state.connected)onDisconnect() else onConnect()
            }
        SenderStatusChip("Receiver",when(state.armed){true->"Armed";false->"Disarmed";null->"Unavailable"},
            when(state.armed){true->R.drawable.sender_shield;false->R.drawable.sender_shield_cancel;null->R.drawable.sender_access_point_off},
            state.armed,Modifier.weight(1f).fillMaxHeight(),"receiver",state.connected&&!state.busy&&state.armed!=null) {
                if(state.armed==true)onDisarm() else onArm()
            }
    }
}

@Composable internal fun BluetoothConnectionCard(state:ScreenState,onChoose:()->Unit,onDisconnect:()->Unit) {
    Row(Modifier.fillMaxWidth().height(IntrinsicSize.Min),horizontalArrangement=Arrangement.spacedBy(8.dp)) {
        SenderStatusChip("Bluetooth",if(state.bluetoothConnected)"Connected" else "Disconnected",
            if(state.bluetoothConnected)R.drawable.sender_plug_connected else R.drawable.sender_plug_x,
            state.bluetoothConnected,Modifier.weight(1f).fillMaxHeight(),"bluetooth",true,onChoose)
        SenderStatusChip("Receiver",if(state.bluetoothConnected)"Available" else "Unavailable",
            if(state.bluetoothConnected)R.drawable.sender_shield else R.drawable.sender_access_point_off,
            if(state.bluetoothConnected)true else null,Modifier.weight(1f).fillMaxHeight(),"receiver",state.bluetoothConnected,onDisconnect)
    }
}

@Composable private fun SenderStatusChip(label:String,status:String,@DrawableRes icon:Int,positive:Boolean?,modifier:Modifier,tag:String,enabled:Boolean,onClick:()->Unit) {
    val foreground=when(positive){true->Color(0xff167449);false->Color(0xffc0392b);null->Color(0xff6a6a6a)}
    val background=when(positive){true->Color(0xfff1fbf6);false->Color(0xfffff8f8);null->Color(0xfff9f9f9)}
    val border=when(positive){true->Color(0xffc1e6d2);false->Color(0xfff0c0c0);null->Color(0xffdddddd)}
    Row(modifier.testTag("status-$tag").clickable(enabled=enabled,onClick=onClick).clearAndSetSemantics { contentDescription="$label: $status";if(enabled)onClick { onClick();true } else disabled() }
        .background(background,RoundedCornerShape(20.dp)).border(.5.dp,border,RoundedCornerShape(20.dp))
        .padding(horizontal=12.dp,vertical=6.dp),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(6.dp)) {
        Icon(painterResource(icon),null,Modifier.size(15.dp),tint=foreground)
        Column(Modifier.weight(1f)) {
            Text(label,fontSize=12.sp,lineHeight=16.sp,color=foreground,fontWeight=FontWeight.Medium)
            Text(status,fontSize=11.sp,lineHeight=14.sp,color=foreground)
        }
    }
}

@Composable private fun ConnectionAction(label:String,@DrawableRes icon:Int,onClick:()->Unit,enabled:Boolean,primary:Boolean,modifier:Modifier) {
    val foreground=if(!enabled)Color(0xff6c7478) else if(primary)Color.White else if(label=="Disarm")Color(0xffc0392b)else SenderDesign.Ink
    Surface(onClick=onClick,enabled=enabled,modifier=modifier.testTag("connection-${label.lowercase()}").semantics { role=Role.Button },
        color=if(!enabled)Color(0xfff0f0f0)else if(primary)SenderDesign.AccessiblePrimary else if(label=="Disarm")Color(0xfffff0ef)else Color(0xffe7f5f1),
        contentColor=foreground,shape=RoundedCornerShape(10.dp),
        border=if(enabled&&primary)BorderStroke(.5.dp,SenderDesign.Primary)else null) {
        Column(Modifier.heightIn(min=64.dp).padding(horizontal=2.dp,vertical=8.dp),horizontalAlignment=Alignment.CenterHorizontally,
            verticalArrangement=Arrangement.spacedBy(4.dp,Alignment.CenterVertically)) {
            Icon(painterResource(icon),null,Modifier.size(20.dp),tint=foreground.copy(alpha=if(enabled)1f else .55f))
            Text(label,fontSize=10.sp,lineHeight=14.sp,fontWeight=FontWeight.Medium,maxLines=1,overflow=TextOverflow.Ellipsis)
        }
    }
}

@Composable internal fun SenderPreferenceSegments(selected:Int,onSelect:(Int)->Unit) {
    Box(Modifier.fillMaxWidth().height(48.dp)) {
      Box(Modifier.fillMaxWidth().height(35.dp).align(Alignment.Center).background(Color(0xfff0f0f0),RoundedCornerShape(8.dp)))
      Row(Modifier.fillMaxSize().padding(horizontal=3.dp).selectableGroup(),horizontalArrangement=Arrangement.spacedBy(3.dp)) {
        for((label,page) in listOf("Timing" to 0,"Humanise" to 1,"Batch" to 2)) {
            Box(Modifier.weight(1f).heightIn(min=48.dp)
                .selectable(selected=selected==page,onClick={onSelect(page)},role=Role.Tab),contentAlignment=Alignment.Center) {
                Box(Modifier.fillMaxWidth().height(26.dp).clip(RoundedCornerShape(6.dp))
                    .background(if(selected==page)SenderDesign.AccessiblePrimary else Color.Transparent),contentAlignment=Alignment.Center) {
                    Text(label,fontSize=12.sp,lineHeight=16.sp,fontWeight=FontWeight.Medium,
                        color=if(selected==page)Color.White else SenderDesign.Secondary)
                }
            }
        }
      }
    }
}

@Composable internal fun SenderNumericField(label:String,value:Int,enabled:Boolean,tag:String,onChange:(Int)->Unit) {
    var raw by remember { mutableStateOf(value.toString()) }
    var focused by remember { mutableStateOf(false) }
    LaunchedEffect(value) {
        // Reflect restored/external preferences without rewriting incomplete edits.
        if(value>=0 && raw.toIntOrNull()!=value)raw=value.toString()
    }
    BasicTextField(raw,{raw=it;onChange(it.toIntOrNull() ?: -1)},
        Modifier.fillMaxWidth().heightIn(min=48.dp).testTag(tag).semantics { contentDescription=label }
            .onFocusChanged { focused=it.isFocused },enabled=enabled,singleLine=true,
        textStyle=MaterialTheme.typography.bodyMedium.copy(fontSize=14.sp,lineHeight=20.sp,color=if(enabled)SenderDesign.Ink else SenderDesign.Secondary),
        keyboardOptions=KeyboardOptions(keyboardType=KeyboardType.Number),cursorBrush=SolidColor(SenderDesign.Primary),
        decorationBox={inner -> Box(Modifier.fillMaxSize(),contentAlignment=Alignment.Center) {
            Column(Modifier.fillMaxWidth().height(41.dp).background(if(enabled)Color.White else Color(0xfff5f5f5),RoundedCornerShape(8.dp))
                .border(if(focused)1.dp else .5.dp,if(focused)SenderDesign.Primary else SenderDesign.FieldBorder,RoundedCornerShape(8.dp))
                .padding(horizontal=10.dp,vertical=2.dp),verticalArrangement=Arrangement.spacedBy(2.dp)) {
                Text(label,fontSize=11.sp,lineHeight=15.sp,color=SenderDesign.Secondary)
                Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
                    Box(Modifier.weight(1f)) { inner() }
                    Column {
                        Text("▴",Modifier.width(28.dp).height(10.dp).clickable(enabled=enabled) { onChange(steppedValue(label,value,1)) }.semantics { contentDescription="Increase $label" },fontSize=12.sp,lineHeight=10.sp)
                        Text("▾",Modifier.width(28.dp).height(10.dp).clickable(enabled=enabled) { onChange(steppedValue(label,value,-1)) }.semantics { contentDescription="Decrease $label" },fontSize=12.sp,lineHeight=10.sp)
                    }
                }
            }
        }})
}

@Composable internal fun EditorAction(label:String,@DrawableRes icon:Int,enabled:Boolean,onClick:()->Unit) {
    IconButton(onClick=onClick,enabled=enabled,modifier=Modifier.size(48.dp).testTag("edit-${label.lowercase().replace(' ','-')}")) {
        Icon(painterResource(icon),contentDescription=label,modifier=Modifier.size(16.dp),
            tint=if(!enabled)Color(0xff8b9396)else if(label=="Clear")Color(0xffc0392b)else SenderDesign.Secondary)
    }
}

@Composable private fun EditorSeparator() {
    Box(Modifier.padding(horizontal=3.dp).width(.5.dp).height(18.dp).background(Color(0xffd7dcda)))
}

/** 48dp hit targets stay intact; on 320dp phones, groups wrap instead of hiding actions. */
@Composable internal fun EditorToolbar(cut:@Composable ()->Unit,copy:@Composable ()->Unit,paste:@Composable ()->Unit,
    selectAll:@Composable ()->Unit,undo:@Composable ()->Unit,redo:@Composable ()->Unit,clear:@Composable ()->Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth().background(Color(0xfff5f5f5))) {
        if(maxWidth>=352.dp) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center) {
                cut();copy();paste();EditorSeparator();selectAll();undo();redo();EditorSeparator();clear()
            }
        } else Column(Modifier.fillMaxWidth()) {
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center) { cut();copy();paste() }
            Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.Center) { selectAll();undo();redo();EditorSeparator();clear() }
        }
    }
}

internal fun numericLimit(label:String):Int=when {
    label.startsWith("Words")->800
    label.startsWith("Batch")->128
    label.startsWith("Rate")->100
    label.startsWith("N chars")->10000
    else->30000
}

/** A labeled slider with the native Switch's semantics and 48dp touch target. */
@Composable internal fun LabeledSlider(checked:Boolean,onCheckedChange:(Boolean)->Unit,enabled:Boolean=true) {
    Box(Modifier.width(68.dp).height(48.dp).semantics { contentDescription=if(checked)"On" else "Off" },contentAlignment=Alignment.Center) {
        Switch(checked=checked,onCheckedChange=onCheckedChange,enabled=enabled,
            thumbContent={ Text(if(checked)"ON" else "OFF",fontSize=7.sp,fontWeight=FontWeight.Bold) },
            colors=SwitchDefaults.colors(checkedTrackColor=SenderDesign.AccessiblePrimary,uncheckedTrackColor=Color(0xff75838d),uncheckedBorderColor=Color.Transparent))
    }
}

internal fun steppedValue(label:String,value:Int,direction:Int):Int {
    val low=if(label.startsWith("Words"))1 else if(label.startsWith("Batch"))2 else 0
    val high=numericLimit(label)
    return (value.coerceIn(low,high)+direction.coerceIn(-1,1)).coerceIn(low,high)
}

/** Keep the brand on one line without shrinking touch targets on narrow/scaled displays. */
@Composable internal fun SenderHeader(updateAvailable:Boolean,downloading:Boolean,onSettings:()->Unit,onAbout:()->Unit,onQuit:()->Unit) {
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val stacked=maxWidth<350.dp || androidx.compose.ui.platform.LocalDensity.current.fontScale>1.3f
        @Composable fun identity(modifier:Modifier=Modifier) {
            Row(modifier,verticalAlignment=Alignment.CenterVertically) {
                Image(painterResource(R.drawable.ghostkeys_logo),"GhostKeys logo",Modifier.size(40.dp).shadow(3.dp,RoundedCornerShape(10.dp)).background(Color.White,RoundedCornerShape(10.dp)).padding(3.dp))
                Column(Modifier.weight(1f).padding(start=8.dp)) {
                    Text("GhostKeys",style=MaterialTheme.typography.titleLarge,maxLines=1,softWrap=false,modifier=Modifier.fillMaxWidth().testTag("brand-name"))
                    Text("Sender${if(BuildConfig.IS_PREVIEW) " Preview" else ""} | v${BuildConfig.VERSION_NAME}",fontSize=11.sp,color=SenderDesign.Secondary)
                }
            }
        }
        @Composable fun actions() {
            IconButton(onClick=onSettings,enabled=!downloading) {Icon(painterResource(R.drawable.icon_settings_vector),"Settings",Modifier.size(28.dp),tint=Color(0xff88949a))}
            Box {
                IconButton(onClick=onAbout) {Icon(painterResource(R.drawable.icon_about_vector),"About",Modifier.size(28.dp),tint=Color(0xff7952b3))}
                if(updateAvailable)Box(Modifier.align(Alignment.TopEnd).padding(3.dp).size(8.dp).background(SenderDesign.Primary,RoundedCornerShape(50)))
            }
            IconButton(onClick=onQuit,enabled=!downloading) {Icon(painterResource(R.drawable.icon_power_vector),"Quit",Modifier.size(28.dp),tint=Color(0xffc0392b))}
        }
        if(stacked)Column {
            identity(Modifier.fillMaxWidth())
            Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.End,verticalAlignment=Alignment.CenterVertically) {actions()}
        } else Row(Modifier.fillMaxWidth(),verticalAlignment=Alignment.CenterVertically) {
            identity(Modifier.weight(1f));actions()
        }
    }
}
