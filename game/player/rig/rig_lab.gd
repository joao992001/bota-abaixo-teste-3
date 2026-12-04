extends Node
## RC03 · P1 — LABORATÓRIO DO RIG (isolado; fora dos menus; não mexe em data/modos.json nem nos robôs do jogo).
## Duas pistas iguais (levels/rig_lab.lvl): em cima o visual ATUAL (robot_visual.gd), embaixo o RIG NOVO — os dois robôs
## recebem os MESMOS comandos no MESMO quadro e têm a MESMA física. Tela dividida: uma câmera por pista.
## Interativo (`-- --rig-lab`): teclado/controle do jogador comanda os dois robôs ao mesmo tempo.
##   1/F1 depuração · 2/F2 câmera lenta (¼) · 3/F3 troca Marretão ↔ Guindaste · 4/F4 recomeça · 5/F5 pausa · 6/F6 avança 1 quadro · ESC sai
##   8/F8 o socador do alvo dá um SOCO (golpe recebido) · 9/F9 PANCADA FORTE (arremesso)
##   7/F7 troca a tela: 2×2 (ATUAL · P1 · P1.1 com juntas · P1.1 limpo) ↔ GRANDE (só o P1.1 limpo, para julgar a arte)
## RC03 P1.1/P2: o robô de baixo tem DOIS rigs (P1 entregue e P1.1 com golpes) lendo a MESMA física; cada painel mostra um
## (camadas de visibilidade: 1 mundo · 2 rig P1 · 4 rig P1.1 · 8 juntas do P1.1 · 16 juntas do P1). Golpe (marreta = rápido/
## estocada, pesado = pesado/puxada) vai para o RIG, não para a física do robô de baixo; o de cima faz o golpe ATUAL do jogo.

const RigNovo := preload("res://player/rig/rig_novo.gd")
const AlvoTreino := preload("res://player/rig/alvo_treino.gd")
# RC03 (2026-12-03, usuário): o Marretão é o MODELO DE REFERÊNCIA do esqueleto-mestre; o Guindaste está SUSPENSO até
# aprovação específica (o dado dele fica como no P1, fora do laboratório e dos testes).
const MODELOS := [["marretao", 0, "Marretão"]]
const ZOOM := 2.6
const X_GOLPES := 520.0             # onde a seção de golpes começa (pista de baixo)
const CHAO := [512.0, 1088.0]       # topo do chão de cada pista (linhas 8 e 17)
const X0 := 224.0                   # coluna 3
const ACOES := ["left", "right", "up", "down", "jump", "hammer", "heavy", "dodge", "item"]

var main: Node
var interativo := false
var mi := 0
var rig: Node2D = null              # P1.1 + P2 (o avaliado)
var rig_ant: Node2D = null          # versão AVALIADA (data/rigs/<robô>_rc03a.json): comparação com o mesmo roteiro
var alvo_ant: Node2D = null         # alvo da versão anterior (camada 2: só aparece nos painéis dela)
var alvo: Node2D = null
var alvo_x := 0.0
var layout := "2x2"
var paineis: Array = []             # [container, subviewport]
var _golpe_ant := {}
var _soco := {}                     # soco do socador em curso: {"q": quadros até o contato, "tipo"}
var r_atual: CharacterBody2D = null
var r_novo: CharacterBody2D = null
var cams: Array = []
var hud: Control
var lento := false
var pausado := false
var passo_q := 0
var quadro := 0
var _teclas := {}
# latência visual: quadros do comando até a física reagir e até cada visual reagir (≥ 0,5 px)
var lat: Array = []
var _ev := {}
var _ent_ant := {}
var _sig_novo := PackedFloat32Array()
var _sig_atual := PackedFloat32Array()
var fase := ""            # nome do trecho do roteiro (vídeo)
var _parado_ant := false
var _vel_ant := Vector2.ZERO
var _pos_ant := Vector2.ZERO
var _sig_novo2 := PackedFloat32Array()
var _sig_atual2 := PackedFloat32Array()
# ---- RC04 · experimento A×C da marretada pesada: os DOIS rigs leem o relógio do golpe do MOTOR (o robô de baixo golpeia
# de verdade num BONECO do jogo, invisível, no lugar do alvo de treino). A = RC03b (`marretao.json`, intocado),
# C = RC04 (`marretao_rc04.json`). Nada do jogo muda: robot.gd, demolicao.gd e controller.json só são lidos.
var rc04 := false
# C2 (RC04 F1.1): a pista C pode carregar outra versão (env RIG04_C=marretao_rc04c2 nos vídeos; tecla 3 no teste)
var c_sufixo := "_rc04" if OS.get_environment("RIG04_C") == "" else OS.get_environment("RIG04_C").trim_prefix("marretao")
# C3 (RC04 F1.4): a pista A pode carregar outra versão (env RIG04_A=marretao_rc04c2: C2 × C3); vazio = RC03b (como antes)
var a_sufixo := OS.get_environment("RIG04_A").trim_prefix("marretao")
var vfx := OS.get_environment("RIG04_VFX") != ""   # efeitos genéricos do jogo (faíscas, impactos, textos) ligados
var alvo_modo := "reage"             # alvo de treino: "reage" (empurrado), "imovel" (não se mexe) ou "quebra" (some)
var boneco: CharacterBody2D = null   # robô-alvo do jogo (main.sandbox_add): o try_attack de verdade acerta nele
var alvo_erro := false               # condição "errando": o boneco fica invulnerável e o alvo de treino sai de cena
var alvo_ativo := true
var _alvo_i := 0
# F2.1 auditoria: layout "oficial" = visual do JOGO (robot_visual, pista de cima) × rig do laboratório (pista de baixo), na
# escala do jogo (zoom 1). A pista oficial ganha o seu próprio boneco-alvo do jogo (visível), para o golpe acertar igual.
var boneco0: CharacterBody2D = null
var alvo0: Node2D = null   # alvo de treino da pista oficial (o boneco0 fica invisível, só como corpo do acerto)

