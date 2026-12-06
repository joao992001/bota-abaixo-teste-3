extends Node
## DV08.01 · LAB01 — LABORATÓRIO DE ANIMAÇÃO do Marretão V2.0 (MA02). Isolado das partidas (arena só de teste rig_lab,
## sem HUD, sem itens, sem eventos). Pista de cima = Marretão ESTÁVEL (referência), pista de baixo = MA02 articulado; os
## DOIS recebem os MESMOS comandos no mesmo quadro (física idêntica: o rig só lê o motor). Alvo de treino em cada pista e o
## degrau do rig_lab como obstáculo.
##   Interativo:  Bota-Abaixo -- --lab01
##     1..9 ação (repete sem parar) · 0/M controle manual (teclado/controle comanda os dois) · R recomeça a ação
##     ESPAÇO pausa · . (ponto) avança 1 quadro · L lento (¼) · TAB câmera (duas pistas · MA02 perto · estável perto · 1×)
##     H golpe leve recebido · G golpe forte (arremesso) · ESC sai
##   Gravação:    --lab01cap=DIR  (env LAB01_SO=a01,a02… · LAB01_CAM=duas,ma02,real) → DIR/<ação>_<câmera>/q_00000.jpg
## Reaproveita a pista dupla e os rótulos do cap_ab.gd e o alvo de treino do RC03 (nada do jogo é alterado).

