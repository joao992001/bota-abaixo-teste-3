extends RefCounted
## M7 CÚPULA RACHA (Fase 2 · Atlântida) — animação PROCEDURAL (manual docs/manuais/animacao.md, 5 batidas).
## Regra em mecanismos.gd (_cupula / cupula_racha): cada marretada no vidro sobe a água 1 degrau; sem marretadas desce.
##   parado    racha em TEIA no vidro (ramos irregulares), brilho tremendo, jato caindo em ARCO (gravidade) que ondula
##             e espirra onde bate na água (anéis, gotas)
##   marretada clarão + CACOS de vidro voando + a teia CRESCE na hora (ramos novos correndo) + tremor + SURTO no jato
##             (engrossa demais e volta) — a água sobe com tranco e passa um pouco do ponto (ver nivel_mola)
##   desce     o jato afina e engasga (pulsos), menos espirro
## Desenho em camadas de papel: água (corpo + faixa clara + espuma), vidro (branco/azul claro), sem contorno.

const C_JATO := Color(0.62, 0.88, 0.97, 0.85)
const C_JATO_L := Color(0.9, 0.98, 1.0, 0.95)
const C_VIDRO := Color(0.88, 0.97, 1.0, 0.95)

var mc
var main
var d: Dictionary
var t := 0.0
var ramos: Array = []        # [{pts: PackedVector2Array (relativos), nivel: int}]
var cresce := 1.0            # 0..1 animação da teia crescendo depois da pancada
var surto := 0.0             # surto de pressão no jato (1 → 0)
var flash := 0.0
var bits: Array = []
var aneis: Array = []
var nivel_v := 0.0           # mola do nível (passa do ponto)
var nivel_x := 0.0
var deg_ant := 0
var iniciado := false
var meu_deg := 0            # tamanho desta racha (cada racha tem as próprias marretadas)

func setup(m, dd: Dictionary, semente := 7) -> void:
	mc = m
	main = m.main
	d = dd
	var rnd := RandomNumberGenerator.new()
	rnd.seed = semente
	for lv in int(d.get("max_degraus", 3)) + 1:   # ramos por nível de racha (o nível 0 já existe; cada marretada abre o próximo)
		var n := 5 if lv == 0 else 3
		for k in n:
			var a := rnd.randf_range(0.0, TAU)
			var comp := 22.0 + lv * 26.0 + rnd.randf_range(0.0, 20.0)
			var pts := PackedVector2Array([Vector2.ZERO])
			var p := Vector2.ZERO
			var seg := 4
			for j in seg:
				a += rnd.randf_range(-0.5, 0.5)
				p += Vector2.from_angle(a) * comp / seg
				pts.append(p)
			ramos.append({"pts": pts, "nivel": lv})
			if lv > 0 and rnd.randf() < 0.7:   # galhinho saindo do meio
				var q := pts[2]
				var b := a + rnd.randf_range(0.6, 1.2) * (1.0 if rnd.randf() < 0.5 else -1.0)
				ramos.append({"pts": PackedVector2Array([q, q + Vector2.from_angle(b) * comp * 0.4]), "nivel": lv})

func _bit(p: Vector2, v: Vector2, r: float, k: String, life: float) -> void:
	if bits.size() < 140:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": k, "a": randf_range(0, TAU), "va": randf_range(-16, 16)})

## Marretada no vidro (chamado por mecanismos.gd depois de cupula_racha).
func pancada(c: Vector2) -> void:
	cresce = 0.0
	surto = 1.0
	flash = 1.0
	main.shake(5.0)
	for n in 14:   # cacos de vidro
		_bit(c + Vector2(randf_range(-10, 10), randf_range(-10, 10)), Vector2.from_angle(randf_range(0, TAU)) * randf_range(160, 520) + Vector2(0, -80), randf_range(6, 12), "caco", randf_range(0.6, 1.0))
	Audio.play("agua", 1.4, -2.0)

