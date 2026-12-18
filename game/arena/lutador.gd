class_name ArenaLutador
extends Node2D
const Kit := preload("res://ui/kit.gd")
## Lutador da ARENA DE TESTE, feito do zero (não usa player/robot.gd).
## Movimento = o mesmo da simulação dos vídeos aprovados (art/src/personagens/animatic.py, Lutador/atualiza):
## 60 ticks/s, corrida com aceleração no chão e no ar, pulo sustentado enquanto segura (até var_jump_time),
## pulo no ar a 82%, esquiva por direção com recarga, pouso de 4 ticks, buffer de 8 ticks para pulo e esquiva.
## O que a arena acrescenta (o vídeo não tinha): plataformas atravessáveis (▼ desce), queda rápida segurando ▼ no ar,
## coyote, nocaute ao sair do mapa e volta pelo alto.
## Golpes (etapa 4): a linha do tempo de cada golpe (desenho, caixas e passo por tick) vem do vídeo aprovado
## (data/arena_teste/golpes_<bicho>.json); o tick segue animatic.py (Cena.atualiza): congelada, preso, sem controle,
## lançado, travado, pairar, quique. Os acertos são resolvidos em golpes.gd depois que todos andaram.

const DT := 1.0 / 60.0
const COYOTE := 6           # ticks para ainda pular depois de sair da beirada
const POUSO := 4            # ticks travado ao pousar de uma queda (animatic: pouso = 4)
const DESCE := 10           # ticks ignorando a plataforma atravessável de onde desceu
const VOLTA_Y := -620.0     # nocaute: volta caindo do alto, em cima do ponto de nascer
const PROTEGE_VOLTA := 90   # ticks piscando depois de voltar
const ALT := 72.0
const LARG := 48.0

var bicho := "capivara"
var cor := Color.WHITE
var num := 0                # 0..3
var dono := ""              # dispositivo que controla ("" = boneco parado)
var corpo := {}
var c := {}                 # controller.json

var vx := 0.0
var vy := 0.0
var face := 1
var no_chao := false
var sobre := -1             # índice da plataforma atravessável em que está (-1 = laje ou ar)
var coyote := 0
var pulos_ar := 1
var pulo_hold := 0
var pulo_v := 0.0
var buf_pulo := 0
var buf_esq := 0
var esq_t := 0
var esq_cd := 0
var esq_dir := 0.0
var esq_dy := 0.0
var esq_dur := 0              # ticks desta esquiva (o corpo do bicho pode ter a sua no chão: corpo.esquiva_chao)
var esq_num := {}             # vel e vel_final desta esquiva
var esq_ar := true
var pouso := 0
var desce_t := 0
var desce_de := -1
var protege := 0
var kos := 0
var nasce := Vector2.ZERO
var debug := false
var tick := 0
var dano := 0.0             # % de dano (sobe com os golpes, etapa 4)
var recarga := {"baixo": 0, "lado": 0, "cima": 0}       # ticks que faltam para cada especial (etapa 4)
var recarga_total := {"baixo": 1, "lado": 1, "cima": 1}
var barra := 0.0            # barrinha do SUPER, 0..1 (etapa 4)
var sprite: Sprite2D        # o desenho do bicho (etapa 3): quadros dos vídeos, cor do jogador pelo shader
var rig: ArenaCapivaraRig   # TESTE: a capivara em partes, animada por código (F7; capivara_rig.gd)
var quadro := ""            # quadro mostrado agora (nome em data/arena_teste/quadros.json)
var dist := 0.0             # distância corrida (escolhe o quadro da corrida, como nos vídeos)
var salto_t := 99           # ticks desde o último pulo no ar (cambalhota da ariranha)
var pouso_vis := 0          # ticks ainda mostrando o desenho de pouso (só o desenho; controller.json → animacao)
var _v := {"nome": "", "o": [], "esc": 1.0, "cat": "", "fase": "", "n": 0}   # o último desenho mostrado (em 2s)
# ---- golpes (etapa 4)
var estado := "livre"       # livre · golpe · preso · lancado · travado
var golpe := ""             # golpe em andamento (chave em data/bichos/<id>.json → golpes)
var gt := 0                 # tick do golpe (o próximo a tocar)
var erro := false           # errou (marretada): linha do tempo do erro
var acertou := false
var alvos := {}             # grupo de caixas → {num do alvo: true}
var congela := 0
var preso := 0
var semctrl := 0
var travado := 0
var lancado := false
var rec_t := 0
var seq := 0
var quica := false
var paira := 0
var cd_pesado := 0
var giro := 0.0
var hit_t := -99
var apanha := ""            # desenho de quem apanhou (ArenaGolpes.tipo_apanha): leve, rasteira, voa, amassa
var finta_de := {}          # a última finta: {golpe, t (o tick do golpe na tela, já no ritmo), tick} (o desenho da esquiva)
var pend: Array = []        # apertos esperando: [botão, direção, ticks que faltam, viu livre, viu recarga, tick do aperto,
                            # lado segurado no aperto (D4)]
var _golpe_aperto := ["", -1000, -1]   # D3: o aperto que começou o golpe atual [botão, tick do aperto, golpe_n]
var _cd_snap := [0, {}]                # D3: recargas de antes do golpe atual (o SUPER da folga devolve)
# ---- medida (plano_jogabilidade J0): aperto perdido = aperto guardado que venceu sem virar ação, ou que foi gasto
# sem começar nada ("recarregando", "barra vazia"). Só conta e registra; não muda o jogo. Aparece no F1.
var apertos := 0
var perdidos := 0
var perdido_ult := ""       # o último perdido (F1)
var perdidos_por := {}      # J3: por que venceu — "ocupado" (num golpe/atordoado o tempo todo), "recarga" (livre, mas
                            # recarregando), "regra" (livre, mas a regra não deixa: sem pulo no ar, especial no ar…)
var _recusa_rec := false
var _pulo_viu := [false, false]     # o aperto de pulo guardado viu o bicho livre / em recarga
var _esq_viu := [false, false]
var choca := true           # as caixas deste bicho chocam com as de outro golpe (animatic.py: choque)
var golpes := {}            # números (data/bichos/<id>.json → golpes)
var entradas := {}
var regras := {}
var arena_ref: Node = null  # para textos e efeitos na tela
# ---- golpes próprios (tatu, ariranha, tamanduá e o kit): a lógica de cada um em bicho_<id>.gd ("esp" dos vídeos)
var esp := {}               # golpe próprio em andamento ({} = nenhum): golpe, t, fase, acertou, erro, alvos_g, ...
var esp_hbs: Array = []     # caixas deste tick, já no mundo: [Rect2, golpe, grupo]
var esp_ar := true          # especial no ar (um por pulo)
var seg_especial := true    # segurando o botão do especial (o Tchibum estoura ao soltar)
var cd := {}                # recargas próprias (pesado, kit), em ticks
var motor: Script = null    # bicho_<id>.gd (null = capivara: linha do tempo de golpes.gd)
var giros := [24.0, 8.0, 14.0]   # giro de quem voa: rápido, devagar, lançado (pose_livre de cada vídeo)
var _mapa: ArenaMapa
var _bola := {}             # desenho de bola girando (tatu): {giro, sx, sy}
var _uid := 0
var _gq := ""               # quadro do golpe neste tick
var kit_trilha := ""        # trilha do kit mostrada neste tick (mostra) e o índice nela
var kit_i := 0
var _gl: Array = []         # linha do tempo em uso

## Quanto do especial ▼/►/▲ já recarregou (0..1), para o placar: recarga do kit do bicho (regras_golpe.esp).
func recarga_frac(k: String) -> float:
	var nome: String = entradas.get("especial", {}).get({"baixo": "baixo", "lado": "", "cima": "cima"}.get(k, k), "")
	var tot := float(regras.get("esp", {}).get("recarga", {}).get(nome, 0))
	if nome == "" or tot <= 0.0:
		return 1.0
	return 1.0 - float(cd.get(nome, 0)) / tot

