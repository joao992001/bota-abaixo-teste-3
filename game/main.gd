extends Node2D
## Partida: MENU → MODO → ARENA → AJUSTES → ENTRADA → RODADA → PLACAR → (próxima rodada | VITÓRIA).
## Regras de cada modo em modes/demolicao.gd + data/modos.json (modos: derruba, batata, rei, fuga).
## Debug: F1 hitboxes/info · F2 pula fase · F5 jogador parado · F6 câmera lenta.

const Level := preload("res://level/level.gd")
const Background := preload("res://level/background.gd")
const Robot := preload("res://player/robot.gd")
const Hud := preload("res://ui/hud.gd")
const Debris := preload("res://fx/debris.gd")
const RobotVis := preload("res://player/robot_visual.gd")
const Demolicao := preload("res://modes/demolicao.gd")
const Bots := preload("res://modes/bots.gd")
const Menus := preload("res://ui/menus.gd")
const Eventos := preload("res://modes/eventos.gd")
const Laboratorio := preload("res://ui/laboratorio.gd")
const RigNovo := preload("res://player/rig/rig_novo.gd")
const RigMa02 := preload("res://player/rig/rig_ma02.gd")
const T := 64

enum S { JOIN, RUN, SCORE, WIN, MENU, MODES, HOWTO, OPTIONS, ARENAS, AJUSTES, EVENTOS, CONTROLES, INTRO, CONFIGPAD, SELSPELLS, SELEVENTOS, DETONAR, TESTPAD }
var state := S.INTRO   # abre com a intro animada (os testes pulam direto para a entrada)
var paused := false
const MENU_STATES := [S.MENU, S.MODES, S.HOWTO, S.OPTIONS, S.ARENAS, S.AJUSTES, S.EVENTOS, S.CONTROLES, S.INTRO, S.CONFIGPAD, S.SELSPELLS, S.SELEVENTOS, S.DETONAR, S.TESTPAD]
var sandbox := false          # LABORATÓRIO: ambiente de testes (respawn infinito, rodada sem fim)
var lab: Node = null
## RC05 (experimental, reversível): `--rc05` veste o Marretão com o rig articulado (data/rigs/marretao_rc05.json) nas
## partidas; sem a flag o jogo é o oficial. `--rc05=N` = só o jogador N (os outros Marretões ficam oficiais: comparação).
var rc05 := false
var rc05_so := -1
## DV08 · MA02 (experimental, reversível): `--ma02` veste o Marretão com o rig da arte MA02 V2.0 (data/rigs/marretao_ma02.json,
## game/player/rig/rig_ma02.gd); sem a flag o jogo é o oficial. `--ma02=N` = só o jogador N (comparação lado a lado).
var ma02 := false
var ma02_so := -1
var lab_mode := false        # LABORATÓRIO aberto
var perf_acc := {}             # tempo gasto por parte (medição --perf)
var lost_pads: Array = []      # jogadores cujo controle desconectou no meio da partida (índices)
var timer := 0.0
var round_no := 0
var players: Array = []      # {dev, color, score, piece, sel, unlock, cursor, ghost, placed, rep}
var robots: Array = []
var finish_order: Array = []
var countdown := 0.0
var end_delay := -1.0
var winner := -1
var debug := false
var floaters: Array = []     # textos flutuantes {pos, text, color, t}
var puffs: Array = []        # poeira {pos, t, r}
var impacts: Array = []      # estouro de impacto dos golpes {pos, dir, s, t, rot}
var sparks: Array = []       # estrelinhas {pos, vel, t, rot}
var shake_amt := 0.0
var shake_on := true          # OPÇÕES > tremor da tela
var door_open := 0.0
var mode := "demolicao"      # motor das partidas (o modo de jogo escolhido fica em game_mode)
var demo: Node
var events: Node2D = null   # eventos dinâmicos (modes/eventos.gd)
var bots: Node
var menus: Node
var fall_log: Array = []
var self_falls := 0          # quedas sem ter levado golpe nos últimos 2 s (bots: deve ficar perto de 0)
var arena_choice := "sorteio"
var game_mode := "derruba"       # modo escolhido no menu: derruba, batata, rei, fuga (data/modos.json → modos)
var event_level := 2             # AJUSTES: 0 desligados, 1 poucos, 2 normal, 3 caos   # arena da Demolição: "sorteio" ou o id do .lvl
var bot_level := 1            # 0 fácil, 1 médio, 2 difícil (M na entrada)
var match_over := false
var cam_lock: Array = []      # [zoom, centro] fixa a câmera (capturas de animação)

var world: Node2D
var level: Level
var bg: Background
var bg_layer: CanvasLayer
var camera: Camera2D
var robots_root: Node2D
var overlay: Node2D
var hud: Hud
var rng := RandomNumberGenerator.new()
var cam_zoom := 1.0
var cam_center := Vector2(960, 512)
var cam_vel := Vector2.ZERO        # câmera adaptativa: mola suave (sem tremer nem pular de um lado para o outro)
const CAM_MAX := 1.9

func _ready() -> void:
	rng.randomize()
	bg_layer = CanvasLayer.new()
	bg_layer.layer = -1
	add_child(bg_layer)
	bg = Background.new()
	bg_layer.add_child(bg)
	camera = Camera2D.new()
	camera.position = Vector2(960, 540)
	add_child(camera)
	camera.make_current()
	world = Node2D.new()
	world.position = Vector2(0, Data.ARENA_Y)
	add_child(world)
	level = Level.new()
	world.add_child(level)
	level.load_level("canteiro")
	events = Eventos.new()
	events.setup(self)
	world.add_child(events)
	robots_root = Node2D.new()
	world.add_child(robots_root)
	for a in OS.get_cmdline_user_args():
		if a == "--rc05" or a.begins_with("--rc05="):
			rc05 = true
			rc05_so = int(a.substr(7)) - 1 if a.begins_with("--rc05=") else -1
	if OS.get_environment("BA_RC05") != "":
		rc05 = true
	robots_root.child_entered_tree.connect(_rc05_anexa)
	for a in OS.get_cmdline_user_args():
		if a == "--ma02" or a.begins_with("--ma02="):
			ma02 = true
			ma02_so = int(a.substr(7)) - 1 if a.begins_with("--ma02=") else -1
	if OS.get_environment("BA_MA02") != "":
		ma02 = true
	robots_root.child_entered_tree.connect(_ma02_anexa)
	overlay = Node2D.new()
	overlay.draw.connect(_draw_overlay)
	world.add_child(overlay)
	var hud_layer := CanvasLayer.new()
	add_child(hud_layer)
	hud = Hud.new()
	hud.main = self
	hud_layer.add_child(hud)
	demo = Demolicao.new()
	demo.setup(self)
	add_child(demo)
	bots = Bots.new()
	bots.setup(self)
	add_child(bots)
	menus = Menus.new()
	menus.setup(self)
	selecao.setup(self)
	fim.setup(self)
	perfil.carregar()
	add_child(menus)
	lab = Laboratorio.new()
	lab.setup(self)
	add_child(lab)
	PlayerInput.pad_changed.connect(_on_pad_changed)
	var args := OS.get_cmdline_user_args()
	for a in args:
		if a == "--autotest" or a.begins_with("--shot") or a.begins_with("--anim") or a.begins_with("--demo") or a.begins_with("--menus") or a.begins_with("--arenas") or a.begins_with("--video") or a.begins_with("--stats") or a.begins_with("--perf") or a.begins_with("--cargueiro") or a.begins_with("--estudo") or a.begins_with("--spells") or a.begins_with("--eventos=") or a.begins_with("--elenco=") or a.begins_with("--fase=") or a.begins_with("--equipa=") or a.begins_with("--mechas=") or a.begins_with("--hud=") or a.begins_with("--manometro=") or a.begins_with("--projetos=") or a.begins_with("--luta=") or a.begins_with("--parede") or a.begins_with("--intro") or a.begins_with("--maquete") or a.begins_with("--robos") or a.begins_with("--combate") or a.begins_with("--rc02") or a.begins_with("--rig") or a.begins_with("--capab") or a.begins_with("--ma02lab") or a.begins_with("--lab") or a.begins_with("--pulo") or a.begins_with("--prancha") or a.begins_with("--canteiro") or a.begins_with("--espiar"):
			state = S.JOIN   # testes e capturas começam direto na entrada de jogadores
			var scr: GDScript = load("res://tests/driver.gd")
			if scr == null or not scr.can_instantiate():
				push_error("driver de testes não compilou")
				get_tree().quit(3)   # não fica parado esperando
				return
			var drv: Node = scr.new()
			drv.main = self
			add_child(drv)
			break
	if state == S.MENU:
		load_arena("demolicao")
		load_options()

