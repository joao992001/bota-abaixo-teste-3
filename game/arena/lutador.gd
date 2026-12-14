class_name ArenaLutador
extends Node2D
const Kit := preload("res://ui/kit.gd")
## Lutador da ARENA DE TESTE, feito do zero (não usa player/robot.gd).
## Movimento = o mesmo da simulação dos vídeos aprovados (art/src/personagens/animatic.py, Lutador/atualiza):
## 60 ticks/s, corrida com aceleração no chão e no ar, pulo sustentado enquanto segura (até var_jump_time),
## pulo no ar a 82%, esquiva por direção com recarga, pouso de 4 ticks, buffer de 8 ticks para pulo e esquiva.
## O que a arena acrescenta (o vídeo não tinha): plataformas atravessáveis (▼ desce), queda rápida segurando ▼ no ar,
## coyote, nocaute ao sair do mapa e volta pelo alto.
## Golpes: etapa 4 (docs/revisoes/arena_teste_combate.md).

const DT := 1.0 / 60.0
const BUFFER := 8           # ticks que um botão fica guardado (igual ao roteiro dos vídeos)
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
var quadro := ""            # quadro mostrado agora (nome em data/arena_teste/quadros.json)
var dist := 0.0             # distância corrida (escolhe o quadro da corrida, como nos vídeos)
var salto_t := 99           # ticks desde o último pulo no ar (cambalhota da ariranha)

func recarga_frac(k: String) -> float:
	return 1.0 - float(recarga.get(k, 0)) / maxf(1.0, float(recarga_total.get(k, 1)))

func configura(id: String, n: int, ctrl: Dictionary) -> void:
	bicho = id
	num = n
	cor = ArenaDados.CORES[n % ArenaDados.CORES.size()]
	corpo = ArenaDados.corpo(id)
	c = ctrl
	pulos_ar = int(corpo.get("pulos_no_ar", 1))
	dist = 0.0
	if sprite != null:
		(sprite.material as ShaderMaterial).set_shader_parameter("cor", Data.COLORS[num % Data.COLORS.size()])
	_anima()
	queue_redraw()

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
	pulo_hold = 0
	pulos_ar = int(corpo.get("pulos_no_ar", 1))
	esq_ar = true
	salto_t = 99
	_anima()

## Um tick. `e` = {x, y (-1 cima / 1 baixo), pulo (apertou), pulo_seg (segurando), esquiva (apertou), baixo (apertou ▼)}
func passo(e: Dictionary, mapa: ArenaMapa) -> void:
	tick += 1
	salto_t += 1
	for a in ["esq_cd", "pouso", "desce_t", "protege", "buf_pulo", "buf_esq"]:
		set(a, maxi(0, int(get(a)) - 1))
	coyote = maxi(0, coyote - 1)
	if e.get("pulo", false):
		buf_pulo = BUFFER
	if e.get("esquiva", false):
		buf_esq = BUFFER
	var ex: int = int(e.get("x", 0))
	var ey: int = int(e.get("y", 0))
	var livre := pouso == 0 and esq_t == 0
	# ▼ em cima de andaime/viga: desce atravessando
	if e.get("baixo", false) and no_chao and sobre >= 0 and esq_t == 0:
		desce_t = DESCE
		desce_de = sobre
		no_chao = false
		position.y += 2.0
	# esquiva (direção segurada na hora; sem direção = no lugar)
	if buf_esq > 0 and livre and esq_cd == 0 and (no_chao or esq_ar):
		var d := Vector2(ex, ey)
		if d.length() > 0.0:
			d = d.normalized()
		esq_dir = d.x
		esq_dy = d.y if not no_chao else minf(d.y, 0.0)
		if not no_chao:
			esq_ar = false
		esq_t = int(round(float(c["esquiva"]["duracao"]) * 60.0))
		esq_cd = int(round(float(c["esquiva"]["recarga"]) * 60.0))
		pulo_hold = 0
		buf_esq = 0
		livre = false
	# pulo (no chão, na beirada pelo coyote, ou no ar enquanto houver pulos)
	if buf_pulo > 0 and livre:
		if no_chao or coyote > 0:
			pulo_v = pulo_vel()
		elif pulos_ar > 0:
			pulo_v = pulo_vel() * ArenaDados.pulo_ar_mult()
			pulos_ar -= 1
			salto_t = 0
		else:
			pulo_v = 0.0
		if pulo_v > 0.0:
			vy = -pulo_v
			pulo_hold = int(round(float(c["var_jump_time"]) * 60.0))
			no_chao = false
			coyote = 0
			buf_pulo = 0
	# andar / correr
	var g_mult := 1.0
	if esq_t == 0:
		var alvo := ex * corrida() if pouso == 0 else 0.0
		var ac: float = float(c["accel_ground"] if alvo != 0.0 else c["decel_ground"]) * (1.0 if no_chao else float(c["air_mult"]))
		vx += clampf(alvo - vx, -ac * DT, ac * DT)
		if ex != 0 and pouso == 0:
			face = ex
	else:
		var dur := float(c["esquiva"]["duracao"]) * 60.0
		var k := esq_t / dur
		var v := float(c["esquiva"]["vel"]) * (float(c["esquiva"]["vel_final"]) + (1.0 - float(c["esquiva"]["vel_final"])) * k)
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
		if e.get("pulo_seg", false):
			vy = minf(vy, -pulo_v)
			pulo_hold -= 1
			g_mult = 0.0
		else:
			pulo_hold = 0
	var queda: float = float(c["fast_max_fall"]) if (ey > 0 and not no_chao and vy > 0.0 and esq_t == 0) else float(c["max_fall"])
	vy = minf(vy + float(c["gravity"]) * g_mult * DT, queda)
	_move(mapa)
	_anima()
	queue_redraw()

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
	if no_chao:
		pulos_ar = int(corpo.get("pulos_no_ar", 1))
		esq_ar = true
		coyote = COYOTE
		if not estava and vy_antes > 200.0 and esq_t == 0:
			pouso = POUSO
	elif estava and pulo_hold == 0 and vy >= 0.0:
		coyote = COYOTE      # acabou de sair da beirada andando