func configura(id: String, n: int, ctrl: Dictionary) -> void:
	bicho = id
	num = n
	cor = ArenaDados.CORES[n % ArenaDados.CORES.size()]
	corpo = ArenaDados.corpo(id)
	c = ctrl
	pulos_ar = int(corpo.get("pulos_no_ar", 1))
	dist = 0.0
	var d := ArenaDados.ler("data/bichos/%s.json" % id)
	golpes = d.get("golpes", {})
	entradas = d.get("entradas", {})
	regras = d.get("regras_golpe", {})
	golpes = d.get("golpes_arena", golpes)
	motor = null
	if regras.get("motor", "") != "":
		motor = load("res://arena/bicho_%s.gd" % regras["motor"])
	giros = regras.get("giros", [24.0, 8.0, 14.0])
	cd = {}
	for k in regras.get("esp", {}).get("recarga", {}):
		cd[k] = 0
	esp = {}
	para_golpe()
	estado = "livre"
	if sprite != null:
		(sprite.material as ShaderMaterial).set_shader_parameter("cor", Data.COLORS[num % Data.COLORS.size()])
	_anima()
	ArenaDados.redesenha(self)

func corrida() -> float:
	return float(corpo.get("corrida_max", c["max_run"]))

func pulo_vel() -> float:
	return float(c["jump_speed"]) * float(corpo.get("pulo_mult", 1.0))

func largura_empurrao() -> float:
	return float(corpo.get("largura_empurrao", 44.0))

func caixa() -> Rect2:
	return Rect2(position.x - LARG / 2.0, position.y - ALT, LARG, ALT)

func renasce(p: Vector2) -> void:
	position = p
	vx = 0.0
	vy = 0.0
	esq_t = 0
	para_golpe()
	esp = {}
	esp_hbs = []
	_bola = {}
	for k in cd:
		cd[k] = 0
	esp_ar = true
	pend = []
	alvos = {}
	estado = "livre"
	esq_cd = 0
	cd_pesado = 0
	pouso = 0
	pouso_vis = 0
	coyote = 0
	desce_t = 0
	giro = 0.0
	hit_t = -99
	apanha = ""
	finta_de = {}
	congela = 0
	preso = 0
	semctrl = 0
	travado = 0
	lancado = false
	rec_t = 0
	seq = 0
	quica = false
	paira = 0
	dano = 0.0
	pulo_hold = 0
	pulos_ar = int(corpo.get("pulos_no_ar", 1))
	esq_ar = true
	salto_t = 99
	_anima()