## Opções salvas no computador (user://opcoes.cfg).
## Controle conectou/desconectou. Na entrada, quem perdeu o controle sai; na partida, o jogo pausa
## até o controle voltar (o mesmo, ou qualquer outro livre apertando START/PULAR).
func _on_pad_changed(dev: String, connected: bool) -> void:
	var i: int = PlayerInput.slots.find(dev)
	if connected:
		if i >= 0:
			lost_pads.erase(i)
		return
	if i < 0:
		return
	if state == S.JOIN:
		players.remove_at(i)
		PlayerInput.slots.remove_at(i)
	elif state in [S.RUN, S.SCORE, S.WIN]:
		if not (i in lost_pads):
			lost_pads.append(i)
		if state != S.WIN:
			paused = true
			menus.pause_sel = 0

# ---------------------------------------------------------------- laboratório (testes)
## Quem cuida do modo de testes: o Laboratório (painel, tick, desenho).
func tester() -> Node:
	return lab

## Outro dispositivo apertou PULAR no Laboratório: entra na hora.
func _sandbox_join() -> void:
	if players.size() >= 4:
		return
	for dev in PlayerInput.all_devices():
		if dev in PlayerInput.slots or dev.begins_with("bot") or dev.begins_with("boneco") or PlayerInput.aliases.has(dev):
			continue
		if PlayerInput.dev_pressed(dev, "jump") and PlayerInput.twin_of(dev) == "":
			add_player(dev)
			_spawn_robot_for(players.size() - 1)
			return

## DV08 · MA02: robô Marretão entrando na partida → rig articulado da arte MA02 V2.0, filho do robô (some com ele).
## O robô (física, combate, controle) não muda: o rig só LÊ o estado dele; o visual oficial cede o desenho do corpo
## (e retoma sozinho nos casos que o rig não cobre: pendurado, escalando, armadura/mecha, armas de spell).
func _ma02_anexa(n: Node) -> void:
	if not ma02 or not (n is CharacterBody2D) or n.get("vis") == null or n.vis.rig_ext != null:
		return
	if Data.MODELS[posmod(int(n.vis.model), Data.MODELS.size())] != "marretao" or (ma02_so >= 0 and int(n.pid) != ma02_so):
		return
	var rg: Node2D = RigMa02.new()
	rg.name = "rig_ma02"
	rg.setup(n)
	rg.no_jogo = true
	n.add_child(rg)
	n.vis.rig_ext = rg

## RC05: robô Marretão entrando na partida → rig articulado vestido com a arte oficial, filho do robô (some com ele).
## O robô (física, combate, controle) não muda: o rig só LÊ o estado dele; o visual oficial cede o desenho do corpo.
func _rc05_anexa(n: Node) -> void:
	if not rc05 or not (n is CharacterBody2D) or n.get("vis") == null or n.get_node_or_null("rig_rc05") != null:
		return
	if Data.MODELS[posmod(int(n.vis.model), Data.MODELS.size())] != "marretao" or (rc05_so >= 0 and int(n.pid) != rc05_so):
		return
	var rg: Node2D = RigNovo.new()
	rg.name = "rig_rc05"
	rg.setup(n, "marretao", "marretao_rc05")
	rg.relogio_motor = true
	rg.debug = false
	rg.no_jogo = true
	n.add_child(rg)
	n.vis.rig_ext = rg

## Robô novo no meio da rodada (Laboratório): aparece pelo guindaste.
func _spawn_robot_for(i: int) -> void:
	var r: CharacterBody2D = Robot.new()
	r.setup(i, players[i]["color"], self, players[i]["model"])
	r.vis.skin = String(players[i].get("skin", ""))
	r.position = level.spawns.get(1, Vector2(960, 300))
	robots_root.add_child(r)
	robots.append(r)
	r.active = true
	r.hammer_left = 999
	demo.respawn(r)

## Laboratório: adiciona boneco de treino (fica parado, apanha) ou bot.
func sandbox_add(kind: String) -> void:
	if players.size() >= 4:
		Audio.play("menu_negado")
		return
	if kind == "bot":
		add_bot()
	else:
		var n := 0
		while PlayerInput.virtual.has("boneco%d" % n):
			n += 1
		var dev := "boneco%d" % n
		PlayerInput.virtual[dev] = {}
		add_player(dev)
		players[-1]["boneco"] = true
	_spawn_robot_for(players.size() - 1)
	Audio.play("menu_ok")

## Tira o último boneco/bot (só se for o último da lista, para não embaralhar os jogadores).
func sandbox_remove(kind: String) -> void:
	if players.size() <= 1 or not players[-1].get(kind, false):
		Audio.play("menu_negado")
		return
	var i := players.size() - 1
	PlayerInput.virtual.erase(players[i]["dev"])
	players.remove_at(i)
	PlayerInput.slots.remove_at(i)
	if i < robots.size():
		robots[i].queue_free()
		robots.remove_at(i)
	Audio.play("menu_voltar")

## Enquanto falta controle: um controle livre que apertar START ou PULAR assume o jogador.
func _reassign_lost_pads() -> bool:
	if lost_pads.is_empty():
		return false
	for dev in PlayerInput.all_devices():
		if dev in PlayerInput.slots or PlayerInput.is_keyboard(dev) or dev.begins_with("bot") or PlayerInput.aliases.has(dev):
			continue
		if PlayerInput.dev_pressed(dev, "start") or PlayerInput.dev_pressed(dev, "jump"):
			var i: int = lost_pads.pop_front()
			PlayerInput.slots[i] = dev
			players[i]["dev"] = dev
			PlayerInput.toasts.append({"text": "P%d agora joga com %s" % [i + 1, PlayerInput.pad_name(dev)], "t": 0.0, "ok": true, "dev": dev})
			Audio.play("menu_ok")
			return true
	return false

func save_options() -> void:
	var cf := ConfigFile.new()
	var full := DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
	cf.set_value("opcoes", "tela_cheia", full)
	cf.set_value("opcoes", "tremor", shake_on)
	cf.set_value("opcoes", "bots", bot_level)
	cf.set_value("opcoes", "musica", Audio.music_vol)
	cf.set_value("opcoes", "efeitos", Audio.sfx_vol)
	cf.set_value("opcoes", "vibracao", PlayerInput.vibration)
	cf.save("user://opcoes.cfg")

func load_options() -> void:
	var cf := ConfigFile.new()
	if cf.load("user://opcoes.cfg") != OK:
		return
	shake_on = cf.get_value("opcoes", "tremor", true)
	bot_level = cf.get_value("opcoes", "bots", 1)
	PlayerInput.vibration = cf.get_value("opcoes", "vibracao", true)
	Audio.set_volumes(cf.get_value("opcoes", "musica", 6), cf.get_value("opcoes", "efeitos", 8))
	if not cf.get_value("opcoes", "tela_cheia", true):
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)

## Volta ao menu principal: sem jogadores, arena da Demolição ao fundo.
func go_menu() -> void:
	if sandbox:
		tester().stop()
		sandbox = false
	paused = false
	lost_pads.clear()
	events.reset_round()
	_clear_robots()
	players.clear()
	PlayerInput.slots.clear()
	for k in PlayerInput.virtual.keys():
		if String(k).begins_with("bot"):
			PlayerInput.virtual.erase(k)
	if level.id != "demolicao":
		load_arena("demolicao")
	state = S.MENU