func fora(mapa: ArenaMapa) -> bool:
	return not mapa.ko.has_point(position)

# ---------------------------------------------------------------- desenho (etapa 3)
## Escolhe o quadro do bicho como a pose_livre dos vídeos aprovados: esquiva (chão para a frente, chão para trás, no
## ar) → pouso → no ar (pela velocidade vertical; ariranha: cambalhota nos pulos no ar) → corre (pela distância
## andada) → parado (respirando). Os quadros e números vêm de data/arena_teste/quadros.json.
func _anima() -> void:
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
	var nome := ""
	if esq_t > 0:
		var lista: Array = est["esquiva_ar"] if not no_chao else (est["esquiva_tras"] if esq_dir * face < 0.0 else est["esquiva"])
		nome = lista[clampi(int(q["esquiva_ticks"]) - 1 - esq_t, 0, lista.size() - 1)]
	elif pouso > 0:
		nome = est["pouso"][0]
	elif not no_chao:
		var salto: Array = est.get("salto", [])
		if salto_t < salto.size():
			nome = salto[salto_t]
		else:
			var vys: Array = q["vys"]
			var k := 0
			for i in vys.size():
				if absf(float(vys[i]) - vy) < absf(float(vys[k]) - vy):
					k = i
			nome = est["ar"][k]
	elif absf(vx) > 60.0:
		dist += absf(vx) * DT
		var c: Array = est["corre"]
		nome = c[int(dist / float(q["passo_corre"])) % c.size()]
	else:
		var p: Array = est["parado"]
		var r := int(q["respira"])
		nome = p[int(float(tick % r) * p.size() / r)]
	quadro = nome
	var esc := float(q["escala"])
	var o: Array = q["quadros"][nome]
	sprite.texture = Data.tex("arena/bichos/%s/%s" % [bicho, nome])
	(sprite.material as ShaderMaterial).set_shader_parameter("mascara", Data.tex("arena/bichos/%s/%s_m" % [bicho, nome]))
	sprite.offset = Vector2(float(o[0]), float(o[1])) * esc
	sprite.scale = Vector2(float(face) / esc, 1.0 / esc)
	sprite.visible = not (protege > 0 and (tick / 4) % 2 == 0)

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
		var lw := largura_empurrao()
		draw_rect(Rect2(-lw, -ALT * 0.5, lw * 2.0, 4.0), Color(0, 0.4, 1, 0.8))
		var txt := "vx %d  vy %d  ar %d%s%s" % [vx, vy, pulos_ar, "  ESQ" if esq_t > 0 else "", "  pouso" if pouso > 0 else ""]
		draw_string_outline(f, Vector2(-120, 26), txt, HORIZONTAL_ALIGNMENT_CENTER, 240, 16, 5, Color("#fffaf0"))
		draw_string(f, Vector2(-120, 26), txt, HORIZONTAL_ALIGNMENT_CENTER, 240, 16, Color("#2a1a2e"))
