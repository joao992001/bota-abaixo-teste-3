extends RefCounted
## M12 KRAKEN (Fase 2 · Atlântida) — prancha APROVADA art/out/fase2/perigo_kraken.png (2026-11-29).
## Regra + desenho procedural (manual docs/manuais/animacao.md, 5 batidas).
##   ronda     (sempre, sem dano) 1–2 tentáculos saem pelas bordas e pelo vão do fundo, balançam e voltam
##   aviso     (aviso_s) a cada ~ciclo_s escolhe a LAJE com mais gente; um tentáculo sobe pela borda mais perto e se
##             ergue bem alto sobre ela; SOMBRA VERMELHA na laje (antecipação)
##   chicotada desce ACELERANDO e bate deitado na laje inteira: estrela, tremor, poeira, laje racha; quem está nela leva
##             o golpe (mec_kraken) e é jogado para os lados
##   assenta   fica deitado um instante e recolhe para a borda
##   revide    marretada no tentáculo (no aviso ou deitado): fica vermelho, RECUA e o Kraken some por foge_s
const T := 64.0
const KR := Color("#b0436a")
const KR_D := Color("#7a2a4a")
const KR_L := Color("#f2b6c6")
const BATE_S := 0.16
const DEITA_S := 0.55
const RECOLHE_S := 0.7

var mc
var main
var inst: Dictionary
var d: Dictionary
var t := 0.0
var fase := "ronda"       # ronda · aviso · bate · deitado · recolhe · recua
var k := 0.0
var espera := 0.0
var foge := 0.0
var peca = null            # laje-alvo (parte do canteiro)
var lado := 1.0            # +1: o tentáculo vem da ESQUERDA (vai para +x)
var base := Vector2.ZERO
var vermelho := 0.0
var idle: Array = []       # tentáculos da ronda {base, dir, t, dur, larg}
var bits: Array = []

func setup(m, i: Dictionary) -> void:
	mc = m
	main = m.main
	inst = i
	d = i["d"]
	espera = float(d.get("primeiro_s", 8.0))

func _area() -> Rect2:
	return main.level.etapa_rect(int(inst["etapa"]))

# ------------------------------------------------------------------ alvo
func _lajes() -> Array:
	var out := []
	var ct = main.demo.canteiro
	if ct == null or not is_instance_valid(ct):
		return out
	for p in ct.parts:
		if p["kind"] == "prancha" and not p["fallen"] and int(p["etapa"]) == int(inst["etapa"]) and not p.get("oculta", false):
			out.append(p)
	return out

func _em_cima(p) -> Array:
	var r: Rect2 = p["rect"]
	var out := []
	for rb in mc._robots():
		var rr: Rect2 = rb.rect()
		if absf(rr.end.y - r.position.y) < 16.0 and rr.end.x > r.position.x and rr.position.x < r.end.x:
			out.append(rb)
	return out

func _escolhe() -> bool:
	var ls := _lajes()
	if ls.is_empty():
		return false
	var melhor = null
	var n := 0
	for p in ls:
		var c := _em_cima(p).size()
		if c > n:
			n = c
			melhor = p
	if melhor == null:   # ninguém em laje: a mais perto de um jogador vivo
		var rs: Array = mc._robots()
		if rs.is_empty():
			return false
		var alvo: Vector2 = rs[main.rng.randi() % rs.size()].position
		var dmin := INF
		for p in ls:
			var dd: float = (p["rect"] as Rect2).get_center().distance_to(alvo)
			if dd < dmin:
				dmin = dd
				melhor = p
	peca = melhor
	var r: Rect2 = peca["rect"]
	var a := _area()
	lado = 1.0 if r.get_center().x - a.position.x < a.end.x - r.get_center().x else -1.0
	base = Vector2(a.position.x - 40.0 if lado > 0.0 else a.end.x + 40.0, minf(r.position.y + 300.0, a.end.y + 40.0))
	return true

## Retângulo de perigo (sombra) para os renascimentos e a leitura.
func zona() -> Rect2:
	if peca == null or not fase in ["aviso", "bate"]:
		return Rect2()
	var r: Rect2 = peca["rect"]
	return Rect2(r.position.x, r.position.y - 140.0, r.size.x, 160.0)

