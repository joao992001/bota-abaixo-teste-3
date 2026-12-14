## Biblioteca de cartas: todos os modelos por categoria, com quantidades; toque para ampliar.
extends Control

const Style := preload("res://ui/style.gd")
const CardView := preload("res://ui/card_view.gd")

var grid: GridContainer
var zoom_layer: Control


func setup(_p: Dictionary) -> void:
	var v := Style.vbox(10)
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(v)
	var top := Style.hbox()
	top.add_child(Style.button("‹ Voltar", func(): App.goto("menu"), 24, 64))
	var t := Style.title("Biblioteca de cartas", 34)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)
	v.add_child(top)
	var tabs := HFlowContainer.new()
	for cat in [["mission", "Missões (24)"], ["resource", "Recursos (80)"], ["trick", "Truques (28)"], ["complication", "Complicações (28)"], ["treasure", "Tesouros (60)"]]:
		var c: String = cat[0]
		tabs.add_child(Style.button(cat[1], func(): _show(c), 20, 56))
	v.add_child(tabs)
	grid = GridContainer.new()
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	v.add_child(Style.scroll_v(grid))
	zoom_layer = Control.new()
	zoom_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	zoom_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(zoom_layer)
	_show("mission")


func _show(cat: String) -> void:
	for c in grid.get_children():
		c.queue_free()
	grid.columns = max(2, int((get_viewport_rect().size.x - 40) / 165))
	var items: Array = []
	match cat:
		"mission":
			for id in App.db.mission_order:
				items.append([CardView.info_for_model(App.db, id), 1])
		"resource":
			for id in App.db.resource_ids:
				items.append([CardView.info_for_model(App.db, id), App.db.models[id].copies])
		"trick":
			for id in App.db.trick_ids:
				items.append([CardView.info_for_model(App.db, id), App.db.models[id].copies])
		"complication":
			for id in App.db.complication_ids:
				items.append([CardView.info_for_model(App.db, id), App.db.models[id].copies])
		"treasure":
			for d in App.db.treasure_distribution:
				items.append([{"category": "treasure", "id": "TS%d" % d.value, "name": "Tesouro", "value": d.value}, d.count])
	for it in items:
		var box := Style.vbox(2)
		var cv := CardView.new()
		cv.setup(it[0], "m")
		cv.tapped.connect(_zoom)
		box.add_child(cv)
		box.add_child(Style.label("× %d" % it[1], 18, Style.PARCH_2, HORIZONTAL_ALIGNMENT_CENTER, false))
		grid.add_child(box)


func _zoom(v) -> void:
	var bg := ColorRect.new()
	bg.color = Color(0, 0, 0, 0.75)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.gui_input.connect(func(ev):
		if ev is InputEventMouseButton and ev.pressed:
			bg.queue_free())
	zoom_layer.add_child(bg)
	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.add_child(cc)
	var cv := CardView.new()
	cv.setup(v.info, "l")
	cv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sz: Vector2 = get_viewport_rect().size
	var sc: float = min(1.0, min((sz.x - 40) / CardView.SIZES.l.x, (sz.y - 120) / CardView.SIZES.l.y))
	cv.custom_minimum_size = CardView.SIZES.l * sc
	cc.add_child(cv)


func on_back() -> void:
	if zoom_layer.get_child_count() > 0:
		for c in zoom_layer.get_children():
			c.queue_free()
	else:
		App.goto("menu")
