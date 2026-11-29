extends RefCounted
## M11 GÊISER (Fase 2 · Atlântida) — animação PROCEDURAL (manual docs/manuais/animacao.md, 5 batidas).
## Regra em mecanismos.gd (_geiser: fendas alternam; aviso borbulha; jorra empurra para cima, sem dano).
##   aviso   o chão da fenda ronca (tremor crescente), bolhas cada vez maiores, a boca da fenda ESTUFA (cúpula d'água) e solta vapor
##   jorra   a coluna DISPARA do fundo até o alto (sai rápido, desacelera), bordas ondulando, faixas subindo por dentro,
##           coroa de espuma no topo que pulsa, gotas laterais; quem está dentro sobe soltando bolhas
##   desaba  no fim a coluna cai de cima para baixo e vira chuva de gotas; a fenda fica soltando bolhinhas
const C_JATO := Color(0.74, 0.94, 1.0, 0.6)
const C_JATO_L := Color(0.92, 0.99, 1.0, 0.9)
const C_ESPUMA := Color("#f4fbf8")

var main
var d: Dictionary
var t := 0.0
var fase_ant := "calmo"
var k := 0.0               # tempo na fase
var topo_atual := 0.0      # topo animado da coluna
var bits: Array = []

func setup(m, dd: Dictionary) -> void:
	main = m.main
	d = dd

func _bit(p: Vector2, v: Vector2, r: float, kd: String, life: float) -> void:
	if bits.size() < 150:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": kd})

func update(s: Dictionary, dt: float, jr: Rect2, fundo: float, robots: Array) -> void:
	t += dt
	var fase := String(s.get("fase", "calmo"))
	if fase != fase_ant:
		k = 0.0
		if fase == "calmo" and fase_ant == "jorra":   # desaba: chuva
			for n in 30:
				_bit(Vector2(randf_range(jr.position.x, jr.end.x), randf_range(jr.position.y, fundo - 100.0)), Vector2(randf_range(-160, 160), randf_range(-80, 120)), randf_range(4, 8), "gota", 1.0)
		if fase == "jorra":
			main.shake(6.0)
			topo_atual = fundo
	fase_ant = fase
	k += dt
	var cx := jr.get_center().x
	match fase:
		"aviso":
			var u := clampf(k / float(d["aviso_s"]), 0.0, 1.0)
			main.shake(0.5 + 2.0 * u * u)
			if randf() < (10.0 + 30.0 * u) * dt:
				_bit(Vector2(cx + randf_range(-jr.size.x * 0.35, jr.size.x * 0.35), fundo - 10.0), Vector2(randf_range(-15, 15), -randf_range(80, 200) * (0.6 + u)), randf_range(4, 8) * (0.7 + u), "bolha", 1.4)
			if u > 0.5 and randf() < 8.0 * dt:   # vapor
				_bit(Vector2(cx + randf_range(-40, 40), fundo - 30.0), Vector2(randf_range(-20, 20), -60), randf_range(16, 26), "vapor", 1.0)
		"jorra":
			var dur := float(d["jorra_s"])
			var sobe := clampf(k / 0.3, 0.0, 1.0)
			topo_atual = lerpf(fundo, jr.position.y, 1.0 - pow(1.0 - sobe, 3.0))
			if k > dur - 0.4:   # perdendo força no fim
				topo_atual = lerpf(jr.position.y, jr.position.y + 160.0, (k - (dur - 0.4)) / 0.4)
			if randf() < 40.0 * dt:   # gotas saindo pelas bordas e pela coroa
				var lado := -1.0 if randf() < 0.5 else 1.0
				_bit(Vector2(cx + lado * jr.size.x * 0.35, topo_atual + randf_range(0, 60)), Vector2(lado * randf_range(80, 260), randf_range(-260, -60)), randf_range(4, 8), "gota", 0.9)
			for r in robots:
				if jr.has_point(r.position) and randf() < 14.0 * dt:
					_bit(r.position + Vector2(randf_range(-16, 16), -40), Vector2(randf_range(-30, 30), -randf_range(120, 220)), randf_range(4, 7), "bolha", 0.8)
		_:
			if randf() < 1.5 * dt:
				_bit(Vector2(cx + randf_range(-30, 30), fundo - 6.0), Vector2(0, -randf_range(40, 80)), randf_range(3, 5), "bolha", 1.2)
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		match String(b["k"]):
			"gota":
				b["v"].y += 1300.0 * dt
			"vapor":
				b["v"] *= pow(0.3, dt)
			_:
				b["v"].x = sin(t * 7.0 + i) * 20.0
		b["p"] += b["v"] * dt
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1

