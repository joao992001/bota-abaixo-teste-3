extends RefCounted
## M10 TUBARÃO (Fase 2 · Destroços) — animação PROCEDURAL (manual docs/manuais/animacao.md, 5 batidas).
## A regra (ronda, alvo, salto em arco, mordida, tonto/foge) continua em mecanismos.gd (_tubarao); aqui o desenho e o "peso".
##   ronda    barbatana cortando a água com ESTEIRA em V e a sombra do corpo embaixo d'água; a cauda faz a barbatana gingar
##   aviso    acelera (esteira e espuma crescem, barbatana sobe) + anel vermelho; no fim MERGULHA (some) e a água
##            ESTUFA embaixo do alvo (antecipação)
##   salta    rompe a água com coluna de espirro; o corpo VERGA acompanhando o arco (cabeça sobe → desce), a cauda bate,
##            a boca abre devagar e FECHA de estalo na mordida (congela 0,07 s, dentes brilham, tremor)
##   volta    cai de cabeça: coroa d'água + gotas + anéis na superfície; a barbatana reaparece depois
##   tonto    barriga para cima, estrelas, afunda soltando bolhas
## Desenho em camadas de papel (borda escura + corpo + barriga clara), sem contorno.

const C_CORPO := Color("#7f8c9b")
const C_CORPO_D := Color("#5d6977")
const C_BARRIGA := Color("#eef0ec")
const C_BOCA := Color("#7a1c28")
const C_DENTE := Color("#fffaf0")
const C_OLHO := Color("#2a1a2e")
const C_AGUA := Color("#cfe9f4")
const C_ESPUMA := Color("#f4fbf8")
const C_ANEL := Color(1, 1, 1, 0.75)
const L := 300.0   # comprimento do corpo

var mc
var main
var d: Dictionary
var bits: Array = []        # {p, v, t, life, r, k}
var aneis: Array = []       # {c, t, life, rx}
var fase_ant := ""
var boca := 0.0             # 0 fechada … 1 aberta
var congela := 0.0
var mergulho := 0.0         # 0..1 no fim do aviso (a barbatana afunda)
var t := 0.0
var ultimo := Vector2.ZERO

func setup(m, dd: Dictionary) -> void:
	mc = m
	main = m.main
	d = dd

func _gota(p: Vector2, v: Vector2, r: float, k := "gota", life := 0.9) -> void:
	if bits.size() < 150:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": k})

func _anel(c: Vector2, rx: float, life := 0.9) -> void:
	aneis.append({"c": c, "t": 0.0, "life": life, "rx": rx})

func _espirro(c: Vector2, forca: float, lado: float) -> void:
	for n in int(22 * forca):
		var a := randf_range(-PI * 0.92, -PI * 0.08)
		var sp := randf_range(260.0, 720.0) * forca
		_gota(c + Vector2(randf_range(-50, 50), 0), Vector2.from_angle(a) * sp + Vector2(lado * 60.0, 0), randf_range(4, 10))
	for n in 5:
		_gota(c + Vector2(randf_range(-60, 60), -10), Vector2(randf_range(-60, 60), randf_range(-160, -60)), randf_range(14, 22), "espuma", 0.5)
	_anel(c, 50.0 * forca, 0.9)
	_anel(c, 30.0 * forca, 1.2)

## Chamado por mecanismos.gd quando a mordida acerta.
func mordida(s: Dictionary, rb, dir: int) -> void:
	boca = 0.0
	congela = 0.07
	rb.hitstop = 0.09
	rb.vis.hurt(0.9, dir)
	rb._apply_knock(dir, 520.0, 1150.0, 0.35)   # joga para CIMA e para o lado (prancha aprovada); depois do take_hit (já validado)
	main.shake(8.0)
	Audio.play("caixote_pancada", 1.6, -4.0)
	for n in 8:
		_gota(rb.position + Vector2(randf_range(-20, 20), randf_range(-60, -20)), Vector2(randf_range(-240, 240), randf_range(-380, -120)), randf_range(4, 7))

func em_congela() -> bool:
	return congela > 0.0

