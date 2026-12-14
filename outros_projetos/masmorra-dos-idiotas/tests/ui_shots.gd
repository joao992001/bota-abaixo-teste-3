## Capturas de tela para revisão visual:  godot --path . --resolution 720x1280 -- --ui-shots=<pasta>
extends Node

const BotAgent := preload("res://ai/bot_agent.gd")
const Observation := preload("res://ai/player_observation.gd")

var out := ""


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--ui-shots="):
			out = a.substr(11)
	DirAccess.make_dir_recursive_absolute(out)
	App.settings.vol_music = 0.0
	App.settings.animations = false
	_run()


func frames(n: int = 3) -> void:
	for i in n:
		await get_tree().process_frame


func shot(name: String) -> void:
	await frames(4)
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(out.path_join(name + ".png"))
	print("[shot] ", name)


func _run() -> void:
	await frames(5)
	await shot("01_menu")
	App.goto("setup", {"mode": "custom"})
	await shot("02_setup")
	App.goto("library")
	await frames(2)
	App.main.current._show("trick")
	await shot("03_biblioteca")
	App.main.current._zoom(App.main.current.grid.get_child(9).get_child(0))
	await shot("04_carta_ampliada")
	var setup := [{"name": "Ana", "kind": "human"}, {"name": "Bot Calculista", "kind": "bot", "personality": "calculista"},
		{"name": "Bot Mentiroso", "kind": "bot", "personality": "mentiroso"}, {"name": "Bot Vingativo", "kind": "bot", "personality": "vingativo"}]
	App.settings.dev_mode = true
	App.goto("match", {"setup": setup, "overrides": {}, "seed": 77, "hotseat": false})
	await frames(3)
	var m = App.main.current
	await _play_until(m, 0, "declare", 1)
	await shot("05_partida_declarar")
	await _play_until(m, 0, "commit", 1)
	await shot("06_partida_comprometer")
	if m.hand_row.get_child_count() > 0:
		var cv = m.hand_row.get_child(0)
		var o := {}
		for opt in m.e.s.pending.options:
			if str(opt.get("card", "")) == cv.info.uid:
				o = opt
		m._zoom(cv.info, o, "commit")
		await shot("07_zoom_escolher")
		m._close_overlays()
	# avança até uma decisão de outro tipo (intervenção como Contestador ou Truque)
	await _play_until(m, 0, "offer_contestador", 40)
	await shot("08_partida_intervencao")
	m._show_debug()
	await shot("08b_depuracao")
	m._close_overlays()
	await _play_until(m, 0, "__none__", 400)
	await frames(10)
	await shot("10_resultado")
	App.goto("match", {"setup": [{"name": "Ana", "kind": "human"}, {"name": "Bruno", "kind": "human"}, {"name": "Carla", "kind": "human"}], "overrides": {}, "seed": 3, "hotseat": true})
	await frames(4)
	await shot("09_passar_aparelho")
	App.goto("lab")
	await frames(2)
	var lab = App.main.current
	lab.games_edit.text = "40"
	lab.compare_cb.button_pressed = true
	lab.ov_edit.text = "{\"copies_override\": {\"T10\": 2}}"
	lab._start()
	while lab.runner != null:
		await frames(1)
	await frames(3)
	lab.get_child(0).get_child(1).scroll_vertical = 900
	await shot("11_laboratorio")
	get_tree().quit()


## Joga (humano por um bot) até o humano `p` receber uma decisão do tipo `type`.
func _play_until(m, p: int, type: String, max_human: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	var agent := BotAgent.new(App.db, "calculista", "normal", rng)
	var n := 0
	var guard := 0
	while guard < 50000:
		guard += 1
		await get_tree().process_frame
		if App.main.current_name != "match":
			return
		m = App.main.current
		var req: Dictionary = m.e.s.pending
		if req.is_empty() or not m.e.is_human(int(req.player)):
			continue
		if int(req.player) == p and req.type == type:
			return
		if n >= max_human:
			return
		var obs := Observation.build(m.e, int(req.player))
		var r: Dictionary = agent.decide(obs, Observation.sanitize_request(req))
		m._choose(str(r.id))
		n += 1
