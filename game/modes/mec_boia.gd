extends RefCounted
## M5 CONTÊINER BOIANDO VIRA (Fase 2 · Destroços) — animação PROCEDURAL com molas (manual docs/manuais/animacao.md).
## A regra (quantos em cima, quanto tempo pesa, range, vira, volta) continua em mecanismos.gd (_boia); aqui o "peso":
##   boia    balança nas ondas; quem CAI em cima afunda ele (mola) e o peso inclina para o lado de quem está em cima
##   range   (antecipação) inclina acelerando para o lado pesado, tremendo; esse lado entra na água (bolhas, espuma
##           passando por cima da borda) e o outro sai pingando
##   vira    (ação + impacto) gira de cabeça para baixo com mola (passa do ponto e volta), TAPA na água: espirro, anel,
##           tremor — quem estava em cima é ARREMESSADO para o lado que afundou
##   virado  (assentamento) boia emborcado, meio afundado, soltando bolhas; no fim DESVIRA sozinho com um tchibum
## A colisão continua a da regra (reta, some quando virado); só o desenho gira.

const C_AGUA := Color(0.22, 0.62, 0.74, 0.55)
const C_ESPUMA := Color("#f4fbf8")
const C_GOTA := Color("#cfe9f4")
const C_FUNDO := Color("#3a3f4a")

var mc
var main
var d: Dictionary
var t := 0.0
var ang := 0.0
var vang := 0.0
var dy := 0.0
var vdy := 0.0
var n_ant := 0
var fase_ant := "boia"
var bate := false            # já deu o tapa na água nesta virada
var bits: Array = []
var aneis: Array = []

func setup(m, dd: Dictionary) -> void:
	mc = m
	main = m.main
	d = dd

func _gota(p: Vector2, v: Vector2, r: float, k := "gota", life := 0.8) -> void:
	if bits.size() < 120:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": k})

func _espirro(c: Vector2, forca: float, lado: float) -> void:
	for n in int(18 * forca):
		var a := randf_range(-PI * 0.95, -PI * 0.05)
		_gota(c + Vector2(randf_range(-50, 50), 0), Vector2.from_angle(a) * randf_range(200, 640) * forca + Vector2(lado * 80.0, 0), randf_range(4, 9))
	for n in 4:
		_gota(c + Vector2(randf_range(-60, 60), -6), Vector2(randf_range(-60, 60), randf_range(-120, -40)), randf_range(12, 20), "espuma", 0.6)
	aneis.append({"c": c, "t": 0.0, "life": 1.0, "rx": 60.0 * forca})

## Quem estava em cima na virada: arremessado para o lado que afundou (chamado por mecanismos.gd).
func arremessa(rb, lado: float) -> void:
	rb._apply_knock(int(lado), 300.0, 560.0, 0.3)
	rb.vis.hurt(0.5, int(lado))

func update(s: Dictionary, dt: float, r: Rect2, mar: float) -> void:
	t += dt
	var fase := String(s.get("fase", "boia"))
	var lado := float(s.get("lado", 1.0))
	var n := int(s.get("n", 0))
	# alvo do giro
	var alvo := 0.0
	var kk := 60.0      # rigidez da mola
	var cc := 9.0       # amortecimento
	match fase:
		"boia":
			alvo = clampf(float(s.get("peso_dx", 0.0)), -1.0, 1.0) * 0.07 * minf(n, 2) + sin(t * 1.3) * 0.025
			if n > n_ant:   # alguém caiu em cima: afunda (mola)
				vdy += 160.0
				_gota(Vector2(r.position.x - 4.0, mar), Vector2(-120, -200), 5)
				_gota(Vector2(r.end.x + 4.0, mar), Vector2(120, -200), 5)
		"range":
			var k := clampf(float(s.get("k", 0.0)), 0.0, 1.0)
			alvo = lado * 0.42 * k * k + sin(t * 38.0) * 0.025 * k
			kk = 120.0
			if randf() < 40.0 * dt:   # bolhas e espuma no lado que afunda
				var lx := r.get_center().x + lado * r.size.x * 0.5
				_gota(Vector2(lx + randf_range(-14, 14), mar + 6.0), Vector2(randf_range(-20, 20), -90), randf_range(4, 7), "bolha", 0.7)
				_gota(Vector2(lx, mar - 2.0), Vector2(lado * randf_range(20, 90), randf_range(-140, -40)), randf_range(3, 6))
			if randf() < 20.0 * dt:   # o lado que sobe sai pingando
				var hx := r.get_center().x - lado * r.size.x * 0.45
				_gota(Vector2(hx, r.end.y - 6.0), Vector2(0, 40), 3.5, "gota", 0.6)
		"virado":
			var vk := float(s.get("k", 0.0))
			var vs := float(d.get("virado_s", 4.0))
			if vk < vs - 0.6:
				alvo = lado * PI
				kk = 70.0
				cc = 6.0     # passa do ponto e volta (continuação)
				if randf() < 6.0 * dt:
					_gota(Vector2(r.get_center().x + randf_range(-50, 50), mar + 10.0), Vector2(randf_range(-15, 15), -80), randf_range(4, 8), "bolha", 1.0)
			else:
				alvo = 0.0   # desvira sozinho
				kk = 90.0
				cc = 10.0
	if fase == "virado" and fase_ant == "range":
		bate = false
		vang += lado * 6.0
		main.shake(6.0)
		Audio.play("agua", 1.0, 0.0)
	if fase == "virado" and not bate and absf(ang) > PI * 0.5:   # TAPA na água
		bate = true
		_espirro(Vector2(r.get_center().x + lado * 40.0, mar), 1.3, lado)
		main.shake(5.0)
		Audio.play("explosao", 1.8, -10.0)
	if fase == "boia" and fase_ant == "virado":   # voltou à tona
		_espirro(Vector2(r.get_center().x, mar), 0.6, 0.0)
		ang = 0.0
		vang = 0.0
	vang += ((alvo - ang) * kk - vang * cc) * dt
	ang += vang * dt
	var alvo_dy := sin(t * 1.6) * 3.0
	vdy += ((alvo_dy - dy) * 40.0 - vdy * 7.0) * dt
	dy += vdy * dt
	n_ant = n
	fase_ant = fase
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		match String(b["k"]):
			"espuma":
				b["v"] *= pow(0.05, dt)
			"bolha":
				b["v"].x = sin(t * 8.0 + i) * 20.0
			_:
				b["v"].y += 1400.0 * dt
		b["p"] += b["v"] * dt
		if String(b["k"]) == "gota" and b["p"].y > mar + 6.0 and b["v"].y > 0.0:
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

