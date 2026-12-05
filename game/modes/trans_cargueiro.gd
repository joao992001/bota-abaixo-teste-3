extends RefCounted
## TRANSIÇÕES do Cargueiro Perdido — v2 (A61, storyboard APROVADO art/out/fase2/transicoes_v2.png).
## Usado por etapas.gd quando o mapa é o Cargueiro; desenho na camada da frente da cena (cena_cargueiro._draw_front).
## MODERADA → Destroços:
##   aviso    TEMPESTADE: céu escurece, chuva, ondas, relâmpagos ao longe, o navio joga (tremor)
##   raio     um raio cai no MEIO do navio: fenda vertical que abre, as peças caem, todos pulam de susto
##   clarão   tela BRANCA (~0,3 s), só as silhuetas
##   escuro   preto (~0,7 s), trovão e ondas — aqui eles vão para os pontos de pouso na ilha e a câmera muda
##   volta    a luz volta (~0,6 s) já nos Destroços; o controle volta na hora
## TOTAL → Atlântida:
##   aviso    ALGO SE MEXE: bolhas enormes, sombra gigante sob o navio, pontas de tentáculo saindo d'água
##   kraken   (KRAKEN_S) os tentáculos sobem e ENROLAM o navio, o olho aparece; o navio é PUXADO para baixo (mar sobe)
##            e todos ficam presos no lugar, sacudindo
##   queda    (física de etapas.gd) caem GIRANDO devagar pelo mar, soltando bolhas; o navio afunda atrás, enrolado
##   chegada  pousam em Atlântida; um tentáculo recolhe na escuridão

const RAIO_S := 0.55
const CLARAO_S := 0.3
const ESCURO_S := 0.7
const VOLTA_S := 0.6
const KRAKEN_S := 1.6
const RECOLHE_S := 1.4
const KR := Color("#b0436a")
const KR_D := Color("#7a2a4a")
const KR_L := Color("#f2b6c6")
const C_AGUA := Color(0.85, 0.96, 1.0, 0.85)

var et
var main
var rota := ""
var fase := ""
var k := 0.0
var t := 0.0
var a1 := Rect2()
var a2 := Rect2()
var presos: Array = []      # {r, p0, alvo}
var bits: Array = []
var conts: Array = []
var flash := 0.0            # relâmpago ao longe (tempestade)
var nome_ilha := ""

func iniciar(etapas, tipo: String) -> void:
	et = etapas
	main = etapas.main
	rota = tipo
	fase = "aviso"
	k = 0.0
	a1 = main.level.etapa_rect(et.etapa)
	a2 = main.level.etapa_rect(et.destino)
	main.demo.banner = "TEMPESTADE!" if rota == "moderada" else "ALGO SE MEXE NO MAR..."
	main.demo.banner_t = float(et.cfg["aviso_s"])

func _bit(p: Vector2, v: Vector2, r: float, kd: String, life: float) -> void:
	if bits.size() < 160:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": kd})

func _mar() -> float:
	return a1.position.y + 15.0 * 64.0

## Pontos de pouso na ilha: chão firme (tile sólido com 2 livres em cima), espalhados.
func alvos(n: int) -> Array:
	var lv = main.level
	var out := []
	var fr := [0.12, 0.45, 0.6, 0.86, 0.3, 0.72]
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