## Nível com mola: a água sobe com tranco e passa ~1/4 de degrau antes de assentar.
func nivel_mola(alvo: float, dt: float) -> float:
	if not iniciado:
		nivel_x = alvo
		iniciado = true
	nivel_v += ((alvo - nivel_x) * 18.0 - nivel_v * 4.5) * dt
	nivel_v = clampf(nivel_v, -260.0, 260.0)
	nivel_x += nivel_v * dt
	return nivel_x

func _jato_pt(c: Vector2, u: float, nivel: float, forca: float) -> Vector2:
	# arco de gravidade: sai para a esquerda e cai; u = 0..1 do vidro até a água
	var queda := maxf(nivel - c.y, 1.0)
	var vx := -(60.0 + 40.0 * forca)
	var tt := sqrt(2.0 * queda / 1400.0) * u
	return c + Vector2(vx * tt + sin(t * 9.0 + u * 8.0) * 3.0 * u, 0.5 * 1400.0 * tt * tt)

func update(s: Dictionary, dt: float, c: Vector2, nivel: float, deg_proprio := -1) -> void:
	t += dt
	var deg := int(s.get("degraus", 0)) if deg_proprio < 0 else deg_proprio
	meu_deg = deg
	var fase := String(s.get("fase", ""))
	if fase == "aviso":   # a racha cede: o vidro range e treme, pinga mais, brilho pulsando
		main.shake(1.4)
		flash = maxf(flash, 0.35 + 0.35 * sin(t * 20.0))
		if randf() < 20.0 * dt:
			_bit(c + Vector2(randf_range(-40, 40), randf_range(-20, 30)), Vector2(randf_range(-40, 40), 60), 3.5, "gota", 1.0)
	elif fase == "enche":   # a racha estoura: torrente
		surto = maxf(surto, 1.0)
		if randf() < 10.0 * dt:
			_bit(c, Vector2.from_angle(randf_range(0, TAU)) * randf_range(160, 420), randf_range(6, 11), "caco", 0.8)
	elif fase == "alagado":
		surto = maxf(surto, 0.25)
	cresce = minf(cresce + dt / 0.28, 1.0)
	surto = maxf(surto - dt * 1.6, 0.0)
	flash = maxf(flash - dt * 4.0, 0.0)
	var forca := float(deg) + 1.0 + surto * 2.0
	var fim := _jato_pt(c, 1.0, nivel, forca)
	if randf() < (14.0 + 10.0 * forca) * dt:   # espirro onde o jato bate na água
		_bit(fim + Vector2(randf_range(-10, 10), 0), Vector2(randf_range(-200, 200), randf_range(-360, -120)) * (0.6 + 0.2 * forca), randf_range(3, 7), "gota", 0.6)
	if randf() < (1.5 + forca) * dt:
		aneis.append({"c": fim, "t": 0.0, "life": 0.9, "rx": 20.0 + 8.0 * forca})
	if randf() < 3.0 * dt:   # pingos soltos saindo da racha
		_bit(c + Vector2(randf_range(-30, 30), randf_range(-10, 20)), Vector2(randf_range(-30, 30), 40), 3.0, "gota", 1.2)
	if deg < deg_ant:   # desceu um degrau: o jato engasga
		surto = -0.6
	deg_ant = deg
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		b["v"].y += (900.0 if String(b["k"]) == "caco" else 1400.0) * dt
		b["p"] += b["v"] * dt
		b["a"] = float(b["a"]) + float(b["va"]) * dt
		if String(b["k"]) == "gota" and b["v"].y > 0.0 and b["p"].y > nivel + 4.0:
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