# ------------------------------------------------------------------ pose do tentáculo de ataque (4 pontos de Bézier)
func _pose_alto() -> Array:
	var r: Rect2 = peca["rect"]
	var cx := r.get_center().x
	var topo := _area().position.y + 90.0   # nunca sai da tela (laje alta: ergue menos)
	var alt := clampf(r.position.y - topo, 160.0, 480.0)
	return [base, Vector2(base.x + lado * 80.0, r.position.y - alt * 0.66), Vector2(cx - lado * 60.0, r.position.y - alt), Vector2(cx + lado * 40.0, r.position.y - alt * 0.83)]

func _pose_bate() -> Array:
	var r: Rect2 = peca["rect"]
	var x0 := r.position.x if lado > 0.0 else r.end.x
	var x1 := r.end.x if lado > 0.0 else r.position.x
	return [base, Vector2(base.x + lado * 60.0, r.position.y - 30.0), Vector2(lerpf(x0, x1, 0.45), r.position.y - 14.0), Vector2(x1 + lado * 10.0, r.position.y - 12.0)]

func _bez(ps: Array, u: float) -> Vector2:
	var a: Vector2 = ps[0]
	var b: Vector2 = ps[1]
	var c: Vector2 = ps[2]
	var e: Vector2 = ps[3]
	var v := 1.0 - u
	return a * v * v * v + b * 3.0 * v * v * u + c * 3.0 * v * u * u + e * u * u * u

func _pontos() -> PackedVector2Array:
	var pts := PackedVector2Array()
	if peca == null:
		return pts
	var ps: Array
	var cresce := 1.0
	match fase:
		"aviso":
			var w := clampf(k / (float(d["aviso_s"]) * 0.6), 0.0, 1.0)
			cresce = 1.0 - pow(1.0 - w, 3.0)
			ps = _pose_alto()
			ps[3] = ps[3] + Vector2(sin(t * 9.0) * 14.0, sin(t * 7.0) * 10.0)   # a ponta treme, carregando
		"bate":
			var w2 := clampf(k / BATE_S, 0.0, 1.0)
			var e := w2 * w2   # acelera (cai)
			var pa := _pose_alto()
			var pb := _pose_bate()
			ps = []
			for i in 4:
				ps.append((pa[i] as Vector2).lerp(pb[i], e))
		"deitado":
			ps = _pose_bate()
		"recolhe", "recua":
			ps = _pose_bate()
			var dur := RECOLHE_S if fase == "recolhe" else 0.45
			cresce = 1.0 - clampf(k / dur, 0.0, 1.0)
		_:
			return pts
	var n := 18
	for i in n + 1:
		pts.append(_bez(ps, float(i) / n * cresce))
	return pts

# ------------------------------------------------------------------ regra
func update(dt: float) -> void:
	t += dt
	k += dt
	vermelho = maxf(vermelho - dt * 1.5, 0.0)
	_ronda(dt)
	_bits(dt)
	if foge > 0.0:
		foge -= dt
	match fase:
		"ronda":
			if foge > 0.0:
				return
			espera -= dt
			if espera <= 0.0 and _escolhe():
				fase = "aviso"
				k = 0.0
				Audio.play("gancho", 0.35, 0.0)   # rangido grave
				Audio.play("agua", 0.6, -6.0)
		"aviso":
			if peca == null or peca["fallen"]:
				_volta()
			elif k >= float(d["aviso_s"]):
				fase = "bate"
				k = 0.0
		"bate":
			if k >= BATE_S:
				_impacto()
				fase = "deitado"
				k = 0.0
		"deitado":
			if k >= DEITA_S:
				fase = "recolhe"
				k = 0.0
		"recolhe":
			if k >= RECOLHE_S:
				_volta()
		"recua":
			if k >= 0.45:
				_volta()

func _volta() -> void:
	fase = "ronda"
	k = 0.0
	peca = null
	espera = float(d["ciclo_s"]) * main.rng.randf_range(0.8, 1.2)