## Toda configuração (jogar, configurar mapa, selecionar mapa) termina AQUI, na escolha dos personagens.
## O aperto que trouxe para cá não vale nesta tela (antes o mesmo START da etapa VIDAS já pulava para DETONAR).
var join_f := -10
func go_join() -> void:
	state = S.JOIN
	join_f = Engine.get_physics_frames()

func player_color(p: int) -> Color:
	if p >= 0 and p < players.size():
		return Data.COLORS[players[p]["color"]]
	return Data.COLORS[clampi(p, 0, 3)]

# ---------------------------------------------------------------- loop
## Música de cada tela: o TEMA aprovado (Rock Cartoon Divertido, pack VB) em loop no menu e em todas as partidas, sem
## reiniciar entre telas; só a vitória tem a vinheta própria. Sem acelerar na tensão (mudaria o tom da música aprovada).
const TEMA := "rock_cartoon"
func _update_music() -> void:
	match state:
		S.WIN: Audio.music("vitoria", false)
		_: Audio.music(TEMA)

func _physics_process(dt: float) -> void:
	_update_music()
	if _reassign_lost_pads():
		return   # o START que assumiu o controle não conta como "continuar"
	menus._repeat_tick(dt)   # segurar direção repete nos menus (1× por quadro)
	if paused:
		if sandbox and tester().open:
			tester().update()
		else:
			menus.update_pause()
		hud.queue_redraw()
		overlay.queue_redraw()
		return
	if state in [S.RUN, S.SCORE]:
		for i in players.size():
			if sandbox and not players[i].get("bot", false) and PlayerInput.pressed(i, "start"):
				tester().toggle()   # no Laboratório, START abre o painel de testes
				return
			var esc_teclado: bool = PlayerInput.is_keyboard(PlayerInput.slots[i]) and PlayerInput.pressed(i, "back") if i < PlayerInput.slots.size() else false
			if not players[i].get("bot", false) and (PlayerInput.pressed(i, "start") or esc_teclado):
				paused = true
				menus.dono_pausa = PlayerInput.slots[i]   # quem pausou também mexe na pausa (além do principal)
				menus.pause_sel = 0
				Audio.play("menu_ok")
				return
	if state in MENU_STATES:
		menus.update(dt)
	world.visible = not (state in MENU_STATES)   # nos menus aparece o cenário próprio do menu, não o mapa
	match state:
		S.JOIN: _join_update()
		S.RUN:
			if sandbox:
				tester().tick()
				_sandbox_join()
			var t0 := Time.get_ticks_usec()
			bots.update(dt)
			var t1 := Time.get_ticks_usec()
			demo.update(dt)
			perf_acc["bots"] = perf_acc.get("bots", 0.0) + (t1 - t0) / 1000.0
			perf_acc["demo"] = perf_acc.get("demo", 0.0) + (Time.get_ticks_usec() - t1) / 1000.0
			if Perf.on:
				Perf.acc["bots"] = float(Perf.acc.get("bots", 0.0)) + (t1 - t0) / 1000.0
				Perf.add("demo_total", t1)
			var t2 := Time.get_ticks_usec()
			_run_update(dt)
			Perf.add("partida", t2)
		S.SCORE:
			timer -= dt
			if timer <= 0.0:
				_after_score()
		S.WIN:
			res_t += dt
			if demo.partida_unica():
				_resultados_update(dt)
			elif menus.pressed("back"):
				go_menu()
			else:
				for i in players.size():
					if PlayerInput.pressed(i, "start") or PlayerInput.pressed(i, "jump"):
						start_match()
						break
	for fl in floaters:
		fl["t"] += dt
	floaters = floaters.filter(func(x): return x["t"] < 1.2)
	for p in puffs:
		p["t"] += dt
	puffs = puffs.filter(func(x): return x["t"] < 0.45)
	for im in impacts:
		im["t"] += dt
	impacts = impacts.filter(func(x): return x["t"] < float(x.get("life", 0.2)))
	for s in sparks:
		s["t"] += dt
		s["pos"] += s["vel"] * dt
		s["vel"] *= 0.9
	sparks = sparks.filter(func(x): return x["t"] < 0.4)
	# portas do elevador abrem com robô por perto ou chegando
	var near := false
	for r in robots:
		if r.visible and r.position.distance_to(level.goal_rect.get_center()) < 170.0:
			near = true
	door_open = move_toward(door_open, 1.0 if near else 0.0, dt * 5.0)
	level.door_open = door_open
	_update_camera(dt)
	overlay.queue_redraw()
	hud.queue_redraw()

