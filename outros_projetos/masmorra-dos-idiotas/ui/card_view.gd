## Componente de carta. Mostra a arte oficial (PNG por ID) quando existir; senão um placeholder
## identificado com título, categoria, ícone, atributo, descrição e moldura temporária.
## Tamanhos: "s" (mão), "m" (mesa), "l" (ampliada).
extends PanelContainer

const Style := preload("res://ui/style.gd")
const AttrIcon := preload("res://ui/attr_icon.gd")
const CardDB := preload("res://core/card_db.gd")

signal tapped(view)

const SIZES := {"xs": Vector2(84, 118), "s": Vector2(122, 171), "m": Vector2(150, 210), "l": Vector2(530, 742)}

var info: Dictionary = {}     # {category, id, name, text, attribute, mission:{...}, value, back:bool, uid}
var size_key := "s"
var selected := false
var selectable := false
var _press_pos := Vector2.ZERO
var _pressed := false


static func art_path(category: String, id: String) -> String:
	var folder := {"mission": "missions", "resource": "resources", "trick": "tricks", "complication": "complications", "treasure": "treasures"}
	return "res://assets/cards/%s/%s.png" % [folder.get(category, "misc"), id]


func setup(card_info: Dictionary, sz: String = "s") -> void:
	info = card_info
	size_key = sz
	custom_minimum_size = SIZES[sz]
	mouse_filter = Control.MOUSE_FILTER_STOP
	_build()


func set_selected(v: bool) -> void:
	selected = v
	_apply_style()


func set_selectable(v: bool) -> void:
	selectable = v
	_apply_style()


func _apply_style() -> void:
	var cat: String = "back" if info.get("back", false) else str(info.get("category", "back"))
	if info.get("back", false) and info.get("back_category", "") != "":
		cat = info.back_category
	var col: Color = Style.CAT_COLORS.get(cat, Style.STONE)
	var border := col.darkened(0.45)
	var bw := 3 if size_key != "l" else 6
	if selectable:
		border = Style.GOLD_LIGHT
		bw += 2
	if selected:
		border = Color.WHITE
		bw += 3
	var bg := col if info.get("back", false) else Style.PARCH
	var sb := Style.flat(bg, border, bw, 10 if size_key != "l" else 22, 4 if size_key in ["xs", "s"] else 8)
	sb.shadow_color = Color(0, 0, 0, 0.45)
	sb.shadow_size = 4 if size_key != "l" else 12
	sb.shadow_offset = Vector2(2, 3)
	add_theme_stylebox_override("panel", sb)


func _fs(base: int) -> int:
	match size_key:
		"xs": return int(base * 0.55)
		"s": return int(base * 0.75)
		"m": return int(base * 0.9)
	return int(base * 2.0)