func setup(m: Node, modelo_i: int, inter: bool) -> void:
	main = m
	mi = modelo_i
	interativo = inter
	process_physics_priority = -100   # espelha a entrada ANTES de o PlayerInput ler (sem quadro de atraso)
	process_mode = Node.PROCESS_MODE_ALWAYS

func _ready() -> void:
	_tela_dividida()
	partida()

## Monta a arena do laboratório e os dois robôs (mesmo modelo); o de baixo esconde o visual atual e ganha o rig novo.
func partida() -> void:
	var tem := false
	for a in main.demo.cfg["arenas"]:
		if a["id"] == "rig_lab":
			tem = true
	if not tem:   # arena só de laboratório: entra na lista em tempo de execução (modos.json intacto)
		main.demo.cfg["arenas"].append({"id": "rig_lab", "nome": "Laboratório do rig (RC03 P1)", "dica": "Mesmos comandos nas duas pistas", "musica": "fabrica"})
	for k in 2:
		main.players[k]["model"] = int(MODELOS[mi][1])
	main.game_mode = "derruba"
	main.demo.lives_setting = 99
	main.event_level = 0
	main.arena_choice = "rig_lab"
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
	r_atual = main.robots[0]
	r_novo = main.robots[1]
	for k in 2:
		var rb: CharacterBody2D = main.robots[k]
		rb.active = true
		rb.invuln = 0.0
		rb.position = Vector2(X0, CHAO[k])
		rb.velocity = Vector2.ZERO
		rb.own_vx = 0.0
		rb.facing = 1
	r_novo.vis.visible = false
	r_atual.vis.visible = not rc04   # RC04: as duas pistas são do robô de baixo (A e C no mesmo corpo)
	for n in [rig, rig_ant, alvo, alvo_ant, alvo0]:
		if n != null and is_instance_valid(n):
			n.queue_free()
	rig_ant = RigNovo.new()
	rig_ant.setup(r_novo, String(MODELOS[mi][0]), String(MODELOS[mi][0]) + (a_sufixo if rc04 else "_rc03a"))
	rig_ant.visibility_layer = 2
	rig_ant.dbg.visibility_layer = 16
	main.world.add_child(rig_ant)
	rig = RigNovo.new()
	rig.setup(r_novo, String(MODELOS[mi][0]), String(MODELOS[mi][0]) + (c_sufixo if rc04 else ""))
	rig.relogio_motor = rc04
	rig_ant.relogio_motor = rc04
	rig.visibility_layer = 4
	rig.dbg.visibility_layer = 8
	main.world.add_child(rig)
	alvo = AlvoTreino.new()
	alvo.visibility_layer = 4
	main.world.add_child(alvo)
	alvo_ant = AlvoTreino.new()
	alvo_ant.visibility_layer = 2
	main.world.add_child(alvo_ant)
	alvo_x = X0 + 300.0 if interativo else 1800.0   # interativo: à frente; roteiro: fora do caminho até os golpes
	alvo.coloca(Vector2(alvo_x, CHAO[1] + main.world.position.y))
	alvo_ant.coloca(Vector2(alvo_x, CHAO[1] + main.world.position.y))
	rig.alvo = alvo
	rig_ant.alvo = alvo_ant
	boneco = null
	boneco0 = null
	if rc04:   # o alvo que o MOTOR enxerga: um boneco do Laboratório do jogo (apanha e congela como um robô)
		main.sandbox_add("boneco")
		boneco = main.robots[main.robots.size() - 1]
		boneco.vis.visible = false
		_prende_boneco()
	_oficial()
	for k in cams.size():
		cams[k].position = Vector2(clampf(X0, 400.0, 1520.0), CHAO[_pista(k)] - 86.0 + main.world.position.y)
		cams[k].reset_smoothing()
	lat.clear()
	_ev = {}
	quadro = 0

