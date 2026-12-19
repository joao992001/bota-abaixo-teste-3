extends Node2D
## ARENA DE TESTE do combate (2026-12-14) — modo isolado, feito do zero, para lapidar o combate dos 4 bichos.
## Mapa puro (data/arena_teste/mapa.json): sem destruição, peças, itens, spells ou engenhoca.
## Os 4 bichos sempre em campo: quem aperta PULAR assume o próximo boneco; START troca de bicho; F1 caixas e números.
## Botões = os mesmos do jogo com funções novas: PULAR, LEVE (hammer), PESADO (heavy), ESQUIVA (dodge), ESPECIAL (item).
## Do jogo antigo só usa a entrada (PlayerInput), a leitura de arquivos (Data) e o som de menu.
## Teste sem tela: godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste

const MENU := "res://main.tscn"

var mapa: ArenaMapa
var cam: Camera2D
var hud: ArenaHud
var botoes: ArenaBotoes   # botões do P1 na tela (liga nas demonstrações; F8)
var lutadores: Array[ArenaLutador] = []
var ctrl := {}
var debug := false
var autoteste := false
var _foto := ""      # --arena-foto=caminho.png: tira uma captura depois de 90 quadros e sai (conferência)
var _quadros := 0
var demo := false     # --arena-demo: os botões vêm do roteiro de demo.gd (vídeo de demonstração)
var demo_log := false
var demo_cena := {}   # --arena-demo=golpes: ArenaDemo.GOLPES (quem entra, onde, os botões)
var fx: ArenaEfeitos
var fx_atras: ArenaEfeitos        # efeitos atrás dos bichos (a coluna e a poça do Tchibum)
var imp := ArenaImpacto.new()   # som, vibração, tremor e coice do acerto (plano_jogabilidade J1)
# ---- ferramentas de treino (etapa 5): F2 câmera lenta · F3 boneco · F4 zera · F5 recarrega os números
const LENTOS := [1, 2, 4, 8]
const BONECOS := ["parado", "anda", "pula", "bate", "esquiva", "luta"]
var lento := 1
var boneco := "parado"
var _teclas := {}
var _acum: Array[Dictionary] = []
var _frame := 0
var aviso := ""
var aviso_t := 0

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	ArenaDados.ligada = not ("--arena-teste" in args or "--arena-demo-log" in args or "--arena-demo" in args
		or Array(args).any(func(a: String) -> bool: return a.begins_with("--arena-demo=") or a.begins_with("--arena-foto=")))
	ctrl = ArenaDados.ctrl()
	mapa = ArenaMapa.new()
	add_child(mapa)
	mapa.carrega(ArenaDados.mapa())
	fx_atras = ArenaEfeitos.new()            # efeitos ATRÁS dos bichos ("atras": true): a coluna do Tchibum
	add_child(fx_atras)
	var elenco := ArenaDados.elenco()
	for i in elenco.size():
		var f := ArenaLutador.new()
		f.configura(elenco[i], i, ctrl)
		f.nasce = mapa.spawns[i % mapa.spawns.size()]
		f.face = 1 if f.nasce.x < 0.0 else -1
		f.renasce(f.nasce)
		f.arena_ref = self
		add_child(f)
		lutadores.append(f)
	fx = ArenaEfeitos.new()
	fx.z_index = 20
	add_child(fx)
	cam = Camera2D.new()
	add_child(cam)
	cam.make_current()
	cam.position = Vector2(0.0, float(mapa.cam.get("centro_y", -170.0)))
	cam.zoom = Vector2.ONE
	var camada := CanvasLayer.new()
	add_child(camada)
	hud = ArenaHud.new()
	hud.arena = self
	camada.add_child(hud)
	botoes = ArenaBotoes.new()
	botoes.arena = self
	botoes.visible = false
	camada.add_child(botoes)
	_camera(true)
	autoteste = "--arena-teste" in OS.get_cmdline_user_args()
	demo_log = "--arena-demo-log" in OS.get_cmdline_user_args()
	demo = demo_log or "--arena-demo" in OS.get_cmdline_user_args()
	var cenas_demo := {"--arena-demo=golpes": ArenaDemo.GOLPES, "--arena-demo=anim": ArenaDemo.ANIM,
		"--arena-demo=parado": ArenaDemo.PARADO, "--arena-demo=corrida": ArenaDemo.CORRIDA,
		"--arena-demo=pulo": ArenaDemo.PULO, "--arena-demo=esquiva": ArenaDemo.ESQUIVA,
		"--arena-demo=leves": ArenaDemo.LEVES, "--arena-demo=apanha": ArenaDemo.APANHA,
		"--arena-demo=combo": ArenaDemo.COMBO, "--arena-demo=marretada": ArenaDemo.MARRETADA,
		"--arena-demo=ariete": ArenaDemo.ARIETE,
		"--arena-demo=gancho": ArenaDemo.GANCHO, "--arena-demo=rasteira": ArenaDemo.RASTEIRA,
		"--arena-demo=meteoro": ArenaDemo.METEORO, "--arena-demo=pilao": ArenaDemo.PILAO,
		"--arena-demo=kit": ArenaDemo.KIT, "--arena-demo=tchibum": ArenaDemo.TCHIBUM, "--arena-demo=redemoinho": ArenaDemo.REDEMOINHO,
		"--arena-demo=geiser": ArenaDemo.GEISER,
		"--arena-demo=marretao": ArenaDemo.MARRETAO}
	for k in cenas_demo:
		if k in OS.get_cmdline_user_args():
			demo_cena = cenas_demo[k]
	if not demo_cena.is_empty():
		demo = true
		var n: int = demo_cena["lutadores"].size()
		for i in range(n, lutadores.size()):          # quem não entra na demonstração sai de cena
			lutadores[i].visible = false
		lutadores.resize(n)
		for i in lutadores.size():
			var li: Dictionary = demo_cena["lutadores"][i]
			lutadores[i].configura(li["bicho"], i, ctrl)
			lutadores[i].renasce(Vector2(float(li["x"]), 0.0))
			lutadores[i].face = int(li["face"])
			lutadores[i].dano = float(li["dano"])
			lutadores[i].barra = float(li.get("barra", 0.0))    # SUPER na demo (kit)
			lutadores[i].protege = 0
		_camera(true)
	if "--arena-demo=cenas" in OS.get_cmdline_user_args():
		demo = true
		for id in ["capivara", "tatu", "ariranha"]:
			for c in ArenaDados.ler("data/arena_teste/rotas_%s.json" % id).get("cenas", []):
				_demo_lista.append([id, c])
	ArenaCapivaraRig.ligado = bool(ArenaCapivaraRig.cfg().get("ligado", false))
	botoes.visible = demo and _demo_lista.is_empty()
	botoes.lutador = int(demo_cena.get("botoes_de", 0))   # de quem são os botões na tela (apanha: do P2, quem bate)
	var exe := ArenaDados.exe()
	if exe.get("partes", false):
		ArenaCapivaraRig.ligado = true
	boneco = str(exe.get("boneco", boneco))
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--boneco="):
			boneco = a.substr(9)
		if a.begins_with("--lento="):
			lento = int(a.substr(8))
		if a.begins_with("--ritmo="):         # TESTE: golpes esticados K vezes (ArenaGolpes.ritmo; 1 = como desenhado)
			ArenaGolpes.ritmo = float(a.substr(8))
			ArenaGolpes.recarrega()
		if a.begins_with("--perfil="):        # perfil de congelada (F6) desde o começo: atual, media, forte
			ArenaGolpes.perfil = a.substr(9)
		if a == "--partes":                   # TESTE: capivara em partes (F7) desde o começo
			ArenaCapivaraRig.ligado = true
		if a.begins_with("--folha="):         # conferência do movimento: as partes da capivara a cada tick (JSON)
			ArenaCapivaraRig.folha = a.substr(8)
		if a.begins_with("--arena-foto="):
			_foto = a.substr(13)
			debug = "--debug" in OS.get_cmdline_user_args()
			for f in lutadores:
				f.debug = debug
	if "--debug" in OS.get_cmdline_user_args():          # F1 ligado desde o começo (capturas e gravações)
		debug = true
		for f in lutadores:
			f.debug = true
	if autoteste:
		ArenaAutoteste.roda(self)
		return
	# quem confirmou no menu (ou quem já estava na partida) entra como jogador 1
	var devs: Array = PlayerInput.slots.duplicate()
	if ArenaDados.primeiro_dev != "" and not ArenaDados.primeiro_dev in devs:
		devs.push_front(ArenaDados.primeiro_dev)
	if devs.is_empty():
		devs = ["kb_a"]
	for i in mini(devs.size(), lutadores.size()):
		lutadores[i].dono = devs[i]