func _build() -> void:
	for c in get_children():
		c.queue_free()
	_apply_style()
	if info.get("back", false):
		var v := VBoxContainer.new()
		v.alignment = BoxContainer.ALIGNMENT_CENTER
		v.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ic := AttrIcon.new("back", _fs(60))
		ic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		v.add_child(ic)
		var lab := Style.label(str(info.get("back_text", "Masmorra\ndos Idiotas")), _fs(18), Style.GOLD_LIGHT, HORIZONTAL_ALIGNMENT_CENTER)
		lab.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(lab)
		add_child(v)
		return
	var cat: String = info.get("category", "")
	var id: String = info.get("id", "")
	var tex_path := art_path(cat, id)
	if ResourceLoader.exists(tex_path):
		var tr := TextureRect.new()
		tr.texture = load(tex_path)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED   # preserva a proporção 1060×1484
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(tr)
		return
	var col: Color = Style.CAT_COLORS.get(cat, Style.STONE)
	var v := VBoxContainer.new()
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_theme_constant_override("separation", 2 if size_key != "l" else 10)
	add_child(v)
	var band := Style.panel(col, Color.TRANSPARENT, 2)
	band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var cat_name: String = CardDB.CATEGORY_NAMES.get(cat, cat)
	var top := Style.label("%s · %s" % [cat_name.to_upper(), id] if size_key != "xs" else id, _fs(14), Style.PARCH, HORIZONTAL_ALIGNMENT_CENTER, false)
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	band.add_child(top)
	v.add_child(band)
	var name_l := Style.label(str(info.get("name", "")), _fs(20), Style.INK, HORIZONTAL_ALIGNMENT_CENTER)
	name_l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if size_key in ["xs", "s"]:
		name_l.add_theme_constant_override("line_spacing", -4)
	v.add_child(name_l)
	var icon_kind: String = cat
	if cat == "resource":
		icon_kind = info.get("attribute", "")
	var with_text: bool = (size_key in ["m", "l"]) and cat in ["trick", "complication"]
	var icon_px: int = _fs(52)
	if with_text and size_key == "m":
		icon_px = 30
	var art := CenterContainer.new()
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	art.custom_minimum_size = Vector2(0, icon_px + 4)
	if not with_text:
		art.size_flags_vertical = Control.SIZE_EXPAND_FILL
	if not (cat == "mission" and size_key != "l"):
		art.add_child(AttrIcon.new(icon_kind, icon_px))
	v.add_child(art)
	if size_key == "l":
		var ph := Style.label("(arte provisória — insira %s)" % tex_path.get_file(), 20, Style.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		ph.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(ph)
	if cat == "resource":
		var at := Style.label(CardDB.ATTR_NAMES.get(info.get("attribute", ""), ""), _fs(20), Style.ATTR_COLORS.get(info.get("attribute", ""), Style.INK).darkened(0.2), HORIZONTAL_ALIGNMENT_CENTER, false)
		at.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(at)
	elif cat == "mission":
		var m: Dictionary = info.get("mission", {})
		var attrs: Array = []
		for a in m.get("attributes", []):
			attrs.append(CardDB.ATTR_NAMES[a] if size_key in ["m", "l"] else a)
		var al := Style.label(" / ".join(attrs), _fs(16), Style.INK, HORIZONTAL_ALIGNMENT_CENTER)
		al.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(al)
		var nums := Style.label("Ganho %d · Perda %d · Dívida %d" % [m.get("gain", 0), m.get("loss", 0), m.get("debt", 0)] if size_key != "xs" else "+%d −%d %d" % [m.get("gain", 0), m.get("loss", 0), m.get("debt", 0)], _fs(15), Style.CAT_COLORS.mission, HORIZONTAL_ALIGNMENT_CENTER)
		nums.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(nums)
	elif cat == "treasure":
		var tv := Style.label("+%d" % int(info.get("value", 0)), _fs(40), Style.CAT_COLORS.treasure.darkened(0.3), HORIZONTAL_ALIGNMENT_CENTER, false)
		tv.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(tv)
	if (size_key in ["m", "l"]) and cat in ["trick", "complication"]:
		var tx := Style.label(str(info.get("text", "")), _fs(15) if size_key == "l" else 13, Style.INK, HORIZONTAL_ALIGNMENT_CENTER)
		tx.mouse_filter = Control.MOUSE_FILTER_IGNORE
		v.add_child(tx)


func _gui_input(ev: InputEvent) -> void:
	if ev is InputEventMouseButton and ev.button_index == MOUSE_BUTTON_LEFT:
		if ev.pressed:
			_pressed = true
			_press_pos = ev.global_position
		elif _pressed:
			_pressed = false
			if ev.global_position.distance_to(_press_pos) < 24.0:
				tapped.emit(self)
				accept_event()


## Constrói o dicionário de exibição a partir de um modelo (R/T/C), Missão ou Tesouro.
static func info_for_model(db, model_id: String, uid: String = "") -> Dictionary:
	if db.missions.has(model_id):
		var m: Dictionary = db.missions[model_id]
		return {"category": "mission", "id": model_id, "name": m.name, "mission": m, "uid": uid}
	var md: Dictionary = db.models.get(model_id, {})
	return {"category": md.get("category", ""), "id": model_id, "name": md.get("name", "?"), "text": md.get("text", ""),
		"attribute": md.get("attribute", ""), "uid": uid}


static func back_info(category: String = "back", text: String = "") -> Dictionary:
	var t := text
	if t == "":
		t = {"mission": "Missão", "treasure": "Tesouro"}.get(category, "Ação")
	return {"back": true, "back_category": category if category != "action" else "back", "back_text": t}
