extends RefCounted
## M6 REDE DE CARGA RASGA (Fase 2 · Destroços) — animação PROCEDURAL (manual docs/manuais/animacao.md, 5 batidas).
## A rede (peça prancha `peca` da cena; o topo das caixas é plataforma) passa a ser desenhada aqui; a regra continua em
## mecanismos.gd (_rede: caixas caem em quem está embaixo e se espatifam).
##   pancada   cada golpe na rede: ela BALANÇA no cabo (pêndulo amortecido), as caixas chacoalham, fios estouram
##   antecip.  quanto menos HP, mais a rede ESTICA (o fundo desce), abre buracos e as caixas aparecem pelos rasgos
##   rasga     marretada pesada (ou HP 0): o fundo ABRE em duas abas, as caixas despencam uma depois da outra, girando
##   impacto   cada caixa ACHATA no chão e ESPATIFA (tábuas, lascas, poeira) — quem está embaixo leva (regra)
##   assenta   o saco vazio balança, o cabo arrebenta e ele cai

const C_CORDA := Color("#5a4a3a")
const C_CORDA_L := Color("#8a7458")
const C_CAIXA := Color("#c98a4b")
const C_CAIXA_D := Color("#9a6a3a")
const C_CAIXA_L := Color("#e0a868")
const INK := Color("#2a1a2e")
const T := 64.0

var mc
var main
var d: Dictionary
var t := 0.0
var th := 0.0          # balanço da rede em torno do ponto do galho
var vth := 0.0
var chac := 0.0        # chacoalhada das caixas
var hp_ant := -1
var frac := 1.0        # HP / máx
var rasgou := false
var rk := 0.0          # tempo desde que rasgou
var saco_y := 0.0      # queda do saco vazio
var saco_vy := 0.0
var bits: Array = []

func setup(m, dd: Dictionary) -> void:
	mc = m
	main = m.main
	d = dd

## Geometria (px da cena → mundo): ponto no galho, gancho, caixas e boca da rede.
func geo(o: Vector2, p: Dictionary) -> Dictionary:
	var r: Rect2 = p["rect"]
	var cx := r.get_center().x
	return {"ancora": Vector2(cx, o.y + 2.0 * T + 30.0), "gancho": Vector2(cx, r.position.y - 50.0), "x0": r.position.x - 10.0,
		"x1": r.end.x + 10.0, "y": r.position.y}

func _bit(pos: Vector2, v: Vector2, r: float, k: String, life: float, cor := C_CAIXA) -> void:
	if bits.size() < 140:
		bits.append({"p": pos, "v": v, "t": 0.0, "life": life, "r": r, "k": k, "c": cor, "a": randf_range(0, TAU), "va": randf_range(-14, 14)})

## Uma caixa chegou ao chão (chamado por mecanismos.gd): achata e espatifa.
func espatifa(pos: Vector2) -> void:
	for n in 7:   # tábuas e lascas
		var lado := -1.0 if n % 2 == 0 else 1.0
		_bit(pos + Vector2(randf_range(-20, 20), -10), Vector2(lado * randf_range(120, 380), randf_range(-460, -180)), randf_range(10, 22), "tabua", randf_range(0.6, 0.9), C_CAIXA if n % 3 else C_CAIXA_D)
	for n in 6:
		var lado2 := -1.0 if n % 2 == 0 else 1.0
		_bit(pos + Vector2(lado2 * randf_range(10, 40), -6), Vector2(lado2 * randf_range(80, 220), randf_range(-60, -10)), randf_range(10, 18), "poeira", 0.6, Color("#d9c8ad"))
	main.shake(4.0)

func update(s: Dictionary, dt: float, p, o: Vector2) -> void:
	t += dt
	if p != null:
		var hp := int(p["hp"])
		frac = clampf(float(hp) / maxf(float(p["max"]), 1.0), 0.0, 1.0)
		if hp_ant >= 0 and hp < hp_ant and not p["fallen"]:   # levou pancada: balança, chacoalha, fios estouram
			vth += randf_range(-1.0, 1.0) * 0.9 + 0.6 * signf(randf() - 0.5)
			chac = 1.0
			var g: Dictionary = geo(o, p)
			for n in 5:
				_bit(Vector2(randf_range(g["x0"], g["x1"]), g["y"] + 40.0), Vector2(randf_range(-160, 160), randf_range(-220, -60)), 6.0, "fio", 0.6, C_CORDA)
		hp_ant = hp
	if s.get("rasgou", false) and not rasgou:
		rasgou = true
		rk = 0.0
		vth += 1.6
		main.shake(5.0)
	if rasgou:
		rk += dt
		if rk > 0.7:   # o cabo arrebenta e o saco vazio cai
			saco_vy += 2400.0 * dt
			saco_y += saco_vy * dt
	vth += (-th * 30.0 - vth * 2.2) * dt
	th += vth * dt
	chac = maxf(chac - dt * 3.0, 0.0)
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		if String(b["k"]) == "poeira":
			b["v"] *= pow(0.05, dt)
		else:
			b["v"].y += 1500.0 * dt
		b["p"] += b["v"] * dt
		b["a"] = float(b["a"]) + float(b["va"]) * dt
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1

func _rot(a: Vector2, q: Vector2, ang: float) -> Vector2:
	return a + (q - a).rotated(ang)

