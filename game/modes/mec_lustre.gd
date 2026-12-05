extends RefCounted
## M8 LUSTRE (Fase 2 · Atlântida) — animação PROCEDURAL (manual docs/manuais/animacao.md, 5 batidas).
## A peça do lustre (prancha `peca`, é plataforma) passa a ser desenhada aqui; a regra continua em mecanismos.gd (_lustre).
##   preso     balança de leve na corrente presa à armação da cúpula; lâmpadas tremeluzem; brilha quando alguém chega perto
##   estala    (aviso) elos ESTOURAM um a um (faíscas), o lustre dá trancos para baixo, inclina, as lâmpadas piscam;
##             sombra vermelha onde vai cair
##   cai       a corrente CHICOTEIA solta no alto; o lustre cai acelerando, gira um pouco, rastro de luz das lâmpadas
##   impacto   achata, ESTOURA em cacos de vidro e pedaços dourados, clarão das lâmpadas, tremor; quem estava embaixo leva
##   caiu      cacos assentam; o resto da corrente balança pendurado na armação
const T := 64.0
const OURO := Color("#e8bc4a")
const OURO_D := Color("#b58a2a")
const LUZ := Color("#fff6c8")
const VIDRO := Color(0.88, 0.97, 1.0, 0.95)

var mc
var main
var d: Dictionary
var t := 0.0
var ancora := Vector2.ZERO
var ang := 0.0              # inclinação do lustre
var vang := 0.0
var tranco := 0.0           # descida em trancos no aviso
var elos_partidos := 0
var chicote := 0.0          # 0..1 a corrente solta recolhendo
var fase_ant := "preso"
var flash := 0.0
var bits: Array = []

func setup(m, dd: Dictionary, a: Vector2) -> void:
	mc = m
	main = m.main
	d = dd
	ancora = a

func _bit(p: Vector2, v: Vector2, r: float, kd: String, life: float, c := VIDRO) -> void:
	if bits.size() < 140:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": kd, "c": c, "a": randf_range(0, TAU), "va": randf_range(-14, 14)})

## Impacto (chamado por mecanismos.gd): estoura em cacos e pedaços dourados.
func impacto(c: Vector2, larg: float) -> void:
	flash = 1.0
	for n in 26:
		_bit(c + Vector2(randf_range(-larg * 0.5, larg * 0.5), -10), Vector2(randf_range(-420, 420), randf_range(-560, -160)), randf_range(6, 12), "caco", randf_range(0.6, 1.0))
	for n in 8:
		_bit(c + Vector2(randf_range(-larg * 0.4, larg * 0.4), -6), Vector2(randf_range(-300, 300), randf_range(-420, -160)), randf_range(10, 18), "ouro", 1.0, OURO)
	for n in 5:
		_bit(c + Vector2(-larg * 0.4 + n * larg * 0.2, -20), Vector2.ZERO, 40.0, "brilho", 0.35, LUZ)

func update(s: Dictionary, dt: float, r: Rect2) -> void:
	t += dt
	flash = maxf(flash - dt * 3.0, 0.0)
	var fase := String(s.get("fase", "preso"))
	match fase:
		"preso":
			vang += (-ang * 18.0 - vang * 1.2 + sin(t * 1.3) * 0.08) * dt
		"estala":
			var k := float(s.get("k", 0.0))
			var av := float(d["aviso_s"])
			var alvo_elos := int(k / av * 4.0) + 1
			if alvo_elos > elos_partidos:   # um elo estoura: tranco para baixo, faísca, inclina
				elos_partidos = alvo_elos
				tranco += 10.0
				vang += (0.35 if elos_partidos % 2 == 0 else -0.35)
				main.shake(2.5)
				var pe := _ponto_corrente(r, 0.35 + 0.15 * elos_partidos)
				for n in 6:
					_bit(pe, Vector2(randf_range(-220, 220), randf_range(-260, -40)), randf_range(2, 4), "faisca", 0.4, LUZ)
				Audio.play("chave", 1.2 + 0.1 * elos_partidos, -4.0)
			vang += (-ang * 30.0 - vang * 2.0) * dt
		"cai":
			chicote = minf(chicote + dt * 2.2, 1.0)
			vang += (0.6 - vang) * dt   # gira um pouco caindo
			if randf() < 30.0 * dt:   # rastro de luz das lâmpadas
				_bit(r.get_center() + Vector2(randf_range(-r.size.x * 0.4, r.size.x * 0.4), -8), Vector2(0, -30), 6.0, "rastro", 0.3, LUZ)
		"caiu":
			chicote = 1.0
	ang += vang * dt
	fase_ant = fase
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		if not String(b["k"]) in ["brilho", "rastro"]:
			b["v"].y += 1500.0 * dt
		b["p"] += b["v"] * dt
		b["a"] = float(b["a"]) + float(b["va"]) * dt
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1

func _topo(r: Rect2) -> Vector2:
	return Vector2(r.get_center().x, r.position.y - 26.0)   # gancho do lustre (acima do aro)