func recomeca(x := X0) -> void:
	for k in 2:
		var rb: CharacterBody2D = main.robots[k]
		rb.position = Vector2(x, CHAO[k])
		rb.velocity = Vector2.ZERO
		rb.own_vx = 0.0
		rb.facing = 1

# ------------------------------------------------------------------ tela: 2×2 ou GRANDE
## Painel → [pista seguida, máscara de camadas, título]. 2×2: ATUAL · P1 (juntas) / P1.1 (juntas) · P1.1 LIMPO.
## RC03 direção de animação: ANTERIOR (versão avaliada) × NOVO, mesmo robô, mesma física, mesmo roteiro.
const PAINEIS := {
	"2x2": [[1, 1 | 2, "ANTERIOR (avaliado) — limpo"], [1, 1 | 4, "NOVO — limpo"],
		[1, 1 | 2 | 16, "ANTERIOR — juntas"], [1, 1 | 4 | 8, "NOVO — juntas"]],
	"lado": [[1, 1 | 2, "ANTERIOR (avaliado)"], [1, 1 | 4, "NOVO"]],
	"grande": [[1, 1 | 4, "NOVO — limpo"]],
	"ac": [[1, 1 | 2, "A"], [1, 1 | 4, "C"]],                     # RC04: A (RC03b) × C (RC04), sem legendas
	"ac_juntas": [[1, 1 | 2 | 16, "A"], [1, 1 | 4 | 8, "C"]],     # RC04: depuração (juntas, contatos, área de acerto)
	"c_jogo": [[1, 1 | 4, "C"]],                                  # F1.4: só a C, na ESCALA DO JOGO (zoom 1)
	"oficial": [[0, 1, "OFICIAL"], [1, 1 | 4, "C"]],              # F2.1: jogo oficial × laboratório, escala do jogo
	"tres": [[0, 1, "OFICIAL"], [1, 1 | 2, "A"], [1, 1 | 4, "C"]],  # F2.2: oficial × A (C3.1) × C (rápido novo), escala do jogo
}
const LAYOUTS := ["2x2", "lado", "grande"]
## Painel k → [posição, tamanho, zoom].
func _geo(k: int) -> Array:
	match layout:
		"lado", "ac", "ac_juntas":
			return [Vector2(k * 960, 0), Vector2(960, 1080), 3.0]
		"grande":
			return [Vector2.ZERO, Vector2(1920, 1080), 3.4]
		"c_jogo":
			return [Vector2.ZERO, Vector2(1920, 1080), 1.0]
		"tres":
			return [Vector2(k * 640, 0), Vector2(640, 1080), float(OS.get_environment("RIG_ZOOM")) if OS.get_environment("RIG_ZOOM") != "" else 1.0]
		"oficial":
			return [Vector2(k * 960, 0), Vector2(960, 1080), float(OS.get_environment("RIG_ZOOM")) if OS.get_environment("RIG_ZOOM") != "" else 1.0]
	return [Vector2((k % 2) * 960, (k / 2) * 540), Vector2(960, 540), ZOOM]

func _pista(k: int) -> int:
	var lista: Array = PAINEIS[layout]
	return int(lista[mini(k, lista.size() - 1)][0])

func _tela_dividida() -> void:
	for pn in paineis:
		(pn[0] as Node).queue_free()
	paineis.clear()
	cams.clear()
	var camada: CanvasLayer = get_node_or_null("telas")
	if camada == null:
		camada = CanvasLayer.new()
		camada.name = "telas"
		camada.layer = 60
		add_child(camada)
	var lista: Array = PAINEIS[layout]
	for k in lista.size():
		var cont := SubViewportContainer.new()
		cont.stretch = true
		var tam: Vector2 = _geo(k)[1]
		cont.position = _geo(k)[0]
		cont.size = tam
		camada.add_child(cont)
		var sv := SubViewport.new()
		sv.size = Vector2i(tam)
		sv.world_2d = main.get_viewport().world_2d   # o MESMO mundo; só a câmera e as camadas mudam
		sv.canvas_cull_mask = int(lista[k][1])
		sv.handle_input_locally = false
		sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		cont.add_child(sv)
		var fundo := CanvasLayer.new()   # papel quadriculado (64 px) que segue o mundo: deslize de pé aparece contra a grade
		fundo.layer = -20
		fundo.follow_viewport_enabled = true
		sv.add_child(fundo)
		var grade := Node2D.new()
		grade.draw.connect(_desenha_grade.bind(grade, int(lista[k][0])))
		fundo.add_child(grade)
		var cam := Camera2D.new()
		cam.zoom = Vector2.ONE * float(_geo(k)[2])
		sv.add_child(cam)
		cam.make_current()
		cams.append(cam)
		paineis.append([cont, sv])
	if hud == null:
		hud = Control.new()
		hud.size = Vector2(1920, 1080)
		hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hud.draw.connect(_desenha_hud)
		var topo := CanvasLayer.new()
		topo.layer = 61
		add_child(topo)
		topo.add_child(hud)
	if r_novo != null and is_instance_valid(r_novo):
		for k in cams.size():
			var rb: CharacterBody2D = r_atual if _pista(k) == 0 else r_novo
			cams[k].position = rb.position + Vector2(0, -86.0 + main.world.position.y)