func update(s: Dictionary, dt: float, mar: float) -> void:
	t += dt
	congela = maxf(congela - dt, 0.0)
	var fase := String(s.get("fase", ""))
	# transições: o que o código de regra não desenha (espirros de saída e de entrada)
	if fase == "salta" and fase_ant != "salta":
		var p0: Vector2 = s.get("pos", Vector2(float(s["x"]), mar))
		_espirro(Vector2(p0.x, mar), 1.2, float(s.get("lado", 1.0)))
		Audio.play("agua", 1.2, -2.0)
		boca = 0.0
	if fase_ant in ["salta", "tonto"] and fase == "ronda":
		_espirro(Vector2(ultimo.x, mar), 1.0 if fase_ant == "salta" else 0.7, 0.0)
		Audio.play("agua", 0.9, -4.0)
	if fase == "aviso":
		var k := float(s.get("k", 0.0))
		mergulho = clampf((k - 0.82) / 0.18, 0.0, 1.0)
		var x := float(s["x"])
		var lado := float(s.get("lado", 1.0))
		if randf() < 40.0 * dt * (0.4 + k):   # espuma da esteira (cresce com a velocidade)
			_gota(Vector2(x - lado * 30.0, mar - 4.0), Vector2(-lado * randf_range(60, 180), randf_range(-160, -40)), randf_range(3, 6), "gota", 0.5)
		if mergulho > 0.0 and randf() < 30.0 * dt:   # a água estufa embaixo do alvo
			var ar: Rect2 = s["alvo_r"]
			_gota(Vector2(ar.get_center().x + randf_range(-80, 80), mar - 2.0), Vector2(randf_range(-40, 40), randf_range(-140, -60)), randf_range(3, 6), "espuma", 0.4)
	else:
		mergulho = 0.0
	if fase == "salta":
		var u := clampf(float(s.get("k", 0.0)), 0.0, 1.0)
		if not congela > 0.0:
			boca = clampf(boca + dt * 2.4, 0.0, 1.0) if u < 0.62 else maxf(boca - dt * 6.0, 0.0)
		var p: Vector2 = s["pos"]
		ultimo = p
		if randf() < 50.0 * dt:   # água escorrendo do corpo
			_gota(p + Vector2(randf_range(-80, 80), randf_range(-20, 30)), Vector2(randf_range(-60, 60), randf_range(-60, 40)), randf_range(3, 6), "gota", 0.7)
	if fase == "tonto" and s.has("pos"):
		ultimo = s["pos"]
		if randf() < 20.0 * dt:
			_gota(ultimo + Vector2(randf_range(-60, 60), 0), Vector2(randf_range(-20, 20), -120), randf_range(4, 8), "bolha", 0.8)
	fase_ant = fase
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		match String(b["k"]):
			"gota":
				b["v"].y += 1500.0 * dt
			"espuma":
				b["v"] *= pow(0.05, dt)
			"bolha":
				b["v"].x = sin(t * 8.0 + i) * 30.0
		b["p"] += b["v"] * dt
		if String(b["k"]) == "gota" and b["p"].y > mar + 8.0 and b["v"].y > 0.0:
			b["t"] = b["life"]
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1
	var j := aneis.size() - 1
	while j >= 0:
		aneis[j]["t"] += dt
		if aneis[j]["t"] >= aneis[j]["life"]:
			aneis.remove_at(j)
		j -= 1

# ------------------------------------------------------------------ corpo (procedural)
## Ponto do corpo: x ao longo da espinha (−L/2 cauda … +L/2 focinho), y para baixo (barriga). Espinha em arco de
## curvatura kap; sg = −1 espelha (nadando para a esquerda, a barriga continua para baixo).
func _pt(p: Vector2, ang: float, kap: float, sg: float, x: float, y: float) -> Vector2:
	var th := ang + kap * x
	var sx: float
	var sy: float
	if absf(kap) < 0.0001:
		sx = x
		sy = 0.0
	else:
		sx = sin(kap * x) / kap
		sy = (1.0 - cos(kap * x)) / kap
	var spine := p + Vector2(sx, sy).rotated(ang)
	var nrm := Vector2(-sin(th), cos(th))
	return spine + nrm * y * sg

