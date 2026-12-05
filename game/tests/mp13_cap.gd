extends RefCounted
## MP13 — evidências em JOGO de verdade (60 q/s, um quadro por passo de física):
##   --mp13cap=DIR   (env MP13CAP_SO=ab,zoom_estavel,zoom_mp13,escuro,luta,luta_zoom — padrão: todas)
## ab / zoom_* / escuro: arena rig_lab (duas pistas iguais); P1 (cima) = Marretão ESTÁVEL, P2 (baixo) = Marretão MP13,
## os DOIS recebem os MESMOS comandos no mesmo quadro (roteiro abaixo). A física dos dois tem de ser idêntica (o rig só
## lê): a telemetria grava a diferença de posição/estado de golpe por quadro.
## luta / luta_zoom: Derruba de verdade no canteiro_obras com 4 bots; P1 = Marretão MP13 (bot), P2 = Marretão estável.

var d        # driver de testes
var main
var cl: CanvasLayer
var rotulos: Array = []
var tel: Array = []

const ROTEIRO := [
	["guarda", 40, {}],
	["corre → freada", 46, {"right": true}], ["corre → freada", 30, {}],
	["virada e corre", 28, {"left": true}], ["virada e corre", 30, {}],
	["vira de volta", 4, {"right": true}], ["guarda", 24, {}],
	["pulo alto", 14, {"jump": true}], ["pulo alto", 56, {}],
	["pulo curto", 3, {"jump": true}], ["pulo curto", 44, {}],
	["rápido ×3 (combo)", 2, {"hammer": true}], ["rápido ×3 (combo)", 12, {}], ["rápido ×3 (combo)", 2, {"hammer": true}],
	["rápido ×3 (combo)", 12, {}], ["rápido ×3 (combo)", 2, {"hammer": true}], ["rápido ×3 (combo)", 40, {}],
	["pesado", 2, {"heavy": true}], ["pesado", 66, {}],
	["guarda", 50, {}], ["pesado carregado", 44, {"heavy": true}], ["pesado carregado", 66, {}],
	["rápido para cima", 2, {"up": true, "hammer": true}], ["rápido para cima", 36, {"up": true}],
	["guarda", 20, {"up": true}], ["pesado para cima", 2, {"up": true, "heavy": true}], ["pesado para cima", 64, {"up": true}], ["guarda", 10, {}],
	["no ar: golpe para baixo", 10, {"jump": true}], ["no ar: golpe para baixo", 6, {}],
	["no ar: golpe para baixo", 2, {"down": true, "hammer": true}], ["no ar: golpe para baixo", 50, {"down": true}],
	["esquiva para trás", 2, {"dodge": true, "left": true}], ["esquiva para trás", 40, {}],
	["esquiva para frente", 2, {"dodge": true, "right": true}], ["esquiva para frente", 40, {}],
	["corre → pesado no degrau", 34, {"right": true}], ["corre → pesado no degrau", 2, {"heavy": true, "right": true}],
	["corre → pesado no degrau", 70, {}],
	["sobe o degrau", 10, {"right": true, "jump": true}], ["sobe o degrau", 30, {"right": true}], ["sobe o degrau", 40, {}],
	["guarda", 50, {}],
]


func _init(driver) -> void:
	d = driver
	main = driver.main


func _limpa_cl() -> void:
	if cl != null and is_instance_valid(cl):
		cl.queue_free()
	cl = CanvasLayer.new()
	cl.layer = 90
	main.add_child(cl)
	rotulos.clear()


func _rotulo(s: String, p: Vector2, tam := 30, cor := Color("#2a2420"), fundo := Color(1, 1, 1, 0.0)) -> Label:
	var l := Label.new()
	l.text = s
	l.position = p
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", cor)
	if fundo.a > 0.0:
		var sb := StyleBoxFlat.new()
		sb.bg_color = fundo
		sb.set_content_margin_all(8)
		l.add_theme_stylebox_override("normal", sb)
	cl.add_child(l)
	rotulos.append(l)
	return l