func draw(ci: CanvasItem, s: Dictionary, r: Rect2, mar: float, tex: Texture2D) -> void:
	var emb := clampf(absf(ang) / PI, 0.0, 1.0)
	var c := r.get_center() + Vector2(0, dy - 46.0 * emb * emb)   # emborcado: boia com o fundo para cima aparecendo
	ci.draw_set_transform(c, ang, Vector2.ONE)
	var rl := Rect2(-r.size / 2.0, r.size)
	ci.draw_rect(Rect2(rl.position + Vector2(4, 6), rl.size), Color(0.1, 0.06, 0.05, 0.22))
	if tex != null:
		ci.draw_texture_rect(tex, rl, false)
	else:
		ci.draw_rect(rl, Color("#3f7fd0"))
	if absf(ang) > PI * 0.5:   # emborcado: aparece o fundo do contêiner (chapa escura com longarinas)
		ci.draw_rect(Rect2(rl.position.x, rl.end.y - 12.0, rl.size.x, 12.0), C_FUNDO)
		for k in 4:
			ci.draw_rect(Rect2(rl.position.x + 12.0 + k * (rl.size.x - 30.0) / 3.0, rl.end.y - 16.0, 8.0, 16.0), C_FUNDO.darkened(0.3))
	ci.draw_set_transform(Vector2.ZERO)
	# a água por cima da parte afundada (tinge) + linha d'água com espuma batendo no casco
	var x0 := r.position.x - 40.0
	var x1 := r.end.x + 40.0
	var top := PackedVector2Array()
	var x := x0
	while x <= x1 + 0.1:
		top.append(Vector2(x, mar + sin(t * 3.0 + x * 0.05) * 3.0))
		x += 12.0
	var band := PackedVector2Array(top)
	band.append(Vector2(x1, mar + 90.0))
	band.append(Vector2(x0, mar + 90.0))
	if not Geometry2D.triangulate_polygon(band).is_empty():
		ci.draw_colored_polygon(band, C_AGUA)
	ci.draw_polyline(top, Color(1, 1, 1, 0.8), 3.0, true)
	for k in 2:   # espuma nas bordas onde o casco corta a água
		var ex := r.position.x if k == 0 else r.end.x
		ci.draw_circle(Vector2(ex, mar + 2.0), 6.0 + 2.0 * sin(t * 9.0 + k), C_ESPUMA)
	for a in aneis:
		var w := float(a["t"]) / float(a["life"])
		ci.draw_set_transform(a["c"], 0.0, Vector2(1.0, 0.22))
		ci.draw_arc(Vector2.ZERO, float(a["rx"]) * (1.0 + 2.0 * w), 0.0, TAU, 24, Color(1, 1, 1, 0.75 * (1.0 - w)), 5.0, true)
		ci.draw_set_transform(Vector2.ZERO)
	for b in bits:
		var w2: float = 1.0 - float(b["t"]) / float(b["life"])
		match String(b["k"]):
			"espuma":
				ci.draw_circle(b["p"], float(b["r"]) * (0.6 + 0.4 * w2), Color(C_ESPUMA, 0.85 * w2))
			"bolha":
				ci.draw_arc(b["p"], float(b["r"]), 0.0, TAU, 10, Color(1, 1, 1, 0.75 * w2), 2.0, true)
			_:
				var v: Vector2 = b["v"]
				var st := clampf(v.length() / 900.0, 0.0, 0.9)
				ci.draw_set_transform(b["p"], v.angle(), Vector2(1.0 + st, 1.0 - st * 0.3))
				ci.draw_circle(Vector2.ZERO, float(b["r"]), C_GOTA)
				ci.draw_set_transform(Vector2.ZERO)