## etapas._desaba chama: começa a parte forte (raio na moderada; Kraken na total). Todos ficam presos sem controle.
func comecar(vivos: Array) -> void:
	presos.clear()
	for r in vivos:
		r.spell_lock = true
		r.hanging = false
		r.invuln = maxf(r.invuln, 3.0)
		presos.append({"r": r, "p0": r.position, "alvo": r.position})
	k = 0.0
	if rota == "moderada":
		fase = "raio"
		main.shake(22.0)
		Audio.play("explosao", 0.4, 4.0)
		Audio.play("terremoto", 0.7, 2.0)
		main.demo.banner = "O NAVIO PARTIU!"
		main.demo.banner_t = 1.2
		for v in presos:   # pulo de susto
			v["r"].velocity = Vector2(0, -520)
		var cx := a1.get_center().x
		for n in 30:
			_bit(Vector2(cx + randf_range(-30, 30), a1.position.y + randf_range(3, 13) * 64.0), Vector2(randf_range(-420, 420), randf_range(-520, -120)), randf_range(4, 9), "faisca", 0.6)
	else:
		fase = "kraken"
		main.demo.banner = "KRAKEN!"
		main.demo.banner_t = KRAKEN_S
		Audio.play("terremoto", 0.5, 3.0)
		Audio.play("agua", 0.4, 2.0)
		conts.clear()
		for i in 5:
			conts.append({"p": Vector2(a1.position.x + randf_range(0.15, 0.85) * a1.size.x, a1.end.y + randf_range(-160, 160)), "v": Vector2(randf_range(-30, 30), randf_range(80, 140)),
				"rot": randf_range(-0.4, 0.4), "spin": randf_range(-0.5, 0.5), "cor": i % 7})

## Segurando os robôs (raio/kraken): etapas não roda a física da queda.
func segura() -> bool:
	return fase in ["raio", "clarao", "escuro", "kraken"]

## Avança; devolve "" ou "fim" (acabou: etapas solta). Chamado em qualquer estado de etapas.
func update(dt: float) -> String:
	t += dt
	k += dt
	_bits(dt)
	if rota == "moderada":
		return _upd_moderada(dt)
	return _upd_total(dt)

func _bits(dt: float) -> void:
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		if not String(b["k"]) in ["chuva", "bolha"]:
			b["v"].y += 1400.0 * dt
		b["p"] += b["v"] * dt
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1

# ------------------------------------------------------------------ MODERADA
func _upd_moderada(dt: float) -> String:
	var vista: Rect2 = main.view_rect()
	if fase in ["aviso", "raio"]:   # chuva caindo na tela inteira
		for n in int(90.0 * dt) + 1:
			_bit(Vector2(randf_range(vista.position.x - 100.0, vista.end.x), vista.position.y - 20.0), Vector2(-260, 1500), randf_range(26, 40), "chuva", 0.9)
	match fase:
		"aviso":
			flash = maxf(flash - dt * 4.0, 0.0)
			if randf() < 0.9 * dt:   # relâmpago ao longe
				flash = 0.6
				Audio.play("explosao", 0.3, -14.0)
		"raio":
			flash = maxf(1.0 - k / RAIO_S, 0.0)
			for v in presos:
				if v["r"].alive:
					v["r"].vis.cena_pose = "cai"
			if k >= RAIO_S:
				fase = "clarao"
				k = 0.0
				Audio.play("explosao", 0.35, 6.0)
		"clarao":
			if k >= CLARAO_S:
				fase = "escuro"
				k = 0.0
				_vai_para_ilha()
		"escuro":
			for v in presos:   # ninguém se mexe no escuro
				var r = v["r"]
				if r.alive:
					r.position = v["alvo"]
					r.velocity = Vector2.ZERO
			if k >= ESCURO_S:
				fase = "volta"
				k = 0.0
				main.cam_lock = []
				main.demo.banner = nome_ilha
				main.demo.banner_t = 2.0
				for v in presos:
					if v["r"].alive:
						et._pousou(v["r"])
		"volta":
			if k >= VOLTA_S:
				fase = "fim"
				return "fim"
	return ""