const CapAb := preload("res://tests/cap_ab.gd")
const AlvoTreino := preload("res://player/rig/alvo_treino.gd")
const CHAO := [512.0, 1088.0]
const X0 := 224.0
const X_ALVO := 293.0   # LAB02.02: borda do alvo no ponto de contato dos golpes (antes ficava ~30 px além da face)
const TECLAS := ["left", "right", "up", "down", "jump", "hammer", "heavy", "dodge"]
## Roteiros: [quadros, comandos]; comandos especiais: "acerto": "leve"/"forte" (golpe recebido nos dois robôs no mesmo quadro),
## "dano": % do Amassômetro antes do golpe (arremesso visível). Cada ação recomeça do mesmo lugar (x = 224, virado à direita).
const ACOES := {
	"a01": ["A01 Repouso", [[240, {}]]],
	"a02": ["A02 Corrida · freada · virada", [[36, {"right": true}], [34, {}], [30, {"left": true}], [30, {}], [8, {"right": true}], [40, {}]]],
	"a03": ["A03 Pulo normal (alto e curto)", [[20, {}], [16, {"jump": true}], [70, {}], [3, {"jump": true}], [50, {}]]],
	"a04": ["A04 Pulo duplo", [[20, {}], [10, {"jump": true}], [16, {}], [10, {"jump": true}], [80, {}]]],
	"a05": ["A05 Ataque rápido (×3, cima, no ar)", [[20, {}], [2, {"hammer": true}], [12, {}], [2, {"hammer": true}], [12, {}], [2, {"hammer": true}], [40, {}],
		[2, {"up": true, "hammer": true}], [36, {"up": true}], [10, {}], [10, {"jump": true}], [6, {}], [2, {"down": true, "hammer": true}], [44, {"down": true}]]],
	"a06": ["A06 Ataque pesado (normal, carregado, cima)", [[20, {}], [2, {"heavy": true}], [70, {}], [44, {"heavy": true}], [70, {}],
		[2, {"up": true, "heavy": true}], [64, {"up": true}], [10, {}]]],
	"a07": ["A07 Esquivas (frente, trás, no ar)", [[20, {}], [2, {"dodge": true, "right": true}], [40, {}], [2, {"dodge": true, "left": true}], [40, {}],
		[2, {"right": true}], [10, {"jump": true}], [4, {}], [2, {"dodge": true, "right": true}], [60, {}]]],
	"a08": ["A08 Reações (leve, forte/arremesso)", [[20, {}], [1, {"acerto": "leve"}], [60, {}], [1, {"acerto": "forte", "dano": 140.0}], [110, {}]]],
	"a09": ["Transições: corre → golpes → esquiva → degrau", [[18, {"right": true}], [2, {"right": true, "hammer": true}], [14, {}], [2, {"dodge": true, "right": true}],
		[16, {}], [2, {"heavy": true}], [64, {}], [10, {"right": true}], [10, {"right": true, "jump": true}], [24, {"right": true}], [30, {}]]],
	# LAB02.01 · coreografia dos ataques (3º item = ajuste do rig só no laboratório: variação do leve por golpe, pesado AP01/AP02).
	# O alvo de treino não é robô: o motor não encadeia o combo nele, então a sequência AL01→AL02→AL03 é forçada no visual.
	"b01": ["AL01 Varredura lateral (isolado)", [[20, {}], [2, {"hammer": true}], [60, {}], [2, {"hammer": true}], [60, {}]], {"seq": [0]}],
	"b02": ["AL02 Golpe de retorno (isolado)", [[20, {}], [2, {"hammer": true}], [60, {}], [2, {"hammer": true}], [60, {}]], {"seq": [1]}],
	"b03": ["AL03 Finalização ascendente (isolado)", [[20, {}], [2, {"hammer": true}], [60, {}], [2, {"hammer": true}], [60, {}]], {"seq": [2]}],
	"b04": ["Sequência AL01 → AL02 → AL03", [[20, {}], [2, {"hammer": true}], [18, {}], [2, {"hammer": true}], [18, {}], [2, {"hammer": true}], [70, {}],
		[2, {"hammer": true}], [18, {}], [2, {"hammer": true}], [18, {}], [2, {"hammer": true}], [60, {}]], {"seq": [0, 1, 2]}],
	"b05": ["AP01 Pesado descendente (normal e carregado)", [[20, {}], [2, {"heavy": true}], [80, {}], [44, {"heavy": true}], [80, {}]], {"pesado": "AP01"}],
	"b06": ["AP02 Pesado circular (normal e carregado)", [[20, {}], [2, {"heavy": true}], [80, {}], [44, {"heavy": true}], [80, {}]], {"pesado": "AP02"}],
	"b07": ["Leves × pesado", [[20, {}], [2, {"hammer": true}], [18, {}], [2, {"hammer": true}], [18, {}], [2, {"hammer": true}], [26, {}],
		[2, {"heavy": true}], [84, {}]], {"seq": [0, 1, 2]}],
	"b08": ["Interrupções (golpe→esquiva, pesado→esquiva, golpe→pulo)", [[20, {}], [2, {"hammer": true}], [6, {}], [2, {"dodge": true, "right": true}],
		[34, {}], [2, {"heavy": true}], [12, {}], [2, {"dodge": true, "right": true}], [40, {}], [2, {"hammer": true}], [8, {}], [6, {"jump": true}],
		[56, {}]], {"seq": [0, 1, 2]}],
	# LAB02.02 · o mesmo golpe em três situações: no ALVO, no VAZIO (de costas para o alvo) e o pesado no CHÃO × no alvo
	"b09": ["Tipos de acerto: alvo · vazio · chão", [[20, {}], [2, {"hammer": true}], [34, {}], [3, {"left": true}], [24, {}],
		[2, {"hammer": true}], [34, {}], [2, {"heavy": true}], [84, {}], [3, {"right": true}], [24, {}], [2, {"heavy": true}], [84, {}]],
		{"seq": [0]}],
	# LAB02.03 · pernas no OUTRO sentido: vira para a esquerda, guarda, três leves, pesado circular
	"b10": ["Virado para a esquerda: leves + pesado", [[4, {"left": true}], [26, {}], [2, {"hammer": true}], [18, {}], [2, {"hammer": true}],
		[18, {}], [2, {"hammer": true}], [44, {}], [2, {"heavy": true}], [84, {}]], {"seq": [0, 1, 2], "pesado": "AP02"}],
}
const CAMS := ["duas", "ma02", "meio", "estavel", "real"]