## Um tick. `e` = {x, y (-1 cima / 1 baixo), pulo (apertou), pulo_seg (segurando), esquiva (apertou), baixo (apertou ▼),
## leve (apertou), pesado (apertou)}. Ordem da simulação dos vídeos (animatic.py): primeiro os botões (tenta), depois o
## tick (atualiza); os acertos são resolvidos pela arena depois que todos andaram.
func passo(e: Dictionary, mapa: ArenaMapa) -> void:
	_mapa = mapa
	tick += 1
	salto_t += 1
	_buf_pulo_antes = buf_pulo
	_buf_esq_antes = buf_esq
	# o aperto guardado não conta durante a congelada (plano J3, item 1; trazido para a J1 por causa dos perfis do F6):
	# o que foi apertado na congelada sai no 1º tick livre
	for a in (["desce_t", "protege", "buf_pulo", "buf_esq"] if congela == 0 else ["desce_t", "protege"]):
		set(a, maxi(0, int(get(a)) - 1))
	coyote = maxi(0, coyote - 1)
	if buf_pulo == 0 and _buf_pulo_antes == 1:
		_perdeu("pulo", _por_que(_pulo_viu))
	if buf_esq == 0 and _buf_esq_antes == 1:
		_perdeu("esquiva", _por_que(_esq_viu))
	var ex: int = int(e.get("x", 0))
	var ey: int = int(e.get("y", 0))
	var dir := "cima" if ey < 0 else ("baixo" if ey > 0 else "")
	if e.get("pulo", false):
		buf_pulo = buffer()
		_pulo_viu = [false, false]
		apertos += 1
	if e.get("esquiva", false):
		buf_esq = buffer()
		_esq_viu = [false, false]
		apertos += 1
	for p in pend:
		if congela == 0:
			p[2] -= 1
		if p[2] <= 0:
			_perdeu(_nome_aperto(p), _por_que([p[3], p[4]]))
	pend = pend.filter(func(p): return p[2] > 0)
	for k in ["leve", "pesado", "especial"]:
		if e.get(k, false):
			apertos += 1
	if e.get("leve", false):                       # D3: leve e pesado juntos (ou com folga) = SUPER, em _super_folga
		pend.append(["leve", dir, buffer(), false, false, tick, ex])
	if e.get("pesado", false):
		pend.append(["pesado", dir, buffer(), false, false, tick, ex])
	if e.get("especial", false):
		pend.append(["especial", dir, buffer(), false, false, tick, ex])
	if e.get("super", false):                      # botão próprio do SUPER (controle: L1/L2) — 2026-12-18
		apertos += 1
		pend.push_front(["super", "", buffer(), false, false, tick, 0])
	_super_folga()
	seg_especial = e.get("especial_seg", true)
	# ---- botões (tenta): cada aperto fica buffer() ticks tentando, um independente do outro (roteiro dos vídeos)
	var feitos := []
	for p in pend:
		var antes := _marca_golpe()
		if livre_total():
			p[3] = true
		_recusa_rec = false
		# D4: no chão, livre, o lado segurado no aperto vira o bicho antes do golpe (bate para o lado novo)
		var face0 := face
		if vira_no_aperto() and no_chao and int(p[6]) != 0 and livre_total():
			face = int(p[6])
		if tenta_golpe(p[0], p[1]):
			feitos.append(p)
			if _marca_golpe() == antes:
				_perdeu(_nome_aperto(p), "gasto sem ação")
			else:
				_golpe_aperto = [String(p[0]), int(p[5]), golpe_n]
			if p[0] in ["leve", "pesado"]:
				lancado = false
		else:
			face = face0                       # nada começou: não vira
			if _recusa_rec:
				p[4] = true
	for p in feitos:
		pend.erase(p)
	var pode := congela == 0 and travado == 0 and preso == 0 and semctrl == 0 and pouso == 0
	# ▼ em cima de andaime/viga: desce atravessando
	if e.get("baixo", false) and no_chao and sobre >= 0 and esq_t == 0 and golpe == "" and esp.is_empty() and congela == 0 and \
			travado == 0 and preso == 0 and semctrl == 0:
		desce_t = DESCE
		desce_de = sobre
		no_chao = false
		position.y += 2.0
	# esquiva (direção segurada na hora; sem direção = no lugar); cancela golpe que pode encadear
	if buf_esq > 0 and livre_total():
		_esq_viu = [true, _esq_viu[1] or esq_cd > 0]
	if buf_esq > 0 and pode and esq_cd == 0 and (no_chao or esq_ar) and pode_agir("esquiva"):
		var d := Vector2(ex, ey)
		if d.length() > 0.0:
			d = d.normalized()
		esq_dir = d.x
		esq_dy = d.y if not no_chao else minf(d.y, 0.0)
		esq_num = c["esquiva"].duplicate()
		if no_chao:
			esq_num.merge(corpo.get("esquiva_chao", {}), true)
		if not no_chao:
			esq_ar = false
		var finta := finta_paga()
		var g_finta := golpe_atual()
		var gt_finta := gt
		cancela_golpe()
		if finta > 0.0:                       # J5: finta — cancela o pesado no preparo e paga parte da recarga
			_paga_finta(g_finta, finta)
			finta_de = {"golpe": g_finta, "t": maxi(gt_finta - 1, 0), "tick": tick}
		estado = "livre"
		lancado = false
		esq_dur = int(round(float(esq_num["duracao"]) * 60.0))
		esq_t = esq_dur
		esq_cd = int(round(float(c["esquiva"]["recarga"]) * 60.0))
		_evento("esquiva" if no_chao else "esquiva_ar")
		pulo_hold = 0
		buf_esq = 0
	# pulo (no chão, na beirada pelo coyote, ou no ar enquanto houver pulos); cancela o golpe se a janela deixa
	var pode_pular := pode_agir("pulo")
	if buf_pulo > 0 and livre_total():
		_pulo_viu[0] = true
	if buf_pulo > 0 and pode and pode_pular and not esp.is_empty():
		cancela_golpe()                   # golpe próprio que a janela deixa cancelar pelo pulo
		pode_pular = livre()
	if buf_pulo > 0 and pode and pode_pular and esp.is_empty():
		if no_chao or coyote > 0:
			pulo_v = pulo_vel()
		elif pulos_ar > 0:
			pulo_v = pulo_vel() * ArenaDados.pulo_ar_mult()
			pulos_ar -= 1
			salto_t = 0
		else:
			pulo_v = 0.0
		if pulo_v > 0.0:
			_evento("pulo_ar" if salto_t == 0 else "pulo")
			para_golpe()
			estado = "livre"
			lancado = false
			vy = -pulo_v
			pulo_hold = int(round(float(c["var_jump_time"]) * 60.0))
			coyote = 0          # no_chao só muda ao andar (_move): neste tick ainda acelera como no chão (animatic.py)
			buf_pulo = 0
	# fluidez (2026-12-18): na volta do golpe, segurar o lado CONTRÁRIO sai andando e vira (janela "anda");
	# segurar para o rival não corta o golpe (os encadeamentos continuam)
	if ex != 0 and ex == -face and golpe != "" and esp.is_empty() and pode and pode_cancelar("anda"):
		para_golpe()
		estado = "livre"
		face = ex
	# ---- o tick (atualiza)
	for k in cd:
		cd[k] = maxi(0, int(cd[k]) - 1)
	if no_chao and esp.is_empty():
		esp_ar = true
	if not esp.is_empty():                # golpe próprio: só a lógica dele anda (kit_anim.py: CenaKit.atualiza)
		if congela > 0:
			congela -= 1
		else:
			esp_hbs = []
			var e0 := esp
			motor.tick(self, e0)
			if not esp.is_empty() and esp["uid"] == e0["uid"]:
				e0["t"] += 1
			if no_chao:
				pulos_ar = int(corpo.get("pulos_no_ar", 1))
		_anima()
		ArenaDados.redesenha(self)
		return
	if congela > 0:                       # congelada: nada anda (nem os contadores)
		congela -= 1
		_anima()
		ArenaDados.redesenha(self)
		return
	for a in ["preso", "semctrl", "travado", "esq_cd", "cd_pesado", "pouso"]:
		set(a, maxi(0, int(get(a)) - 1))
	if estado in ["preso", "lancado"] and preso == 0 and semctrl == 0:
		estado = "livre"
	if estado == "travado" and travado == 0:
		estado = "livre"
	if semctrl == 0 and rec_t > 0:
		rec_t -= 1
	var arr: Dictionary = Data.golpes["arremesso"]
	var g_mult := 1.0
	if paira > 0:
		paira -= 1
	if lancado and semctrl == 0 and rec_t == 0:
		lancado = false
	if silhueta() or lancado or paira > 0:
		g_mult = float(arr["gravidade_mult"]) * (float(arr["boia_mult"]) if absf(vy) < float(arr["boia_vel"]) else 1.0)
	var vmax := float(c["max_fall"])
	# golpe: o tick da linha do tempo
	_gq = ""
	if golpe != "":
		var gd: Dictionary = linha()
		if gd.has("erro") and gt == int(gd["erro"]["em"]) and not acertou and not erro:
			erro = true
			_gl = gd["erro"]["ticks"]
			ArenaGolpes.registra("%s: errou a %s" % [nome_log(), golpe_num().get("nome", golpe)])
		if golpe_num().get("queda_vel") != null:
			vmax = float(golpe_num()["queda_vel"])
		if gt >= _gl.size():
			para_golpe()
			estado = "livre"
		else:
			var tk: Dictionary = _gl[gt]
			_gq = tk["q"]
			var dx := float(tk.get("dx", 0.0))
			if dx != 0.0:
				position.x += face * passo_livre(dx)
			if tk.has("vy"):
				vy = float(tk["vy"])
			if tk.has("g"):
				g_mult = float(tk["g"])
			if tk.has("dy"):
				position.y += float(tk["dy"])
			if tk.get("cai", false) and not no_chao:
				gt -= 1                   # ainda no ar: segura este quadro até pousar
			gt += 1
	# andar / correr (sem controle segue o impulso; depois o controle volta aos poucos)
	if esq_t == 0:
		if estado in ["livre", "golpe", "lancado"] and not (golpe != "" and no_chao) and preso == 0:
			var alvo := ex * corrida() if (semctrl == 0 and pouso == 0) else 0.0
			var ac: float = float(c["accel_ground"] if alvo != 0.0 else c["decel_ground"]) * (1.0 if no_chao else float(c["air_mult"]))
			if semctrl > 0:
				ac *= 0.15
			elif rec_t > 0:
				var ci := float(c["arremesso"]["controle_inicial"])
				ac *= ci + (1.0 - ci) * (1.0 - rec_t / 30.0)
			vx += clampf(alvo - vx, -ac * DT, ac * DT)
			if ex != 0 and pouso == 0 and golpe == "" and semctrl == 0:
				face = ex
		elif travado > 0:
			vx -= vx / (travado + 1)
		elif preso > 0:
			vx -= vx / (preso + 1)
		elif no_chao and golpe == "":
			vx += clampf(-vx, -float(c["decel_ground"]) * DT, float(c["decel_ground"]) * DT)
		elif golpe != "" and no_chao and golpe_num().get("zera_vx") != "sempre":
			vx += clampf(-vx, -float(c["decel_ground"]) * DT, float(c["decel_ground"]) * DT)
	else:
		var k := float(esq_t) / float(maxi(esq_dur, 1))
		var vf := float(esq_num["vel_final"])
		var v := float(esq_num["vel"]) * (vf + (1.0 - vf) * k)
		vx = esq_dir * v
		if esq_dy != 0.0:
			vy = esq_dy * v
			g_mult = 0.0
		elif not no_chao:
			g_mult = 0.0
			vy = 0.0
		esq_t -= 1
		if esq_t == 0:
			vx *= 0.3
			vy *= 0.3
	# pulo sustentado: enquanto segura, a subida não perde velocidade
	if pulo_hold > 0:
		if e.get("pulo_seg", false):     # segurando: força cheia; só o último pulo no ar segura a 82% (animatic.py)
			vy = minf(vy, -pulo_vel() * (ArenaDados.pulo_ar_mult() if pulos_ar == 0 else 1.0))
			pulo_hold -= 1
			g_mult = 0.0
		else:
			pulo_hold = 0
	var livre_ar := esq_t == 0 and golpe == "" and not silhueta()
	var queda: float = float(c["fast_max_fall"]) if (ey > 0 and not no_chao and vy > 0.0 and livre_ar) else vmax
	vy = minf(vy + float(c["gravity"]) * g_mult * DT, queda)
	_move(mapa)
	if golpe == "" and congela == 0:      # o giro de quem foi lançado (pose_livre dos vídeos)
		if travado == 0 and silhueta() and not (no_chao and estado == "preso"):
			giro = fmod(giro + (float(giros[0]) if Vector2(vx, vy).length() > 700.0 else float(giros[1])), 360.0)
		elif travado == 0 and not silhueta() and lancado and not no_chao and Vector2(vx, vy).length() > 300.0:
			giro = fmod(giro + float(giros[2]), 360.0)
	_anima()
	ArenaDados.redesenha(self)

