extends RefCounted
## TRANSIÇÕES do Cargueiro Perdido (storyboard APROVADO art/out/fase2/transicoes.png; ficha cenas/conves.md).
## Usado por etapas.gd quando o mapa é o Cargueiro. Desenho na camada da frente da cena (cena_cargueiro._draw_front).
## ROTA MODERADA — "O NAVIO VAI ENCALHAR!" (5 batidas):
##   aviso    sirenes girando nos mastros + a CORRENTE puxando (setas e riscos d'água correndo para a direita)
##   arrasto  (arrasto_s) o navio anda: o mar corre para trás, espuma no casco, a ROCHA entra pela direita e cresce
##   tranco   bate nas rochas: estrela de impacto, tremor forte, congela um instante, as peças se soltam
##   voo      todos são LANÇADOS num arco para a direita (rastro tracejado), girando, a câmera acompanha de lado
##   chegada  pousam nos destroços (poeira) — o controle volta na hora (etapas._pousou)

const ARRASTO_S := 1.1
const VOO_S := 1.35
const C_AGUA := Color(0.85, 0.96, 1.0, 0.85)
const C_ROCHA := Color("#7f8794")
const C_ROCHA_D := Color("#5f6672")
const C_SIRENE := Color("#e8433a")

var et                 # etapas.gd
var main
var rota := ""
var fase := ""         # aviso · arrasto · voo · fim
var k := 0.0
var t := 0.0
var a1 := Rect2()
var a2 := Rect2()
var voos: Array = []   # {r, p0, alvo, atraso, rastro: PackedVector2Array}
var bits: Array = []
var estrela := 0.0
var tranco_feito := false

func iniciar(etapas, tipo: String) -> void:
	et = etapas
	main = etapas.main
	rota = tipo
	fase = "aviso"
	k = 0.0
	a1 = main.level.etapa_rect(et.etapa)
	a2 = main.level.etapa_rect(et.destino)

## Pontos de pouso nos Destroços: topo de chão firme (tile sólido com 2 livres em cima), espalhados da esquerda à direita.
func alvos(n: int) -> Array:
	var lv = main.level
	var out := []
	var fr := [0.12, 0.42, 0.58, 0.86, 0.3, 0.7]
	for i in n:
		var x := a2.position.x + a2.size.x * float(fr[i % fr.size()])
		var achou := Vector2.INF
		for dx in [0, 64, -64, 128, -128, 192, -192, 256, -256]:
			var c := int((x + dx) / 64.0)
			for row in range(int(a2.position.y / 64.0) + 3, int(a2.end.y / 64.0)):
				if lv.is_solid(Vector2i(c, row)) and not lv.is_solid(Vector2i(c, row - 1)) and not lv.is_solid(Vector2i(c, row - 2)):
					achou = Vector2(c * 64.0 + 32.0, row * 64.0)
					break
			if achou != Vector2.INF:
				break
		out.append(achou if achou != Vector2.INF else a2.get_center())
	return out

## Começa o arrasto (chamado por etapas._desaba): todos ficam sem controle, presos onde estão, balançando com o navio.
func arrasto(vivos: Array) -> void:
	fase = "arrasto"
	k = 0.0
	tranco_feito = false
	var al := alvos(vivos.size())
	vivos.sort_custom(func(p, q): return p.position.x > q.position.x)   # quem está mais à direita voa primeiro
	voos.clear()
	for i in vivos.size():
		var r = vivos[i]
		r.spell_lock = true
		r.hanging = false
		r.invuln = maxf(r.invuln, 3.0)
		voos.append({"r": r, "p0": r.position, "alvo": al[i], "atraso": i * 0.1, "rastro": PackedVector2Array(), "pousou": false})
	Audio.play("terremoto", 0.6, 0.0)

func _bit(p: Vector2, v: Vector2, r: float, kd: String, life: float) -> void:
	if bits.size() < 120:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": kd})

## Ponto de contato da rocha (borda direita da balsa da direita, na linha do mar).
func _contato() -> Vector2:
	return Vector2(a1.end.x - 40.0, a1.position.y + 15.0 * 64.0 - 30.0)