var d
var main
var cab
var rs: Array = []
var alvos: Array = []
var acao := "a01"
var manual := false
var seg_i := 0
var seg_q := 0
var quadro := 0
var cam := "duas"
var cam_c := Vector2.ZERO
var lento := false
var pausado := false
var passo_q := 0
var interativo := false
var _teclas := {}
var _hit_ant := [false, false]
var info: Label
var ajuda: Label
var banco := "a"              # teclas 1–9: banco "a" (LAB01) ou "b" (LAB02 · ataques) — B troca
var efeitos := true           # E liga/desliga os efeitos do rig (avaliar só o corpo)
var pesado_manual := ""       # P alterna AP01/AP02 no controle manual
var _impactos := 0
var _sem_leve := 0
var acoes := ACOES.duplicate()   # + "c01" (livre), gerada com semente fixa


func _init(driver) -> void:
	d = driver
	main = driver.main
	cab = CapAb.new(driver)
	cab.rig = "ma02"
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_physics_priority = -100   # comandos do quadro ANTES da física dos robôs
	acoes["c01"] = ["LIVRE (entrada improvisada, não coreografada)", _gera_livre(), {"livre": true}]


## LAB02.02 · roteiro LIVRE: comandos improvisados por sorteio (semente fixa), pelo mesmo caminho do controle manual —
## corre, vira, pula, esquiva, golpeia perto e longe do alvo, leves soltos e em rajada, pesado normal e carregado.
## Não é coreografia: a variação do leve segue a regra do manual (AL01→AL02→AL03, zera após 0,5 s sem leve).
func _gera_livre() -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261206
	var rt: Array = [[20, {}]]
	var x := 0.0      # deslocamento estimado desde o começo (px)
	var lado := 1.0   # para onde está virado
	var n := 20
	while n < 1500:
		var k := rng.randf()
		var seg: Array = []
		var para := 1.0 if x < 40.0 else -1.0   # o alvo fica ~70 px à frente do começo
		if k < 0.3:   # leves: 1 a 3, ritmo irregular (às vezes vira antes para o alvo)
			if lado != para and rng.randf() < 0.7:
				seg.append([3, {("right" if para > 0 else "left"): true}])
				lado = para
			for i in rng.randi_range(1, 3):
				seg.append([2, {"hammer": true}])
				seg.append([rng.randi_range(13, 26), {}])
		elif k < 0.44:   # pesado, às vezes carregado
			if lado != para:
				seg.append([3, {("right" if para > 0 else "left"): true}])
				lado = para
			seg.append([rng.randi_range(30, 50) if rng.randf() < 0.35 else 2, {"heavy": true}])
			seg.append([rng.randi_range(36, 60), {}])
		elif k < 0.64:   # corre (e às vezes golpeia correndo)
			var dd := (-1.0 if x > 220.0 else (1.0 if x < -120.0 else (1.0 if rng.randf() < 0.5 else -1.0)))
			var q := rng.randi_range(8, 30)
			var nome := "right" if dd > 0 else "left"
			seg.append([q, {nome: true}])
			x += dd * q * 8.0
			lado = dd
			if rng.randf() < 0.45:
				seg.append([2, {nome: true, "hammer": true}])
				seg.append([16, {}])
			else:
				seg.append([rng.randi_range(6, 20), {}])
		elif k < 0.76:   # pulo (curto ou alto), às vezes golpe no ar ou pulo duplo
			seg.append([rng.randi_range(4, 14), {"jump": true}])
			seg.append([rng.randi_range(6, 14), {}])
			var z := rng.randf()
			if z < 0.35:
				seg.append([2, {"hammer": true}])
			elif z < 0.6:
				seg.append([8, {"jump": true}])
			elif z < 0.75:
				seg.append([2, {"down": true, "hammer": true}])
			seg.append([36, {}])
		elif k < 0.88:   # esquiva, às vezes logo depois de um golpe (interrupção que o motor permite)
			if rng.randf() < 0.4:
				seg.append([2, {"hammer": true}])
				seg.append([rng.randi_range(5, 9), {}])
			var dd := -1.0 if x > 150.0 else 1.0 if x < -60.0 else (1.0 if rng.randf() < 0.5 else -1.0)
			seg.append([2, {"dodge": true, ("right" if dd > 0 else "left"): true}])
			x += dd * 110.0
			seg.append([rng.randi_range(18, 30), {}])
		elif k < 0.93:   # golpe para cima
			seg.append([2, {"up": true, "hammer": true}])
			seg.append([26, {"up": true}])
			seg.append([8, {}])
		else:
			seg.append([rng.randi_range(14, 40), {}])
		for sg in seg:
			n += int(sg[0])
		rt.append_array(seg)
	return rt


