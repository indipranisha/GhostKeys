package dev.ghostkeys.receiver

import android.content.Context
import android.content.res.ColorStateList
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.view.Gravity
import android.view.View
import android.widget.*

/** Mac receiver tokens and pinned Lucide geometry, rendered natively for Android. */
internal object ReceiverDesign {
    val page = Color.parseColor("#F0F5F5")
    val ink = Color.parseColor("#1C3260")
    val muted = Color.parseColor("#617584")
    val teal = Color.parseColor("#087E74")
    val action = Color.parseColor("#E8F1F1")
    val border = Color.parseColor("#DCE3EE")
    val green = Color.parseColor("#11633F")
    val red = Color.parseColor("#9D2434")
    val violet = Color.parseColor("#7952B3")
    val gray = Color.parseColor("#52616B")
    fun dp(c: Context, value: Int) = (value * c.resources.displayMetrics.density + .5f).toInt()
    fun shape(c: Context, fill: Int, radius: Int = 8, stroke: Int? = null) = GradientDrawable().apply {
        setColor(fill); cornerRadius = dp(c, radius).toFloat()
        if (stroke != null) setStroke(dp(c, 1), stroke)
    }
    fun text(c: Context, value: String, size: Float = 14f, color: Int = ink) = TextView(c).apply {
        text = value; textSize = size; setTextColor(color); includeFontPadding = false
    }
    fun icon(c: Context, resource: Int, color: Int, size: Int = 20) = c.getDrawable(resource)!!.mutate().apply {
        setTint(color); setBounds(0, 0, dp(c, size), dp(c, size))
    }
    fun button(c: Context, title: String, resource: Int? = null, primary: Boolean = false, danger: Boolean = false, action: () -> Unit) = Button(c).apply {
        stateListAnimator = null; elevation = 0f
        text = title; isAllCaps = false; textSize = 13f
        typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
        minHeight = dp(c, 48); minimumHeight = dp(c, 48); minWidth = 0; minimumWidth = 0
        setPadding(dp(c, 12), dp(c, 8), dp(c, 12), dp(c, 8))
        val foreground = if (primary) Color.WHITE else if (danger) red else ink
        setTextColor(ColorStateList(arrayOf(intArrayOf(-android.R.attr.state_enabled), intArrayOf()), intArrayOf(gray, foreground)))
        background = RippleDrawable(ColorStateList.valueOf(Color.parseColor("#26087E74")), shape(c, if (primary) teal else if (danger) Color.parseColor("#FFF0EF") else ReceiverDesign.action, 4), null)
        if (resource != null) { setCompoundDrawables(icon(c, resource, foreground, 18), null, null, null); compoundDrawablePadding = dp(c, 6) }
        contentDescription = title; tooltipText = title
        setOnClickListener { action() }
    }
    fun compactIconButton(c: Context, title: String, resource: Int, color: Int = teal, action: () -> Unit) = iconButton(c, title, resource, color, action).apply {
        // 85% glyph and face, with the same accessible 48dp touch target.
        scaleType = ImageView.ScaleType.FIT_CENTER
        val padding = ((48f - 22f * .85f) / 2 * c.resources.displayMetrics.density + .5f).toInt()
        setPadding(padding, padding, padding, padding)
        val face = RippleDrawable(ColorStateList.valueOf(Color.parseColor("#26087E74")), shape(c, ReceiverDesign.action, 4), null)
        background = android.graphics.drawable.InsetDrawable(face, .075f)
    }
    fun iconButton(c: Context, title: String, resource: Int, color: Int = teal, action: () -> Unit) = ImageButton(c).apply {
        setImageDrawable(icon(c, resource, color, 22)); scaleType = ImageView.ScaleType.CENTER
        minimumWidth = dp(c, 48); minimumHeight = dp(c, 48)
        setPadding(dp(c, 12), dp(c, 12), dp(c, 12), dp(c, 12))
        background = RippleDrawable(ColorStateList.valueOf(Color.parseColor("#26087E74")), shape(c, ReceiverDesign.action, 4), null)
        contentDescription = title; tooltipText = title; setOnClickListener { action() }
    }
}

/** The entire capsule is the confirmed-state control; there is no nested switch. */
internal class ReceiverStatusControl(c: Context, private val title: String, resource: Int, action: () -> Unit) : LinearLayout(c) {
    private val icon = ImageView(c)
    private val caption = ReceiverDesign.text(c, title, 12f)
    private var activeState = false
    init {
        orientation = HORIZONTAL; gravity = Gravity.CENTER
        minimumHeight = ReceiverDesign.dp(c, 48)
        setPadding(ReceiverDesign.dp(c, 10), ReceiverDesign.dp(c, 10), ReceiverDesign.dp(c, 10), ReceiverDesign.dp(c, 10))
        icon.setImageDrawable(ReceiverDesign.icon(c, resource, ReceiverDesign.ink, 18))
        addView(icon, LayoutParams(ReceiverDesign.dp(c, 18), ReceiverDesign.dp(c, 18)))
        caption.maxLines = 2; caption.gravity = Gravity.CENTER_VERTICAL
        addView(caption, LayoutParams(LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT).apply { leftMargin = ReceiverDesign.dp(c, 7) })
        caption.importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO
        isClickable = true; isFocusable = true; setOnClickListener { action() }
        accessibilityDelegate = object : View.AccessibilityDelegate() {
            override fun onInitializeAccessibilityNodeInfo(host: View, info: android.view.accessibility.AccessibilityNodeInfo) {
                super.onInitializeAccessibilityNodeInfo(host, info); info.className = "android.widget.ToggleButton"; info.isCheckable = true; info.isChecked = activeState
            }
        }
    }
    private var lastRender: Triple<String, Boolean, Boolean>? = null
    fun render(state: String, active: Boolean, available: Boolean = true) {
        val next = Triple(state, active, available)
        if (lastRender == next) return
        lastRender = next; activeState = active
        val color = if (!available) ReceiverDesign.gray else if (active) ReceiverDesign.green else ReceiverDesign.red
        val fill = Color.parseColor(if (!available) "#E9EEF1" else if (active) "#E4F4E9" else "#FDECEF")
        caption.text = "$title: $state"; caption.setTextColor(color)
        val resource = when (title) { "Network", "SSH" -> if (active) R.drawable.network_connected else R.drawable.ic_unplug; else -> if (active) R.drawable.ic_shield_check else R.drawable.ic_shield_x }
        icon.setImageDrawable(ReceiverDesign.icon(context, resource, color, 18))
        background = RippleDrawable(ColorStateList.valueOf(Color.parseColor("#18087E74")), ReceiverDesign.shape(context, fill, 24), null)
        contentDescription = "$title: $state"; stateDescription = state
        tooltipText = when (title) { "Network" -> "Disconnect sender"; "SSH" -> if (active) "Stop SSH" else "Start SSH"; else -> "Arm or disarm receiver" }
    }
}