func _rotulo_c() -> String:
	return {"_rc04c2": "C2", "_rc04c3": "C3", "_rc04c31": "C3.1", "_rc04r1": "R1", "_rc04r1a": "R1A", "_rc05": "RC05 (articulado)"}.get(c_sufixo, "C")

func _rotulo_a() -> String:
	return {"_rc04c2": "C2", "_rc04c3": "C3", "_rc04c31": "C3.1"}.get(a_sufixo, "A")

func troca_layout(novo: String) -> void:
	layout = novo
	_tela_dividida()
	_oficial()

## F2.1: no layout "oficial" o robô de cima mostra o visual do jogo e tem um boneco-alvo próprio; fora dele, como antes.
func _oficial() -> void:
	if r_atual == null or not is_instance_valid(r_atual):
		return
	r_atual.vis.visible = not rc04 or layout in ["oficial", "tres"]
	if rc04 and layout in ["oficial", "tres"] and (boneco0 == null or not is_instance_valid(boneco0)):
		main.sandbox_add("boneco")
		boneco0 = main.robots[main.robots.size() - 1]
	if boneco0 != null and is_instance_valid(boneco0):
		boneco0.vis.visible = false
	if rc04 and layout in ["oficial", "tres"] and (alvo0 == null or not is_instance_valid(alvo0)):
		alvo0 = AlvoTreino.new()
		alvo0.visibility_layer = 1
		main.world.add_child(alvo0)
		alvo0.coloca(Vector2(alvo_x, CHAO[0] + main.world.position.y))
	_prende_boneco()

func _desenha_grade(g: Node2D, k: int) -> void:
	var oy: float = main.world.position.y
	var y0: float = CHAO[k] - 512.0 + oy
	g.draw_rect(Rect2(0, y0 - 64, 1920, 640), Color("#eef1f4"))
	for x in range(0, 1921, 32):
		g.draw_line(Vector2(x, y0), Vector2(x, CHAO[k] + oy), Color(0.55, 0.6, 0.68, 0.22 if x % 64 == 0 else 0.1), 1.0)
	for y in range(int(y0), int(CHAO[k] + oy) + 1, 32):
		g.draw_line(Vector2(0, y), Vector2(1920, y), Color(0.55, 0.6, 0.68, 0.22 if (y - int(y0)) % 64 == 0 else 0.1), 1.0)

## Seção de golpes: os dois robôs voltam para X_GOLPES e o alvo fica na distância de golpe deste robô.
func prepara_golpes() -> void:
	recomeca(X_GOLPES)
	alvo_x = X_GOLPES + float(rig.d.get("alvo_dist", 70.0))
	alvo.coloca(Vector2(alvo_x, CHAO[1] + main.world.position.y))
	alvo_ant.coloca(Vector2(alvo_x, CHAO[1] + main.world.position.y))
	if alvo0 != null and is_instance_valid(alvo0):
		alvo0.coloca(Vector2(alvo_x, CHAO[0] + main.world.position.y))
	_prende_boneco()

## RC04: alvo a `dist` px do robô (ou fora de cena, `erro`); o boneco do jogo vai junto.
func poe_alvo(dist: float, erro := false, modo := "") -> void:
	alvo_erro = erro
	if modo != "" and modo != "erro":
		alvo_modo = modo
	alvo_x = r_novo.position.x + dist * float(r_novo.facing)
	var y: float = CHAO[1] + main.world.position.y
	for a in [alvo, alvo_ant]:
		a.coloca(Vector2(alvo_x, y))
		a.visible = not erro
		a.modo = alvo_modo
	if alvo0 != null and is_instance_valid(alvo0):
		alvo0.coloca(Vector2(alvo_x, CHAO[0] + main.world.position.y))
		alvo0.visible = not erro
	_prende_boneco()

