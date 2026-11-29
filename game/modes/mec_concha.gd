extends RefCounted
## M9 CONCHA-TRAMPOLIM (Fase 2 · Atlântida) — animação PROCEDURAL (manual docs/manuais/animacao.md, 5 batidas).
## A regra continua em mecanismos.gd (_concha): pisou aberta → lança alto; fecha fecha_s e prende; marretada abre.
##   aberta   a tampa (leque com estrias) fica em pé e RESPIRA; a pérola brilha; bolhinhas sobem (convite)
##   lança    quem pisa AFUNDA a concha (achata, mola) e é cuspido para cima com jato de bolhas
##   fecha    a tampa BATE fechada (acelera, estalo, passa do ponto e quica), areia e bolhas saem pelas bordas
##   presa    fechada, a concha treme e range com quem está dentro; bolhas escapando pela fresta
##   abre     abre com mola (passa do ponto e volta), solta uma nuvem de bolhas
const C := Color("#ff9ab8")
const C_D := Color("#d4668a")
const C_L := Color("#ffd0de")
const PEROLA := Color("#fff6f0")

var main
var d: Dictionary
var t := 0.0
var aber := 1.0          # 1 = tampa em pé (aberta) … 0 = fechada
var vab := 0.0
var achata := 0.0        # afundar da base ao lançar
var vach := 0.0
var fase_ant := "aberta"
var preso := false        # alguém dentro da concha fechada
var bits: Array = []

func setup(m, dd: Dictionary) -> void:
	main = m.main
	d = dd

func _bolha(p: Vector2, v: Vector2, r: float, life := 1.0) -> void:
	if bits.size() < 100:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": "bolha"})

func update(s: Dictionary, dt: float, cr: Rect2) -> void:
	t += dt
	var fase := String(s.get("fase", "aberta"))
	var base := Vector2(cr.get_center().x, cr.end.y)
	if fase == "fechada" and fase_ant == "aberta":   # lançou: a base afunda e cospe bolhas para cima; a tampa vai bater
		vach += 9.0
		vab = -9.0
		for n in 14:
			_bolha(base + Vector2(randf_range(-30, 30), -20), Vector2(randf_range(-60, 60), -randf_range(260, 520)), randf_range(4, 9), 0.9)
	if fase == "aberta" and fase_ant == "fechada":   # abriu: mola e nuvem de bolhas
		vab = 7.0
		for n in 10:
			_bolha(base + Vector2(randf_range(-50, 50), -20), Vector2(randf_range(-80, 80), -randf_range(80, 200)), randf_range(4, 8), 1.0)
	fase_ant = fase
	var alvo := 1.0 if fase == "aberta" else 0.0
	var antes := aber
	vab += ((alvo - aber) * 140.0 - vab * 9.0) * dt
	aber += vab * dt
	if alvo == 0.0 and aber < 0.0:   # bateu fechada: estalo, quica
		aber = 0.0
		if vab < -2.0:
			main.shake(3.0)
			Audio.play("bonk", 1.3, -4.0)
			for n in 8:
				var lado := -1.0 if n % 2 == 0 else 1.0
				bits.append({"p": base + Vector2(lado * 56.0, -6), "v": Vector2(lado * randf_range(60, 200), randf_range(-120, -40)), "t": 0.0, "life": 0.6, "r": randf_range(6, 12), "k": "areia"})
		vab = -vab * 0.35
	vach += (-achata * 220.0 - vach * 14.0) * dt
	achata += vach * dt
	if fase == "aberta" and randf() < 2.0 * dt:
		_bolha(base + Vector2(randf_range(-16, 16), -30), Vector2(randf_range(-10, 10), -randf_range(50, 90)), randf_range(3, 5), 1.4)
	if fase == "fechada" and randf() < 8.0 * dt:   # presa: bolhas escapando pela fresta
		_bolha(base + Vector2(randf_range(-40, 40), -26), Vector2(randf_range(-20, 20), -randf_range(60, 120)), randf_range(3, 6), 1.0)
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		if String(b["k"]) == "areia":
			b["v"] *= pow(0.05, dt)
		else:
			b["v"].x = b["v"].x * pow(0.3, dt) + sin(t * 6.0 + i) * 8.0
		b["p"] += b["v"] * dt
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1

