## Paleta, tema e pequenos construtores de interface (tudo em código, sem depender de arte final).
extends RefCounted

const WOOD := Color("2b1d14")
const WOOD_2 := Color("3d2a1c")
const WOOD_3 := Color("5a3f2a")
const PARCH := Color("efe0bf")
const PARCH_2 := Color("e2cd9f")
const INK := Color("2a1c12")
const INK_SOFT := Color("5b4632")
const GOLD := Color("c9a23a")
const GOLD_LIGHT := Color("f0d27a")
const STONE := Color("6f6a63")

const CAT_COLORS := {
	"mission": Color("8e2a22"),        # vermelho medieval
	"resource": Color("5b3a7a"),       # roxo medieval
	"trick": Color("3f6b35"),          # verde medieval
	"complication": Color("c46a1e"),   # laranja medieval
	"treasure": Color("b8902a"),       # dourado
	"back": Color("4a2a5e"),
}
const ATTR_COLORS := {
	"ARM": Color("8a8f98"), "DEF": Color("4f6d8f"), "FOR": Color("a3452f"), "AGI": Color("5f9a4a"),
	"MAG": Color("7a4fb0"), "FER": Color("8a6a3a"), "INT": Color("3d3d3d"), "COR": Color("c4473f"),
}


static func flat(bg: Color, border: Color = Color.TRANSPARENT, bw: int = 0, radius: int = 10, pad: int = 8) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.set_border_width_all(bw)
	sb.set_corner_radius_all(radius)
	sb.content_margin_left = pad
	sb.content_margin_right = pad
	sb.content_margin_top = pad
	sb.content_margin_bottom = pad
	return sb


static func build_theme() -> Theme:
	var t := Theme.new()
	t.default_font_size = 24
	t.set_color("font_color", "Label", PARCH)
	t.set_color("font_color", "Button", PARCH)
	t.set_color("font_hover_color", "Button", GOLD_LIGHT)
	t.set_color("font_pressed_color", "Button", GOLD_LIGHT)
	t.set_color("font_disabled_color", "Button", Color(PARCH, 0.4))
	t.set_color("font_focus_color", "Button", GOLD_LIGHT)
	t.set_stylebox("normal", "Button", flat(WOOD_3, GOLD, 2, 12, 12))
	t.set_stylebox("hover", "Button", flat(WOOD_3.lightened(0.1), GOLD_LIGHT, 2, 12, 12))
	t.set_stylebox("pressed", "Button", flat(WOOD_2, GOLD_LIGHT, 3, 12, 12))
	t.set_stylebox("disabled", "Button", flat(WOOD_2, Color(GOLD, 0.3), 2, 12, 12))
	t.set_stylebox("focus", "Button", flat(Color.TRANSPARENT, GOLD_LIGHT, 2, 12, 12))
	t.set_stylebox("panel", "PanelContainer", flat(WOOD_2, Color(GOLD, 0.35), 1, 12, 10))
	t.set_stylebox("panel", "Panel", flat(WOOD_2))
	t.set_color("font_color", "LineEdit", INK)
	t.set_color("font_placeholder_color", "LineEdit", Color(INK_SOFT, 0.7))
	t.set_stylebox("normal", "LineEdit", flat(PARCH, GOLD, 1, 8, 8))
	t.set_stylebox("focus", "LineEdit", flat(PARCH, GOLD_LIGHT, 2, 8, 8))
	t.set_color("font_color", "TextEdit", INK)
	t.set_stylebox("normal", "TextEdit", flat(PARCH, GOLD, 1, 8, 8))
	t.set_stylebox("normal", "OptionButton", flat(WOOD_3, GOLD, 2, 10, 10))
	t.set_stylebox("hover", "OptionButton", flat(WOOD_3.lightened(0.1), GOLD_LIGHT, 2, 10, 10))
	t.set_stylebox("pressed", "OptionButton", flat(WOOD_2, GOLD_LIGHT, 2, 10, 10))
	t.set_color("font_color", "OptionButton", PARCH)
	t.set_color("font_color", "CheckBox", PARCH)
	t.set_color("font_color", "CheckButton", PARCH)
	t.set_color("default_color", "RichTextLabel", PARCH)
	t.set_font_size("normal_font_size", "RichTextLabel", 22)
	t.set_font_size("bold_font_size", "RichTextLabel", 22)
	t.set_stylebox("panel", "PopupMenu", flat(WOOD_2, GOLD, 1, 8, 6))
	t.set_font_size("font_size", "PopupMenu", 26)
	t.set_constant("separation", "VBoxContainer", 10)
	t.set_constant("separation", "HBoxContainer", 10)
	t.set_stylebox("background", "ProgressBar", flat(WOOD, GOLD, 1, 6, 2))
	t.set_stylebox("fill", "ProgressBar", flat(GOLD, Color.TRANSPARENT, 0, 6, 2))
	t.set_stylebox("panel", "TabContainer", flat(WOOD_2, Color(GOLD, 0.35), 1, 8, 8))
	t.set_font_size("font_size", "TabBar", 22)
	t.set_icon("grabber", "HSlider", _dot(GOLD_LIGHT, 18))
	t.set_icon("grabber_highlight", "HSlider", _dot(Color.WHITE, 18))
	t.set_stylebox("slider", "HSlider", flat(WOOD, GOLD, 1, 4, 4))
	return t


static func _dot(c: Color, size: int) -> ImageTexture:
	var img := Image.create(size, size, false, Image.FORMAT_RGBA8)
	img.fill(Color.TRANSPARENT)
	var r := size / 2.0
	for y in size:
		for x in size:
			if Vector2(x + 0.5 - r, y + 0.5 - r).length() <= r - 0.5:
				img.set_pixel(x, y, c)
	return ImageTexture.create_from_image(img)


static func label(text: String, size: int = 24, color: Color = PARCH, align := HORIZONTAL_ALIGNMENT_LEFT, wrap := true) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.horizontal_alignment = align
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


static func button(text: String, cb: Callable, size: int = 26, min_h: int = 72, wrap: bool = false) -> Button:
	var b := Button.new()
	b.text = text
	b.add_theme_font_size_override("font_size", size)
	b.custom_minimum_size = Vector2(0, min_h)
	if wrap:
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.pressed.connect(cb)
	return b


static func title(text: String, size: int = 44) -> Label:
	var l := label(text, size, GOLD_LIGHT, HORIZONTAL_ALIGNMENT_CENTER)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 8)
	return l


static func vbox(sep: int = 10) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", sep)
	return v


static func hbox(sep: int = 10) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", sep)
	return h


static func panel(bg: Color = WOOD_2, border: Color = Color(GOLD, 0.35), pad: int = 12) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", flat(bg, border, 1, 12, pad))
	return p


static func margin(child: Control, m: int) -> MarginContainer:
	var mc := MarginContainer.new()
	for side in ["left", "right", "top", "bottom"]:
		mc.add_theme_constant_override("margin_" + side, m)
	mc.add_child(child)
	return mc


static func scroll_v(child: Control) -> ScrollContainer:
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(child)
	return sc


static func option_button(items: Array, selected: int = 0) -> OptionButton:
	var ob := OptionButton.new()
	for it in items:
		ob.add_item(str(it))
	ob.selected = selected
	ob.fit_to_longest_item = false
	ob.clip_text = true
	ob.custom_minimum_size = Vector2(120, 60)
	ob.add_theme_font_size_override("font_size", 22)
	return ob