## Diagnóstico de fluidez (linha de baixo da tela): pior quadro do último segundo e engasgos (quadros > 25 ms) nos
## últimos 10 s. Engasgo = o computador demorou; sem engasgo e "parado" = é a congelada do golpe (F6).
var diag_pior := 0.0
var diag_eng := 0
var _dq: Array[float] = []       # duração dos quadros do último segundo (ms)
var _deng: Array[int] = []       # quando (ms) houve engasgo
var _dult := 0
func _process(_dt: float) -> void:
	ArenaDados.redesenha_agora()
	var agora := Time.get_ticks_msec()
	if _dult > 0:
		var d := float(agora - _dult)
		_dq.append(d)
		if _dq.size() > 60:
			_dq.pop_front()
		if d > 25.0:
			_deng.append(agora)
	_dult = agora
	while not _deng.is_empty() and agora - _deng[0] > 10000:
		_deng.pop_front()
	diag_pior = _dq.max() if not _dq.is_empty() else 0.0
	diag_eng = _deng.size()

func _physics_process(_dt: float) -> void:
	if autoteste:
		return
	if not _demo_lista.is_empty():
		_demo_cenas()
		return
	if demo:
		tick(ArenaDemo.entradas(_quadros, demo_cena))
		if demo_log and _quadros % int(OS.get_environment("LOG_CADA") if OS.get_environment("LOG_CADA") != "" else "10") == 0:
			var l := "t%03d" % _quadros
			for f in lutadores:
				l += "  %s (%.0f,%.0f)%s %s" % [f.bicho.left(4), f.position.x, f.position.y, "c" if f.no_chao else "a", f.quadro]
			print(l)
		_quadros += 1
		if _quadros >= (int(demo_cena["dur"]) if not demo_cena.is_empty() else ArenaDemo.DUR):
			get_tree().quit()
		return
	if _foto != "":
		_quadros += 1
		if _quadros == 90:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(_foto)
			get_tree().quit()
			return
	if _tecla(KEY_F1):
		debug = not debug
		for f in lutadores:
			f.debug = debug
	if _tecla(KEY_F2):
		lento = LENTOS[(LENTOS.find(lento) + 1) % LENTOS.size()]
		_avisa("câmera lenta: 1/%d" % lento if lento > 1 else "velocidade normal")
	if _tecla(KEY_F3):
		boneco = BONECOS[(BONECOS.find(boneco) + 1) % BONECOS.size()]
		_avisa("boneco: %s" % boneco)
	if _tecla(KEY_F4):
		for f in lutadores:
			f.dano = 0.0
			f.barra = 0.0
			f.apertos = 0
			f.perdidos = 0
			f.perdidos_por = {}
			f.perdido_ult = ""
			f.renasce(f.nasce)
		_avisa("tudo zerado")
	if _tecla(KEY_F5):
		recarrega()
	if _tecla(KEY_F6):
		_avisa("congelada: " + ArenaGolpes.proximo_perfil())
	if _tecla(KEY_F8):
		botoes.visible = not botoes.visible
		_avisa("botões na tela: " + ("ligados" if botoes.visible else "desligados"))
	if _tecla(KEY_F9):
		ArenaCapivaraRig.adesivo = not ArenaCapivaraRig.adesivo
		_avisa("borda e sombra das capivaras: " + ("ligadas" if ArenaCapivaraRig.adesivo else "DESLIGADAS (teste)"))
	if _tecla(KEY_F7):
		ArenaCapivaraRig.ligado = not ArenaCapivaraRig.ligado
		_avisa("capivara: " + ("EM PARTES (teste)" if ArenaCapivaraRig.ligado else "quadros"))
	if aviso_t > 0:
		aviso_t -= 1
	# entrar / sair / trocar de bicho
	for dev in PlayerInput.all_devices():
		var dono := _de(dev)
		if dono == null:
			if PlayerInput.dev_pressed(dev, "jump"):
				for f in lutadores:
					if f.dono == "":
						f.dono = dev
						Audio.play("menu_ok")
						break
		else:
			if quer_sair(dev):
				Audio.play("menu_voltar")
				get_tree().change_scene_to_file(MENU)
				return
			if PlayerInput.dev_pressed(dev, "start") and ArenaDados.exe().get("troca_bicho", true):
				var i := (ArenaDados.BICHOS.find(dono.bicho) + 1) % ArenaDados.BICHOS.size()
				dono.configura(ArenaDados.BICHOS[i], dono.num, ctrl)
				Audio.play("menu_mover")
	var entradas: Array[Dictionary] = []
	for f in lutadores:
		entradas.append(entrada_de(f.dono) if f.dono != "" else ArenaBoneco.entrada(self, f, boneco))
	# câmera lenta: o jogo anda 1 tick a cada `lento` quadros; os apertos do meio não se perdem
	if _acum.size() != entradas.size():
		_acum = entradas.duplicate()
	else:
		for i in entradas.size():
			var e := entradas[i]
			for k in ["pulo", "esquiva", "baixo", "leve", "pesado", "especial"]:
				if _acum[i].get(k, false):
					e[k] = true
			_acum[i] = e
	_frame += 1
	if _frame % lento != 0:
		ArenaDados.redesenha(hud)
		return
	tick(_acum)
	_acum = []

