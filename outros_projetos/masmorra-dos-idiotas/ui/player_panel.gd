## Painel público de um participante: nome, Tesouros (quantidade), Dívidas, cartas na mão e papel.
extends PanelContainer

const Style := preload("res://ui/style.gd")

var name_l: Label
var info_l: Label
var role_l: Label


func _init() -> void:
	custom_minimum_size = Vector2(150, 118)
	var v := Style.vbox(2)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(v)
	name_l = Style.label("", 19, Style.GOLD_LIGHT, HORIZONTAL_ALIGNMENT_LEFT, false)
	name_l.clip_text = true
	info_l = Style.label("", 17, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, true)
	role_l = Style.label("", 16, Style.PARCH_2, HORIZONTAL_ALIGNMENT_LEFT, false)
	v.add_child(name_l)
	v.add_child(info_l)
	v.add_child(role_l)


func show_player(e, p: int, role: String, deciding: bool, is_viewer: bool) -> void:
	var pl: Dictionary = e.s.players[p]
	var dt := 0
	for d in pl.debts:
		dt += int(d.value)
	name_l.text = ("» " if role == "aventureiro" else "") + pl.name
	info_l.text = "Tesouros: %d · Mão: %d\nDívidas: %d%s" % [pl.treasures.size(), pl.hand.size(), dt, "" if pl.kind == "human" else " · bot"]
	var rn := {"aventureiro": "Aventureiro", "sabotador": "Sabotador", "contestador": "Contestador", "reserva": "Reserva",
		"sabotador ✓": "Sabotou", "contestador ✓": "Contestou"}
	role_l.text = rn.get(role, "") + ("  (decidindo…)" if deciding else "")
	var bg: Color = Style.WOOD_2
	var border := Color(Style.GOLD, 0.3)
	if role == "aventureiro":
		bg = Style.CAT_COLORS.mission.darkened(0.45)
	elif role.begins_with("sabotador"):
		bg = Style.CAT_COLORS.complication.darkened(0.55)
	elif role.begins_with("contestador"):
		bg = Style.CAT_COLORS.resource.darkened(0.45)
	if deciding:
		border = Style.GOLD_LIGHT
	if is_viewer:
		border = Color.WHITE
	add_theme_stylebox_override("panel", Style.flat(bg, border, 3 if (deciding or is_viewer) else 1, 10, 8))