## O boneco fica parado no lugar do alvo de treino, sem dano acumulado (hitstop sempre o mesmo) e sem ser arremessado.
func _prende_boneco() -> void:
	if boneco == null or not is_instance_valid(boneco):
		return
	boneco.position = Vector2(alvo_x, CHAO[1]) if not alvo_erro else Vector2(alvo_x, CHAO[1])
	boneco.velocity = Vector2.ZERO
	boneco.own_vx = 0.0
	boneco.dmg = 0.0
	boneco.stun_t = 0.0
	boneco.recover_t = 0.0
	boneco.invuln = 9999.0 if alvo_erro else 0.0
	boneco.facing = -1
	boneco.active = true
	if layout in ["oficial", "tres"] and r_atual != null and is_instance_valid(r_atual) and r_atual.stun_t <= 0.0:
		r_atual.invuln = 0.0   # F2.1: sem o pisca-pisca de invulnerabilidade do jogo (atrapalha ver a animação)
		r_novo.invuln = 0.0
	if boneco0 != null and is_instance_valid(boneco0):   # F2.1: o mesmo, na pista oficial (fora de cena quando "erro")
		boneco0.position = Vector2(alvo_x if not alvo_erro and alvo.visible else alvo_x + 4000.0, CHAO[0])
		boneco0.velocity = Vector2.ZERO
		boneco0.own_vx = 0.0
		boneco0.dmg = 0.0
		boneco0.stun_t = 0.0
		boneco0.recover_t = 0.0
		boneco0.invuln = 0.0
		boneco0.facing = -1
		boneco0.active = true

# ------------------------------------------------------------------ entrada (interativo) e atalhos
## Os botões de golpe saem da entrada do robô de baixo (a física dele fica só com o movimento) e disparam o golpe do
## rig no MESMO quadro (o lab roda antes da física e o rig depois: resposta no quadro do comando).
func _golpes_para_o_rig() -> void:
	var v1: Dictionary = PlayerInput.virtual.get("v1", {})
	if rig == null or not is_instance_valid(rig) or rc04:   # RC04: o golpe é do MOTOR (o robô golpeia de verdade)
		return
	var bot: Dictionary = rig.G.get("botoes", {})
	var seg := false
	for b in ["hammer", "heavy"]:
		var agora := bool(v1.get(b, false))
		if agora and not bool(_golpe_ant.get(b, false)) and bot.has(b):
			rig.golpear(String(bot[b]))
			if rig_ant != null and is_instance_valid(rig_ant):
				rig_ant.golpear(String(bot[b]))
		if agora and b == "heavy":
			seg = true
		_golpe_ant[b] = agora
		v1.erase(b)
	rig.segurando = seg
	if rig_ant != null and is_instance_valid(rig_ant):
		rig_ant.segurando = seg
func _physics_process(_dt: float) -> void:
	if interativo:
		var s := {}
		for dev in PlayerInput.all_devices():
			if dev == "v0" or dev == "v1":
				continue
			var lido: Dictionary = PlayerInput._read(dev)   # leitura fresca deste quadro (sem atraso)
			for a in ACOES:
				if bool(lido.get(a, false)):
					s[a] = true
		PlayerInput.virtual["v0"] = s
		PlayerInput.virtual["v1"] = s.duplicate()
	_golpes_para_o_rig()
	_prende_boneco()
	_soco_quadro()
	if pausado and passo_q > 0:
		passo_q -= 1
		if passo_q == 0:
			get_tree().paused = true

## REAÇÕES: o socador do alvo bate no robô de baixo; no quadro do contato os DOIS robôs recebem o mesmo empurrão
## (física do jogo, `knock`) e o rig P1.1 recebe a reação. Para onde empurra = para longe do alvo.
func soca(tipo: String) -> void:
	if rig == null or not is_instance_valid(rig) or not _soco.is_empty():
		return
	var R: Dictionary = rig.d.get("reacoes", {}).get(tipo, {})
	if R.is_empty():
		return
	alvo.soca(r_novo.global_position + Vector2(0, -50.0), tipo == "arremesso")
	alvo_ant.soca(r_novo.global_position + Vector2(0, -50.0), tipo == "arremesso")
	if alvo0 != null and is_instance_valid(alvo0):
		alvo0.soca(r_atual.global_position + Vector2(0, -50.0), tipo == "arremesso")
	_soco = {"q": 3, "tipo": tipo}