func draw(ci: CanvasItem, s: Dictionary, jr: Rect2, fundo: float) -> void:
	var fase := String(s.get("fase", "calmo"))
	var cx := jr.get_center().x
	var meia := jr.size.x * 0.36
	if fase == "aviso":   # a boca da fenda estufa (cúpula d'água) e brilha
		var u := clampf(k / float(d["aviso_s"]), 0.0, 1.0)
		var h := 14.0 + 46.0 * u
		var dome := PackedVector2Array()
		for n in 17:
			var a := PI * float(n) / 16.0
			dome.append(Vector2(cx - cos(a) * meia * (0.8 + 0.2 * u), fundo - sin(a) * h + sin(t * 30.0 + n) * 2.0 * u))
		if not Geometry2D.triangulate_polygon(dome).is_empty():
			ci.draw_colored_polygon(dome, Color(0.74, 0.94, 1.0, 0.35 + 0.3 * u))
		ci.draw_polyline(dome, C_JATO_L, 3.0, true)
	elif fase == "jorra" and topo_atual < fundo - 4.0:
		# corpo da coluna: bordas onduladas (duas ondas), mais largo embaixo
		var esq := PackedVector2Array()
		var dir := PackedVector2Array()
		var n := 24
		for i in n + 1:
			var u2 := float(i) / n
			var y := lerpf(fundo, topo_atual, u2)
			var w := meia * (1.05 - 0.2 * u2) + sin(t * 14.0 + u2 * 9.0) * 8.0
			esq.append(Vector2(cx - w + sin(t * 9.0 + u2 * 6.0) * 5.0, y))
			dir.append(Vector2(cx + w + sin(t * 9.0 + u2 * 6.0 + 1.5) * 5.0, y))
		var poly := PackedVector2Array(esq)
		for i in range(n, -1, -1):
			poly.append(dir[i])
		if not Geometry2D.triangulate_polygon(poly).is_empty():
			ci.draw_colored_polygon(poly, C_JATO)
		ci.draw_polyline(esq, C_JATO_L, 5.0, true)
		ci.draw_polyline(dir, C_JATO_L, 5.0, true)
		var y0 := fposmod(t * 520.0, 90.0)   # faixas subindo por dentro (a água corre para cima)
		var yy := fundo - y0
		while yy > topo_atual + 20.0:
			var f := clampf((fundo - yy) / maxf(fundo - topo_atual, 1.0), 0.0, 1.0)
			var w2 := meia * (1.0 - 0.2 * f) * 0.6
			ci.draw_line(Vector2(cx - w2, yy), Vector2(cx + w2 * 0.4, yy - 26.0), Color(1, 1, 1, 0.5), 4.0, true)
			yy -= 90.0
		for i in 9:   # coroa de espuma pulsando no topo
			var a := PI + PI * float(i) / 8.0
			var rr := 18.0 + 6.0 * sin(t * 12.0 + i)
			ci.draw_circle(Vector2(cx + cos(a) * meia * 1.1, topo_atual + sin(a) * 26.0 + 10.0), rr, C_ESPUMA)
		ci.draw_circle(Vector2(cx, fundo - 6.0), meia * 0.9, Color(1, 1, 1, 0.35))   # espuma na boca
	for b in bits:
		var w3: float = 1.0 - float(b["t"]) / float(b["life"])
		match String(b["k"]):
			"bolha":
				ci.draw_arc(b["p"], float(b["r"]), 0.0, TAU, 12, Color(1, 1, 1, 0.8 * w3), 2.5, true)
			"vapor":
				ci.draw_circle(b["p"], float(b["r"]) * (1.0 + (1.0 - w3)), Color(1, 1, 1, 0.25 * w3))
			_:
				ci.draw_circle(b["p"], float(b["r"]), Color(C_JATO_L, w3))