## No escuro: cada um vai para um ponto da ilha, a cena passa a ser a dos Destroços e a câmera já está lá.
func _vai_para_ilha() -> void:
	var al := alvos(presos.size())
	for i in presos.size():
		var v: Dictionary = presos[i]
		var r = v["r"]
		v["alvo"] = al[i] - Vector2(0, 4)
		if r.alive:
			r.position = v["alvo"]
			r.velocity = Vector2.ZERO
			r.own_vx = 0.0
			r.vis.cena_pose = ""
			r.reset_physics_interpolation()
	et._chega()
	for v in presos:   # ninguém age no escuro: o controle volta com a luz (_pousou)
		if v["r"].alive:
			v["r"].spell_lock = true
	nome_ilha = main.demo.banner
	main.demo.banner_t = 0.0   # o nome aparece quando a luz volta
	var z: float = minf(1.0, minf(1920.0 / a2.size.x, 1024.0 / a2.size.y))
	main.cam_lock = [z, a2.get_center()]
	bits.clear()
	Audio.play("terremoto", 0.4, -4.0)

# ------------------------------------------------------------------ TOTAL (Kraken)
func _upd_total(dt: float) -> String:
	match fase:
		"aviso":
			if randf() < 16.0 * dt:   # bolhas enormes subindo
				_bit(Vector2(randf_range(a1.position.x + 100.0, a1.end.x - 100.0), _mar() + 20.0), Vector2(randf_range(-20, 20), -randf_range(60, 120)), randf_range(10, 22), "bolha", 0.8)
			main.shake(1.0 + 2.0 * clampf(k / 2.0, 0.0, 1.0))
		"kraken":
			var u := clampf(k / KRAKEN_S, 0.0, 1.0)
			main.shake(3.0 + 6.0 * u)
			var desce := 160.0 * u * u   # o navio (e quem está nele) é puxado para baixo
			for v in presos:
				var r = v["r"]
				if r.alive:
					r.position = v["p0"] + Vector2(sin(t * 30.0 + r.pid) * 4.0, desce)
					r.velocity = Vector2.ZERO
					r.vis.cena_pose = "cai"
					r.reset_physics_interpolation()
			if randf() < 40.0 * dt:
				_bit(Vector2(randf_range(a1.position.x, a1.end.x), _mar() - 180.0 * u), Vector2(randf_range(-200, 200), randf_range(-400, -120)), randf_range(5, 9), "gota", 0.7)
			if k >= KRAKEN_S:
				fase = "queda"
				k = 0.0
				main.demo.banner = "AFUNDANDO..."
				main.demo.banner_t = 1.4
				Audio.play("agua", 0.5, 2.0)
				for v in presos:
					if v["r"].alive:
						v["r"].velocity = Vector2(randf_range(-60, 60), 80)
		"queda":
			for v in presos:   # caem girando, soltando bolhas
				var r = v["r"]
				if not r.alive:
					continue
				if r.has_meta("pousou_cena") or et.state == "etapa":
					_zera_giro(r)
					continue
				var ang: float = t * (2.4 + 0.4 * float(r.pid)) * (1.0 if int(r.pid) % 2 == 0 else -1.0)
				r.vis.rotation = ang
				r.vis.position = Vector2(0, -36) - Vector2(0, -36).rotated(ang)
				if randf() < 12.0 * dt:
					_bit(r.position + Vector2(randf_range(-14, 14), -50), Vector2(randf_range(-20, 20), -randf_range(80, 150)), randf_range(4, 8), "bolha", 1.2)
			for c in conts:
				c["p"] += c["v"] * dt
				c["rot"] = float(c["rot"]) + float(c["spin"]) * dt
			if et.state == "etapa":
				fase = "recolhe"
				k = 0.0
		"recolhe":
			for v in presos:
				if v["r"].alive:
					_zera_giro(v["r"])
			if k >= RECOLHE_S:
				fase = "fim"
				return "fim"
	return ""

func _zera_giro(r) -> void:
	r.vis.rotation = 0.0
	r.vis.position = Vector2.ZERO