func abre(inter: bool) -> void:
	interativo = inter
	main.add_child(self)
	await cab._partida_ab()
	rs = [main.robots[0], main.robots[1]]
	for k in 2:
		var a: Node2D = AlvoTreino.new()
		main.world.add_child(a)
		a.coloca(Vector2(X_ALVO, CHAO[k]))
		alvos.append(a)
	cab._limpa_cl()
	info = cab._rotulo("", Vector2(30, 1036), 24, Color("#f4efe6"), Color(0.16, 0.15, 0.2, 0.85))
	if interativo:
		ajuda = cab._rotulo("B banco LAB01/LAB02/livre · 1-9 ação · E efeitos · P AP01/AP02 · 0/M manual · R recomeça · ESPAÇO pausa · . quadro · L lento · TAB câmera · H leve · G forte · ESC sai",
			Vector2(30, 994), 20, Color("#f4efe6"), Color(0.16, 0.15, 0.2, 0.7))
	recomeca()


var aquece := 0


func recomeca() -> void:
	seg_i = 0
	seg_q = 0
	quadro = 0
	cam_c = Vector2.ZERO
	for k in 2:
		var rb: CharacterBody2D = rs[k]
		rb.position = Vector2(X0, CHAO[k])
		rb.velocity = Vector2.ZERO
		rb.own_vx = 0.0
		rb.facing = 1
		rb.dmg = 0.0
		rb.invuln = 0.0
		for campo in ["atk_t", "atk_cd", "stun_t", "dodge_t", "heavy_charge", "hitstop", "buffer", "push_vx", "guard_t"]:
			if rb.get(campo) != null:
				rb.set(campo, 0.0)
		if rb.get("atk") != null:
			rb.set("atk", "")
		(alvos[k] as Node2D).coloca(Vector2(X_ALVO, CHAO[k]))
	_config_rig()


func _rig():
	return rs[1].get_node_or_null("rig_ma02") if rs.size() > 1 and is_instance_valid(rs[1]) else null


func _config_rig() -> void:
	var rg = _rig()
	if rg == null:
		return
	var cfg: Dictionary = acoes[acao][2] if acoes[acao].size() > 2 else {}
	var livre := manual or bool(cfg.get("livre", false))
	rg.lab_alvos = [alvos[1]] if alvos.size() > 1 else []
	rg.lab_seq_rapido = [0, 1, 2] if livre else Array(cfg.get("seq", []))
	rg.lab_pesado = pesado_manual if manual else String(cfg.get("pesado", ""))
	rg.n_rapidos = 0
	rg.efeitos = efeitos