func _ponto_corrente(r: Rect2, u: float) -> Vector2:
	return ancora.lerp(_topo(r) + Vector2(0, tranco), u)

func _corrente(ci: CanvasItem, a: Vector2, b: Vector2, partida_em := -1.0) -> void:
	var n := maxi(int(a.distance_to(b) / 16.0), 2)
	for i in n:
		var u0 := float(i) / n
		var u1 := float(i + 1) / n
		if partida_em >= 0.0 and absf(u0 - partida_em) < 0.04:
			continue   # elo estourado
		ci.draw_line(a.lerp(b, u0), a.lerp(b, u1), OURO_D if i % 2 == 0 else OURO, 6.0 if i % 2 == 0 else 4.0, true)

func draw(ci: CanvasItem, s: Dictionary, r: Rect2) -> void:
	var fase := String(s.get("fase", "preso"))
	# corrente
	if fase == "preso" or fase == "estala":
		var b := _topo(r) + Vector2(0, tranco)
		_corrente(ci, ancora, b)
		if fase == "estala":
			for n in elos_partidos:   # elos rachados (brilho branco)
				ci.draw_circle(_ponto_corrente(r, 0.35 + 0.15 * (n + 1)), 6.0, Color(1, 1, 1, 0.8))
	else:   # o pedaço que ficou na armação, chicoteando e balançando
		var comp := lerpf(120.0, 70.0, chicote)
		var ponta := ancora + Vector2(sin(t * 4.0) * 30.0 * (1.0 - chicote * 0.5), comp)
		_corrente(ci, ancora, ponta)
	if fase == "caiu":
		_draw_bits(ci)
		return
	# o lustre (aro dourado + cúpula de arame + 5 lâmpadas)
	var c := r.get_center() + Vector2(0, tranco if fase == "estala" else 0.0)
	var w := r.size.x
	ci.draw_set_transform(c, ang * 0.25, Vector2.ONE)
	var pisca := 1.0 if fase == "preso" else (0.4 + 0.6 * float(sin(t * 40.0) > 0.0))
	for k in 5:   # halo das lâmpadas
		var lx := -w * 0.4 + k * w * 0.2
		ci.draw_circle(Vector2(lx, -22), 22.0, Color(LUZ.r, LUZ.g, LUZ.b, 0.22 * pisca))
	var arco := PackedVector2Array()
	for k in 13:
		var u := float(k) / 12.0
		arco.append(Vector2(lerpf(-w * 0.46, w * 0.46, u), 8.0 + sin(u * PI) * 56.0))
	ci.draw_polyline(arco, OURO_D, 10.0, true)
	ci.draw_polyline(arco, OURO, 5.0, true)
	ci.draw_line(Vector2(-w * 0.2, 8), Vector2(0, -24), OURO_D, 4.0, true)   # hastes até o gancho
	ci.draw_line(Vector2(w * 0.2, 8), Vector2(0, -24), OURO_D, 4.0, true)
	ci.draw_rect(Rect2(-w * 0.5, -6, w, 18), OURO_D)   # aro (é onde se pisa)
	ci.draw_rect(Rect2(-w * 0.5, -6, w, 7), OURO)
	for k in 5:
		var lx := -w * 0.4 + k * w * 0.2
		ci.draw_circle(Vector2(lx, -14), 9.0, Color(1, 0.98, 0.85, 0.5 + 0.5 * pisca))
	ci.draw_set_transform(Vector2.ZERO)
	_draw_bits(ci)

func _draw_bits(ci: CanvasItem) -> void:
	if flash > 0.0:
		for b in bits:
			if String(b["k"]) == "brilho":
				ci.draw_circle(b["p"], 60.0 * flash, Color(LUZ.r, LUZ.g, LUZ.b, 0.6 * flash))
	for b in bits:
		var w: float = 1.0 - float(b["t"]) / float(b["life"])
		var cc: Color = b["c"]
		match String(b["k"]):
			"faisca":
				ci.draw_circle(b["p"], float(b["r"]), Color(1.0, 0.92, 0.5, w))
			"rastro":
				ci.draw_circle(b["p"], float(b["r"]) * w, Color(cc.r, cc.g, cc.b, 0.6 * w))
			"caco":
				var rr := float(b["r"])
				ci.draw_set_transform(b["p"], float(b["a"]), Vector2.ONE)
				ci.draw_colored_polygon(PackedVector2Array([Vector2(-rr, -rr * 0.4), Vector2(rr * 0.8, -rr * 0.6), Vector2(rr * 0.2, rr * 0.7)]), Color(cc.r, cc.g, cc.b, 0.9 * w))
				ci.draw_set_transform(Vector2.ZERO)
			"ouro":
				ci.draw_set_transform(b["p"], float(b["a"]), Vector2.ONE)
				ci.draw_rect(Rect2(-float(b["r"]) * 0.5, -3, float(b["r"]), 6), Color(cc.r, cc.g, cc.b, w))
				ci.draw_set_transform(Vector2.ZERO)