func _move(mapa: ArenaMapa) -> void:
	var estava := no_chao
	var vy_antes := vy
	# x
	position.x += vx * DT
	for s in mapa.solidos:
		var r := caixa()
		if r.intersects(s):
			if position.x < s.get_center().x:
				position.x = s.position.x - LARG / 2.0
			else:
				position.x = s.end.x + LARG / 2.0
			vx = 0.0
	# y
	var pe_antes := position.y
	position.y += vy * DT
	no_chao = false
	sobre = -1
	for s in mapa.solidos:
		var r := caixa()
		if r.intersects(s):
			if vy >= 0.0 and pe_antes <= s.position.y + 1.0:
				position.y = s.position.y
				vy = 0.0
				no_chao = true
			elif vy < 0.0:
				position.y = s.end.y + ALT
				vy = 0.0
	if vy >= 0.0 and not no_chao:
		for i in mapa.atravessaveis.size():
			var p: Dictionary = mapa.atravessaveis[i]
			if desce_t > 0 and i == desce_de:
				continue
			var py: float = p["y"]
			if position.x >= float(p["x0"]) - 10.0 and position.x <= float(p["x1"]) + 10.0 and pe_antes <= py + 0.5 and position.y >= py:
				position.y = py
				vy = 0.0
				no_chao = true
				sobre = i
				break
	if no_chao and quica and vy_antes > 300.0:     # cravado: quica no chão (mesmo se já estava no chão)
		var arr: Dictionary = Data.golpes["arremesso"]
		vy = -maxf(float(arr["quique_min"]), float(arr["quique_mult"]) * vy_antes)
		quica = false          # fica no chão neste tick (como no vídeo: o empurrão ainda vale), sobe no próximo
		semctrl = maxi(semctrl, int(round(-vy / (float(c["gravity"]) * float(arr["gravidade_mult"])) * 60.0)))
		estado = "lancado"
		lancado = true
		rec_t = 30
		texto("quica!", Color("#262320"))
		_evento("pouso_forte")
		return
	if no_chao:
		if not estava:
			if (lancado or silhueta()) and vy_antes > float(Data.ctrl.get("impacto", {}).get("pouso_forte_vel", 700.0)):
				_evento("pouso_forte")      # só quem foi lançado e bate forte no chão (manual de áudio)
			# D7: pulo comum pousa sem trava (pouso.comum); quem foi lançado trava pouso.lancado; o golpe começado no
			# ar acaba ao pousar (regras_golpe.termina_ao_pousar) com trava curta (trava_pouso do golpe ou pouso.golpe_ar)
			if golpe != "" and golpe_no_ar and termina_ao_pousar() and not linha().has("pousa"):
				pouso = int(golpe_num().get("trava_pouso", trava_pouso("golpe_ar")))
				ArenaGolpes.registra("%s: %s acaba ao pousar" % [nome_log(), golpe_num().get("nome", golpe)])
				para_golpe()
				estado = "livre"
			elif vy_antes > 200.0 and esq_t == 0 and golpe == "":
				pouso = trava_pouso("lancado" if (lancado or silhueta()) else "comum")
				var an: Dictionary = c.get("animacao", {})
				pouso_vis = int(an.get("pouso_vis_correndo", 2) if absf(vx) > 60.0 else an.get("pouso_vis", 0))
			var pz: Dictionary = linha().get("pousa", {}) if golpe != "" else {}
			if not pz.is_empty() and gt <= int(pz["ate"]):        # Pilão: pousou → o quadro da onda
				gt = int(pz["vai"])
				_gq = _gl[gt]["q"]
				gt += 1
				if arena_ref != null and arena_ref.has_method("fx_onda"):
					arena_ref.fx_onda(self)
		pulos_ar = int(corpo.get("pulos_no_ar", 1))
		esq_ar = true
		coyote = COYOTE
		quica = false
		lancado = false
	elif estava and pulo_hold == 0 and vy >= 0.0:
		coyote = COYOTE      # acabou de sair da beirada andando

## D7: ticks travado ao pousar (controller.json → pouso: comum, golpe_ar, lancado).
func trava_pouso(k: String) -> int:
	return int(c.get("pouso", {}).get(k, POUSO))

func termina_ao_pousar() -> bool:
	return bool(regras.get("termina_ao_pousar", false))

# ---- medida do aperto perdido (J0)
var _buf_pulo_antes := 0
var _buf_esq_antes := 0

func _marca_golpe() -> String:
	return "%s|%d|%d" % [golpe, gt, int(esp.get("uid", -1))]

func _nome_aperto(p: Array) -> String:
	return String(p[0]) + ("" if String(p[1]) == "" else " " + String(p[1]))

## Por que um aperto guardado venceu sem virar ação (medida J3): viu = [viu o bicho livre, viu recarga].
func _por_que(viu: Array) -> String:
	return "recarga" if viu[1] else ("regra" if viu[0] else "ocupado")

## Livre de verdade: sem golpe, sem congelada, sem trava, sem atordoar, sem pouso.
func livre_total() -> bool:
	return golpe == "" and esp.is_empty() and livre() and congela == 0 and travado == 0 and preso == 0 and \
		semctrl == 0 and pouso == 0

func _perdeu(o_que: String, porque: String) -> void:
	perdidos_por[porque] = int(perdidos_por.get(porque, 0)) + 1
	perdidos += 1
	perdido_ult = "%s (%s)" % [o_que, porque]
	ArenaGolpes.registra("%s: aperto perdido: %s" % [nome_log(), perdido_ult])

# ---------------------------------------------------------------- golpes (etapa 4)
func livre() -> bool:
	return estado == "livre" and esq_t <= 0

func silhueta() -> bool:
	return preso > 0 or semctrl > 0

func linha() -> Dictionary:
	return ArenaGolpes.linhas(bicho).get("golpes", {}).get(golpe, {})

func numeros(k: String) -> Dictionary:
	return golpes.get(k, {})

func golpe_num() -> Dictionary:
	return golpes.get(golpe, {})

func fase() -> String:
	if golpe == "":
		return ""
	return String(_gl[gt]["f"]) if gt < _gl.size() else "volta"

# ---- J2: um só jeito de sair de um golpe, para a linha do tempo (capivara) e para os golpes próprios (esp)
func golpe_atual() -> String:
	return String(esp["golpe"]) if not esp.is_empty() else golpe

func fase_atual() -> String:
	return String(esp.get("fase", "")) if not esp.is_empty() else fase()

func acertou_atual() -> bool:
	return bool(esp.get("acertou", false)) if not esp.is_empty() else acertou

## A janela de uma ação no golpe g (data/bichos/<id>.json → regras_golpe.janelas), em camadas:
## padrao ← por_botao[botão do golpe] ← por_tipo[tipo do golpe] ← golpes[g]. false (ou nada) = não sai.
func janela(g: String, acao: String) -> Variant:
	var jn: Dictionary = regras.get("janelas", {})
	var n: Dictionary = golpes.get(g, {})
	var j: Variant = jn.get("padrao", {}).get(acao, false)
	for camada in [jn.get("por_botao", {}).get(String(n.get("botao", "")), {}),
			jn.get("por_tipo", {}).get(String(n.get("tipo", "")), {}), jn.get("golpes", {}).get(g, {})]:
		if camada.has(acao):
			j = camada[acao]
	return j

## Dá para sair do golpe atual por esta ação agora? acao = esquiva, pulo, leve, pesado, especial ou super.
func pode_cancelar(acao: String) -> bool:
	var g := golpe_atual()
	if g == "":
		return false
	var j: Variant = janela(g, acao)
	if not j is Dictionary:
		return false
	if _na_fase(j.get("no_erro", [])):          # D9: esta parte da janela não exige acerto (leve → leve)
		return true
	if j.get("so_acerto", false) and not acertou_atual():
		return false
	return _na_fase(j.get("fases", []))