func caixa(ci: CanvasItem, c: Vector2, rot: float, sx := 1.0, sy := 1.0) -> void:
	ci.draw_set_transform(c, rot, Vector2(sx, sy))
	ci.draw_rect(Rect2(-27, -25, 54, 50), C_CAIXA_D)
	ci.draw_rect(Rect2(-24, -22, 48, 44), C_CAIXA)
	ci.draw_rect(Rect2(-24, -22, 48, 6), C_CAIXA_L)
	ci.draw_line(Vector2(-22, -20), Vector2(22, 20), C_CAIXA_D, 4.0)
	ci.draw_line(Vector2(-22, 20), Vector2(22, -20), C_CAIXA_D, 4.0)
	ci.draw_set_transform(Vector2.ZERO)

func draw(ci: CanvasItem, s: Dictionary, p, o: Vector2) -> void:
	if p != null:
		var g: Dictionary = geo(o, p)
		var A: Vector2 = g["ancora"]
		var ang := th * 0.08
		var x0: float = g["x0"]
		var x1: float = g["x1"]
		var y: float = g["y"]
		var dy := saco_y
		if dy < 900.0:
			var H := _rot(A, g["gancho"], ang) + Vector2(0, dy)
			if not rasgou or rk <= 0.7:
				ci.draw_line(A, H, INK, 4.0, true)   # cabo até o galho
			else:
				ci.draw_line(A, A + Vector2(0, 30), INK, 4.0, true)   # ponta do cabo arrebentado
			ci.draw_circle(H + Vector2(0, -6), 7.0, Color("#5a5f6a"))
			var cl := _rot(A, Vector2(x0, y - 6), ang) + Vector2(0, dy)
			var cr := _rot(A, Vector2(x1, y - 6), ang) + Vector2(0, dy)
			ci.draw_line(H + Vector2(0, 14), cl, C_CORDA, 3.0, true)   # lingas
			ci.draw_line(H + Vector2(0, 14), cr, C_CORDA, 3.0, true)
			var sag := 110.0 + (1.0 - frac) * 46.0   # quanto menos HP, mais a rede estica
			if not rasgou:
				for k in 3:   # caixas dentro (chacoalham)
					var cc := _rot(A, Vector2(x0 + 10.0 + (k + 0.5) * (x1 - x0 - 20.0) / 3.0, y + 25.0), ang)
					caixa(ci, cc + Vector2(sin(t * 40.0 + k) * 3.0 * chac, -absf(sin(t * 30.0 + k * 2.0)) * 5.0 * chac), ang + sin(t * 25.0 + k) * 0.08 * chac)
			# a malha: curva do fundo + fios diagonais (buracos quando o HP cai; abre em duas abas quando rasga)
			var abre := clampf(rk / 0.25, 0.0, 1.0) if rasgou else 0.0
			var fundo := PackedVector2Array()
			for i in 13:
				var u := i / 12.0
				var px := lerpf(x0, x1, u)
				var py := y - 6.0 + sag * 4.0 * u * (1.0 - u) * (1.0 - 0.35 * abre)
				var q := Vector2(px, py)
				if rasgou:   # as abas caem para os lados a partir do meio
					var lado := -1.0 if u < 0.5 else 1.0
					var dist := absf(u - 0.5) * 2.0
					q = Vector2(x0 if lado < 0.0 else x1, y - 6.0) + (q - Vector2(x0 if lado < 0.0 else x1, y - 6.0)).rotated(lado * abre * 0.9 * (1.0 - dist * 0.3))
				fundo.append(_rot(A, q, ang) + Vector2(0, dy))
			for i in fundo.size() - 1:
				if rasgou and i == 5:
					continue   # o rasgo no meio
				if not rasgou and frac < 0.6 and (i == 4 or (frac < 0.35 and i == 8)):
					continue   # buracos
				ci.draw_line(fundo[i], fundo[i + 1], C_CORDA, 4.0, true)
			for k in 6:   # fios da malha
				var a0 := lerpf(x0 + 6.0, x1 - 6.0, k / 5.0)
				var top := _rot(A, Vector2(a0, y - 4.0), ang) + Vector2(0, dy)
				var bot: Vector2 = fundo[clampi(int(k * 12 / 5.0), 0, 12)]
				if not rasgou and frac < 0.6 and k == 2:
					bot = top.lerp(bot, 0.55)   # fio solto
				ci.draw_line(top, bot, C_CORDA_L, 3.0, true)
			if not rasgou and frac < 0.6:   # pontas de fio desfiadas nos buracos
				for i in [4, 8]:
					if i < fundo.size():
						ci.draw_line(fundo[i], fundo[i] + Vector2(sin(t * 5.0 + i) * 6.0, 14.0), C_CORDA_L, 2.0, true)
	for cx in s.get("caixas", []):   # caixas despencando (posição/rotação da regra; estica na velocidade)
		var st := clampf(float(cx["vy"]) / 1600.0, 0.0, 0.12)
		caixa(ci, cx["p"], float(cx["rot"]), 1.0 - st * 0.5, 1.0 + st)
	for b in bits:
		var w: float = 1.0 - float(b["t"]) / float(b["life"])
		var c: Color = b["c"]
		match String(b["k"]):
			"poeira":
				ci.draw_circle(b["p"], float(b["r"]) * (1.0 + (1.0 - w)), Color(c.r, c.g, c.b, 0.55 * w))
			"fio":
				ci.draw_line(b["p"], b["p"] + Vector2.from_angle(float(b["a"])) * 10.0, Color(c.r, c.g, c.b, w), 2.0, true)
			_:
				var sz := Vector2(float(b["r"]), float(b["r"]) * 0.35)
				ci.draw_set_transform(b["p"], float(b["a"]), Vector2.ONE)
				ci.draw_rect(Rect2(-sz * 0.5, sz), Color(c.r, c.g, c.b, w))
				ci.draw_set_transform(Vector2.ZERO)