## -- --arena-demo=cenas: o jogo repete as cenas dos vídeos aprovados (capivara, tatu, ariranha), uma atrás da outra,
## com o nome de cada uma; os mesmos botões que o autoteste confere. É o vídeo de demonstração dos golpes.
var _demo_lista := []
var _demo_i := -1
var _demo: ArenaCena = null
var _demo_folga := 0
var _todos: Array[ArenaLutador] = []
const NOME_BICHO := {"capivara": "CAPIVARA", "tatu": "TATU-BOLA", "ariranha": "ARIRANHA", "tamandua": "TAMANDUÁ"}

func _demo_cenas() -> void:
	if _todos.is_empty():
		_todos = lutadores.duplicate()
	if _demo == null or (_demo.acabou() and _demo_folga <= 0):
		_demo_i += 1
		if _demo_i >= _demo_lista.size():
			get_tree().quit()
			return
		var id: String = _demo_lista[_demo_i][0]
		var c: Dictionary = _demo_lista[_demo_i][1]
		fx.itens.clear()
		fx_atras.itens.clear()
		_demo = ArenaCena.prepara(self, _todos, c, id)
		_demo_folga = 40
		titulo = "%s · %s" % [NOME_BICHO.get(id, id), c["nome"]]
		_camera(true)
		ArenaDados.redesenha(hud)
	if not _demo.acabou():
		_demo.passo(self)
	else:
		_demo_folga -= 1
		var vazio: Array[Dictionary] = []
		tick(vazio)