func _meia(x: float) -> float:
	var u := (x - 15.0) / 150.0
	return 50.0 * sqrt(maxf(0.0, 1.0 - u * u)) + 6.0

func corpo(ci: CanvasItem, p: Vector2, ang: float, kap: float, lado: float, abre: float, cauda: float, barriga_cima := false) -> void:
	var sg := 1.0 if lado > 0.0 else -1.0
	if barriga_cima:
		sg = -sg
	var a := abre * 0.55   # abertura da mandíbula (rad)
	var hx := 92.0          # dobradiça da boca
	# aletas atrás do corpo: peitoral do lado de lá e caudal (bate com "cauda")
	var tc := -L * 0.5
	var lobo1 := PackedVector2Array([_pt(p, ang, kap, sg, tc + 8, -4), _pt(p, ang, kap, sg, tc - 50, -62 + cauda * 26.0), _pt(p, ang, kap, sg, tc - 22, 0)])
	var lobo2 := PackedVector2Array([_pt(p, ang, kap, sg, tc + 8, 4), _pt(p, ang, kap, sg, tc - 40, 54 + cauda * 26.0), _pt(p, ang, kap, sg, tc - 22, 0)])
	ci.draw_colored_polygon(lobo1, C_CORPO_D)
	ci.draw_colored_polygon(lobo2, C_CORPO_D)
	var dorsal := PackedVector2Array([_pt(p, ang, kap, sg, -18, -_meia(-18) + 4), _pt(p, ang, kap, sg, 22, -_meia(22) - 64), _pt(p, ang, kap, sg, 48, -_meia(48) + 4)])
	ci.draw_colored_polygon(dorsal, C_CORPO_D)
	# boca aberta (vermelha) atrás do corpo
	var nariz := _pt(p, ang, kap, sg, L * 0.5, -6)
	var dob := _pt(p, ang, kap, sg, hx, 8)
	var jx := hx + 56.0 * cos(a)
	var jy := 8.0 + 56.0 * sin(a)
	var queixo := _pt(p, ang, kap, sg, jx, jy)
	if abre > 0.05:
		ci.draw_colored_polygon(PackedVector2Array([nariz, dob, queixo]), C_BOCA)
		for k in 5:   # dentes em cima e embaixo
			var f := (k + 0.5) / 5.0
			var cu := dob.lerp(nariz, f)
			var cl := dob.lerp(queixo, f)
			var nu := (nariz - dob).orthogonal().normalized() * sg
			ci.draw_colored_polygon(PackedVector2Array([cu - (nariz - dob).normalized() * 6.0, cu + (nariz - dob).normalized() * 6.0, cu - nu * 12.0]), C_DENTE)
			ci.draw_colored_polygon(PackedVector2Array([cl - (queixo - dob).normalized() * 6.0, cl + (queixo - dob).normalized() * 6.0, cl + nu * 12.0]), C_DENTE)
	# contorno do corpo: dorso (cauda → focinho), boca, mandíbula, barriga (→ cauda)
	var pts := PackedVector2Array()
	var n := 18
	for i in n + 1:
		var x := -L * 0.5 + L * i / n
		pts.append(_pt(p, ang, kap, sg, x, -_meia(x)))
	pts.append(nariz)
	pts.append(dob)
	pts.append(queixo)
	for i in range(n, -1, -1):
		var x := -L * 0.5 + (hx + 8.0 - (-L * 0.5)) * i / n
		var yb := _meia(x) * 1.05
		if x > hx - 30.0:   # a mandíbula de baixo gira junto
			var w := clampf((x - (hx - 30.0)) / 38.0, 0.0, 1.0)
			yb += w * (jy - 8.0) * 0.5
		pts.append(_pt(p, ang, kap, sg, x, yb))
	if Geometry2D.triangulate_polygon(pts).is_empty():
		return
	ci.draw_colored_polygon(pts, C_CORPO_D)
	for pp in Geometry2D.offset_polygon(pts, -5.0):
		if pp.size() >= 3 and not Geometry2D.triangulate_polygon(pp).is_empty():
			ci.draw_colored_polygon(pp, C_CORPO)
	var bar := PackedVector2Array()   # barriga clara
	for i in 13:   # borda de cima da barriga: curva que sobe no meio e afina nas pontas
		var x := -110.0 + 200.0 * i / 12.0
		var f := sin(PI * i / 12.0)
		bar.append(_pt(p, ang, kap, sg, x, _meia(x) * (1.0 - 0.62 * f)))
	for i in range(12, -1, -1):
		var x := -110.0 + 200.0 * i / 12.0
		bar.append(_pt(p, ang, kap, sg, x, _meia(x) * 1.0))
	if not Geometry2D.triangulate_polygon(bar).is_empty():
		ci.draw_colored_polygon(bar, C_BARRIGA)
	var peit := PackedVector2Array([_pt(p, ang, kap, sg, 30, _meia(30) - 4), _pt(p, ang, kap, sg, 20, _meia(20) + 56), _pt(p, ang, kap, sg, 62, _meia(62) - 4)])
	ci.draw_colored_polygon(peit, C_CORPO_D)
	for k in 3:   # guelras
		var gx := 58.0 + k * 11.0
		ci.draw_line(_pt(p, ang, kap, sg, gx, -12), _pt(p, ang, kap, sg, gx - 4, 16), C_CORPO_D, 4.0, true)
	var olho := _pt(p, ang, kap, sg, 112, -20)
	ci.draw_circle(olho, 11.0, C_OLHO)
	ci.draw_circle(olho + Vector2(3, -3), 3.5, Color.WHITE)