func _cmd_do_quadro() -> Dictionary:
	if aquece > 0:   # gravação: quadros parados antes de cada tomada (o estado da tomada anterior assenta)
		aquece -= 1
		if aquece == 0:
			recomeca()
		return {}
	if manual:
		var s := {}
		for dev in PlayerInput.all_devices():
			if dev == "v0" or dev == "v1":
				continue
			var lido: Dictionary = PlayerInput._read(dev)
			for a in TECLAS:
				if bool(lido.get(a, false)):
					s[a] = true
		return s
	var roteiro: Array = acoes[acao][1]
	if seg_i >= roteiro.size():
		recomeca()
	var seg: Array = roteiro[seg_i]
	var c: Dictionary = seg[1]
	if seg_q == 0 and c.has("acerto"):
		for k in 2:
			var rb = rs[k]
			rb.invuln = 0.0
			rb.guard_t = 0.0
			rb.dmg = float(c.get("dano", rb.dmg))
			rb.take_hit(-1, "pesado" if String(c["acerto"]) == "forte" else "rapido", 9)
	seg_q += 1
	if seg_q >= int(seg[0]):
		seg_q = 0
		seg_i += 1
	return c


func _physics_process(_dt: float) -> void:
	if rs.is_empty() or not is_instance_valid(rs[0]) or not is_instance_valid(rs[1]):
		return
	if interativo:
		_teclado()
	if get_tree().paused:
		return
	var c := _cmd_do_quadro()
	var s := {}
	for a in TECLAS:
		if bool(c.get(a, false)):
			s[a] = true
	PlayerInput.virtual["v0"] = s
	PlayerInput.virtual["v1"] = s.duplicate()
	quadro += 1
	_camera()
	_alvo_acerto()
	var rg = _rig()
	if rg != null:
		if int(rg.impactos_n) > _impactos and efeitos:   # tremor de câmera no impacto (só no laboratório): alvo > chão; vazio não treme
			var pz := String(rs[1].atk) == "pesado"
			main.shake((9.0 if pz else 2.5) if String(rg.tipo_imp) == "alvo" else 6.0)
		_impactos = int(rg.impactos_n)
		_sem_leve = 0 if String(rs[1].atk) == "rapido" else _sem_leve + 1
		if (manual or acao == "c01") and _sem_leve > 30:
			rg.n_rapidos = 0
	info.text = "%s   ·   %s   ·   câmera: %s%s%s   ·   quadro %d" % [("MANUAL" if manual else String(acoes[acao][0])),
		("cima ESTÁVEL · baixo MA02" if cam in ["duas", "real"] else ("MA02" if cam in ["ma02", "meio"] else "ESTÁVEL")) + ("" if efeitos else " · SEM EFEITOS"), cam,
		"   ·   LENTO ¼" if lento else "", "   ·   PAUSA" if pausado else "", quadro]
	if pausado and passo_q > 0:
		passo_q -= 1
		if passo_q == 0:
			get_tree().paused = true


## No quadro em que o MOTOR marca o acerto, o alvo de treino da pista recebe o empurrão (só visual: o alvo não é corpo).
func _alvo_acerto() -> void:
	for k in 2:
		var rb = rs[k]
		var h := String(rb.atk) != "" and bool(rb.atk_hit)
		var al: Node2D = alvos[k]
		var ax := float(al.base.x) + float(al.dx)
		if h and not _hit_ant[k] and absf(ax - (rb.position.x + float(rb.facing) * 50.0)) < 75.0 and absf(float(al.base.y) - rb.position.y) < 60.0:
			var pes := String(rb.atk) == "pesado"
			# congela o MESMO tempo do congelamento do motor (pesado 0,085 s ≈ 5 quadros, leve 0,035 s ≈ 2)
			al.atinge(Vector2(float(rb.facing) * (420.0 if pes else 220.0), 0.0), float(rb.facing) * (4.0 if pes else 2.0), 5 if pes else 2)
		_hit_ant[k] = h