var titulo := ""

func _tecla(k: Key) -> bool:
	var agora := Input.is_key_pressed(k)
	var antes: bool = _teclas.get(k, false)
	_teclas[k] = agora
	return agora and not antes

func _avisa(txt: String) -> void:
	aviso = txt
	aviso_t = 120
	ArenaDados.redesenha(hud)

## F5: relê data/ (controller, golpes, bichos, mapa de golpes) e reconfigura cada bicho sem reiniciar:
## mesmo lugar, mesmo dano, mesmo dono. Para ajustar números com o jogo aberto.
func recarrega() -> void:
	Data.ctrl = Data.read_json("data/controller.json")
	Data.golpes = Data.read_json("data/golpes.json")
	Data.quadros = Data.read_json("data/golpes_quadros.json")
	ArenaGolpes.recarrega()
	ArenaDados.recarrega()
	ArenaCapivaraRig.recarrega()
	ctrl = ArenaDados.ctrl()
	for f in lutadores:
		var p := f.position
		var d := f.dano
		var fc := f.face
		var b := f.barra
		f.configura(f.bicho, f.num, ctrl)
		f.position = p
		f.dano = d
		f.face = fc
		f.barra = b
	_avisa("números recarregados de data/")

func _de(dev: String) -> ArenaLutador:
	for f in lutadores:
		if f.dono == dev:
			return f
	return null