## Avança; devolve "" ou "tranco" (soltar as peças) ou "fim" (todos pousaram).
func update(dt: float) -> String:
	t += dt
	k += dt
	var ev := ""
	if rota == "total":
		_update_total(dt)
		return ""
	match fase:
		"aviso":
			if randf() < 30.0 * dt:   # riscos d'água correndo para a direita (a corrente puxa)
				_bit(Vector2(randf_range(a1.position.x, a1.end.x), a1.position.y + 15.0 * 64.0 + randf_range(-10, 30)), Vector2(randf_range(380, 620), 0), randf_range(30, 70), "risco", 0.6)
		"arrasto":
			var u := clampf(k / ARRASTO_S, 0.0, 1.0)
			main.shake(1.5 + 3.0 * u)
			for v in voos:   # todos balançam com o navio (o mundo não anda: o mar e a rocha correm)
				var r = v["r"]
				if r.alive:
					r.position = v["p0"] + Vector2(sin(t * 14.0 + v["atraso"] * 9.0) * 3.0, 0)
					r.velocity = Vector2.ZERO
					r.vis.cena_pose = "desliza"
					r.reset_physics_interpolation()
			if randf() < 60.0 * dt:   # o mar corre para trás (para a esquerda)
				_bit(Vector2(a1.end.x + randf_range(0, 200), a1.position.y + 15.0 * 64.0 + randf_range(-14, 40)), Vector2(-randf_range(700, 1100), 0), randf_range(40, 90), "risco", 0.7)
			if randf() < 25.0 * dt:   # espuma no casco
				_bit(_contato() + Vector2(randf_range(-30, 10), randf_range(-10, 10)), Vector2(randf_range(-120, 40), randf_range(-260, -80)), randf_range(4, 8), "gota", 0.7)
			if k >= ARRASTO_S:
				fase = "voo"
				k = 0.0
				estrela = 1.0
				main.shake(20.0)
				Audio.play("explosao", 0.5, 2.0)
				Audio.play("caixote_quebra", 0.5, 2.0)
				for n in 26:
					_bit(_contato(), Vector2.from_angle(randf_range(-PI, 0.0)) * randf_range(200, 700), randf_range(5, 11), "gota", 0.9)
				for n in 10:
					_bit(_contato() + Vector2(-40, -60), Vector2(randf_range(-420, 120), randf_range(-520, -160)), randf_range(8, 16), "lasca", 1.0)
				ev = "tranco"
		"voo":
			estrela = maxf(estrela - dt * 2.5, 0.0)
			var todos := true
			for v in voos:
				var r = v["r"]
				if not r.alive or v["pousou"]:
					continue
				var u2 := clampf((k - float(v["atraso"])) / VOO_S, 0.0, 1.0)
				var p0: Vector2 = v["p0"]
				var p1: Vector2 = v["alvo"]
				var alto := minf(p0.y, p1.y) - 260.0
				# parábola de p0 a p1 passando por cima (arco para a direita)
				var x := lerpf(p0.x, p1.x, u2)
				var y := (1.0 - u2) * (1.0 - u2) * p0.y + 2.0 * (1.0 - u2) * u2 * (alto - 120.0) + u2 * u2 * p1.y
				r.position = Vector2(x, y)
				r.velocity = Vector2.ZERO
				r.facing = 1
				r.vis.cena_pose = "cai"
				r.reset_physics_interpolation()
				if u2 > 0.0 and u2 < 1.0:
					var rs: PackedVector2Array = v["rastro"]
					rs.append(r.position + Vector2(0, -40))
					if rs.size() > 26:
						rs.remove_at(0)
					v["rastro"] = rs
				if u2 >= 1.0:
					v["pousou"] = true
					r.position = p1 - Vector2(0, 4)
					r.reset_physics_interpolation()
					et._pousou(r)
				else:
					todos = false
			if todos and k > 0.3:
				fase = "fim"
				ev = "fim"
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		if not String(b["k"]) in ["risco", "bolha"]:
			b["v"].y += 1400.0 * dt
		b["p"] += b["v"] * dt
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1
	return ev

# ------------------------------------------------------------------ ROTA TOTAL — "O NAVIO VAI AFUNDAR!"
##   aviso   rachadura CORRE pelo casco de uma ponta à outra (estalos, faíscas), sirenes
##   parte   (afunda) o casco abre ao meio: fenda escura que alarga, jorros d'água entrando, o mar SOBE por cima do convés
##   descida queda lenta pelo mar (a física de etapas.gd): luz que escurece, fachos de sol, bolhas saindo de cada robô,
##           peixes fugindo, contêineres afundando junto e girando devagar
##   chegada pousam em Atlântida (o resto é etapas._pousou/_chega)
var conts: Array = []      # contêineres afundando {p, v, rot, spin, cor}
var peixes: Array = []