# ------------------------------------------------------------------ desenho
## Atrás do palco/água da frente: o tubarão saltando (ou tonto).
func draw(ci: CanvasItem, s: Dictionary) -> void:
	var fase := String(s.get("fase", ""))
	if (fase == "salta" or fase == "tonto") and s.has("pos"):
		var p: Vector2 = s["pos"]
		var ang := float(s.get("ang", 0.0))
		var lado := float(s.get("lado", 1.0))
		var u := clampf(float(s.get("k", 0.0)), 0.0, 1.0)
		var kap := (-(0.5 - u) * 0.0042) * (1.0 if lado > 0.0 else -1.0)   # verga: cabeça para cima na subida, para baixo na descida
		var cauda := sin(t * 26.0) * (1.0 - u * 0.5)
		if fase == "tonto":
			corpo(ci, p, ang, 0.0, lado, 0.3, sin(t * 6.0) * 0.3, true)
			for k in 3:
				var q := p + Vector2(cos(t * 6.0 + k * 2.1) * 54.0, -76.0 + sin(t * 6.0 + k * 2.1) * 12.0)
				ci.draw_circle(q, 8.0, Color("#f2c84b"))
		else:
			corpo(ci, p, ang, kap, lado, boca, cauda)
			if congela > 0.0:   # brilho dos dentes no estalo
				ci.draw_circle(_pt(p, ang, kap, 1.0 if lado > 0.0 else -1.0, L * 0.5 - 10.0, 0), 26.0, Color(1, 1, 1, 0.55))