func _soco_quadro() -> void:
	if _soco.is_empty():
		return
	_soco["q"] = int(_soco["q"]) - 1
	if int(_soco["q"]) > 0:
		return
	var tipo: String = _soco["tipo"]
	_soco = {}
	var R: Dictionary = rig.d["reacoes"][tipo]
	var dirp := 1 if r_novo.position.x >= alvo.base.x else -1
	var e: Array = R["empurrao"]
	for rb in [r_atual, r_novo]:
		rb.invuln = 0.0
		rb.knock(dirp, float(e[0]), float(e[1]), float(R["stun"]))
	rig.reagir(tipo, float(dirp), Vector2(r_novo.position.x - dirp * 10.0, r_novo.position.y - 50.0))
	rig_ant.reagir(tipo, float(dirp), Vector2(r_novo.position.x - dirp * 10.0, r_novo.position.y - 50.0))

func _tecla(nomes: Array) -> bool:
	var agora := false
	for k in nomes:
		agora = agora or Input.is_physical_key_pressed(k)
	var chave := str(nomes[0])
	var antes: bool = _teclas.get(chave, false)
	_teclas[chave] = agora
	return agora and not antes

func _process(_dt: float) -> void:
	if r_novo == null or not is_instance_valid(r_novo) or not is_instance_valid(r_atual):
		return
	if interativo:
		if _tecla([KEY_F1, KEY_1]):
			rig.debug = not rig.debug
			rig_ant.debug = rig.debug
		if _tecla([KEY_F8, KEY_8]):
			soca("leve")
		if _tecla([KEY_F9, KEY_9]):
			soca("arremesso")
		if _tecla([KEY_F7, KEY_7]):
			if rc04:   # RC04: limpo ↔ depuração (juntas, contatos)
				troca_layout({"ac": "ac_juntas", "ac_juntas": "c_jogo", "c_jogo": "oficial", "oficial": "tres"}.get(layout, "ac"))
			else:
				troca_layout(LAYOUTS[(LAYOUTS.find(layout) + 1) % LAYOUTS.size()])
		if _tecla([KEY_F2, KEY_2]):
			lento = not lento
			Engine.time_scale = 0.25 if lento else 1.0
		if _tecla([KEY_F3, KEY_3]):
			if rc04:   # C ↔ C2 na pista da direita
				var cic := ["_rc04", "_rc04c2", "_rc04c3", "_rc04c31"]
				c_sufixo = cic[(cic.find(c_sufixo) + 1) % cic.size()]
			mi = (mi + 1) % MODELOS.size()
			get_tree().paused = false
			pausado = false
			partida()
			return
		if _tecla([KEY_F4, KEY_4, KEY_R]):
			recomeca()
		if _tecla([KEY_F5, KEY_5]):
			pausado = not pausado
			get_tree().paused = pausado
		if _tecla([KEY_F6, KEY_6]) and pausado:
			passo_q = 1
			get_tree().paused = false
		if _tecla([KEY_ESCAPE]):
			Engine.time_scale = 1.0
			get_tree().quit()
		if main.state != main.S.RUN or main.robots.size() < 2 or not r_novo.alive or not r_atual.alive:
			partida()   # caiu/explodiu ou a rodada acabou: o laboratório recomeça sozinho
			return
	if rc04:   # efeitos genéricos do jogo (estrela no centro do alvo, texto, faíscas) ficam fora do teste de animação
		if interativo and _tecla([KEY_V]):
			vfx = not vfx
		if not vfx:
			main.sparks.clear()
			main.impacts.clear()
			main.floaters.clear()
		if interativo and _tecla([KEY_0]):
			var ciclo := [[62.0, "imovel"], [44.0, "imovel"], [62.0, "reage"], [62.0, "quebra"], [62.0, "erro"]]
			_alvo_i = (_alvo_i + 1) % ciclo.size()
			poe_alvo(float(ciclo[_alvo_i][0]), String(ciclo[_alvo_i][1]) == "erro", String(ciclo[_alvo_i][1]))
	for k in cams.size():
		var pista := _pista(k)
		var rb: CharacterBody2D = r_atual if pista == 0 else r_novo
		# câmera em coordenadas do CANVAS: o mundo fica deslocado pela faixa do placar (world.position.y)
		var oy: float = main.world.position.y
		var ac := Vector2(clampf(rb.position.x, 300.0, 1620.0), minf(CHAO[pista] - 70.0, rb.position.y - 70.0) + oy)
		cams[k].position = cams[k].position.lerp(ac, 0.3)   # segue de perto: o robô não sai do quadro
	hud.queue_redraw()