# ------------------------------------------------------------------ desenho
func _tentaculo(ci: CanvasItem, pts: PackedVector2Array, w0: float, w1: float, al := 1.0) -> void:
	var n := pts.size()
	if n < 2 or al <= 0.01:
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
	ci.draw_colored_polygon(poly, Color(KR_D, al))
	var claro := PackedVector2Array(esq)
	for i in range(n - 1, -1, -1):
		claro.append(esq[i].lerp(dir[i], 0.55))
	if not Geometry2D.triangulate_polygon(claro).is_empty():
		ci.draw_colored_polygon(claro, Color(KR, al))
	for i in range(1, n - 1, 2):   # ventosas
		ci.draw_circle(dir[i].lerp(esq[i], 0.18), maxf(lerpf(w0, w1, float(i) / (n - 1)) * 0.14, 2.5), Color(KR_L, al))

## Tentáculo que sobe do mar e enrola: curva base→meio→ponta; u = 0..1 do crescimento.
func _tent_curva(base: Vector2, meio: Vector2, ponta: Vector2, enrola: float, u: float, ondula: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var n := 14
	for i in n + 1:
		var s := float(i) / n * u
		var p := base.lerp(meio, s).lerp(meio.lerp(ponta, s), s)
		p += Vector2(sin(t * 3.0 + s * 6.0) * ondula * s, 0)
		if s > 0.75:   # a ponta enrola
			var e := (s - 0.75) / 0.25 * enrola
			p += Vector2(cos(e * 5.0) * 30.0 * e, -sin(e * 5.0) * 30.0 * e)
		pts.append(p)
	return pts

func _olho(ci: CanvasItem, c: Vector2, s: float) -> void:
	ci.draw_set_transform(c, 0.0, Vector2(1.0, 0.7))
	ci.draw_circle(Vector2.ZERO, 52.0 * s, KR_D)
	ci.draw_circle(Vector2.ZERO, 40.0 * s, Color("#f2c84b"))
	ci.draw_set_transform(c, 0.0, Vector2.ONE)
	ci.draw_rect(Rect2(Vector2(-6, -24) * s, Vector2(12, 48) * s), Color("#2a1a2e"))
	ci.draw_circle(Vector2(-14, -10) * s, 6.0 * s, Color.WHITE)
	ci.draw_set_transform(Vector2.ZERO)

func _raio(ci: CanvasItem, x: float, y0: float, y1: float, w: float, a: float) -> void:
	var pts := PackedVector2Array([Vector2(x, y0)])
	var y := y0
	var i := 0
	while y < y1:
		y += 50.0
		i += 1
		pts.append(Vector2(x + (36.0 if i % 2 == 0 else -30.0) + sin(i * 2.3) * 14.0, minf(y, y1)))
	ci.draw_polyline(pts, Color(1.0, 0.9, 0.5, 0.35 * a), w + 22.0, true)
	ci.draw_polyline(pts, Color(1.0, 1.0, 0.9, a), w, true)

func draw(ci: CanvasItem) -> void:
	if fase == "" or fase == "fim":
		return
	var v: Rect2 = main.view_rect().grow(80)
	if fase in ["clarao", "escuro", "volta"]:   # a câmera troca de cena no meio: o véu cobre as duas
		v = v.merge(a1).merge(a2).grow(1200)
	if rota == "moderada":
		_draw_moderada(ci, v)
	else:
		_draw_total(ci, v)
	if fase in ["clarao", "escuro"]:
		return
	for b in bits:
		var w: float = 1.0 - float(b["t"]) / float(b["life"])
		match String(b["k"]):
			"chuva":
				ci.draw_line(b["p"], b["p"] - (b["v"] as Vector2).normalized() * float(b["r"]), Color(0.82, 0.88, 1.0, 0.55), 3.0, true)
			"bolha":
				ci.draw_arc(b["p"], float(b["r"]), 0.0, TAU, 14, Color(1, 1, 1, 0.75 * w), 2.5, true)
			"faisca":
				ci.draw_circle(b["p"], float(b["r"]), Color(1.0, 0.9, 0.45, w))
			_:
				ci.draw_circle(b["p"], float(b["r"]), Color(C_AGUA, w))

func _draw_moderada(ci: CanvasItem, v: Rect2) -> void:
	match fase:
		"aviso":
			var u := clampf(k / 1.2, 0.0, 1.0)
			ci.draw_rect(v, Color(0.08, 0.06, 0.18, 0.45 * u))   # céu da tempestade
			if flash > 0.0:
				ci.draw_rect(v, Color(1, 1, 1, 0.35 * flash))
				_raio(ci, a1.position.x + 300.0 + fposmod(t * 997.0, a1.size.x - 600.0), v.position.y, a1.position.y + 5.0 * 64.0, 4.0, flash)
			_ondao(ci, 14.0 + 10.0 * u)
		"raio":
			ci.draw_rect(v, Color(0.08, 0.06, 0.18, 0.45))
			var cx := a1.get_center().x
			var w := 20.0 + 220.0 * clampf(k / RAIO_S, 0.0, 1.0)
			ci.draw_colored_polygon(PackedVector2Array([Vector2(cx - w * 0.4, a1.position.y + 2.0 * 64.0), Vector2(cx + w * 0.4, a1.position.y + 2.0 * 64.0),
				Vector2(cx + w * 0.6, a1.end.y + 60.0), Vector2(cx - w * 0.6, a1.end.y + 60.0)]), Color(0.04, 0.06, 0.12, 0.9))   # o navio partindo
			_raio(ci, cx, v.position.y, a1.end.y, 9.0, 1.0)
			if flash > 0.5:
				ci.draw_rect(v, Color(1, 1, 1, (flash - 0.5) * 1.2))
			_ondao(ci, 26.0)
		"clarao":
			ci.draw_rect(v, Color(1.0, 0.99, 0.94, 0.92))
		"escuro":
			ci.draw_rect(v, Color(0.02, 0.02, 0.05, 1.0))
		"volta":
			ci.draw_rect(v, Color(0.02, 0.02, 0.05, 1.0 - clampf(k / VOLTA_S, 0.0, 1.0)))

func _ondao(ci: CanvasItem, amp: float) -> void:
	var y := _mar() - 10.0
	var pts := PackedVector2Array()
	var x := a1.position.x - 200.0
	while x <= a1.end.x + 200.0:
		pts.append(Vector2(x, y - absf(sin(t * 1.6 + x * 0.006)) * amp * 3.0))
		x += 30.0
	var poly := PackedVector2Array(pts)
	poly.append(Vector2(a1.end.x + 200.0, y + 120.0))
	poly.append(Vector2(a1.position.x - 200.0, y + 120.0))
	if not Geometry2D.triangulate_polygon(poly).is_empty():
		ci.draw_colored_polygon(poly, Color(0.12, 0.3, 0.45, 0.85))
	ci.draw_polyline(pts, Color(0.9, 0.97, 1.0, 0.9), 4.0, true)

func _draw_total(ci: CanvasItem, v: Rect2) -> void:
	var mar := _mar()
	match fase:
		"aviso":
			var u := clampf(k / 2.0, 0.0, 1.0)
			ci.draw_set_transform(Vector2(a1.get_center().x, mar + 40.0), 0.0, Vector2(1.0, 0.22))
			ci.draw_circle(Vector2.ZERO, 900.0 * (0.5 + 0.5 * u), Color(0.03, 0.1, 0.16, 0.45 * u))   # sombra gigante
			ci.draw_set_transform(Vector2.ZERO)
			for i in 2:   # pontas de tentáculo espiando
				var bx := a1.position.x + (260.0 if i == 0 else a1.size.x - 260.0)
				var sg := 1.0 if i == 0 else -1.0
				_tentaculo(ci, _tent_curva(Vector2(bx, mar + 60.0), Vector2(bx + sg * 40.0, mar - 80.0), Vector2(bx + sg * 90.0, mar - 60.0), 0.6, 0.6 * u, 10.0), 46.0, 12.0)
		"kraken", "queda":
			var u := clampf(k / KRAKEN_S, 0.0, 1.0) if fase == "kraken" else 1.0
			var desce := 160.0 * u * u
			if fase == "queda":   # o navio afunda atrás deles, enrolado, mais devagar que eles
				desce = 160.0 + 260.0 * k
			var al := 1.0 - clampf((k - 0.6) / 0.9, 0.0, 1.0) if fase == "queda" else 1.0   # navio e Kraken somem no fundo escuro
			var nivel := lerpf(mar, a1.position.y + 2.0 * 64.0, u)   # o mar sobe por cima do navio (só no navio)
			ci.draw_rect(Rect2(a1.position.x - 300.0, nivel, a1.size.x + 600.0, a1.end.y - nivel + 40.0), Color(0.12, 0.38, 0.55, 0.55))
			ci.draw_line(Vector2(a1.position.x - 300.0, nivel), Vector2(a1.end.x + 300.0, nivel), Color(1, 1, 1, 0.8), 4.0)
			if fase == "queda" and al > 0.0:   # casco afundando (silhueta) e contêineres afundando junto
				var c := Vector2(a1.get_center().x + 120.0, a1.position.y + 11.0 * 64.0 + desce)
				ci.draw_set_transform(c, -0.25, Vector2.ONE)
				ci.draw_rect(Rect2(-520, -90, 1040, 180), Color(0.42, 0.2, 0.16, 0.85 * al))
				ci.draw_rect(Rect2(-520, -90, 1040, 30), Color(0.35, 0.37, 0.42, 0.85 * al))
				ci.draw_set_transform(Vector2.ZERO)
				for cc in conts:
					var tx: Texture2D = Data.tex("cargueiro/cont_%d" % int(cc["cor"]))
					var some := 1.0 - clampf(((cc["p"] as Vector2).y - a2.position.y) / 220.0, 0.0, 1.0)
					if tx != null and some > 0.0:
						ci.draw_set_transform(cc["p"], float(cc["rot"]), Vector2.ONE)
						ci.draw_texture_rect(tx, Rect2(-96, -32, 192, 64), false, Color(0.75, 0.85, 0.95, 0.85 * some))
						ci.draw_set_transform(Vector2.ZERO)
			var bases := [a1.position.x + 120.0, a1.position.x + 760.0, a1.end.x - 760.0, a1.end.x - 120.0]
			for i in bases.size():   # tentáculos enrolando o navio (sobem do mar até o convés)
				var bx: float = bases[i]
				var sg := 1.0 if i % 2 == 0 else -1.0
				var base := Vector2(bx, mar + 160.0 + desce)
				var meio := Vector2(bx - sg * 120.0, a1.position.y + 6.0 * 64.0 + desce)
				var ponta := Vector2(bx + sg * 180.0, a1.position.y + 9.0 * 64.0 + desce)
				_tentaculo(ci, _tent_curva(base, meio, ponta, 1.0, clampf(u * 1.4 - i * 0.08, 0.0, 1.0), 14.0), 70.0, 16.0, al)
			if fase == "kraken":
				_olho(ci, Vector2(a1.get_center().x + 420.0, mar + 40.0 + desce * 0.5), 0.6 + 0.6 * u)
		"recolhe":   # um tentáculo some na escuridão, no alto da cúpula
			var u2 := 1.0 - clampf(k / RECOLHE_S, 0.0, 1.0)
			var b := Vector2(a2.end.x + 60.0, a2.position.y - 40.0)
			_tentaculo(ci, _tent_curva(b, b + Vector2(-140, 120), b + Vector2(-60, 260), 0.8, u2, 8.0), 40.0, 10.0)
