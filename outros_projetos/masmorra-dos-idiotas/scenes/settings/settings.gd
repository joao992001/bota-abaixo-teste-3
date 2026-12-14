## Configurações: animações, velocidade, volumes (geral, música, efeitos) e modo de desenvolvimento.
extends Control

const Style := preload("res://ui/style.gd")


func setup(_p: Dictionary) -> void:
	var v := Style.vbox(14)
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(v)
	var top := Style.hbox()
	top.add_child(Style.button("‹ Voltar", func(): App.goto("menu"), 24, 64))
	var t := Style.title("Configurações", 36)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)
	v.add_child(top)
	var body := Style.vbox(14)
	v.add_child(Style.scroll_v(body))
	body.add_child(_check("Animações", "animations"))
	body.add_child(_check("Pausa curta ao fim de cada aventura", "pause_after_adventure"))
	body.add_child(_slider("Velocidade (bots e animações)", "speed", 0.5, 3.0, 0.25))
	body.add_child(_slider("Volume geral", "vol_master", 0.0, 1.0, 0.05))
	body.add_child(_slider("Música", "vol_music", 0.0, 1.0, 0.05))
	body.add_child(_slider("Efeitos", "vol_sfx", 0.0, 1.0, 0.05))
	body.add_child(_check("Modo de desenvolvimento (depuração e justificativas dos bots)", "dev_mode"))
	body.add_child(Style.label("Sons e música são sintetizados pelo próprio projeto (tools/gerar_sons.py).", 18, Style.STONE))
	if App.has_save():
		body.add_child(Style.button("Apagar partida salva", func():
			App.delete_save()
			App.goto("settings"), 22, 64))
	body.add_child(Style.label("Dados salvos em: " + ProjectSettings.globalize_path("user://"), 16, Style.STONE))


func _check(text: String, key: String) -> CheckButton:
	var c := CheckButton.new()
	c.text = text
	c.add_theme_font_size_override("font_size", 24)
	c.custom_minimum_size = Vector2(0, 64)
	c.button_pressed = bool(App.settings[key])
	c.toggled.connect(func(on):
		App.settings[key] = on
		App.save_settings())
	return c


func _slider(text: String, key: String, a: float, b: float, st: float) -> Control:
	var v := Style.vbox(4)
	var lab := Style.label("%s: %.2f" % [text, float(App.settings[key])], 22)
	v.add_child(lab)
	var s := HSlider.new()
	s.min_value = a
	s.max_value = b
	s.step = st
	s.value = float(App.settings[key])
	s.custom_minimum_size = Vector2(0, 52)
	s.value_changed.connect(func(val):
		App.settings[key] = val
		lab.text = "%s: %.2f" % [text, val]
		App.save_settings())
	v.add_child(s)
	return v