## Partida de duas pistas (rig_lab): os dois de Marretão; o P2 (pista de baixo) com o corpo MP13.
func _partida_ab() -> void:
	main.go_menu()
	await d.frames(2)
	PlayerInput.virtual = {"v0": {}, "v1": {}}
	main.mode = "demolicao"
	main.go_join()
	await d.frames(2)
	await d.tap("v0", "jump")
	await d.tap("v1", "jump")
	var tem := false
	for a in main.demo.cfg["arenas"]:
		tem = tem or a["id"] == "rig_lab"
	if not tem:   # arena só de laboratório: entra na lista em tempo de execução (modos.json intacto)
		main.demo.cfg["arenas"].append({"id": "rig_lab", "nome": "Laboratório do rig", "dica": "Mesmos comandos nas duas pistas", "musica": "fabrica"})
	for k in 2:
		main.players[k]["model"] = 0
	main.rng.seed = 20261205
	main.game_mode = "derruba"
	main.demo.lives_setting = 99
	main.event_level = 0
	main.arena_choice = "rig_lab"
	main.mp13 = true
	main.mp13_so = 1
	main.start_match()
	main.demo.start_round()
	main.state = main.S.RUN
	main.countdown = 0.0
	main.timer = 99999.0
	if main.demo.etapas != null:
		main.demo.etapas.ativo = false
	if main.demo.spells != null:
		main.demo.spells.spawn_t = 99999.0
		main.demo.spells.boxes.clear()
	main.hud.visible = false
	for k in 2:
		var rb: CharacterBody2D = main.robots[k]
		rb.active = true
		rb.invuln = 0.0
		rb.position = Vector2(224.0, [512.0, 1088.0][k])
		rb.velocity = Vector2.ZERO
		rb.own_vx = 0.0
		rb.facing = 1
	await d.frames(40)


func _grava(dir: String, f: int) -> void:
	await RenderingServer.frame_post_draw
	var img: Image = d.get_viewport().get_texture().get_image()
	img.save_jpg(dir.path_join("q_%05d.jpg" % f), 0.9)


## Roteiro A/B. camera: "tudo" (as duas pistas a 1×) · "estavel"/"mp13" (segue aquele robô ampliado).
func ab(dir: String, camera: String, escuro := false) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	await _partida_ab()
	var r0: CharacterBody2D = main.robots[0]
	var r1: CharacterBody2D = main.robots[1]
	var rg = r1.get_node_or_null("rig_mp13")
	if rg == null:
		print("MP13CAP;ERRO;sem rig no P2")
		return
	if escuro:
		main.bg.modulate = Color("#34323c")
	_limpa_cl()
	var claro := Color("#f4efe6") if escuro else Color("#2a2420")
	var seg_l := _rotulo("", Vector2(40, 20), 34, claro)
	if camera == "tudo":
		_rotulo("ESTÁVEL (atual)", Vector2(40, 330), 30, Color("#f4efe6"), Color(0.16, 0.15, 0.2, 0.85))
		_rotulo("MP13 (novo, arte aprovada)", Vector2(40, 900), 30, Color("#f4efe6"), Color(0.75, 0.25, 0.2, 0.9))
	else:
		_rotulo("ESTÁVEL (atual)" if camera == "estavel" else "MP13 (novo)", Vector2(40, 980), 34, Color("#f4efe6"),
			Color(0.16, 0.15, 0.2, 0.85) if camera == "estavel" else Color(0.75, 0.25, 0.2, 0.9))
	var alvo_r: CharacterBody2D = r0 if camera == "estavel" else r1
	var cam_c := Vector2.ZERO
	var z := 2.5
	tel = ["quadro;segmento;comandos;x_estavel;x_mp13;dy_pistas;atk_estavel;atk_mp13;atk_t_mp13;acerto_mp13;congelado;chao_mp13;rosto;marreta_x;marreta_y;rig_ms"]
	var f := 0
	var difs := 0
	for seg in ROTEIRO:
		var cmd: Dictionary = seg[2]
		for q in int(seg[1]):
			for dv in ["v0", "v1"]:
				for k in ["left", "right", "up", "down", "jump", "hammer", "heavy", "dodge"]:
					d.vset(dv, k, bool(cmd.get(k, false)))
			seg_l.text = "%s   ·   quadro %d" % [String(seg[0]), f]
			if camera == "tudo":
				main.cam_lock = [1.0, Vector2(960, 600)]
			else:
				var alvo_c: Vector2 = alvo_r.global_position + Vector2(40, -60)
				cam_c = alvo_c if cam_c == Vector2.ZERO else cam_c.lerp(alvo_c, 0.15)
				main.cam_lock = [z, cam_c]
			await d.frames(1)
			await _grava(dir, f)
			var mp: Vector2 = rg.marreta_no_robo()
			var dif := absf(r0.position.x - r1.position.x) > 0.01 or String(r0.atk) != String(r1.atk) or absf((r1.position.y - r0.position.y) - 576.0) > 0.01
			if dif:
				difs += 1
			tel.append("%d;%s;%s;%.2f;%.2f;%.2f;%s;%s;%.4f;%d;%d;%d;%s;%.1f;%.1f;%.3f" % [f, String(seg[0]), "+".join(cmd.keys()),
				r0.position.x, r1.position.x, r1.position.y - r0.position.y, String(r0.atk), String(r1.atk), float(r1.atk_t),
				int(r1.atk_hit), int(float(r1.hitstop) > 0.0), int(r1.is_on_floor()), String(rg.rosto), mp.x, mp.y,
				float(rg.relatorio()["ms_medio"])])
			f += 1
	for dv in ["v0", "v1"]:
		PlayerInput.virtual[dv] = {}
	main.cam_lock = []
	main.bg.modulate = main.bg_tint()
	var fa := FileAccess.open(dir.path_join("telemetria.csv"), FileAccess.WRITE)
	fa.store_string("\n".join(tel) + "\n")
	fa.close()
	print("MP13CAP;%s;quadros=%d;fisica_diferente_em=%d;rig_ms=%s" % [dir.get_file(), f, difs, JSON.stringify(rg.relatorio())])
	cl.queue_free()