# ---------------------------------------------------------------- câmera
## Na corrida, aproxima para enquadrar todos os robôs ainda em jogo (1x a CAM_MAX); nas outras fases mostra a obra inteira.
func _update_camera(dt: float) -> void:
	var ao: Vector2 = level.area.position   # fases em etapas: a câmera fica na área da etapa atual
	var lw: float = level.area.size.x
	var lh: float = level.area.size.y
	var zmin := minf(1.0, minf(1920.0 / lw, 1024.0 / lh))   # mapa maior que a tela: pode afastar um pouco
	var zfloor := maxf(zmin, 0.72)                          # ...mas não muito (a câmera rola)
	var tz := zmin
	var tc := ao + Vector2(lw, lh) / 2.0
	if state in MENU_STATES:
		tz = 1.25
		tc = Vector2(1000, 470)
	if state == S.RUN:
		var box := Rect2()
		var first := true
		for r in robots:
			if r.alive and not r.finished:
				var p: Vector2 = r.rect().get_center()
				box = Rect2(p, Vector2.ZERO) if first else box.expand(p)
				first = false
		if not first:
			box = box.grow_individual(380, 300, 380, 220)
			tz = clampf(minf(1920.0 / box.size.x, 1024.0 / box.size.y), zfloor, CAM_MAX)
			tc = box.get_center()
		else:
			tz = cam_zoom
			tc = cam_center
		tz = zmin   # arena inteira na tela, sempre (pedido: ver tudo, mesmo com poucos jogadores)
		tc = ao + Vector2(lw, lh) / 2.0
		if String(level.prop("camera", "")) == "adaptativa":
			# câmera adaptativa (Derruba novo): enquadra todos os robôs vivos + para onde estão voando (antecipa arremesso)
			var cb := Rect2()
			var cf := true
			for r in robots:
				if r.alive and not r.finished and r.visible:
					var p: Vector2 = r.rect().get_center()
					var qs := [p]
					# antecipa SÓ quem foi arremessado forte (andar, pular e esquivar não mexem a câmera à frente)
					if r.stun_t > 0.0 and r.velocity.length() > 900.0:
						qs.append(p + (r.velocity * float(demo.cfg.get("camera", {}).get("antecipa_s", 0.3))).limit_length(320.0))
					for q in qs:
						cb = Rect2(q, Vector2.ZERO) if cf else cb.expand(q)
						cf = false
			if not cf:
				var mg: Array = demo.cfg.get("camera", {}).get("margem", [420, 300, 420, 240])
				cb = cb.grow_individual(mg[0], mg[1], mg[2], mg[3])
				var zmax: float = float(demo.cfg.get("camera", {}).get("zoom_max", 1.0))
				tz = clampf(minf(1920.0 / cb.size.x, 1024.0 / cb.size.y), zmin, zmax)
				tc = cb.get_center()
		if demo != null and demo.fx != null and is_instance_valid(demo.fx) and demo.fx.scroll_on:
			# câmera que rola: a arena manda (Torre sobe, Ponte avança); quem sai da tela está fora
			tz = demo.fx.scroll_zoom
			tc = demo.fx.scroll_center
	var queda: bool = state == S.RUN and demo != null and demo.get("etapas") != null and is_instance_valid(demo.etapas) and demo.etapas.state == "queda"
	if queda:
		# virada: a câmera DESCE junto com os robôs num movimento só (sem afastar para o mapa inteiro nem pular),
		# já no enquadramento da etapa 2; quando todos pousam ela já está no lugar
		var dst: int = demo.etapas.destino if demo.etapas.destino > 0 else demo.etapas.etapa + 1
		var a2: Rect2 = level.etapa_rect(dst)
		tz = minf(1.0, minf(1920.0 / a2.size.x, 1024.0 / a2.size.y))
		var my := 0.0
		var mx := 0.0
		var n := 0
		var qb := Rect2()
		for r in robots:
			if r.alive:
				my += r.position.y
				mx += r.position.x
				qb = Rect2(r.position, Vector2.ZERO) if n == 0 else qb.expand(r.position)
				n += 1
		if n > 0:   # aproxima nos robôs para ver que estão caindo/escorregando (avaliação 2026-11-26), sem cortar ninguém
			qb = qb.grow_individual(420, 320, 420, 260)
			tz = clampf(minf(1920.0 / qb.size.x, 1024.0 / qb.size.y), tz, 1.0)
		var c2 := a2.get_center()
		if demo.etapas.rota == "moderada" and demo.etapas._deslize_dur > 0.0:
			# rota moderada (destino AO LADO): a câmera vai para o lado junto com quem escorrega, até a cena nova
			var lo := minf(cam_center.x, c2.x)
			var hi := maxf(cam_center.x, c2.x)
			tc = Vector2(clampf(mx / maxf(n, 1) if n > 0 else c2.x, lo, hi), lerpf(cam_center.y, c2.y, 0.15))
		else:
			tc = Vector2(c2.x, clampf((my / maxf(n, 1)) + 140.0 if n > 0 else c2.y, cam_center.y, c2.y))
	var k := 1.0 - exp(-dt * 3.0)
	if cam_lock.size() == 2:
		tz = cam_lock[0]
		tc = cam_lock[1]
		k = 1.0
	if k < 1.0 and state == S.RUN and String(level.prop("camera", "")) == "adaptativa":
		# mola criticamente amortecida + zona morta: a câmera desliza, não treme; afasta rápido, aproxima devagar
		var dz := tc - cam_center
		if absf(dz.x) < 40.0 and not queda:
			dz.x = 0.0
		if absf(dz.y) < 30.0 and not queda:
			dz.y = 0.0
		var w := float(demo.cfg["etapas"]["camera_queda_mola"]) if queda else 2.6
		cam_vel += (dz * w * w - cam_vel * 2.0 * w) * dt
		cam_center += cam_vel * dt
		cam_zoom = lerpf(cam_zoom, tz, 1.0 - exp(-dt * (2.2 if tz < cam_zoom else 0.7)))
	else:
		cam_vel = Vector2.ZERO
		cam_zoom = lerpf(cam_zoom, tz, k)
		cam_center = cam_center.lerp(tc, k)
	var hw := 960.0 / cam_zoom
	var hh := 512.0 / cam_zoom
	cam_center.x = clampf(cam_center.x, ao.x + hw, ao.x + lw - hw) if lw > hw * 2.0 else ao.x + lw / 2.0
	cam_center.y = clampf(cam_center.y, ao.y + hh, ao.y + lh - hh) if lh > hh * 2.0 else ao.y + lh / 2.0
	camera.zoom = Vector2(cam_zoom, cam_zoom)
	camera.position = cam_center + Vector2(0, Data.ARENA_Y) - Vector2(0, 28) / cam_zoom
	shake_amt = move_toward(shake_amt, 0.0, dt * 40.0)
	# tremor: menor e mais "pesado" (seno em vez de ruído a cada quadro, que parecia travamento)
	var sa := minf(shake_amt, 10.0) * 0.7
	var tt := Time.get_ticks_msec() / 1000.0
	camera.offset = Vector2(sin(tt * 61.0), cos(tt * 53.0)) * sa
	# fundo em paralaxe (camada própria, move menos que o mundo)
	var zb := 1.0 + (cam_zoom - 1.0) * 0.4
	var bc := Vector2(960, 540) + (cam_center - Vector2(960, 512)) * 0.5
	if lw > 1920.0 or lh > 1024.0:
		# mapa grande: o fundo fica um pouco ampliado e rola uma fração do caminho
		zb = maxf(zb, 1.15)
		# posição da câmera em relação ao CENTRO do mapa (-1..1): suave mesmo quando a câmera abre o enquadramento
		# (a conta antiga dividia pela folga da câmera, que vira ~0 com o mapa todo na tela → o fundo pulava de um lado ao outro)
		var rel := ((cam_center - ao - Vector2(lw, lh) / 2.0) / (Vector2(lw, lh) / 2.0)).clamp(Vector2(-1, -1), Vector2(1, 1))
		bc = Vector2(960, 540) + rel * Vector2(960, 540) * (1.0 - 1.0 / zb)
	zb = maxf(zb, 1.0)
	bc.x = clampf(bc.x, 960.0 / zb, 1920.0 - 960.0 / zb)
	bc.y = clampf(bc.y, 540.0 / zb, 1080.0 - 540.0 / zb)
	bg_layer.scale = Vector2(zb, zb)
	bg_layer.offset = Vector2(960, 540) - bc * zb

## Retângulo do mundo que a câmera mostra agora.
func view_rect() -> Rect2:
	var hw := 960.0 / cam_zoom
	var hh := 512.0 / cam_zoom
	return Rect2(cam_center - Vector2(hw, hh), Vector2(hw, hh) * 2.0)

func to_screen(p: Vector2) -> Vector2:
	return (p + world.position - camera.position) * cam_zoom + Vector2(960, 540)

# ---------------------------------------------------------------- entrada
func _join_update() -> void:
	if Engine.get_physics_frames() <= join_f + 1:
		return
	var devs: Array = PlayerInput.all_devices()
	devs.sort_custom(func(a, b): return PlayerInput.is_known(a) and not PlayerInput.is_known(b))   # reconhecidos primeiro
	for dev in devs:
		if dev in PlayerInput.slots or not PlayerInput.dev_pressed(dev, "jump"):
			continue
		if PlayerInput.aliases.has(dev):
			# gêmeo apertou sozinho: era um controle de verdade, libera para entrar no próximo aperto
			if PlayerInput.twin_of(dev) == "":
				PlayerInput.aliases.erase(dev)
			continue
		var twin := PlayerInput.twin_of(dev)
		if twin != "":
			PlayerInput.aliases[dev] = twin
			continue
		if players.size() < 4:
			add_player(dev)
	for i in range(players.size() - 1, -1, -1):
		if PlayerInput.pressed(i, "back") and Engine.get_physics_frames() - join_volta_f > 1:
			if String(players[i].get("edita", "")) != "":
				players[i]["edita"] = ""   # editando um bot: VOLTAR só volta para o próprio cartão
				Audio.play("menu_voltar")
				continue
			players.remove_at(i)
			PlayerInput.slots.remove_at(i)
	if players.is_empty() and menus.pressed("back"):
		state = S.AJUSTES if selecao.ativo_para(arena_choice) else S.ARENAS   # etapa 4 → volta à etapa 3 (vidas)
	for i in players.size():
		if players[i].get("bot", false):
			continue
		if PlayerInput.pressed(i, "dodge"):
			_proximo_bot(i)
			continue
		var alvo := bot_editado(i)
		if alvo >= 0:
			if _editar_bot(i, alvo):
				break   # um bot saiu: os índices mudaram
			continue
		if PlayerInput.pressed(i, "left"):
			_cycle_color(i, -1)
		if PlayerInput.pressed(i, "right"):
			_cycle_color(i, 1)
		if PlayerInput.pressed(i, "up"):
			cycle_robot(i, -1)
		if PlayerInput.pressed(i, "down"):
			cycle_robot(i, 1)
		if PlayerInput.pressed(i, "hammer"):
			cycle_skin(i)
		if PlayerInput.pressed(i, "heavy") and not PlayerInput.held(i, "back"):
			# Y/△ (marretada pesada): adiciona um bot na próxima vaga (tirar = editar o bot ▸ TIRAR BOT)
			if players.size() < 4:
				add_bot()
				Audio.play("menu_ok")
			else:
				Audio.play("menu_negado")
			break
	if players.size() >= 2:
		for i in players.size():
			if PlayerInput.pressed(i, "start"):
				if selecao.ativo_para(arena_choice):
					state = S.DETONAR   # etapa 5: conferir e detonar (A21)
				else:
					start_match()
				return