## Na frente (por cima da água): barbatana com esteira, sombra embaixo d'água, anel, espirros, anéis e gotas.
func draw_frente(ci: CanvasItem, s: Dictionary, mar: float) -> void:
	var fase := String(s.get("fase", ""))
	if (fase == "ronda" and not s.has("foge")) or fase == "aviso":
		var x := float(s["x"])
		var lado := signf(float(s.get("vx", 1.0))) if fase == "ronda" else float(s["lado"])
		var vel := 1.0 if fase == "ronda" else 1.0 + 1.6 * clampf(float(s.get("k", 0.0)) * 2.0, 0.0, 1.0)
		var some := mergulho
		# sombra do corpo embaixo d'água
		ci.draw_set_transform(Vector2(x - lado * 40.0, mar + 34.0), 0.0, Vector2(1.0, 0.28))
		ci.draw_circle(Vector2.ZERO, 120.0, Color(0.08, 0.18, 0.26, 0.35 * (1.0 - some * 0.5)))
		ci.draw_set_transform(Vector2.ZERO)
		# esteira em V (duas cristas que abrem atrás)
		for k in 2:
			var sgv := -1.0 if k == 0 else 1.0
			var pv := PackedVector2Array()
			for i in 8:
				var f := i / 7.0
				pv.append(Vector2(x - lado * (10.0 + f * 150.0 * vel), mar - 2.0 + sgv * f * 10.0 + sin(t * 10.0 + f * 6.0) * 2.0))
			ci.draw_polyline(pv, Color(C_ESPUMA, 0.8 * (1.0 - some)), 4.0, true)
		# barbatana (gingando com a cauda, sobe com a velocidade, afunda no mergulho)
		var alt := (58.0 + 14.0 * (vel - 1.0)) * (1.0 - some)
		if alt > 2.0:
			var gin := sin(t * 7.0) * 6.0
			var base0 := Vector2(x - lado * 34.0, mar + 2.0)
			var base1 := Vector2(x + lado * 30.0, mar + 2.0)
			var ponta := Vector2(x - lado * (10.0 + 10.0 * vel) + gin, mar - alt)
			var fin := PackedVector2Array([base0, ponta, ponta + Vector2(lado * 8.0, 6.0), base1])
			ci.draw_colored_polygon(fin, C_CORPO_D)
			ci.draw_colored_polygon(PackedVector2Array([base0 + Vector2(lado * 6.0, -2), ponta + Vector2(lado * 3.0, 8.0), base1 + Vector2(-lado * 12.0, -2)]), C_CORPO)
			ci.draw_arc(Vector2(x + lado * 26.0, mar), 14.0, PI, TAU, 8, C_ESPUMA, 3.0, true)   # espuma na frente da barbatana
	if fase == "aviso":
		var ar: Rect2 = s["alvo_r"]
		var c := Vector2(ar.get_center().x, mar + 4.0)
		var rx := ar.size.x * 0.6 + 30.0
		var a := 0.6 + 0.4 * sin(t * 16.0)
		for k in 16:
			if k % 2 == 1:
				continue
			var a0 := TAU * k / 16.0
			var a1 := TAU * (k + 1) / 16.0
			ci.draw_line(c + Vector2(cos(a0) * rx, sin(a0) * 18.0), c + Vector2(cos(a1) * rx, sin(a1) * 18.0), Color(0.83, 0.13, 0.21, a), 6.0)
		if mergulho > 0.0:   # a água estufa embaixo do alvo
			ci.draw_set_transform(c + Vector2(0, -2), 0.0, Vector2(1.0, 0.35))
			ci.draw_circle(Vector2.ZERO, 70.0 * mergulho, Color(C_AGUA, 0.5))
			ci.draw_set_transform(Vector2.ZERO)
	for r in aneis:
		var w := float(r["t"]) / float(r["life"])
		var rx2 := float(r["rx"]) * (1.0 + 2.2 * w)
		ci.draw_set_transform(r["c"], 0.0, Vector2(1.0, 0.22))
		ci.draw_arc(Vector2.ZERO, rx2, 0.0, TAU, 28, Color(C_ANEL, 0.75 * (1.0 - w)), 5.0, true)
		ci.draw_set_transform(Vector2.ZERO)
	for b in bits:
		var w2: float = 1.0 - float(b["t"]) / float(b["life"])
		match String(b["k"]):
			"gota":
				var v: Vector2 = b["v"]
				var st := clampf(v.length() / 900.0, 0.0, 0.9)
				ci.draw_set_transform(b["p"], v.angle(), Vector2(1.0 + st, 1.0 - st * 0.3))
				ci.draw_circle(Vector2.ZERO, float(b["r"]), C_AGUA)
				ci.draw_set_transform(Vector2.ZERO)
			"espuma":
				ci.draw_circle(b["p"], float(b["r"]) * (0.6 + 0.4 * w2), Color(C_ESPUMA, 0.85 * w2))
			"bolha":
				ci.draw_arc(b["p"], float(b["r"]), 0.0, TAU, 12, Color(1, 1, 1, 0.7 * w2), 2.0, true)