func _camera() -> void:
	var rb: Node2D = rs[0] if cam == "estavel" else rs[1]
	var z := 1.4
	var alvo_c := Vector2(rb.global_position.x + 60.0, 745.0)
	match cam:
		"ma02", "estavel":
			z = 3.0
			alvo_c = rb.global_position + Vector2(40.0, -60.0)
		"meio":
			z = 2.5
			alvo_c = Vector2(rb.global_position.x + 30.0, minf(rb.global_position.y - 60.0, 1088.0 - 150.0))
		"real":
			z = 1.0
			alvo_c = Vector2(maxf(rb.global_position.x, 760.0), 800.0)
	cam_c = alvo_c if cam_c == Vector2.ZERO else Vector2(lerpf(cam_c.x, alvo_c.x, 0.12), lerpf(cam_c.y, alvo_c.y, 0.3))
	main.cam_lock = [z, cam_c]


func _tecla(nomes: Array) -> bool:
	var agora := false
	for k in nomes:
		agora = agora or Input.is_physical_key_pressed(k)
	var chave := str(nomes[0])
	var antes: bool = _teclas.get(chave, false)
	_teclas[chave] = agora
	return agora and not antes


func _teclado() -> void:
	var nums := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9]
	var lista := acoes.keys().filter(func(k): return String(k).begins_with(banco))
	for i in nums.size():
		if _tecla([nums[i]]) and i < lista.size():
			acao = lista[i]
			manual = false
			recomeca()
	if _tecla([KEY_B]):
		banco = {"a": "b", "b": "c", "c": "a"}[banco]
	if _tecla([KEY_E]):
		efeitos = not efeitos
		_config_rig()
	if _tecla([KEY_P]):
		pesado_manual = "AP02" if pesado_manual != "AP02" else "AP01"
		_config_rig()
	if _tecla([KEY_0]) or _tecla([KEY_M]):
		manual = true
		_config_rig()
	if _tecla([KEY_R]):
		recomeca()
	if _tecla([KEY_TAB]):
		cam = CAMS[(CAMS.find(cam) + 1) % CAMS.size()]
		cam_c = Vector2.ZERO
	if _tecla([KEY_L]):
		lento = not lento
		Engine.time_scale = 0.25 if lento else 1.0
	if _tecla([KEY_SPACE]):
		pausado = not pausado
		get_tree().paused = pausado
	if _tecla([KEY_PERIOD]) and pausado:
		passo_q = 1
		get_tree().paused = false
	if _tecla([KEY_H]):
		for rb in rs:
			rb.invuln = 0.0
			rb.take_hit(-1, "rapido", 9)
	if _tecla([KEY_G]):
		for rb in rs:
			rb.invuln = 0.0
			rb.dmg = maxf(float(rb.dmg), 140.0)
			rb.take_hit(-1, "pesado", 9)
	if _tecla([KEY_ESCAPE]):
		Engine.time_scale = 1.0
		get_tree().quit()


## Gravação: cada ação pedida × cada câmera pedida, do começo ao fim do roteiro (uma volta), um JPG por quadro.
func grava(dir: String) -> void:
	var so := OS.get_environment("LAB01_SO")
	var cs := OS.get_environment("LAB01_CAM")
	var lista: Array = acoes.keys() if so == "" else Array(so.split(","))
	var cams: Array = ["duas", "ma02"] if cs == "" else Array(cs.split(","))
	efeitos = OS.get_environment("LAB01_FX") != "0"
	for a in lista:
		for c in cams:
			acao = String(a)
			cam = String(c)
			recomeca()
			aquece = 40
			while aquece > 0:
				await d.frames(1)
			var n := 0
			for seg in acoes[acao][1]:
				n += int(seg[0])
			var sub := dir.path_join("%s_%s" % [acao, cam])
			DirAccess.make_dir_recursive_absolute(sub)
			for f in n:
				await d.frames(1)
				await cab._grava(sub, f)
			print("LAB01;%s;%s;quadros=%d;rig_ms=%s" % [acao, cam, n, cab._ms(rs[1].get_node_or_null("rig_ma02"))])