func _impacto() -> void:
	var r: Rect2 = peca["rect"]
	main.shake(12.0)
	Audio.play("caixote_pancada", 0.5, 2.0)
	Audio.play("explosao", 1.3, -6.0)
	for x in range(int(r.position.x), int(r.end.x), 56):
		main.dust(Vector2(x + 28.0, r.position.y - 4.0), 1.1)
	for n in 10:
		bits.append({"p": Vector2(randf_range(r.position.x, r.end.x), r.position.y - 6.0), "v": Vector2(randf_range(-300, 300), randf_range(-420, -140)),
			"t": 0.0, "life": 0.7, "r": randf_range(5, 10), "k": "lasca"})
	bits.append({"p": Vector2(r.get_center().x, r.position.y - 30.0), "v": Vector2.ZERO, "t": 0.0, "life": 0.35, "r": 90.0, "k": "estrela"})
	var faixa := Rect2(r.position.x - 10.0, r.position.y - 96.0, r.size.x + 20.0, 104.0)
	for rb in mc._robots():
		if not rb.rect().intersects(faixa):
			continue
		var dir := int(signf(rb.position.x - r.get_center().x))
		if dir == 0:
			dir = int(lado)
		if rb.take_hit(dir, "mec_kraken", -1):
			rb.hitstop = 0.09
			rb.vis.hurt(0.8, dir)
			rb._apply_knock(dir, float(d.get("empurra_x", 460.0)), float(d.get("empurra_y", 520.0)), 0.3)   # jogado para os lados
	var ct = main.demo.canteiro
	if ct != null and is_instance_valid(ct):
		ct.damage(peca, int(d.get("dano_peca", 1)), Vector2(r.get_center().x, r.position.y), "perigo")

## Marretada: acerta se pegar perto de algum ponto do tentáculo (aviso ou deitado).
func marretada(hit: Rect2) -> bool:
	if not fase in ["aviso", "deitado", "bate"]:
		return false
	var g := hit.grow(30.0)
	for p in _pontos():
		if g.has_point(p):
			fase = "recua"
			k = 0.0
			vermelho = 1.0
			foge = float(d.get("foge_s", 12.0))
			main.float_text(hit.get_center() + Vector2(0, -60), "RECUOU!", Color("#ff7aa8"))
			main.spark(hit.get_center(), 8)
			Audio.play("bonk", 0.7, 0.0)
			return true
	return false

# ------------------------------------------------------------------ ronda (clima)
func _ronda(dt: float) -> void:
	var a := _area()
	var max_n := 0 if foge > 0.0 else 2
	if idle.size() < max_n and main.rng.randf() < 0.6 * dt:
		var spots := [[a.position.x - 30.0, a.position.y + main.rng.randf_range(5.0, 12.0) * T, 1.0],
			[a.end.x + 30.0, a.position.y + main.rng.randf_range(5.0, 12.0) * T, -1.0],
			[a.position.x + main.rng.randf_range(8.0, 11.0) * T, a.end.y + 30.0, 0.0],
			[a.position.x + main.rng.randf_range(19.0, 23.0) * T, a.end.y + 30.0, 0.0]]
		var s: Array = spots[main.rng.randi() % spots.size()]
		idle.append({"base": Vector2(float(s[0]), float(s[1])), "dir": float(s[2]), "t": 0.0, "dur": main.rng.randf_range(3.0, 5.0), "larg": main.rng.randf_range(34.0, 48.0)})
	var i := idle.size() - 1
	while i >= 0:
		idle[i]["t"] = float(idle[i]["t"]) + dt
		if float(idle[i]["t"]) >= float(idle[i]["dur"]) or (foge > 0.0 and float(idle[i]["t"]) < float(idle[i]["dur"]) - 0.6):
			if foge > 0.0:
				idle[i]["t"] = maxf(float(idle[i]["t"]), float(idle[i]["dur"]) - 0.6)
			if float(idle[i]["t"]) >= float(idle[i]["dur"]):
				idle.remove_at(i)
		i -= 1

func _bits(dt: float) -> void:
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		if String(b["k"]) == "lasca":
			b["v"].y += 1400.0 * dt
		b["p"] += b["v"] * dt
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1