func _leque(ci: CanvasItem, c: Vector2, rx: float, ry: float, sy: float, cor: Color, cor_d: Color, cor_l: Color) -> void:
	# leque de concha (semicírculo com borda ondulada e estrias), aberto para cima (sy > 0) ou dobrado sobre a base (sy < 0)
	var pts := PackedVector2Array([c])
	var n := 30
	for i in n + 1:
		var a := PI + PI * float(i) / n
		var bump := 1.0 + 0.06 * absf(sin(float(i) * PI / 3.0))
		pts.append(c + Vector2(cos(a) * rx * bump, sin(a) * ry * bump * sy))
	if absf(sy) < 0.02 or Geometry2D.triangulate_polygon(pts).is_empty():
		return
	ci.draw_colored_polygon(pts, cor_d)
	var pts2 := PackedVector2Array([c])
	for i in n + 1:
		var a := PI + PI * float(i) / n
		pts2.append(c + Vector2(cos(a) * rx * 0.9, sin(a) * ry * 0.9 * sy))
	if not Geometry2D.triangulate_polygon(pts2).is_empty():
		ci.draw_colored_polygon(pts2, cor)
	for k in 7:   # estrias
		var a2 := PI + PI * (k + 0.5) / 7.0
		ci.draw_line(c, c + Vector2(cos(a2) * rx * 0.86, sin(a2) * ry * 0.86 * sy), cor_l, 3.0, true)

func draw(ci: CanvasItem, s: Dictionary, cr: Rect2) -> void:
	var base := Vector2(cr.get_center().x, cr.end.y + 2.0)
	var sq := clampf(achata, -0.4, 0.4)
	var rx := 64.0 * (1.0 + sq * 0.5)
	var ry := 30.0 * (1.0 - sq)
	var tampa := base + Vector2(0, -ry * 0.4)
	# tampa (atrás) — em pé quando aberta, dobrada sobre a base quando fechada
	var sy := lerpf(-0.95, 2.1, clampf(aber, -0.2, 1.2))
	if sy > 0.0:
		_leque(ci, tampa, rx, ry, sy, C, C_D, C_L)
	# pérola (brilha aberta)
	if aber > 0.15:
		var g := 0.5 + 0.5 * sin(t * 3.0)
		ci.draw_circle(base + Vector2(0, -ry * 0.55), 22.0, Color(1, 0.95, 0.9, 0.25 * g * aber))
		ci.draw_circle(base + Vector2(0, -ry * 0.55), 12.0, PEROLA)
		ci.draw_circle(base + Vector2(-4, -ry * 0.55 - 4), 4.0, Color.WHITE)
	# base (tigela na frente)
	var bowl := PackedVector2Array()
	for i in 21:
		var a := PI * float(i) / 20.0
		bowl.append(base + Vector2(-cos(a) * rx, sin(a) * ry * 0.9 - ry * 0.25))
	if not Geometry2D.triangulate_polygon(bowl).is_empty():
		ci.draw_colored_polygon(bowl, C_D)
	ci.draw_line(base + Vector2(-rx, -ry * 0.25), base + Vector2(rx, -ry * 0.25), C_L, 4.0, true)
	if sy <= 0.0 and not preso:   # fechada vazia: a tampa baixa por cima (com alguém dentro ela vai na FRENTE: draw_frente)
		_leque(ci, tampa + Vector2(0, -4), rx, ry * 0.9, 1.0 + clampf(aber, 0.0, 0.3), C, C_D, C_L)
	for b in bits:
		var w: float = 1.0 - float(b["t"]) / float(b["life"])
		if String(b["k"]) == "areia":
			ci.draw_circle(b["p"], float(b["r"]) * (1.2 - 0.4 * w), Color(0.93, 0.85, 0.68, 0.7 * w))
		else:
			ci.draw_arc(b["p"], float(b["r"]), 0.0, TAU, 12, Color(1, 1, 1, 0.75 * w), 2.0, true)

## Fechada com alguém dentro: a tampa vem na FRENTE do robô (só a cabeça aparece), tremendo — leitura de "preso" em 1 s.
func draw_frente(ci: CanvasItem, s: Dictionary, cr: Rect2) -> void:
	if not preso or aber > 0.1:
		return
	var base := Vector2(cr.get_center().x, cr.end.y + 2.0)
	var treme := Vector2(sin(t * 40.0) * 3.0, 0)
	_leque(ci, base + treme + Vector2(0, -10), 68.0, 30.0, 1.6, C, C_D, C_L)
	ci.draw_line(base + treme + Vector2(-66, -10), base + treme + Vector2(66, -10), C_L, 4.0, true)