## A fase do golpe atual está na lista? "volta_meia" = a 1ª metade da volta (D9).
func _na_fase(fases: Array) -> bool:
	var f := fase_atual()
	if f in fases:
		return true
	return f == "volta" and "volta_meia" in fases and _meia_volta()

## Na 1ª metade da volta do golpe atual (linha do tempo da capivara ou golpe próprio com linha do tempo).
func _meia_volta() -> bool:
	var tks: Array = _gl
	var t := gt
	if not esp.is_empty():
		var lin: Dictionary = ArenaGolpes.linhas(bicho).get("golpes", {}).get(String(esp["golpe"]), {})
		tks = lin.get("erro", {}).get("ticks", []) if esp.get("erro", false) else lin.get("ticks", [])
		t = int(esp["t"]) - 1            # e["fase"] é a do último tick tocado
	var i0 := -1
	var n := 0
	for i in tks.size():
		if String(tks[i]["f"]) == "volta":
			i0 = i if i0 < 0 else i0
			n += 1
	return i0 >= 0 and t >= i0 and t - i0 < ceili(n / 2.0)

## D9: rajada (janela "rajada": true): do leve para outro leve da matriz, mesmo sem a entrada em "encadeia".
func rajada(botao: String, novo: String) -> bool:
	var g := golpe_atual()
	var j: Variant = janela(g, botao)
	return j is Dictionary and j.get("rajada", false) and pode_cancelar(botao) and \
		golpes.get(g, {}).get("botao") == "leve" and golpes.get(novo, {}).get("botao") == "leve" and \
		golpes.get(novo, {}).get("tipo", "") != "kit"

## J5 (finta, bíblia §3): a janela da esquiva no golpe atual paga parte da recarga (paga_recarga)? 0 = não.
func finta_paga() -> float:
	var j: Variant = janela(golpe_atual(), "esquiva")
	# finta = só no preparo (ação 7: depois de acertar, a esquiva também sai, mas não é finta)
	return float(j.get("paga_recarga", 0.0)) if j is Dictionary and pode_cancelar("esquiva") and fase_atual() == "prep" else 0.0

## Pode começar esta ação: livre e sem golpe, ou num golpe cuja janela deixa sair por ela.
## D3 (aprovada 2026-12-14): SUPER com folga, em qualquer ordem, sem botão novo. Um leve e um pesado apertados a até
## controller.json → entrada.super_folga ticks um do outro viram SUPER (barra cheia, no chão): os dois ainda guardados,
## ou um deles já é o golpe atual e ainda não acertou ninguém (o plano dizia "no preparo", mas o leve da capivara e o
## da ariranha passam do preparo antes de 4 t); ele é cancelado e as recargas voltam. O 1º sai na hora:
## nenhum atraso no leve. Ocupado: os dois ficam guardados e viram SUPER quando der. Juntos e com a barra vazia: avisa "barra vazia" e o leve sai.
func _super_folga() -> void:
	var folga := int(c.get("entrada", {}).get("super_folga", 0))
	var t_ap := {"leve": -1000, "pesado": -1000}
	for p in pend:
		if p[0] in t_ap:
			t_ap[p[0]] = maxi(int(t_ap[p[0]]), int(p[5]))
	var do_golpe := golpe_atual() != "" and golpe_n == int(_golpe_aperto[2]) and not acertou_atual() and \
		String(_golpe_aperto[0]) in t_ap
	if do_golpe:
		t_ap[_golpe_aperto[0]] = maxi(int(t_ap[_golpe_aperto[0]]), int(_golpe_aperto[1]))
	var tl: int = t_ap["leve"]
	var tp: int = t_ap["pesado"]
	if tl < 0 or tp < 0 or absi(tl - tp) > folga:
		return
	if barra < 1.0:
		if tl == tp and tl == tick:
			texto("barra vazia", Color("#262320"))
		return
	if motor == null or not no_chao or congela > 0 or travado > 0 or preso > 0 or semctrl > 0 or pouso > 0:
		return
	if not (livre_total() or do_golpe):
		return                                 # ocupado: os dois ficam guardados e tentam como sempre
	if do_golpe:
		cancela_golpe()
		cd_pesado = int(_cd_snap[0])
		cd = (_cd_snap[1] as Dictionary).duplicate()
	pend = pend.filter(func(p): return not (p[0] in ["leve", "pesado"] and int(p[5]) in [tl, tp]))
	pend.push_front(["super", "", buffer(), false, false, tick, 0])

## D4 (aprovada 2026-12-15): virar no aperto (controller.json → entrada.vira_no_aperto).
func vira_no_aperto() -> bool:
	return bool(c.get("entrada", {}).get("vira_no_aperto", false))

## Ticks que um aperto fica guardado tentando (controller.json → entrada.buffer; para durante a congelada).
func buffer() -> int:
	return int(c.get("entrada", {}).get("buffer", 8))

var _aviso_t := -1000
## J3: "recarregando" não gasta o aperto. Devolve falso: o aperto continua guardado e sai se a recarga acabar dentro
## do buffer. O aviso aparece uma vez (não a cada tick em que o aperto guardado tenta de novo).
func recarregando(txt := "recarregando") -> bool:
	_recusa_rec = true
	if tick - _aviso_t > buffer():
		texto(txt, Color("#262320"))
	_aviso_t = tick
	return false

func pode_agir(acao: String) -> bool:
	return (golpe == "" and esp.is_empty() and livre()) or pode_cancelar(acao)

## Sai do golpe atual (cancelado por esquiva, pulo ou golpe novo).
func cancela_golpe() -> void:
	if not esp.is_empty() and motor != null:
		motor.cancela(self)
	else:
		para_golpe()

## A finta paga frac da recarga do pesado g (em vez da recarga inteira que ele pôs ao começar).
func _paga_finta(g: String, frac: float) -> void:
	texto("finta", Color("#2f7a4f"))
	ArenaGolpes.registra("%s: finta (%s cancelado no preparo)" % [nome_log(), golpes.get(g, {}).get("nome", g)])
	if motor == null or not cd.has("pesado"):
		var n: Dictionary = golpes.get(g, {})
		cd_pesado = int(round((int(n["recarga"]) if n.get("recarga") != null else recarga_pesado()) * frac))
	else:
		cd["pesado"] = int(round(float(regras["esp"]["recarga"]["pesado"]) * frac))

func recarga_pesado() -> int:
	return int(regras.get("recarga_pesado", 54))

func voa_mult() -> float:
	return float(corpo.get("voa_mult", 1.0))

## Botão + direção → golpe (a matriz do bicho; encadeamentos da segura de um golpe que acertou).
func resolve(botao: String, dir: String) -> String:
	var chave := botao + ("_" + dir if dir != "" else "")
	if botao == "leve" and no_chao and dir == "" and golpe == "" and regras.has("correndo") and \
			vx * face > corrida() * float(c["combo"]["corrida_vel"]):
		return String(regras["correndo"])
	if golpe != "" and pode_cancelar(botao):
		var enc: Dictionary = golpe_num().get("encadeia", {})
		if enc.has(chave):
			return String(enc[chave])
	var tab: Dictionary = entradas.get("chao" if no_chao else "ar", {})
	return String(tab.get(chave, tab.get(botao, "")))

func tenta_golpe(botao: String, dir: String) -> bool:
	if motor != null:
		return motor.tenta(self, botao, dir)
	return tenta_matriz(botao, dir)