## SKINS: escolhidas na entrada (depois de modo e mapa). Só as que nasceram NO MAPA escolhido (manifesto →
## skins_originadas) para aquele robô; "" = padrão. Só troca o desenho (robot_visual.skin), nunca o jogo.
func _mapa_da_entrada() -> String:
	if arena_choice != "sorteio":
		return arena_choice
	var ars: Array = demo.mode_arenas(game_mode)   # sorteio num modo de mapa único: é esse mapa
	return String(ars[0]["id"]) if ars.size() == 1 else ""

func skins_do_robo(model: int) -> Array:
	var out := [""]
	var nome: String = Data.MODELS[posmod(model, Data.MODELS.size())]
	for k in MapaReg.manifesto(game_mode, _mapa_da_entrada()).get("skins_originadas", []):
		if k is Dictionary and String(k.get("robo", "")) == nome:
			out.append(String(k["id"]).to_lower())
	return out

func skin_nome(model: int, skin: String) -> String:
	for k in MapaReg.manifesto(game_mode, _mapa_da_entrada()).get("skins_originadas", []):
		if k is Dictionary and String(k["id"]).to_lower() == skin:
			return String(k.get("nome", skin)).to_upper()
	return ""

## X/□ (golpe rápido) na entrada: passa pelas skins do mapa para o robô escolhido.
func cycle_skin(i: int, d := 1) -> void:
	var ops := skins_do_robo(int(players[i]["model"]))
	if ops.size() <= 1:
		Audio.play("menu_negado")
		return
	players[i]["skin"] = ops[posmod(ops.find(String(players[i].get("skin", ""))) + d, ops.size())]
	Audio.play("menu_mover")

## BOTS na entrada (prancha jogadores_bots, 2026-11-28): R1/RB passa a editar o próximo bot (e volta para o próprio
## cartão); editando: ▲▼ linha · ◄► muda (ROBÔ, VISUAL, COR, DIFICULDADE) · PULAR em TIRAR BOT tira só ele · VOLTAR volta.
const BOT_LINHAS := ["robo", "visual", "cor", "nivel", "tirar"]

## Índice do bot que o jogador i está editando (-1 = o próprio cartão).
func bot_editado(i: int) -> int:
	var dev := String(players[i].get("edita", ""))
	if dev == "":
		return -1
	var b: int = PlayerInput.slots.find(dev)
	if b < 0 or b >= players.size() or not players[b].get("bot", false):
		players[i]["edita"] = ""
		return -1
	return b

func _proximo_bot(i: int) -> void:
	var bots_i: Array = []
	for b in players.size():
		if players[b].get("bot", false):
			bots_i.append(b)
	if bots_i.is_empty():
		Audio.play("menu_negado")
		return
	var k := bots_i.find(bot_editado(i))
	if k == bots_i.size() - 1:
		players[i]["edita"] = ""   # passou do último: volta para o próprio cartão
	else:
		players[i]["edita"] = players[bots_i[k + 1]]["dev"]
		players[i]["linha"] = 0
	Audio.play("menu_mover")

## Um aperto do jogador i no bot b. true = o bot saiu.
func _editar_bot(i: int, b: int) -> bool:
	var ln := int(players[i].get("linha", 0))
	var v := int(PlayerInput.pressed(i, "down")) - int(PlayerInput.pressed(i, "up"))
	if v != 0:
		players[i]["linha"] = posmod(ln + v, BOT_LINHAS.size())
		Audio.play("menu_mover")
		return false
	var h := int(PlayerInput.pressed(i, "right")) - int(PlayerInput.pressed(i, "left"))
	match BOT_LINHAS[ln]:
		"robo":
			if h != 0:
				cycle_robot(b, h)
		"visual":
			if h != 0:
				cycle_skin(b, h)
		"cor":
			if h != 0:
				_cycle_color(b, h)
				Audio.play("menu_mover")
		"nivel":
			if h != 0:
				players[b]["level"] = posmod(int(players[b].get("level", bot_level)) + h, 3)
				Audio.play("menu_mover")
		"tirar":
			if PlayerInput.pressed(i, "jump"):
				var dev: String = players[b]["dev"]
				PlayerInput.virtual.erase(dev)
				players.remove_at(b)
				PlayerInput.slots.remove_at(b)
				for p in players:
					if String(p.get("edita", "")) == dev:
						p["edita"] = ""
				Audio.play("menu_voltar")
				return true
	return false

func add_player(dev: String) -> void:
	var used := players.map(func(p): return p["color"])
	var col := 0
	while col in used:
		col += 1
	players.append({"dev": dev, "color": col, "model": players.size() % Data.MODELS.size(), "skin": "", "score": 0,
		"stats": {"derrubadas": 0, "caixotes": 0, "quedas": 0}})
	Audio.voice("voz_oi", players[-1]["model"])
	PlayerInput.slots.append(dev)

## ▲▼ na entrada: passa pelos 8 modelos de robô (sempre na cor do jogador).
func cycle_robot(i: int, d: int) -> void:
	players[i]["model"] = posmod(int(players[i]["model"]) + d, Data.MODELS.size())
	players[i]["skin"] = ""   # a skin é de um robô: trocou de robô, volta ao padrão
	Audio.voice("voz_oi", players[i]["model"])

func _cycle_color(i: int, d: int) -> void:
	var used := players.map(func(p): return p["color"])
	var col: int = players[i]["color"]
	for _k in 4:
		col = posmod(col + d, 4)
		if not (col in used):
			players[i]["color"] = col
			return

## Troca a fase em jogo (arena nova, caixotes inteiros).
func load_arena(id: String) -> void:
	level.queue_free()
	level = Level.new()
	world.add_child(level)
	world.move_child(level, 0)
	level.load_level(id)
	bg.visible = true   # a cena viva da fase (modes/cena.gd) esconde de novo quando existir
	bg.set_theme(level.theme)
	bg.modulate = bg_tint()

## Tom do fundo: o Canteiro aceita o tom do mapa ("fundo:" no .lvl); os temas usam a própria imagem.
func bg_tint() -> Color:
	var tint: String = level.prop("fundo", "")
	return Color(tint) if tint != "" and level.theme == "canteiro" else Color.WHITE

## Cor do Amassômetro: branco → amarelo → laranja → vermelho.
func dmg_color(d: float) -> Color:
	if d < 50.0:
		return Color("#ffffff").lerp(Color("#f2c84b"), d / 50.0)
	if d < 100.0:
		return Color("#f2c84b").lerp(Color("#f08a3d"), (d - 50.0) / 50.0)
	return Color("#f08a3d").lerp(Color("#d42035"), clampf((d - 100.0) / 60.0, 0.0, 1.0))

## Derruba v2 (A13): estrelas = placar da SESSÃO — somam em Jogar de novo, Configurar mapa e Selecionar mapa; só o
## Menu principal zera (go_menu limpa os jogadores). Mapas-ferramenta seguem com placar por partida.
func estrelas_da_sessao() -> bool:
	return game_mode == "derruba" and bool(MapaReg.modo_cfg("derruba").get("partida_unica", false)) \
		and arena_choice != "" and not MapaReg.eh_ferramenta(arena_choice)

var res_sel := 0   # opção escolhida na tela de resultados (Derruba v2)
var join_volta_f := -10   # quadro em que se voltou da etapa 5 para a 4 (o mesmo ESC não tira jogador)
var spells_on := {}      # Derruba v2 (D3): spells acesas na tela de seleção (conjunto que pode sair nas caixas)
var spells_mapa := ""    # mapa a que spells_on se refere (mapa novo → tudo aceso)
var selecao := preload("res://ui/selecao.gd").new()
var perfil := preload("res://modes/perfil.gd").new()   # perfil salvo local (D4)
var res_info := {}   # gangorra/Projetos da última partida (tela de resultados)
var res_t := 0.0     # tempo na tela de resultados (animação da agulha)
const RES_OPCOES := ["JOGAR DE NOVO", "CONFIGURAR MAPA", "SELECIONAR MAPA", "MENU PRINCIPAL"]
var fim := preload("res://ui/fim.gd").new()   # telas do fim: gangorra → Projetos → resultados (pranchas r1–r3)
var res_fase := "resultados"   # "gangorra" | "projetos" | "resultados"
var res_crono := 0.0           # cronômetro dos resultados (A25: 15 s; mexer reinicia; zerou = vale a opção marcada)