var _bt_ant := {}     # botões do controle na arena (borda: apertou agora)
var _y_ant := {}     # cima/baixo de cada controle no tick anterior (o ▼ "apertado" sai da mudança)

func entrada_de(dev: String) -> Dictionary:
	if dev == "":
		return {}
	var x := int(PlayerInput.dev_held(dev, "right")) - int(PlayerInput.dev_held(dev, "left"))
	var y := eixo_y(dev)
	var baixo := y > 0 and int(_y_ant.get(dev, 0)) <= 0
	_y_ant[dev] = y
	var e := {"x": x, "y": y, "pulo": PlayerInput.dev_pressed(dev, "jump"), "pulo_seg": PlayerInput.dev_held(dev, "jump"),
		"esquiva": PlayerInput.dev_pressed(dev, "dodge"), "baixo": baixo,
		"leve": PlayerInput.dev_pressed(dev, "hammer"), "pesado": PlayerInput.dev_pressed(dev, "heavy"),
		"especial": PlayerInput.dev_pressed(dev, "item"), "especial_seg": PlayerInput.dev_held(dev, "item")}
	if dev.begins_with("joy"):
		# controle na arena (2026-12-18, usuário: "mais direto"): ✕ pula · □ leve · △ pesado · ○ especial (+ direção)
		# R1/R2 esquiva · L1/L2 SUPER · SELECT sai. O ○ não sai mais da arena.
		var j := int(dev.substr(3))
		var bo := PlayerInput.jbtn(j, JOY_BUTTON_B)
		var su := PlayerInput.jbtn(j, JOY_BUTTON_LEFT_SHOULDER) or PlayerInput.jaxis(j, JOY_AXIS_TRIGGER_LEFT) > 0.5
		e["especial"] = bo and not bool(_bt_ant.get(dev + "o", false))
		e["especial_seg"] = bo
		e["super"] = su and not bool(_bt_ant.get(dev + "L", false))
		_bt_ant[dev + "o"] = bo
		_bt_ant[dev + "L"] = su
	return e

## SAIR da arena: no controle só o SELECT (o ○ é o especial); no teclado o VOLTAR de sempre.
func quer_sair(dev: String) -> bool:
	if not dev.begins_with("joy"):
		return PlayerInput.dev_pressed(dev, "back")
	var j := int(dev.substr(3))
	var se := PlayerInput.jbtn(j, JOY_BUTTON_BACK)
	var antes := bool(_bt_ant.get(dev + "S", false))
	_bt_ant[dev + "S"] = se
	return se and not antes

func eixo_y(dev: String) -> int:
	var y := int(PlayerInput.dev_held(dev, "down")) - int(PlayerInput.dev_held(dev, "up"))
	if y == 0 or not dev.begins_with("joy"):
		return y
	var j := int(dev.substr(3))
	if PlayerInput.jbtn(j, JOY_BUTTON_DPAD_UP) or PlayerInput.jbtn(j, JOY_BUTTON_DPAD_DOWN):
		return y
	return y if pelo_angulo(PlayerInput.jaxis(j, JOY_AXIS_LEFT_X), PlayerInput.jaxis(j, JOY_AXIS_LEFT_Y)) != 0 else 0