## A matriz pela linha do tempo (capivara: leve/pesado; o kit vai pelo motor bicho_capivara.gd).
func tenta_matriz(botao: String, dir: String) -> bool:
	if botao in ["especial", "super", "solta"]:
		return false
	if congela > 0 or travado > 0 or preso > 0 or semctrl > 0 or pouso > 0:
		return false
	var g := resolve(botao, dir)
	if g == "" or not golpes.has(g) or not ArenaGolpes.linhas(bicho).get("golpes", {}).has(g):
		return false
	if golpe_atual() != "":
		if not ((pode_cancelar(botao) and g in golpes.get(golpe_atual(), {}).get("encadeia", {}).values()) or rajada(botao, g)):
			return false
	elif not livre():
		return false
	if golpes[g].get("botao") == "pesado" and cd_pesado > 0:
		return recarregando("ainda recarregando")
	if not esp.is_empty():
		cancela_golpe()
	comeca(g)
	return true

var golpe_n := 0             # conta os golpes começados (o rastro de cada golpe é separado)
var golpe_vem := ""          # o golpe de onde este saiu encadeado ("" = começou parado): a Emenda sai de onde ele parou
var golpe_no_ar := false     # o golpe atual começou no ar (D7: acaba ao pousar)

func comeca(g: String) -> void:
	_cd_snap = [cd_pesado, cd.duplicate()]
	golpe_n += 1
	golpe_vem = golpe
	golpe = g
	golpe_no_ar = not no_chao
	gt = 0
	erro = false
	acertou = false
	alvos = {}
	estado = "golpe"
	_gl = ArenaGolpes.linhas(bicho)["golpes"][g]["ticks"]
	var n: Dictionary = golpes[g]
	if n.get("botao") == "pesado":
		cd_pesado = int(n["recarga"]) if n.get("recarga") != null else recarga_pesado()
	if n.get("queda_vel") != null:
		vy = 0.0
	var z = n.get("zera_vx")
	if z == "sempre" or (z == "chao" and no_chao):
		vx = 0.0
	ArenaGolpes.registra("%s: %s" % [nome_log(), n.get("nome", g)])
	ArenaGolpes.eventos.append([ArenaGolpes.t, "comeca", num, g])

func para_golpe() -> void:
	golpe = ""
	gt = 0
	erro = false
	_gl = []
	if estado == "golpe":
		estado = "livre"

## O passo do golpe. D2: com corpo.atravessam o passo não para no rival; sem, para encostado (soma das larguras).
func passo_livre(dx: float) -> float:
	if arena_ref == null or bool(c.get("corpo", {}).get("atravessam", false)):
		return dx
	for o in arena_ref.lutadores:
		if o == self or absf(o.position.y - position.y) > 72.0:
			continue
		var frente: float = (o.position.x - position.x) * face
		if frente >= 0.0:
			dx = maxf(0.0, minf(dx, frente - (largura_empurrao() + o.largura_empurrao())))
	return dx

## D2: parado para o afastamento devagar (no chão, sem golpe, esquiva, trava ou lançado, quase sem velocidade).
func parado() -> bool:
	return golpe == "" and esp.is_empty() and esq_t == 0 and not lancado and not silhueta() and \
		absf(vx) < float(c.get("corpo", {}).get("parado_vel", 40.0))

## Caixas de acerto deste tick no mundo: [[Rect2, golpe, grupo], ...] (vazio fora do golpe ou congelado).
func caixas_mundo() -> Array:
	var out := []
	if golpe == "" or congela > 0 or gt <= 0 or gt - 1 >= _gl.size():
		return out
	for r in _gl[gt - 1].get("hb", []):
		var x0: float = position.x + float(r[0]) if face > 0 else position.x - float(r[2])
		var x1: float = position.x + float(r[2]) if face > 0 else position.x - float(r[0])
		out.append([Rect2(x0, position.y + float(r[1]), x1 - x0, float(r[3]) - float(r[1])), String(r[4]), String(r[5])])
	return out

func ja_acertou(b: ArenaLutador, grupo: String) -> bool:
	return alvos.get(grupo, {}).has(b.num)

# ---- golpes próprios (esp)
func comeca_esp(nome: String, extra := {}) -> void:
	_cd_snap = [cd_pesado, cd.duplicate()]
	_uid += 1
	golpe_n += 1
	esp = {"uid": _uid, "golpe": nome, "t": 0, "fase": "prep", "acertou": false, "erro": false, "no_ar": not no_chao,
		"alvos_g": {}, "pouso_t": -1, "arrasta": {}, "armadura": false, "atravessa": false}
	esp.merge(extra, true)
	esp_hbs = []
	golpe = ""
	estado = "esp"
	ArenaGolpes.registra("%s: %s" % [nome_log(), golpes.get(nome, {}).get("nome", nome)])
	ArenaGolpes.eventos.append([ArenaGolpes.t, "comeca", num, nome])

func intangivel() -> bool:
	return not esp.is_empty() and esp.get("intangivel", false)

func fim_esp() -> void:
	esp = {}
	esp_hbs = []
	_bola = {}
	estado = "livre"
	if no_chao:
		vx = 0.0

## Física simples dos golpes próprios (tatu_anim.py: fisica): gravidade × g, teto de queda, anda e pousa.
func fisica(g_mult := 1.0, vmax := -1.0) -> void:
	vy = minf(vy + float(c["gravity"]) * g_mult * DT, vmax if vmax > 0.0 else float(c["max_fall"]))
	_move(_mapa)

## Mostra o desenho de uma trilha (data/arena_teste/golpes_<id>.json → trilhas) no índice i (preso no último).
func mostra(trilha: String, i: int) -> void:
	var tr: Array = ArenaGolpes.linhas(bicho)["trilhas"][trilha]
	_gq = tr[clampi(i, 0, tr.size() - 1)]
	kit_trilha = trilha                 # a capivara em partes desenha a pose deste tick da trilha (kit)
	kit_i = i
	_bola = {}

func mostra_bola(giro_b: float, sx := 1.0, sy := 1.0) -> void:
	mostra("bola", 0)
	_bola = {"giro": giro_b, "sx": sx, "sy": sy}

## Caixa local [x0, y0, x1, y1] (olhando para a direita, a partir dos pés) → mundo.
func ret_mundo(r: Array) -> Rect2:
	var x0: float = position.x + float(r[0]) if face > 0 else position.x - float(r[2])
	var x1: float = position.x + float(r[2]) if face > 0 else position.x - float(r[0])
	return Rect2(x0, position.y + float(r[1]), x1 - x0, float(r[3]) - float(r[1]))

func ja_acertou_algum(b: ArenaLutador) -> bool:
	for gr in alvos:
		if alvos[gr].has(b.num):
			return true
	return false

func marca_alvo(b: ArenaLutador, grupo: String) -> void:
	if not alvos.has(grupo):
		alvos[grupo] = {}
	alvos[grupo][b.num] = true

func nome_log() -> String:
	return "P%d" % (num + 1)

## Som de movimento (J1): a arena toca o id de data/controller.json → impacto.sons[tipo].
func _evento(tipo: String) -> void:
	if arena_ref != null and arena_ref.has_method("evento"):
		arena_ref.evento(self, tipo)

func texto(txt: String, cor_t: Color) -> void:
	if arena_ref != null and arena_ref.has_method("texto"):
		arena_ref.texto(position + Vector2(0, -175), txt, cor_t)

func fx_acerto(b: ArenaLutador, ponto: Vector2, g: Dictionary, d: float, pesado: bool) -> void:
	if arena_ref != null and arena_ref.has_method("fx_acerto"):
		arena_ref.fx_acerto(self, b, ponto, g, d, pesado)

func fx_choque(meio: Vector2, pesado: bool) -> void:
	if arena_ref != null and arena_ref.has_method("fx_choque"):
		arena_ref.fx_choque(meio, pesado)

func anima_agora() -> void:
	_anima()
	ArenaDados.redesenha(self)

func fora(mapa: ArenaMapa) -> bool:
	return not mapa.ko.has_point(position)