func start_match() -> void:
	lost_pads.clear()
	res_sel = 0
	if selecao.ativo_para(arena_choice) and spells_mapa == arena_choice:   # última configuração (perfil, D4)
		perfil.guardar_config({"mapa": arena_choice, "vidas": demo.lives_setting,
			"spells": spells_on.keys().filter(func(id): return spells_on[id]),
			"conhecidas": selecao.spells_do_mapa(),
			"eventos": selecao.eventos_do_mapa().filter(func(id): return events.enabled.get(id, true)),
			"jogadores": players.map(func(p): return {"dispositivo": String(p.get("dev", "")), "robo": int(p.get("model", 0)), "skin": String(p.get("skin", "")), "bot": bool(p.get("bot", false))})})
	for p in players:
		if not estrelas_da_sessao():
			p["score"] = 0
		p["stats"] = {"derrubadas": 0, "caixotes": 0, "quedas": 0, "engenhocas": 0, "golpes": 0}
	match_over = false
	aquecer = 3   # primeiros quadros (contagem): sobe as texturas de todas as cenas para a placa de vídeo
	round_no = 0
	winner = -1
	_demo_next_round()

# ---------------------------------------------------------------- escolha
# ---------------------------------------------------------------- construção
# ---------------------------------------------------------------- corrida
## Caixote quebrado: tábuas e lascas voando.
func break_crate(center: Vector2) -> void:
	var parts := []
	var plank := Data.tex("cenario/tabua")
	var crate := Data.tex("cenario/caixote_0")
	for k in 4:
		parts.append({"tex": [plank], "rect": Rect2(Vector2(-16 + (k % 2) * 16, -16 + (k / 2) * 20), Vector2(28, 8)), "mod": Color.WHITE})
	for k in 2:
		parts.append({"tex": [crate], "rect": Rect2(Vector2(-12 + k * 14, -6), Vector2(18, 18)), "mod": Color.WHITE})
	var d: Node2D = Debris.new()
	d.setup(parts, center, 1, Vector2.ZERO)
	world.add_child(d)

func _clear_robots() -> void:
	for r in robots:
		r.queue_free()
	robots.clear()

func _demo_next_round() -> void:
	round_no += 1
	bots.reset()
	_clear_robots()
	demo.start_round()

func start_run() -> void:
	start_run_at([1, 2, 3, 4])

## Corrida/rodada com os robôs nos spawns indicados (um por jogador, na ordem).
func start_run_at(spots: Array) -> void:
	_clear_robots()
	state = S.RUN
	timer = 0.0
	countdown = 1.5
	end_delay = -1.0
	finish_order = []
	for i in players.size():
		var r: CharacterBody2D = Robot.new()
		r.setup(i, players[i]["color"], self, players[i]["model"])
		r.vis.skin = String(players[i].get("skin", ""))
		r.position = level.spawns.get(int(spots[i]) if i < spots.size() else i + 1, level.spawns[1])
		robots_root.add_child(r)
		robots.append(r)

func _run_update(dt: float) -> void:
	if countdown > 0.0:
		countdown -= dt
		if countdown <= 0.0:
			for r in robots:
				r.active = true
		return
	if end_delay >= 0.0:
		end_delay -= dt
		if end_delay < 0.0:
			match_over = demo.end_round()
			if match_over and demo.partida_unica():
				_after_score()   # Derruba v2: sem a tela antiga de placar ("1 de 5 estrelas"); direto ao fim (avaliação 2026-11-26)
				return
			state = S.SCORE
			timer = float(demo.cfg["score_seconds"])

func check_contacts(r: CharacterBody2D) -> void:
	if state != S.RUN or not r.alive or r.finished:
		return
	var rr: Rect2 = r.rect()
	for h in level.hazard_rects:
		if rr.intersects(h):
			kill(r, -1, null)
			return
	if level.elevator_cell != Vector2i(-1, -1) and demo.rule() == "fuga" and rr.intersects(level.goal_rect):
		finish(r)   # Fuga: chegou ao elevador primeiro
	elif level.ko_off and not r.has_meta("pousou_cena"):
		pass   # virada da fase: quem ainda está caindo não é eliminado (quem já pousou joga normal, com KO da cena nova)
	elif level.ko_rect().has_area():
		# KO no MUNDO (independente da câmera): saiu da zona em qualquer direção → explode na borda
		if not level.ko_rect().has_point(r.position + Vector2(0, -36)):
			ko_blast(r)
			kill(r, -1, null)
	elif r.position.y > level.rows * T + 100:
		kill(r, -1, null)

func kill(r: CharacterBody2D, owner: int, pc: Node2D) -> void:
	if not r.alive or r.finished:
		return
	if mode == "demolicao" and demo.spells != null:
		demo.spells.clear(r)   # eliminado perde a spell (nada passa para o respawn)
	if r.last_hit > 2.0 and r.fall_reason == "":
		self_falls += 1
	if r.last_hit > 2.0:
		fall_log.append("P%d %s %s" % [r.pid + 1, str(Vector2i(r.position / 64.0)), r.fall_reason if r.fall_reason != "" else "andou"])
		if r.has_meta("takeoff"):
			print("    QUEDA P%d — saiu do chão: %s" % [r.pid + 1, r.get_meta("takeoff")])
	if true:
		var cause: String = r.last_cause if r.last_hit <= 2.5 or r.last_cause == "ficou parado" or r.last_cause == "lama" else "caiu sozinho"
		if cause == "":
			cause = "caiu sozinho"
		var by: int = r.last_attacker if r.last_hit <= 2.5 else -1
		demo.death_log.append({"arena": demo.arena.get("id", ""), "t": demo.t, "victim": r.pid, "cause": cause,
			"by": by, "round": round_no})
		if by >= 0 and by != r.pid and by < players.size():
			players[by]["stats"]["derrubadas"] += 1
			demo.feed.append({"text": "P%d derrubou P%d" % [by + 1, r.pid + 1], "col": by, "t": 0.0})
			demo.on_knockout(by, r.pid)
		else:
			players[r.pid]["stats"]["quedas"] += 1
			demo.feed.append({"text": "P%d %s" % [r.pid + 1, "caiu sozinho" if cause == "caiu sozinho" else "caiu (%s)" % cause], "col": r.pid, "t": 0.0})
			demo.on_knockout(-1, r.pid)
		if demo.intercept_kill(r):
			return
	r.eliminate()

func finish(r: CharacterBody2D) -> void:
	r.finish()
	finish_order.append(r.pid)
	float_text(r.position + Vector2(0, -100), "1º!" if finish_order.size() == 1 else "%dº" % finish_order.size(), player_color(r.pid))

## Bot entra como jogador com dispositivo virtual (o cérebro em modes/bots.gd aperta os botões).
func add_bot() -> void:
	if players.size() >= 4:
		return
	var n := 1
	while ("bot%d" % n) in PlayerInput.slots:
		n += 1
	var dev := "bot%d" % n
	PlayerInput.virtual[dev] = {}
	add_player(dev)
	players[-1]["bot"] = true
	players[-1]["level"] = bot_level
	players[-1]["model"] = rng.randi() % Data.MODELS.size()

func remove_last_bot() -> void:
	for i in range(players.size() - 1, -1, -1):
		if players[i].get("bot", false):
			PlayerInput.virtual.erase(players[i]["dev"])
			players.remove_at(i)
			PlayerInput.slots.remove_at(i)
			return

## Bloco de números de data/controller.json (testes e ferramentas).
func c_ctrl(key: String) -> Dictionary:
	return Data.ctrl[key]

## Impacto de um golpe ("rapido" ou "pesado"). true = acertou um robô.
func try_attack(r: CharacterBody2D, kind: String) -> bool:
	return demo.attack(r, kind)

func danger_near(r: CharacterBody2D) -> bool:
	var c: Vector2 = r.rect().get_center()
	for h in level.hazard_rects:
		if h.get_center().distance_to(c) < 1.3 * T:
			return true
	return false