## O analógico (ax, ay) aponta para cima (-1), para baixo (1) ou para o lado (0)? Vale só até o ângulo da vertical.
func pelo_angulo(ax: float, ay: float) -> int:
	var ang := float(ctrl.get("entrada", {}).get("angulo_vertical", 45.0))
	if absf(ay) < 0.45 or absf(ax) > absf(ay) * tan(deg_to_rad(ang)):
		return 0
	return 1 if ay > 0.0 else -1

## Um tick da arena com as entradas dadas (uma por lutador): movimento, empurrão, acertos, nocaute, câmera.
func tick(entradas: Array[Dictionary]) -> void:
	if botoes.visible:
		botoes.registra(entradas[botoes.lutador] if botoes.lutador < entradas.size() else {})
	for i in lutadores.size():
		lutadores[i].passo(entradas[i] if i < entradas.size() else {}, mapa)
	_empurra()
	ArenaGolpes.resolve(lutadores)
	imp.passo()
	fx.rastros(lutadores)
	fx.passo()
	fx_atras.passo()
	for f in lutadores:
		if f.fora(mapa):
			imp.som("ko", f.num)
			Audio.duck()
			f.kos += 1
			f.renasce(Vector2(f.nasce.x, ArenaLutador.VOLTA_Y))
			f.protege = ArenaLutador.PROTEGE_VOLTA
	_camera()
	ArenaDados.redesenha(hud)

## D2 (2026-12-16): os corpos se atravessam (controller.json → corpo). Só no chão, com os dois parados (sem golpe,
## esquiva, congelada ou lançado, |vx| < parado_vel) e um em cima do outro, eles se afastam separa_parado px por tick
## (metade para cada), para um não esconder o outro. Com corpo.atravessam = false volta o empurrão antigo.
func _empurra() -> void:
	var cp: Dictionary = ctrl.get("corpo", {})
	var atravessa := bool(cp.get("atravessam", false))
	var vel := float(cp.get("separa_parado", 1.0)) if atravessa else ArenaDados.empurra_vel()
	for i in lutadores.size():
		for j in range(i + 1, lutadores.size()):
			var a := lutadores[i]
			var b := lutadores[j]
			if a.esp.get("atravessa", false) or b.esp.get("atravessa", false):
				continue
			if not (a.no_chao and b.no_chao) or a.esq_t > 0 or b.esq_t > 0 or a.congela > 0 or b.congela > 0 \
					or absf(a.position.y - b.position.y) > 1.0:
				continue
			if atravessa and not (a.parado() and b.parado()):
				continue
			var d := b.position.x - a.position.x
			var falta := a.largura_empurrao() + b.largura_empurrao() - absf(d)
			if falta > 0.0:
				var m := minf(falta, vel) / 2.0
				var sg := (1.0 if d > 0.0 else -1.0) if d != 0.0 else float(-a.face)
				a.position.x -= sg * m
				b.position.x += sg * m
	for a in lutadores:                           # Marretão (capivara): parede, quem encosta é afastado na hora
		var pd: float = a.esp.get("parede", 0.0)
		if pd <= 0.0:
			continue
		for b in lutadores:
			if b == a or not b.esp.is_empty() or not b.no_chao or b.esq_t > 0:
				continue
			var d := b.position.x - a.position.x
			var falta := pd - absf(d)
			if falta > 0.0:
				b.position.x += ((1.0 if d > 0.0 else -1.0) if d != 0.0 else float(a.face)) * falta