func _casco_y() -> float:
	return a1.position.y + 12.0 * 64.0

## Ponta da rachadura (0..1 do aviso): zigue-zague da esquerda para a direita na altura do casco.
func _racha_pts(u: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var n := 22
	var y0 := _casco_y()
	for i in int(ceil(n * clampf(u, 0.0, 1.0))) + 1:
		var f := float(i) / n
		pts.append(Vector2(a1.position.x + f * a1.size.x, y0 + (24.0 if i % 2 == 0 else -26.0) + sin(i * 1.7) * 10.0))
	return pts

func _update_total(dt: float) -> void:
	var vista: Rect2 = main.view_rect()
	if et.state == "aviso":
		fase = "aviso"
		var u := 1.0 - clampf(et.st_t / float(et.cfg["aviso_s"]), 0.0, 1.0)
		var pts := _racha_pts(u)
		if pts.size() > 0 and randf() < 30.0 * dt:   # faíscas e lascas na ponta da rachadura
			_bit(pts[pts.size() - 1], Vector2(randf_range(-200, 200), randf_range(-360, -100)), randf_range(3, 6), "faisca", 0.4)
		return
	if fase != "afunda":
		fase = "afunda"
		k = 0.0
		Audio.play("terremoto", 0.5, 2.0)
		main.demo.banner = "PARTIU! CAI-SE PELO PORÃO!"
		main.demo.banner_t = 1.6
		conts.clear()
		for i in 5:   # contêineres que afundam junto
			conts.append({"p": Vector2(a1.position.x + randf_range(0.15, 0.85) * a1.size.x, a1.end.y + randf_range(-200, 200)), "v": Vector2(randf_range(-40, 40), randf_range(90, 160)),
				"rot": randf_range(-0.4, 0.4), "spin": randf_range(-0.5, 0.5), "cor": i % 7})
		peixes.clear()
		for i in 6:
			peixes.append({"p": Vector2(a1.position.x + randf_range(0, a1.size.x), a1.end.y + 300.0 + i * 260.0), "v": randf_range(140, 260) * (1.0 if i % 2 == 0 else -1.0)})
	var mar_sobe := clampf(k / 1.2, 0.0, 1.0)
	if mar_sobe < 1.0 and randf() < 50.0 * dt:   # jorros entrando pela fenda
		var cx := a1.get_center().x + randf_range(-60, 60)
		_bit(Vector2(cx, _casco_y()), Vector2(randf_range(-260, 260), randf_range(-420, -160)), randf_range(5, 9), "gota", 0.7)
	for r in main.robots:   # bolhas saindo de quem está afundando
		if r.alive and r.position.y > a1.end.y - 60.0 and not r.has_meta("pousou_cena") and randf() < 14.0 * dt:
			_bit(r.position + Vector2(randf_range(-16, 16), -60), Vector2(randf_range(-20, 20), -randf_range(80, 160)), randf_range(4, 9), "bolha", 1.2)
	if randf() < 12.0 * dt:   # bolhas soltas subindo na coluna d'água
		_bit(Vector2(randf_range(vista.position.x, vista.end.x), vista.end.y + 20.0), Vector2(0, -randf_range(120, 220)), randf_range(4, 10), "bolha", 2.5)
	for c in conts:
		c["p"] += c["v"] * dt
		c["rot"] = float(c["rot"]) + float(c["spin"]) * dt
	for f in peixes:
		f["p"].x += float(f["v"]) * dt

func _draw_total(ci: CanvasItem) -> void:
	var y0 := _casco_y()
	if fase == "aviso":
		var u := 1.0 - clampf(et.st_t / float(et.cfg["aviso_s"]), 0.0, 1.0)
		var pts := _racha_pts(u)
		if pts.size() >= 2:
			ci.draw_polyline(pts, Color(0.1, 0.05, 0.05, 0.9), 9.0, true)
			ci.draw_polyline(pts, Color(1.0, 0.85, 0.5, 0.9), 3.0, true)
		for x in [7.0 * 64.0 + 32.0, 21.0 * 64.0 + 32.0]:
			_sirene(ci, Vector2(a1.position.x + x, a1.position.y + 4.0 * 64.0 - 6.0))
		return
	# fenda escura alargando no meio do casco e o mar subindo por cima do convés
	var w := 30.0 + 260.0 * clampf(k / 0.9, 0.0, 1.0)
	var cx := a1.get_center().x
	ci.draw_colored_polygon(PackedVector2Array([Vector2(cx - w * 0.5, a1.position.y + 3.0 * 64.0), Vector2(cx + w * 0.5, a1.position.y + 3.0 * 64.0),
		Vector2(cx + w * 0.25, a1.end.y + 40.0), Vector2(cx - w * 0.25, a1.end.y + 40.0)]), Color(0.05, 0.12, 0.2, 0.85))
	var nivel := lerpf(a1.end.y, a1.position.y + 2.0 * 64.0, clampf(k / 1.4, 0.0, 1.0))
	if nivel < a1.end.y:
		ci.draw_rect(Rect2(a1.position.x - 200.0, nivel, a1.size.x + 400.0, a1.end.y - nivel + 40.0), Color(0.16, 0.45, 0.62, 0.55))
		var top := PackedVector2Array()
		var x := a1.position.x - 200.0
		while x <= a1.end.x + 200.0:
			top.append(Vector2(x, nivel + sin(k * 6.0 + x * 0.02) * 6.0))
			x += 24.0
		ci.draw_polyline(top, Color(1, 1, 1, 0.85), 4.0, true)
	# coluna d'água: fachos de sol, escurecendo para baixo; peixes e contêineres afundando
	var a2t := a2.position.y
	for i in 4:
		var bx := a1.position.x + 200.0 + i * 460.0 + sin(k * 0.8 + i) * 40.0
		ci.draw_colored_polygon(PackedVector2Array([Vector2(bx, a1.end.y), Vector2(bx + 90.0, a1.end.y), Vector2(bx + 260.0, a2t), Vector2(bx + 120.0, a2t)]), Color(1, 1, 0.85, 0.07))
	for f in peixes:
		var p: Vector2 = f["p"]
		var sg := signf(float(f["v"]))
		ci.draw_colored_polygon(PackedVector2Array([p + Vector2(sg * 22, 0), p + Vector2(-sg * 8, -10), p + Vector2(-sg * 8, 10)]), Color("#f2a33a"))
		ci.draw_colored_polygon(PackedVector2Array([p + Vector2(-sg * 8, 0), p + Vector2(-sg * 22, -9), p + Vector2(-sg * 22, 9)]), Color("#d98a2a"))
	for c in conts:
		var tx: Texture2D = Data.tex("cargueiro/cont_%d" % int(c["cor"]))
		var some := 1.0 - clampf(((c["p"] as Vector2).y - a2t) / 220.0, 0.0, 1.0)   # some ao entrar na cúpula (vira peça lá embaixo)
		if some <= 0.0:
			continue
		ci.draw_set_transform(c["p"], float(c["rot"]), Vector2.ONE)
		if tx != null:
			ci.draw_texture_rect(tx, Rect2(-96, -32, 192, 64), false, Color(0.75, 0.85, 0.95, 0.85 * some))
		ci.draw_set_transform(Vector2.ZERO)

# ------------------------------------------------------------------ desenho (camada da frente da cena)
func _sirene(ci: CanvasItem, c: Vector2) -> void:
	var a := t * 9.0
	ci.draw_rect(Rect2(c - Vector2(12, 2), Vector2(24, 18)), Color("#3a3f4a"))
	ci.draw_circle(c, 13.0, C_SIRENE)
	for s in [-1.0, 1.0]:   # facho girando
		var d := Vector2.from_angle(a + (0.0 if s > 0.0 else PI))
		var pts := PackedVector2Array([c, c + d.rotated(0.25) * 150.0, c + d.rotated(-0.25) * 150.0])
		ci.draw_colored_polygon(pts, Color(1.0, 0.35, 0.3, 0.22))

func _rocha(ci: CanvasItem, u: float) -> void:
	# a rocha entra pela direita (visão de lado): sai de fora da tela e encosta no casco
	var mar := a1.position.y + 15.0 * 64.0
	var x0 := lerpf(a1.end.x + 520.0, a1.end.x - 30.0, u * u * (3.0 - 2.0 * u))
	var pts := PackedVector2Array([Vector2(x0, mar + 40.0), Vector2(x0 + 30.0, mar - 140.0), Vector2(x0 + 110.0, mar - 230.0),
		Vector2(x0 + 260.0, mar - 250.0), Vector2(x0 + 420.0, mar - 160.0), Vector2(x0 + 480.0, mar + 40.0)])
	ci.draw_colored_polygon(pts, C_ROCHA_D)
	var p2 := PackedVector2Array()
	for p in pts:
		p2.append(p + (Vector2(x0 + 240.0, mar) - p) * 0.08)
	ci.draw_colored_polygon(p2, C_ROCHA)
	for n in 6:   # cracas
		ci.draw_circle(Vector2(x0 + 60.0 + n * 62.0, mar - 60.0 - (n % 3) * 40.0), 5.0, Color("#d9d2c0"))
	ci.draw_arc(Vector2(x0 + 20.0, mar), 30.0, PI, TAU, 10, Color(1, 1, 1, 0.8), 4.0, true)   # espuma na base

func draw(ci: CanvasItem) -> void:
	if fase == "" or (fase == "fim" and bits.is_empty()):
		return
	if rota == "total":
		_draw_total(ci)
		_draw_bits(ci)
		return
	if fase == "aviso" or fase == "arrasto":   # sirenes no alto dos mastros e na torre da grua
		for x in [7.0 * 64.0 + 32.0, 21.0 * 64.0 + 32.0]:
			_sirene(ci, Vector2(a1.position.x + x, a1.position.y + 4.0 * 64.0 - 6.0))
		if fase == "aviso":   # setas da corrente no mar
			var mar := a1.position.y + 15.0 * 64.0 + 26.0
			for n in 3:
				var bx := a1.position.x + fposmod(t * 260.0 + n * 640.0, a1.size.x)
				var pts := PackedVector2Array([Vector2(bx, mar - 8), Vector2(bx + 120, mar - 8), Vector2(bx + 120, mar - 22), Vector2(bx + 160, mar), Vector2(bx + 120, mar + 22), Vector2(bx + 120, mar + 8), Vector2(bx, mar + 8)])
				ci.draw_colored_polygon(pts, Color(1, 1, 1, 0.75))
	if fase == "arrasto":
		_rocha(ci, clampf(k / ARRASTO_S, 0.0, 1.0))
	elif fase == "voo" or fase == "fim":
		_rocha(ci, 1.0)
		if estrela > 0.0:   # estrela de impacto
			var c := _contato() + Vector2(0, -70)
			var pts2 := PackedVector2Array()
			for n in 10:
				var rr := (110.0 if n % 2 == 0 else 46.0) * (0.7 + 0.5 * (1.0 - estrela))
				pts2.append(c + Vector2.from_angle(n * TAU / 10.0 - PI / 2.0) * rr)
			ci.draw_colored_polygon(pts2, Color(1.0, 0.85, 0.25, estrela))
		for v in voos:   # rastro tracejado de cada arco
			var rs: PackedVector2Array = v["rastro"]
			for n in range(0, rs.size() - 1, 2):
				ci.draw_line(rs[n], rs[n + 1], Color(1, 1, 1, 0.75 * float(n) / maxf(rs.size(), 1.0)), 5.0, true)
	_draw_bits(ci)

func _draw_bits(ci: CanvasItem) -> void:
	for b in bits:
		var w: float = 1.0 - float(b["t"]) / float(b["life"])
		match String(b["k"]):
			"bolha":
				ci.draw_arc(b["p"], float(b["r"]), 0.0, TAU, 12, Color(1, 1, 1, 0.7 * w), 2.0, true)
			"faisca":
				ci.draw_circle(b["p"], float(b["r"]), Color(1.0, 0.85, 0.4, w))
			"risco":
				ci.draw_line(b["p"], b["p"] - (b["v"] as Vector2).normalized() * float(b["r"]), Color(C_AGUA, 0.8 * w), 4.0, true)
			"lasca":
				ci.draw_rect(Rect2(b["p"] - Vector2(b["r"], b["r"] * 0.4) * 0.5, Vector2(b["r"], b["r"] * 0.4)), Color(0.55, 0.32, 0.22, w))
			_:
				ci.draw_circle(b["p"], float(b["r"]), Color(C_AGUA, w))