# ---------------------------------------------------------------- desenho (etapa 3)
## Escolhe o quadro do bicho como a pose_livre dos vídeos aprovados: esquiva (chão para a frente, chão para trás, no
## ar) → pouso → no ar (pela velocidade vertical; ariranha: cambalhota nos pulos no ar) → corre (pela distância
## andada) → parado (respirando). Os quadros e números vêm de data/arena_teste/quadros.json.
func _anima() -> void:
	if ArenaCapivaraRig.ligado and bicho == "capivara":     # TESTE: em partes, no lugar dos quadros
		if rig == null:
			rig = ArenaCapivaraRig.new()
			rig.show_behind_parent = true
			add_child(rig)
			rig.configura(num)
		if congela == 0:
			pouso_vis = maxi(0, pouso_vis - 1)
		rig.visible = not (protege > 0 and (tick / 4) % 2 == 0)
		rig.atualiza(self)
		if sprite != null:
			sprite.visible = false
		return
	if rig != null:
		rig.visible = false
	var q := ArenaDados.quadros(bicho)
	if q.is_empty():
		if sprite != null:
			sprite.visible = false
		return
	if sprite == null:
		sprite = Sprite2D.new()
		sprite.centered = false
		sprite.show_behind_parent = true          # rótulo e caixas (F1) por cima do desenho
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://arena/bicho.gdshader")
		mat.set_shader_parameter("cor", Data.COLORS[num % Data.COLORS.size()])
		sprite.material = mat
		add_child(sprite)
	var est: Dictionary = q["estados"]
	var an: Dictionary = c.get("animacao", {})
	if congela == 0:
		pouso_vis = maxi(0, pouso_vis - 1)
	var nome := ""
	var pasta := "arena/bichos/%s/" % bicho
	var o: Array = []
	var esc := float(q["escala"])
	var spin := 0.0
	if (golpe != "" or not esp.is_empty()) and _gq != "":
		var gl := ArenaGolpes.linhas(bicho)
		nome = _gq
		o = gl["quadros"][nome]
		esc = float(gl["escala"])
	elif golpe != "" and gt > 0 and gt - 1 < _gl.size():          # congelada no meio do golpe: o mesmo quadro
		var gl := ArenaGolpes.linhas(bicho)
		nome = String(_gl[gt - 1]["q"])
		o = gl["quadros"][nome]
		esc = float(gl["escala"])
	elif travado > 0:
		nome = est["travado"][0]
	elif silhueta() and no_chao and estado == "preso":
		nome = est["apanha"][tick % 2]
	elif silhueta() or (lancado and not no_chao and Vector2(vx, vy).length() > 300.0):
		nome = est["roda"][0]
		spin = -giro * (1.0 if vx * face < 0.0 else -1.0)
	elif esq_t > 0:
		var lista: Array = est["esquiva_ar"] if not no_chao else (est["esquiva_tras"] if esq_dir * face < 0.0 else est["esquiva"])
		nome = lista[clampi(int(q["esquiva_ticks"]) - 1 - esq_t, 0, lista.size() - 1)]
	elif pouso > 0 or (pouso_vis > 0 and no_chao):
		nome = est["pouso"][0]
	elif not no_chao:
		var salto: Array = est.get("salto", [])
		var gp: Dictionary = an.get("giro_pulo_ar", {})
		if salto_t < salto.size():
			nome = salto[salto_t]
		elif salto.is_empty() and salto_t < int(gp.get("ticks", 0)):     # cambalhota no pulo no ar (sem desenho novo)
			var k := float(salto_t + 1) / float(gp["ticks"])
			nome = est["roda"][0]
			spin = float(gp.get("graus", 360.0)) * (1.0 - (1.0 - k) * (1.0 - k))
		else:
			var vys: Array = q["vys"]
			var k := 0
			for i in vys.size():
				if absf(float(vys[i]) - vy) < absf(float(vys[k]) - vy):
					k = i
			nome = est["ar"][k]
	elif absf(vx) > 60.0:
		dist += absf(vx) * DT
		var cr: Array = est["corre"]
		nome = cr[int(dist / (float(q["passo_corre"]) * float(an.get("passo_corre_mult", 1.0)))) % cr.size()]
	else:
		var p: Array = est["parado"]
		var r := int(q["respira"])
		nome = p[int(float(tick % r) * p.size() / r)]
	# em 2s (só o desenho): no golpe e na esquiva cada desenho fica 2 ticks; o 1º de cada fase sai na hora
	var cat := "g" if (golpe != "" or not esp.is_empty()) and _gq != "" else ("e" if esq_t > 0 else "")
	var fase_v := fase_atual() if cat == "g" else cat
	if bool(an.get("em_dois", false)) and cat != "" and congela == 0 and cat == _v["cat"] and fase_v == _v["fase"] and \
			nome != _v["nome"] and int(_v["n"]) < 2:
		nome = _v["nome"]
		o = _v["o"]
		esc = _v["esc"]
		_v["n"] = int(_v["n"]) + 1
	elif congela == 0:
		_v = {"nome": nome, "o": o, "esc": esc, "cat": cat, "fase": fase_v, "n": 1 if nome != _v["nome"] else int(_v["n"]) + 1}
	quadro = nome
	if not q["quadros"].has(nome):   # quadro de outro bicho (troca de bicho no meio do golpe)
		nome = "parado_0" if q["quadros"].has("parado_0") else String(q["quadros"].keys()[0])
		o = []
	if o.is_empty():
		o = q["quadros"][nome]
	sprite.texture = Data.tex(pasta + nome)
	var mat := sprite.material as ShaderMaterial
	mat.set_shader_parameter("mascara", Data.tex(pasta + nome + "_m"))
	# quem apanha (LOOK C dos vídeos): silhueta de tinta enquanto congelada no impacto; depois desbotado
	var idade := tick - hit_t
	var efeito := 0
	if silhueta() or travado > 0:
		efeito = 1 if (congela > 0 and idade < 3) else 2
	mat.set_shader_parameter("efeito", efeito)
	var sq := Vector2(1.08, 0.88) if (silhueta() and idade < 2) else Vector2.ONE
	var off := Vector2(float(o[0]), float(o[1]))
	if not _bola.is_empty() and not esp.is_empty():       # bola girando no centro do desenho (tatu)
		var tam := sprite.texture.get_size() / esc
		var cc := off + tam / 2.0
		sprite.position = Vector2(face * cc.x, cc.y)
		sprite.offset = -tam / 2.0 * esc
		sprite.rotation = deg_to_rad(face * float(_bola["giro"]))
		sq = Vector2(float(_bola["sx"]), float(_bola["sy"]))
	elif spin != 0.0 or nome in est.get("roda", []):
		var sc: Array = q.get("spin_c", [0, -44])
		var cc := Vector2(float(sc[0]), float(sc[1]))
		sprite.position = Vector2(face * cc.x, cc.y)
		sprite.offset = (off - cc) * esc
		sprite.rotation = deg_to_rad(face * spin)
	else:
		sprite.position = Vector2.ZERO
		sprite.offset = off * esc
		sprite.rotation = 0.0
	sprite.scale = Vector2(float(face) / esc * sq.x, 1.0 / esc * sq.y)
	# J1: quem apanha treme na congelada (só o desenho; a caixa do corpo não mexe): de lado no chão, para cima e para
	# baixo no ar, alternando a cada tick; e um clarão creme no tick do impacto (data/controller.json → impacto)
	var imp: Dictionary = Data.ctrl.get("impacto", {})
	if congela > 0 and (silhueta() or travado > 0):
		var tp := float(imp.get("treme_px", 3.0)) * (1.0 if tick % 2 == 0 else -1.0)
		sprite.position += Vector2(tp, 0.0) if no_chao else Vector2(0.0, tp)
	mat.set_shader_parameter("clarao", float(imp.get("clarao_forca", 0.0)) if tick - hit_t < int(imp.get("clarao_ticks", 0)) else 0.0)
	sprite.visible = not (protege > 0 and (tick / 4) % 2 == 0)
	_familia()