# ---------------------------------------------------------------- resultados (Derruba v2, A7)
func _resultados_update(dt: float) -> void:
	var apertou := false
	var mexeu := 0
	for i in players.size():
		if players[i].get("bot", false):
			continue
		if PlayerInput.pressed(i, "jump") or PlayerInput.pressed(i, "start"):
			apertou = true
		elif PlayerInput.pressed(i, "up"):
			mexeu = -1
		elif PlayerInput.pressed(i, "down"):
			mexeu = 1
	if res_fase != "resultados":
		var dur: float = fim.duracao(res_fase)
		if apertou:
			Audio.play("menu_ok")
			if res_t < dur:
				res_t = dur   # 1º aperto: pula a animação
			else:
				_proxima_fase_fim()
		return   # avaliação 2026-11-26: as telas de recompensa só passam quando um jogador confirma
	if mexeu != 0:
		res_sel = posmod(res_sel + mexeu, RES_OPCOES.size())
		res_crono = fim.cronometro_s()   # mexer reinicia o relógio (A25)
		Audio.play("menu_mover")
	elif apertou:
		Audio.play("menu_ok")
		resultado_escolhe(res_sel)
		return
	res_crono -= dt
	if res_crono <= 0.0:
		resultado_escolhe(res_sel)

## Gangorra → Projetos → Resultados. Luta que não vale: só a tela "NÃO CONTOU" (A24) e os resultados.
func _proxima_fase_fim() -> void:
	if res_fase == "gangorra" and not res_info.is_empty() and res_info["valida"]:
		res_fase = "projetos"
	else:
		res_fase = "resultados"
		res_crono = fim.cronometro_s()
	res_t = 0.0

## Estatística do jogador (quadro dos resultados).
func add_stat(pid: int, key: String, n := 1) -> void:
	if pid >= 0 and pid < players.size() and players[pid].has("stats"):
		players[pid]["stats"][key] = int(players[pid]["stats"].get(key, 0)) + n

func resultado_escolhe(k: int) -> void:
	match k:
		0: start_match()                    # mesmo mapa, cena inicial; estrelas somam
		1:
			_clear_robots()
			if selecao.ativo_para(arena_choice):
				selecao.abrir_spells()      # configurar o mapa: spells → eventos → ajustes (D3)
			else:
				menus.adj_sel = 0
				state = S.AJUSTES
		2:
			_clear_robots()
			state = S.ARENAS                # selecionar mapa
		3: go_menu()                        # menu principal: estrelas zeram

# ---------------------------------------------------------------- placar
func _after_score() -> void:
	if match_over:
		winner = demo.round_winner
		state = S.WIN
		res_t = 0.0
		res_info = {}
		var et = demo.etapas
		if demo.partida_unica() and et != null and is_instance_valid(et):
			var ids: Array = et.visitadas.map(func(o): return String(MapaReg.cena(game_mode, level.id, o).get("id", str(o))))
			var mc: Dictionary = MapaReg.modo_cfg("derruba")
			res_info = perfil.fim_de_partida(String(level.id), ids, et.progresso, demo.luta_t, winner >= 0,
				mc.get("progressao", {}), mc.get("destruicao", {}).get("mostrador", [0.1, 0.9]))
		res_fase = "gangorra" if not res_info.is_empty() else "resultados"
		res_crono = fim.cronometro_s()
		_clear_robots()
	else:
		_demo_next_round()

# ---------------------------------------------------------------- efeitos
func float_text(pos: Vector2, text: String, col: Color) -> void:
	floaters.append({"pos": pos, "text": text, "color": col, "t": 0.0})

func dust(pos: Vector2, size := 1.0) -> void:
	for k in (3 if size >= 1.0 else 1):
		puffs.append({"pos": pos + Vector2(rng.randf_range(-18, 18), rng.randf_range(-8, 0)) * size, "t": 0.0, "r": rng.randf_range(7, 12) * size})

## Estrelinhas de impacto (marretada, eliminação).
func spark(pos: Vector2, n := 5) -> void:
	for k in n:
		var a := rng.randf_range(0, TAU)
		sparks.append({"pos": pos, "vel": Vector2.from_angle(a) * rng.randf_range(120, 320), "t": 0.0, "rot": rng.randf_range(0, TAU)})

## Estouro de impacto do golpe (estrela serrilhada branca/amarela + anel). s = força (0,5 rápido, 1 pesado).
func impact_fx(pos: Vector2, dir: int, s: float) -> void:
	impacts.append({"pos": pos, "dir": dir, "s": s, "t": 0.0, "rot": rng.randf_range(0, TAU)})

## KO pela borda: explosão cartoon onde o robô cruzou o limite, trazida para dentro do que a câmera mostra,
## e as peças do robô voltando para o meio da tela.
func ko_blast(r: CharacterBody2D) -> void:
	var view := Rect2(camera.position - Vector2(960, 540) / cam_zoom, Vector2(1920, 1080) / cam_zoom).grow(-60.0 / cam_zoom)
	var p: Vector2 = r.position + Vector2(0, -36)
	var at := Vector2(clampf(p.x, view.position.x, view.end.x), clampf(p.y, view.position.y, view.end.y))
	var dir := (p - view.get_center()).normalized()
	var kc: Dictionary = demo.cfg.get("ko_explosao", {"tremor": 14, "duracao_s": 0.55})
	impacts.append({"pos": at, "dir": 0, "s": 1.0, "t": 0.0, "rot": rng.randf_range(0, TAU), "ko": true, "aim": dir, "life": float(kc["duracao_s"])})
	r.position = at + Vector2(0, 36)
	r.velocity = -dir * 900.0
	shake(float(kc["tremor"]))
	Audio.play("ba_ko_fora")   # explosão aprovada: UMA por eliminação fora da arena (sem o som de peças caindo)
	Audio.duck()
	r.set_meta("ko_fora", true)
	PlayerInput.vibrate(r.pid, 1.0, 1.0, 0.5)

## Anel de ar (pulo duplo, recuperou o equilíbrio no ar).
func ring_fx(pos: Vector2, s: float) -> void:
	impacts.append({"pos": pos, "dir": 0, "s": s, "t": 0.0, "rot": 0.0, "ring": true})

## Parafuso que pula do robô quando ele passa de um estágio de amassado.
func pop_bolt(pos: Vector2, dir: int) -> void:
	var d: Node2D = Debris.new()
	d.setup([{"tex": [Data.tex("robo/parafuso")], "rect": Rect2(-6, -6, 12, 12), "mod": Color.WHITE}], pos, dir, Vector2(dir * 140.0, -260.0))
	world.add_child(d)

## Tremor leve de câmera (desligável nas OPÇÕES).
func shake(amount: float) -> void:
	if shake_on:
		shake_amt = maxf(shake_amt, amount)

## Explosão do KO (estilo da referência de explosões): fumaça escura, laranja, amarelo e miolo branco, crescendo e sumindo,
## com um facho apontando para dentro da tela.
func _draw_ko(im: Dictionary) -> void:
	var life: float = im.get("life", 0.55)
	var k: float = im["t"] / life
	var grow := 1.0 - pow(1.0 - minf(k / 0.35, 1.0), 3.0)
	var fade := clampf((1.0 - k) / 0.4, 0.0, 1.0)
	var c: Vector2 = im["pos"]
	var aim: Vector2 = im.get("aim", Vector2.RIGHT)
	# facho para dentro da tela
	var side := Vector2(-aim.y, aim.x)
	overlay.draw_colored_polygon(PackedVector2Array([c - side * 40.0 * grow, c - aim * 520.0 * grow, c + side * 40.0 * grow]), Color(1.0, 0.95, 0.7, 0.45 * fade))
	var layers := [[Color("#3d3340"), 190.0], [Color("#f08a3d"), 150.0], [Color("#f2c84b"), 110.0], [Color("#fff4c8"), 58.0]]
	for li in layers.size():
		var col: Color = layers[li][0]
		col.a = fade
		var R: float = layers[li][1] * grow * (1.0 + 0.15 * k)
		var pts := PackedVector2Array()
		for i in 28:
			var a: float = float(im["rot"]) + li * 0.2 + i * TAU / 28.0
			var rr := R * (1.0 if i % 2 == 0 else 0.7)
			pts.append(c + Vector2.from_angle(a) * rr * Vector2(1.15, 1.0))
		overlay.draw_colored_polygon(pts, col)
	# bolhas de fumaça subindo
	for i in 6:
		var a: float = float(im["rot"]) + i
		var pp := c + Vector2.from_angle(a) * (150.0 + 90.0 * k) * grow - Vector2(0, 80.0 * k)
		overlay.draw_circle(pp, (26.0 + i * 3.0) * grow, Color(0.24, 0.2, 0.25, 0.7 * fade))