func draw(ci: CanvasItem, s: Dictionary, c: Vector2, nivel: float) -> void:
	var deg := meu_deg
	# vidro em volta da racha (brilho que treme) + clarão da pancada
	var br := 0.5 + 0.5 * sin(t * 7.0)
	ci.draw_circle(c, 34.0 + 14.0 * deg, Color(0.75, 0.95, 1.0, 0.12 + 0.1 * br))
	if flash > 0.0:
		ci.draw_circle(c, 40.0 + 60.0 * (1.0 - flash), Color(1, 1, 1, 0.7 * flash))
	# teia: ramos dos níveis já abertos; os do nível novo CORREM do centro para fora
	for rm in ramos:
		var lv := int(rm["nivel"])
		if lv > deg:
			continue
		var pts: PackedVector2Array = rm["pts"]
		var f := cresce if lv == deg and deg > 0 else 1.0
		var n := maxi(2, int(ceil(pts.size() * f)))
		var q := PackedVector2Array()
		for k in mini(n, pts.size()):
			q.append(c + pts[k])
		if q.size() >= 2:
			ci.draw_polyline(q, Color(0.35, 0.55, 0.65, 0.6), 5.0, true)
			ci.draw_polyline(q, C_VIDRO, 2.5, true)
	# jato em arco: corpo que engrossa com o degrau e com o surto (engasga quando desce)
	var forca := float(deg) + 1.0 + surto * 2.0
	var larg := clampf(5.0 + 5.0 * deg + 10.0 * surto, 2.0, 40.0)
	if surto < 0.0:
		larg *= 0.5 + 0.5 * absf(sin(t * 18.0))
	var esq := PackedVector2Array()
	var dir := PackedVector2Array()
	var nseg := 14
	for k in nseg + 1:
		var u := float(k) / nseg
		var p := _jato_pt(c + Vector2(0, 8), u, nivel, forca)
		var p2 := _jato_pt(c + Vector2(0, 8), minf(u + 0.02, 1.0), nivel, forca)
		var nrm := (p2 - p).orthogonal().normalized()
		var w := larg * (0.6 + 0.4 * u) * 0.5
		esq.append(p + nrm * w)
		dir.append(p - nrm * w)
	var poly := PackedVector2Array(esq)
	for k in range(dir.size() - 1, -1, -1):
		poly.append(dir[k])
	if not Geometry2D.triangulate_polygon(poly).is_empty():
		ci.draw_colored_polygon(poly, C_JATO)
	ci.draw_polyline(esq, C_JATO_L, 2.5, true)
	var fim := _jato_pt(c + Vector2(0, 8), 1.0, nivel, forca)
	ci.draw_circle(fim + Vector2(0, -2), 8.0 + larg * 0.4 + 2.0 * sin(t * 14.0), Color(1, 1, 1, 0.85))   # espuma no pé do jato
	for a in aneis:
		var w2 := float(a["t"]) / float(a["life"])
		ci.draw_set_transform(a["c"], 0.0, Vector2(1.0, 0.25))
		ci.draw_arc(Vector2.ZERO, float(a["rx"]) * (1.0 + 2.0 * w2), 0.0, TAU, 20, Color(1, 1, 1, 0.7 * (1.0 - w2)), 4.0, true)
		ci.draw_set_transform(Vector2.ZERO)
	for b in bits:
		var w3: float = 1.0 - float(b["t"]) / float(b["life"])
		if String(b["k"]) == "caco":
			var r := float(b["r"])
			ci.draw_set_transform(b["p"], float(b["a"]), Vector2.ONE)
			ci.draw_colored_polygon(PackedVector2Array([Vector2(-r, -r * 0.4), Vector2(r * 0.8, -r * 0.6), Vector2(r * 0.2, r * 0.7)]), Color(C_VIDRO.r, C_VIDRO.g, C_VIDRO.b, 0.9 * w3))
			ci.draw_set_transform(Vector2.ZERO)
		else:
			var v: Vector2 = b["v"]
			var st := clampf(v.length() / 900.0, 0.0, 0.9)
			ci.draw_set_transform(b["p"], v.angle(), Vector2(1.0 + st, 1.0 - st * 0.3))
			ci.draw_circle(Vector2.ZERO, float(b["r"]), C_JATO_L)
			ci.draw_set_transform(Vector2.ZERO)