## O Bando (ariranha): os filhotes e a mãe correndo pela faixa (ariranha_anim.py: familia_svg).
var _fam: Array[Sprite2D] = []
func _familia() -> void:
	var corre: Array = esp.get("corre", []) if not esp.is_empty() else []
	while _fam.size() < corre.size():
		var s2 := Sprite2D.new()
		s2.centered = false
		var m2 := ShaderMaterial.new()
		m2.shader = preload("res://arena/bicho.gdshader")
		m2.set_shader_parameter("cor", Data.COLORS[num % Data.COLORS.size()])
		s2.material = m2
		add_child(s2)
		_fam.append(s2)
	for i in _fam.size():
		var s2 := _fam[i]
		if i >= corre.size():
			s2.visible = false
			continue
		var cc: Dictionary = corre[i]
		var idade: int = int(esp["t"]) - int(cc["t0"])
		var op := 1.0 if cc["viva"] else maxf(0.0, 1.0 - float(int(esp["t"]) - int(cc["fim"])) / 6.0)
		s2.visible = op > 0.0
		if not s2.visible:
			continue
		var gl := ArenaGolpes.linhas(bicho)
		var tr: Array = gl["trilhas"]["familia_mae" if cc["g"] == "mae" else "familia"]
		var nome: String = tr[int(idade * float(regras["esp"]["bando_vel"]) / 8.0) % tr.size()]
		var pasta := "arena/bichos/%s/" % bicho
		s2.texture = Data.tex(pasta + nome)
		(s2.material as ShaderMaterial).set_shader_parameter("mascara", Data.tex(pasta + nome + "_m"))
		var o: Array = gl["quadros"][nome]
		var e2 := float(gl["escala"])
		var k: float = cc["k"]
		s2.position = Vector2(float(cc["x"]) - position.x, float(esp["y0"]) - position.y)
		s2.offset = Vector2(float(o[0]), float(o[1])) * e2
		s2.scale = Vector2(float(cc["face"]) * k / e2, k / e2)
		s2.modulate.a = op

# ---------------------------------------------------------------- desenho provisório (forma simples, etapa 2)
const PELO := {"capivara": Color("#9a6a3e"), "ariranha": Color("#6b4630"), "tatu": Color("#b08a5e"), "tamandua": Color("#8c8a86")}
const LETRA := {"capivara": "CAPI", "ariranha": "ARI", "tatu": "TATU", "tamandua": "TAMA"}

func _draw() -> void:
	if protege > 0 and (tick / 4) % 2 == 0:
		return
	var f := Kit.font()
	if sprite != null and sprite.texture != null:            # etapa 3: o desenho é o sprite; aqui só P1..P4 e F1
		var tag := "P%d" % (num + 1)
		draw_string_outline(f, Vector2(-40, -104), tag, HORIZONTAL_ALIGNMENT_CENTER, 80, 22, 7, Color("#fffaf0"))
		draw_string(f, Vector2(-40, -104), tag, HORIZONTAL_ALIGNMENT_CENTER, 80, 22, Data.COLORS[num % Data.COLORS.size()].darkened(0.25))
		_debug(f)
		return
	var a := 0.45 if esq_t > 0 else 1.0
	var sq := 1.0
	if pouso > 0:
		sq = 0.86
	var h := ALT * sq
	var w := LARG / sqrt(sq)
	var corpo_r := Rect2(-w / 2.0, -h, w, h)
	var pelo: Color = PELO.get(bicho, Color.GRAY)
	draw_rect(corpo_r.grow(4.0), Color("#fffaf0", a))
	draw_rect(corpo_r, Color(pelo, a))
	draw_rect(Rect2(-w / 2.0, -h * 0.62, w, h * 0.3), Color(cor, a))            # colete na cor do jogador
	draw_circle(Vector2(face * w * 0.22, -h * 0.8), 5.0, Color("#fffaf0", a))   # olho: para onde olha
	draw_circle(Vector2(face * w * 0.26, -h * 0.8), 2.6, Color("#2a1a2e", a))
	draw_rect(Rect2(face * w / 2.0 - (8.0 if face < 0 else 0.0), -h * 0.72, 8.0, 10.0), Color(pelo.darkened(0.25), a))
	var nome: String = LETRA.get(bicho, bicho)
	draw_string_outline(f, Vector2(-60, -h - 12), nome, HORIZONTAL_ALIGNMENT_CENTER, 120, 20, 6, Color("#fffaf0"))
	draw_string(f, Vector2(-60, -h - 12), nome, HORIZONTAL_ALIGNMENT_CENTER, 120, 20, cor.darkened(0.35))
	_debug(f)

func _debug(f: Font) -> void:
	if debug:
		draw_rect(Rect2(-LARG / 2.0, -ALT, LARG, ALT), Color(1, 0, 0, 0.9), false, 2.0)
		# F1 (etapa 5): caixas de acerto deste tick (golpe da linha do tempo e golpe próprio/kit), com o nome
		for cx in caixas_mundo() + esp_hbs:
			var r: Rect2 = cx[0]
			var lr := Rect2(r.position - position, r.size)
			draw_rect(lr, Color(1.0, 0.55, 0.0, 0.28))
			draw_rect(lr, Color(1.0, 0.45, 0.0, 0.95), false, 2.0)
			draw_string(f, lr.position + Vector2(2, -4), String(cx[1]), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("#7a2a00"))
		var gs := ""
		if golpe != "":
			gs = "%s t%d %s" % [golpe, gt, fase()]
		elif not esp.is_empty():
			gs = "%s t%d %s" % [esp["golpe"], int(esp["t"]), esp["fase"]]
		var st := "%s %.0f%%" % [estado, dano]
		for k in ["congela", "preso", "semctrl", "travado"]:
			if int(get(k)) > 0:
				st += " %s %d" % [k, int(get(k))]
		if not esp.is_empty() and esp.get("armadura", false):
			st += " ARMADURA"
		for i in 2:
			var tx: String = [gs, st][i]
			if tx == "":
				continue
			draw_string_outline(f, Vector2(-150, 48 + 18 * i), tx, HORIZONTAL_ALIGNMENT_CENTER, 300, 15, 5, Color("#fffaf0"))
			draw_string(f, Vector2(-150, 48 + 18 * i), tx, HORIZONTAL_ALIGNMENT_CENTER, 300, 15, Color("#7a2a00"))
		var lw := largura_empurrao()
		draw_rect(Rect2(-lw, -ALT * 0.5, lw * 2.0, 4.0), Color(0, 0.4, 1, 0.8))
		var txt := "vx %d  vy %d  ar %d%s%s" % [vx, vy, pulos_ar, "  ESQ" if esq_t > 0 else "", "  pouso" if pouso > 0 else ""]
		if apertos > 0:              # J0: apertos perdidos (venceu no buffer ou gasto sem começar nada)
			var tps := ["perdidos %d de %d" % [perdidos, apertos], perdido_ult]
			for i in 2:
				draw_string_outline(f, Vector2(-80, 84 + 16 * i), tps[i], HORIZONTAL_ALIGNMENT_CENTER, 160, 14, 5, Color("#fffaf0"))
				draw_string(f, Vector2(-80, 84 + 16 * i), tps[i], HORIZONTAL_ALIGNMENT_CENTER, 160, 14, Color("#b3261e"))
		draw_string_outline(f, Vector2(-120, 26), txt, HORIZONTAL_ALIGNMENT_CENTER, 240, 16, 5, Color("#fffaf0"))
		draw_string(f, Vector2(-120, 26), txt, HORIZONTAL_ALIGNMENT_CENTER, 240, 16, Color("#2a1a2e"))