## Luta livre: Derruba de verdade (canteiro_obras), 4 bots; P1 = Marretão MP13, P2 = Marretão estável.
func luta(dir: String, segundos: float, zoom: bool) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	main.go_menu()
	await d.frames(2)
	PlayerInput.virtual = {}
	main.mode = "demolicao"
	main.game_mode = "derruba"
	main.arena_choice = "canteiro_obras"
	main.go_join()
	await d.frames(2)
	main.bot_level = 2
	for k in 4:
		main.add_bot()
	main.players[0]["model"] = 0
	main.players[1]["model"] = 0
	main.rng.seed = 20261205
	main.demo.lives_setting = 9
	main.event_level = 1
	main.mp13 = true
	main.mp13_so = 0
	main.start_match()
	await d.demo_round()
	main.hud.visible = true
	_limpa_cl()
	_rotulo("P1 = Marretão MP13 (novo)  ·  P2 = Marretão estável  ·  bots, Derruba de verdade", Vector2(40, 64), 26,
		Color("#f4efe6"), Color(0.16, 0.15, 0.2, 0.8))
	var cam_c := Vector2.ZERO
	var n := int(segundos * 60.0)
	var rg_ms := {}
	for f in n:
		if zoom and main.robots.size() > 0 and is_instance_valid(main.robots[0]) and main.robots[0].alive and main.robots[0].visible:
			var alvo_c: Vector2 = main.robots[0].global_position + Vector2(30, -70)
			cam_c = alvo_c if cam_c == Vector2.ZERO or cam_c.distance_to(alvo_c) > 700.0 else cam_c.lerp(alvo_c, 0.12)
			main.cam_lock = [2.2, cam_c]
		elif zoom:
			main.cam_lock = []
		await d.frames(1)
		await _grava(dir, f)
		if main.robots.size() > 0 and is_instance_valid(main.robots[0]) and main.robots[0].has_node("rig_mp13"):
			rg_ms = main.robots[0].get_node("rig_mp13").relatorio()
	main.cam_lock = []
	print("MP13CAP;%s;quadros=%d;rig_ms=%s" % [dir.get_file(), n, JSON.stringify(rg_ms)])
	cl.queue_free()


func provas(dir: String) -> void:
	var so := OS.get_environment("MP13CAP_SO")
	var quer := func(nome: String) -> bool: return so == "" or nome in so.split(",")
	if quer.call("ab"):
		await ab(dir.path_join("ab"), "tudo")
	if quer.call("zoom_estavel"):
		await ab(dir.path_join("zoom_estavel"), "estavel")
	if quer.call("zoom_mp13"):
		await ab(dir.path_join("zoom_mp13"), "mp13")
	if quer.call("escuro"):
		await ab(dir.path_join("escuro"), "tudo", true)
	if quer.call("luta"):
		await luta(dir.path_join("luta"), 24.0, false)
	if quer.call("luta_zoom"):
		await luta(dir.path_join("luta_zoom"), 24.0, true)
	main.mp13 = false
	main.mp13_so = -1
