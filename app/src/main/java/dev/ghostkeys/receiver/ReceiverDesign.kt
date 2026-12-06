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
    fun iconButton(c: Context, title: String, resource: Int, color: Int = teal, action: () -> Unit) = ImageButton(c).apply {
        setImageDrawable(icon(c, resource, color, 22)); scaleType = ImageView.ScaleType.CENTER
        minimumWidth = dp(c, 48); minimumHeight = dp(c, 48)
        setPadding(dp(c, 12), dp(c, 12), dp(c, 12), dp(c, 12))
        background = RippleDrawable(ColorStateList.valueOf(Color.parseColor("#26087E74")), shape(c, ReceiverDesign.action, 4), null)
        contentDescription = title; tooltipText = title; setOnClickListener { action() }
    }
}

/** Read-only switch indicator: only confirmed receiver state changes its position/color. */
internal class ReceiverStatusControl(c: Context, private val title: String, resource: Int, action: () -> Unit) : LinearLayout(c) {
    private val icon = ImageView(c)
    private val caption = ReceiverDesign.text(c, title, 12f)
    private val toggle = Switch(c).apply { isClickable = false; isFocusable = false; importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO; setShowText(false); switchMinWidth = ReceiverDesign.dp(c, 34) }
    init {
        orientation = VERTICAL; gravity = Gravity.CENTER_VERTICAL
        minimumHeight = ReceiverDesign.dp(c, 76)
        setPadding(ReceiverDesign.dp(c, 10), ReceiverDesign.dp(c, 8), ReceiverDesign.dp(c, 8), ReceiverDesign.dp(c, 8))
        icon.setImageDrawable(ReceiverDesign.icon(c, resource, ReceiverDesign.ink, 18))
        val top = LinearLayout(c).apply { orientation = HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
        top.addView(icon, LayoutParams(ReceiverDesign.dp(c, 16), ReceiverDesign.dp(c, 16)))
        top.addView(ReceiverDesign.text(c, title, 11f).apply { importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO }, LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f).apply { leftMargin = ReceiverDesign.dp(c, 5) })
        top.addView(toggle, LayoutParams(ReceiverDesign.dp(c, 56), ReceiverDesign.dp(c, 32)))
        addView(top, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT))
        caption.setSingleLine(true); caption.textSize = 12f
        addView(caption, LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT))
        caption.importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO
        isClickable = true; isFocusable = true; setOnClickListener { action() }
        accessibilityDelegate = object : View.AccessibilityDelegate() {
            override fun onInitializeAccessibilityNodeInfo(host: View, info: android.view.accessibility.AccessibilityNodeInfo) {
                super.onInitializeAccessibilityNodeInfo(host, info); info.className = "android.widget.Switch"; info.isCheckable = true; info.isChecked = toggle.isChecked
            }
        }
    }
    private var lastRender: Triple<String, Boolean, Boolean>? = null
    fun render(state: String, active: Boolean, available: Boolean = true) {
        val next = Triple(state, active, available)
        if (lastRender == next) return
        lastRender = next
        val color = if (!available) ReceiverDesign.gray else if (active) ReceiverDesign.green else ReceiverDesign.red
        val fill = Color.parseColor(if (!available) "#E9EEF1" else if (active) "#E4F4E9" else "#FDECEF")
        caption.text = state; caption.setTextColor(color)
        val resource = if (title == "Network") { if (active) R.drawable.ic_plug else R.drawable.ic_unplug } else { if (active) R.drawable.ic_shield_check else R.drawable.ic_shield_x }
        icon.setImageDrawable(ReceiverDesign.icon(context, resource, color, 18))
        toggle.isChecked = active
        toggle.thumbTintList = ColorStateList.valueOf(color)
        toggle.trackTintList = ColorStateList.valueOf(Color.parseColor(if (!available) "#C7D0D5" else if (active) "#B5DCC4" else "#E9BAC3"))
        background = ReceiverDesign.shape(context, fill, 24)
        contentDescription = "$title: $state"; stateDescription = state
        tooltipText = if (title == "Network") "Disconnect sender" else "Arm or disarm receiver"
    }
}