## Robô eliminado desmonta: partes voando + poeira + estrelas.
func break_robot(r: CharacterBody2D) -> void:
	var d: Node2D = Debris.new()
	d.setup(RobotVis.parts(r.vis.look()), r.position, r.facing, Vector2(r.velocity.x * 0.3, 0))
	world.add_child(d)
	dust(r.position + Vector2(0, -30))
	spark(r.position + Vector2(0, -40), 7)
	shake(8.0)

## "Aquece" as texturas da fase na placa de vídeo durante a contagem: desenha cada uma num canto, quase invisível, para o
## envio à GPU acontecer antes da luta e não no meio dela (trancos ao trocar de cena — avaliação 2026-11-26).
var aquecer := 0
func _aquece_texturas() -> void:
	var key := String(level.prop("cena", ""))
	var n := 0
	for path in Data._tex.keys():
		var ps := String(path)
		if not (ps.begins_with(key + "/") or ps.begins_with("canteiro/") or ps.begins_with("cenario/") or ps.begins_with("spells/")) or key == "":
			continue
		var tx: Texture2D = Data._tex[path]
		if tx != null:
			overlay.draw_texture_rect(tx, Rect2(camera.position - Vector2(940, 520) + Vector2(n % 40, n / 40) * 2.0, Vector2(2, 2)), false, Color(1, 1, 1, 0.01))
			n += 1

func _draw_overlay() -> void:
	var _pf := Perf.t0()
	_draw_overlay_perf()
	Perf.add("draw_overlay", _pf)

func _draw_overlay_perf() -> void:
	if aquecer > 0:
		aquecer -= 1
		_aquece_texturas()
	var puff := Data.tex("cenario/poeira")
	for p in puffs:
		var k: float = p["t"] / 0.45
		var sz: float = p["r"] * 3.0 * (0.8 + k * 0.7)
		overlay.draw_texture_rect(puff, Rect2(p["pos"] + Vector2(-sz / 2, -sz * 0.75 - k * 14), Vector2(sz, sz)), false, Color(1, 1, 1, 1.0 - k * k))
	for im in impacts:
		var k: float = im["t"] / 0.2
		var e := 1.0 - pow(1.0 - k, 3.0)
		if im.get("ko", false):
			_draw_ko(im)
			continue
		if im.get("ring", false):
			var rr2: float = (20.0 + 40.0 * e) * float(im["s"])
			overlay.draw_set_transform(im["pos"], 0.0, Vector2(1.0, 0.38))
			overlay.draw_arc(Vector2.ZERO, rr2, 0, TAU, 28, Color(1, 1, 1, 0.9 * (1.0 - k)), 5.0 * (1.0 - k) + 1.0, true)
			overlay.draw_set_transform(Vector2.ZERO)
			continue
		var R: float = (34.0 + 46.0 * float(im["s"])) * (0.55 + 0.45 * e)
		var pts := PackedVector2Array()
		var inner := PackedVector2Array()
		for i in 16:
			var a: float = float(im["rot"]) + i * TAU / 16.0
			var rr := R * (1.0 if i % 2 == 0 else 0.5)
			pts.append(im["pos"] + Vector2.from_angle(a) * rr * Vector2(1.25, 1.0))
			inner.append(im["pos"] + Vector2.from_angle(a) * rr * 0.55 * Vector2(1.25, 1.0))
		if k < 0.55:
			overlay.draw_colored_polygon(pts, Color(1.0, 0.86, 0.35, 1.0 - k))
			overlay.draw_colored_polygon(inner, Color(1, 1, 1, 1.0 - k))
		overlay.draw_arc(im["pos"], R * 1.15, 0, TAU, 28, Color(1, 1, 1, (1.0 - k) * 0.9), 4.0 * (1.0 - k) + 1.0, true)
		# riscos de velocidade na direção do golpe
		for j in 3:
			var y0 := (j - 1) * 14.0
			var x0: float = -float(im["dir"]) * (20.0 + 40.0 * e)
			overlay.draw_line(im["pos"] + Vector2(x0, y0), im["pos"] + Vector2(x0 - float(im["dir"]) * 30.0 * (1.0 - k), y0), Color(1, 1, 1, 1.0 - k), 3.0, true)
	var star := Data.tex("cenario/brilho")
	for sp in sparks:
		var k: float = sp["t"] / 0.4
		var sz := 22.0 * (1.0 - k * 0.6)
		overlay.draw_set_transform(sp["pos"], sp["rot"] + k * 3.0)
		overlay.draw_texture_rect(star, Rect2(-sz / 2, -sz / 2, sz, sz), false, Color(1, 1, 1, 1.0 - k))
	overlay.draw_set_transform(Vector2.ZERO)
	for r in robots:
		if r.alive and r.visible and r.drop_t > 0.0:
			# voltando pendurado no guindaste
			var hk: Vector2 = r.position + Vector2(0, -96)
			overlay.draw_line(Vector2(hk.x, -400), hk, Color("#5a6370"), 3.0, true)
			overlay.draw_arc(hk + Vector2(0, 8), 9, 0, PI, 10, Color("#5a6370"), 4.0, true)
	for r in robots:
		if r.alive and r.visible and r.stun_t > 0.12:
			var hc: Vector2 = r.rect().position + Vector2(24, -10)
			for k in 3:
				var ang := Time.get_ticks_msec() / 160.0 + k * TAU / 3.0
				overlay.draw_texture_rect(star, Rect2(hc + Vector2(cos(ang) * 22, sin(ang) * 7) - Vector2(7, 7), Vector2(14, 14)), false)
	if lab_mode and state == S.RUN:
		lab.draw_world(overlay)
	if debug:
		for r in robots:
			overlay.draw_rect(r.rect(), Color(0, 1, 0, 0.8), false, 2)
		for h in level.hazard_rects:
			overlay.draw_rect(h, Color(1, 0, 0, 0.9), false, 2)
		overlay.draw_rect(level.goal_rect, Color(0, 1, 1, 0.9), false, 2)

# ---------------------------------------------------------------- debug
func _input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_F1: debug = not debug
			KEY_F2: skip_phase()
			KEY_F5:
				if state == S.JOIN and players.size() < 4:
					PlayerInput.virtual["parado%d" % players.size()] = {}
					add_player("parado%d" % players.size())
			KEY_F6: Engine.time_scale = 0.3 if Engine.time_scale == 1.0 else 1.0
			KEY_F11: toggle_fullscreen()
			KEY_TAB:
				if sandbox and state == S.RUN:
					tester().toggle()
			KEY_B:
				if state == S.JOIN:
					add_bot()
			KEY_N:
				if state == S.JOIN:
					remove_last_bot()
			KEY_M:
				if state == S.JOIN:
					bot_level = (bot_level + 1) % 3
					for p in players:
						if p.get("bot", false):
							p["level"] = bot_level

## F11: tela cheia <-> janela (o jogo abre em tela cheia: display/window/size/mode=3).
func toggle_fullscreen() -> void:
	if DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)

func skip_phase() -> void:
	match state:
		S.JOIN:
			while players.size() < 2:
				PlayerInput.virtual["parado%d" % players.size()] = {}
				add_player("parado%d" % players.size())
			start_match()
		S.SCORE: timer = 0.0
		S.RUN:
			demo.round_winner = -1
			end_delay = 0.01
			countdown = 0.0
			timer = 0.0
			for r in robots:
				r.active = true
		S.WIN: start_match()