# ------------------------------------------------------------------ latência visual (depois do rig no mesmo quadro)
func mede_quadro() -> void:
	quadro += 1
	var ent: Dictionary = PlayerInput.virtual.get("v1", {})
	var sig_n: PackedFloat32Array = rig.assinatura()
	var sig_a := _assina_atual()
	var mudou := ""
	for a in ["left", "right", "jump"]:
		if bool(ent.get(a, false)) != bool(_ent_ant.get(a, false)):
			mudou += ("+" if ent.get(a, false) else "-") + a + " "
	# só comandos dados com o robô PARADO no chão (arrancar, saltar): aí "a pose começou a reagir" é inequívoco
	if mudou != "" and _ev.is_empty() and _parado_ant:
		# referência = o quadro ANTERIOR ao comando; a pose "sem comando" é extrapolada do balanço de parado
		_ev = {"q": quadro, "cmd": mudou.strip_edges(), "v0": _vel_ant, "p0": _pos_ant, "n0": _sig_novo, "n1": _sig_novo2,
			"a0": _sig_atual, "a1": _sig_atual2, "fis": -1, "novo": -1, "atual": -1}
	if not _ev.is_empty():
		var dq: int = quadro - int(_ev["q"])
		if int(_ev["fis"]) < 0 and ((r_novo.velocity - (_ev["v0"] as Vector2)).length() > 1.0 or r_novo.position.distance_to(_ev["p0"]) > 0.05):
			_ev["fis"] = dq
		if int(_ev["novo"]) < 0 and _dif_prev(sig_n, _ev["n0"], _ev["n1"], dq + 1) > 0.5:
			_ev["novo"] = dq
		if int(_ev["atual"]) < 0 and _dif_prev(sig_a, _ev["a0"], _ev["a1"], dq + 1) > 0.5:
			_ev["atual"] = dq
		if dq >= 20 or (int(_ev["fis"]) >= 0 and int(_ev["novo"]) >= 0 and int(_ev["atual"]) >= 0):
			lat.append(_ev.duplicate())
			_ev = {}
	_ent_ant = ent.duplicate()
	_parado_ant = r_novo.is_on_floor() and r_novo.velocity.length() < 1.0
	_vel_ant = r_novo.velocity
	_pos_ant = r_novo.position
	_sig_novo2 = _sig_novo
	_sig_atual2 = _sig_atual
	_sig_novo = sig_n
	_sig_atual = sig_a

## Diferença entre a pose agora e a pose "sem comando" (extrapolada dos 2 quadros antes do comando, n passos adiante).
func _dif_prev(a: PackedFloat32Array, b0, b1, n: int) -> float:
	if not (b0 is PackedFloat32Array) or not (b1 is PackedFloat32Array) or (b0 as PackedFloat32Array).size() != a.size() or (b1 as PackedFloat32Array).size() != a.size():
		return 0.0
	var m := 0.0
	for i in a.size():
		m = maxf(m, absf(a[i] - (b0[i] + (b0[i] - b1[i]) * n)))
	return m

func _dif(a: PackedFloat32Array, b) -> float:
	if not (b is PackedFloat32Array) or (b as PackedFloat32Array).size() != a.size():
		return 999.0
	var m := 0.0
	for i in a.size():
		m = maxf(m, absf(a[i] - b[i]))
	return m

## Assinatura da pose do visual ATUAL (números da pose atual, em px/graus aproximados).
func _assina_atual() -> PackedFloat32Array:
	var o := PackedFloat32Array()
	var p: Dictionary = r_atual.vis.current_pose()
	var ks := p.keys()
	ks.sort()
	for k in ks:
		var v = p[k]
		if v is float or v is int:
			o.append(float(v) * (57.3 if String(k).contains("ang") or String(k) == "tool" or String(k) == "lean" else 1.0))
		elif v is Vector2:
			o.append((v as Vector2).x)
			o.append((v as Vector2).y)
		elif v is Array:
			for e in v:
				if e is Vector2:
					o.append((e as Vector2).x)
					o.append((e as Vector2).y)
				elif e is float or e is int:
					o.append(float(e))
	return o

func resumo_latencia() -> Dictionary:
	var fis := []
	var novo := []
	var atual := []
	for e in lat:
		if int(e["fis"]) >= 0 and int(e["novo"]) >= 0:
			fis.append(int(e["fis"]))
			novo.append(int(e["novo"]) - int(e["fis"]))
		if int(e["fis"]) >= 0 and int(e["atual"]) >= 0:
			atual.append(int(e["atual"]) - int(e["fis"]))
	return {"eventos": lat.size(), "novo_max_q": novo.max() if novo.size() > 0 else -1, "atual_max_q": atual.max() if atual.size() > 0 else -1,
		"novo_medio_q": snappedf(_media(novo), 0.01), "atual_medio_q": snappedf(_media(atual), 0.01)}

func _media(a: Array) -> float:
	var s := 0.0
	for x in a:
		s += float(x)
	return s / maxf(a.size(), 1.0)

# ------------------------------------------------------------------ painel
func _txt(p: Vector2, s: String, tam := 22, cor := Color("#20242c")) -> void:
	hud.draw_string(ThemeDB.fallback_font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam, cor)

