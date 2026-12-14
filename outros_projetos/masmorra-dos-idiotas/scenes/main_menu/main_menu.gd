## Tela inicial.
extends Control

const Style := preload("res://ui/style.gd")
const CardView := preload("res://ui/card_view.gd")


func setup(_p: Dictionary) -> void:
	var col := Style.vbox(16)
	col.set_anchors_preset(Control.PRESET_FULL_RECT)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(col)
	var center := CenterContainer.new()
	center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var inner := Style.vbox(14)
	inner.custom_minimum_size = Vector2(min(620, get_viewport_rect().size.x - 40), 0)
	center.add_child(inner)
	col.add_child(Style.scroll_v(center))
	var deco := Style.hbox(-30)
	deco.alignment = BoxContainer.ALIGNMENT_CENTER
	for m in ["M07", "R43", "T10", "C11"]:
		var cv := CardView.new()
		cv.setup(CardView.info_for_model(App.db, m), "xs")
		cv.rotation_degrees = [-10, -3, 4, 11][deco.get_child_count()]
		cv.mouse_filter = Control.MOUSE_FILTER_IGNORE
		deco.add_child(cv)
	inner.add_child(deco)
	inner.add_child(Style.title("Masmorra\ndos Idiotas", 64))
	inner.add_child(Style.label("Blefe, dedução e aventureiros incompetentes", 24, Style.PARCH_2, HORIZONTAL_ALIGNMENT_CENTER))
	inner.add_child(Style.label("Protótipo de playtest v1.0", 18, Style.STONE, HORIZONTAL_ALIGNMENT_CENTER))
	if App.has_save():
		inner.add_child(Style.button("Continuar partida salva", func(): App.goto("match", {"load": true}), 30, 84))
	inner.add_child(Style.button("Jogar (contra bots)", func(): App.goto("setup", {"mode": "bots"}), 30, 84))
	inner.add_child(Style.button("Partida personalizada", func(): App.goto("setup", {"mode": "custom"})))
	inner.add_child(Style.button("Multiplayer local (passar o aparelho)", func(): App.goto("setup", {"mode": "local"})))
	inner.add_child(Style.button("Laboratório de testes", func(): App.goto("lab")))
	inner.add_child(Style.button("Biblioteca de cartas", func(): App.goto("library")))
	inner.add_child(Style.button("Como jogar", func(): App.goto("rules")))
	inner.add_child(Style.button("Configurações", func(): App.goto("settings")))
	if App.settings.dev_mode:
		inner.add_child(Style.label("Modo de desenvolvimento ATIVO", 20, Style.CAT_COLORS.complication, HORIZONTAL_ALIGNMENT_CENTER))