# ------------------------------------------------------------------ desenho
func _tentaculo(ci: CanvasItem, pts: PackedVector2Array, w0: float, w1: float, tinta := 0.0) -> void:
	var n := pts.size()
	if n < 2:
		return
	var esq := PackedVector2Array()
	var dir := PackedVector2Array()
	for i in n:
		var a := pts[maxi(i - 1, 0)]
		var b := pts[mini(i + 1, n - 1)]
		var nrm := (b - a).orthogonal().normalized()
		var w := lerpf(w0, w1, float(i) / (n - 1)) * 0.5
		esq.append(pts[i] + nrm * w)
		dir.append(pts[i] - nrm * w)
	var poly := PackedVector2Array(esq)
	for i in range(n - 1, -1, -1):
		poly.append(dir[i])
	if Geometry2D.triangulate_polygon(poly).is_empty():
		return
	var cd := KR_D.lerp(Color("#c82a2a"), tinta)
	var cc := KR.lerp(Color("#ff5a4a"), tinta)
	ci.draw_colored_polygon(poly, cd)
	var claro := PackedVector2Array(esq)
	for i in range(n - 1, -1, -1):
		claro.append(esq[i].lerp(dir[i], 0.55))
	if not Geometry2D.triangulate_polygon(claro).is_empty():
		ci.draw_colored_polygon(claro, cc)
	for i in range(1, n - 1, 2):
		ci.draw_circle(dir[i].lerp(esq[i], 0.18), maxf(lerpf(w0, w1, float(i) / (n - 1)) * 0.14, 2.5), KR_L)

func _idle_pts(e: Dictionary) -> PackedVector2Array:
	var tt := float(e["t"])
	var dur := float(e["dur"])
	var sai := clampf(tt / 0.8, 0.0, 1.0) * clampf((dur - tt) / 0.8, 0.0, 1.0)
	sai = sai * sai * (3.0 - 2.0 * sai)
	var b: Vector2 = e["base"]
	var dx := float(e["dir"])
	var comp := 260.0 * sai
	var pts := PackedVector2Array()
	for i in 13:
		var s := float(i) / 12.0
		var ond := sin(t * 2.2 + s * 5.0 + b.x * 0.01) * 26.0 * s
		var p: Vector2
		if dx == 0.0:   # sai do vão do fundo, para cima
			p = b + Vector2(ond, -comp * s)
		else:           # sai da borda, para dentro e para cima
			p = b + Vector2(dx * comp * s * 0.8, -comp * s * 0.6 + ond)
		if s > 0.7:     # a ponta enrola
			var e2 := (s - 0.7) / 0.3
			p += Vector2(cos(e2 * 4.0 + t) * 18.0 * e2, -sin(e2 * 4.0 + t) * 18.0 * e2)
		pts.append(p)
	return pts

func draw(ci: CanvasItem) -> void:
	for e in idle:
		_tentaculo(ci, _idle_pts(e), float(e["larg"]), 10.0)
	if peca != null and fase in ["aviso", "bate"]:   # SOMBRA VERMELHA na laje que vai apanhar
		var r: Rect2 = peca["rect"]
		var a := 0.45 + 0.35 * sin(t * 18.0) if fase == "aviso" else 0.8
		ci.draw_rect(Rect2(r.position.x, r.position.y - 8.0, r.size.x, 14.0), Color(0.83, 0.13, 0.21, a))
		var w := clampf(k / float(d["aviso_s"]), 0.0, 1.0) if fase == "aviso" else 1.0
		ci.draw_set_transform(Vector2(r.get_center().x, r.position.y - 2.0), 0.0, Vector2(1.0, 0.18))
		ci.draw_circle(Vector2.ZERO, r.size.x * 0.5 * (0.4 + 0.6 * w), Color(0.1, 0.02, 0.08, 0.35))
		ci.draw_set_transform(Vector2.ZERO)
	var pts := _pontos()
	if pts.size() >= 2:
		_tentaculo(ci, pts, 72.0, 18.0, vermelho)
	for b in bits:
		var w2: float = 1.0 - float(b["t"]) / float(b["life"])
		if String(b["k"]) == "estrela":
			var c: Vector2 = b["p"]
			var est := PackedVector2Array()
			for n in 10:
				est.append(c + Vector2.from_angle(n * TAU / 10.0 - PI / 2.0) * float(b["r"]) * (1.0 if n % 2 == 0 else 0.42) * (0.7 + 0.3 * w2))
			ci.draw_colored_polygon(est, Color(1.0, 0.85, 0.25, w2))
		else:
			ci.draw_rect(Rect2(b["p"] - Vector2(b["r"], b["r"] * 0.45) * 0.5, Vector2(b["r"], b["r"] * 0.45)), Color(0.94, 0.9, 0.82, w2))