func _desenha_hud() -> void:
	var nome: String = MODELOS[mi][2]
	var lista: Array = PAINEIS[layout]
	if rc04:   # RC04: só a letra de cada versão (o vídeo vai para avaliação sem legendas)
		for k in range(1, lista.size()):
			hud.draw_rect(Rect2(_geo(k)[0].x - 3, 0, 6, 1080), Color("#20242c"))
		for k in lista.size():
			var o: Vector2 = _geo(k)[0]
			_txt(o + Vector2(20, 44), _rotulo_c() if String(lista[k][2]) == "C" else (_rotulo_a() if String(lista[k][2]) == "A" else String(lista[k][2])), 34, Color("#20242c"))
		if interativo:
			hud.draw_rect(Rect2(10, 1044, 1480, 28), Color(1, 1, 1, 0.85))
			_txt(Vector2(20, 1064), "MARRETA golpe · PESADO (segura = carga) · 2 lento ¼%s · 3 C/C2/C3 · 4 recomeça · 5 pausa · 6 quadro · 7 tela · 0 alvo (%s) · V efeitos · ESC" % [" (LIGADO)" if lento else "", "sem alvo" if alvo_erro else ("%d %s" % [int(absf(alvo_x - r_novo.position.x)), alvo_modo])], 17)
		if pausado:
			_txt(Vector2(880, 300), "PAUSA", 48, Color("#c0392b"))
		return
	if layout == "2x2":
		hud.draw_rect(Rect2(0, 537, 1920, 6), Color("#20242c"))
	if layout != "grande":
		hud.draw_rect(Rect2(957, 0, 6, 1080), Color("#20242c"))
	for k in lista.size():
		var o: Vector2 = _geo(k)[0]
		var tit := "%s · %s" % [lista[k][2], nome]
		hud.draw_rect(Rect2(o + Vector2(8, 8), Vector2(tit.length() * 10.5 + 20, 30)), Color(1, 1, 1, 0.85))
		_txt(o + Vector2(18, 30), tit, 19, Color("#20242c") if k % 2 == 0 else Color("#0b5e8a"))
	# comandos deste quadro (os MESMOS nas duas pistas) e trecho do roteiro
	var ent: Dictionary = PlayerInput.virtual.get("v0", {})
	var cmd := ""
	for par in [["left", "←"], ["right", "→"], ["up", "↑"], ["down", "↓"], ["jump", "PULO"], ["hammer", "GOLPE"], ["heavy", "PESADO"]]:
		cmd += (par[1] + " ") if bool(ent.get(par[0], false)) else ""
	var o2 := Vector2(1500, 1000) if layout == "2x2" else Vector2(1500, 990)
	hud.draw_rect(Rect2(o2, Vector2(410, 30)), Color(1, 1, 1, 0.85))
	_txt(o2 + Vector2(12, 22), "comando: " + (cmd if cmd != "" else "—"), 18)
	if fase != "":
		hud.draw_rect(Rect2(o2 + Vector2(0, 34), Vector2(410, 30)), Color(1, 1, 1, 0.85))
		_txt(o2 + Vector2(12, 56), fase, 18, Color("#7a4a00"))
	if rig != null and is_instance_valid(rig) and not rig.J.is_empty() and layout == "2x2":
		var rp: Dictionary = rig.relatorio()
		hud.draw_rect(Rect2(10, 994, 900, 56), Color(1, 1, 1, 0.85))
		var g := ("golpe: %s · %s" % [rig.golpe["id"], rig.golpe.get("seg", "")]) if not rig.golpe.is_empty() else "golpe: —"
		_txt(Vector2(20, 1015), "pernas: %s · %s · %.3f ms/quadro" % [rig.estados(), g, rp["ms_medio"]], 17)
		_txt(Vector2(20, 1040), "comprimento ±%.3f px · deslize máx %.2f px · mão fora da pega %.2f px · acertos %d" % [rp["seg_max_px"], rp["deslize_max_px"], rp["mao_pega_px"], rig.acertos.size()], 17)
	if interativo:
		hud.draw_rect(Rect2(10, 1052 if layout == "2x2" else 1044, 1480, 28), Color(1, 1, 1, 0.85))
		_txt(Vector2(20, 1072 if layout == "2x2" else 1064), "MARRETA golpe · PESADO (segura = carga) · 8 leva soco · 9 arremesso · 1 juntas · 2 lento ¼%s · 4 recomeça · 5 pausa · 6 quadro · 7 tela · ESC" % (" (LIGADO)" if lento else ""), 17)
	if pausado:
		_txt(Vector2(880, 300), "PAUSA", 48, Color("#c0392b"))