## Câmera de jogo de luta de plataforma: enquadra todos (com margem), aproxima/afasta entre zoom_min e zoom_max.
func _camera(na_hora := false) -> void:
	var sv: Array = mapa.cam.get("sempre_ve", [-640, -620, 640, 120])
	var dc: Dictionary = mapa.cam.get("demo", {})          # demonstração dos golpes: câmera perto da briga
	var perto: bool = (not _demo_lista.is_empty() or bool(demo_cena.get("perto", false))) and not dc.is_empty()
	if demo_cena.has("zoom_fixo"):                         # demo de animação: câmera presa no bicho, zoom fixo
		var zf := float(demo_cena["zoom_fixo"])
		cam.position = lutadores[0].position + Vector2(0, -50)
		cam.zoom = Vector2(zf, zf)
		cam.offset = imp.deslocamento() / zf
		return
	if perto:
		var f0: ArenaLutador = lutadores[0]
		sv = [f0.position.x - float(dc["meia_largura"]), f0.position.y - float(dc["altura"]), f0.position.x + float(dc["meia_largura"]), f0.position.y + 40.0]
	var r := Rect2(float(sv[0]), float(sv[1]), float(sv[2]) - float(sv[0]), float(sv[3]) - float(sv[1]))
	for f in lutadores:
		if mapa.ko.has_point(f.position):
			r = r.expand(f.position + Vector2(0, -36))
	var margem := float(dc.get("margem", 120.0)) if perto else float(mapa.cam.get("margem", 220.0))
	r = r.grow(margem)
	r = r.grow_individual(0.0, 110.0, 0.0, 0.0)   # espaço para a faixa do HUD em cima
	var z := clampf(minf(1920.0 / r.size.x, 1080.0 / r.size.y), float(mapa.cam.get("zoom_min", 0.85)),
		float(dc.get("zoom_max", 2.2)) if perto else float(mapa.cam.get("zoom_max", 1.35)))
	var alvo := r.get_center()
	cam.position = alvo if na_hora else cam.position.lerp(alvo, 0.12)
	cam.zoom = Vector2(z, z) if na_hora else cam.zoom.lerp(Vector2(z, z), 0.08)
	cam.offset = imp.deslocamento() / cam.zoom.x       # tremor e coice em px de tela (J1)

# ---------------------------------------------------------------- textos e efeitos dos golpes (etapa 4)
func texto(p: Vector2, txt: String, cor_t: Color) -> void:
	fx.texto(p, txt, cor_t)

func fx_acerto(a: ArenaLutador, b: ArenaLutador, ponto: Vector2, g: Dictionary, d: float, pesado: bool) -> void:
	var palavra = g.get("palavra")
	if g.get("nome", "") in ["Tchibum", "Gêiser"]:      # Tchibum e Gêiser (2026-12-17): pingos de papel no lugar da estrela
		fx.itens.append({"tipo": "espirra", "t": 0, "dur": 22, "p": ponto, "n": 14, "seed": int(absf(ponto.x)) % 97,
			"papel": true})
	elif g.get("nome", "") == "Marretão":              # Marretão (2026-12-17): lascas de papel (o balão KABUM! já está na área)
		fx.itens.append({"tipo": "lascas", "t": 0, "dur": 26, "p": ponto, "seed": int(absf(ponto.x)) % 97, "papel": true})
	elif palavra != null and String(palavra) != "":     # design C: balão com a palavra do golpe no lugar da estrela
		fx.balao(ponto + Vector2(24.0 * a.face, -48.0), Data.COLORS[a.num % Data.COLORS.size()], String(palavra), pesado,
			a.face, a.num)
	else:
		fx.acerto(ponto, Data.COLORS[a.num % Data.COLORS.size()], pesado)
	fx.texto(b.position + Vector2(0, -150), "%d%%" % roundi(b.dano), Color("#b3261e"), "dano%d" % b.num)
	imp.acerto(a, b, d, pesado)

func fx_choque(meio: Vector2, pesado: bool) -> void:
	fx.choque(meio, pesado)
	imp.choque(pesado)

## Sons de movimento do lutador (J1): pulo, pulo no ar, esquiva, esquiva no ar, pouso forte de quem foi lançado.
func evento(f: ArenaLutador, tipo: String) -> void:
	imp.som(tipo, f.num)

## Efeito próprio de um golpe (onda do Berro, faixa do Bando...): o dicionário fica vivo, o golpe pode mudá-lo.
func efeito(d: Dictionary) -> void:
	(fx_atras if d.get("atras", false) else fx).itens.append(d)

func fx_onda(f: ArenaLutador) -> void:
	fx.onda(f.position, f.face)
