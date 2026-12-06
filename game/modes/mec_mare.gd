extends RefCounted
## M4 MARÉ (Fase 2 · Destroços) — animação PROCEDURAL (manual docs/manuais/animacao.md, 5 batidas).
## A regra continua em mecanismos.gd (_mare: o topo da zona de água sobe até alta_px, quem fica abaixo está ALAGADO);
## aqui o nível ganha "peso" (passa do ponto e volta) e o mar ganha vida:
##   aviso   o mar ronca e INCHA: as ondas crescem, espuma estoura nas bases das rochas, linha da maré alta tracejada
##   sobe    a água sobe agitada (ondas grandes, crista de espuma), passa ~22 px da linha e volta (continuação)
##   chega   estoura nas rochas e na balsa: leque de espirro em cada borda + tremor + som
##   alta    ondulação calma; o que boia (bote, jangada) balança
##   desce   ao baixar, deixa as rochas MOLHADAS (faixa escura que seca) e as plataformas pingando
## Desenho: camadas de papel (corpo d'água + faixa clara + espuma), sem contorno.

const C_AGUA := Color(0.22, 0.66, 0.78, 0.55)
const C_CLARO := Color(0.75, 0.93, 0.98, 0.9)
const C_ESPUMA := Color("#f4fbf8")
const C_MOLHADO := Color(0.08, 0.16, 0.22, 0.28)

var mc
var main
var d: Dictionary
var t := 0.0
var fase_ant := "baixa"
var amp := 4.0              # altura das ondas da superfície (cresce no aviso e na subida)
var bits: Array = []
var molhado := 0.0          # 0..1: faixa molhada nas rochas depois que a água desce
var molhado_y := 0.0        # até onde a água chegou

func setup(m, dd: Dictionary) -> void:
	mc = m
	main = m.main
	d = dd

static func ease_back(x: float) -> float:   # passa do ponto (~8%) e volta
	x = clampf(x, 0.0, 1.0)
	var c1 := 1.9
	var c3 := c1 + 1.0
	return 1.0 + c3 * pow(x - 1.0, 3.0) + c1 * pow(x - 1.0, 2.0)

## Nível com "peso" para a fase "sobe" (u 0..1): sai devagar, sobe rápido, passa do ponto e assenta.
func nivel_sobe(baixa: float, alta: float, u: float) -> float:
	return lerpf(baixa, alta, ease_back(u))

func _bordas(o: Vector2) -> Array:
	var out := []
	for x in d.get("bordas_x", []):
		out.append(o.x + float(x))
	return out

func _gota(p: Vector2, v: Vector2, r: float, k := "gota", life := 0.8) -> void:
	if bits.size() < 150:
		bits.append({"p": p, "v": v, "t": 0.0, "life": life, "r": r, "k": k})

func _estouro(x: float, y: float, forca: float) -> void:
	for n in int(10 * forca):
		var a := randf_range(-PI * 0.95, -PI * 0.05)
		_gota(Vector2(x + randf_range(-16, 16), y), Vector2.from_angle(a) * randf_range(220, 620) * forca, randf_range(4, 9))
	for n in 3:
		_gota(Vector2(x + randf_range(-24, 24), y - 6), Vector2(randf_range(-50, 50), randf_range(-120, -40)), randf_range(12, 20), "espuma", 0.6)

func update(s: Dictionary, dt: float, o: Vector2, nivel: float) -> void:
	t += dt
	var fase := String(s.get("fase", "baixa"))
	var alvo_amp := 4.0
	match fase:
		"aviso":
			var k := fmod(float(s["t"]), float(d["ciclo_s"])) - (float(d["ciclo_s"]) - float(d["aviso_s"]) - 2.0 * float(d["sobe_s"]) - float(d["alta_s"]))
			var u := clampf(k / float(d["aviso_s"]), 0.0, 1.0)
			alvo_amp = 4.0 + 12.0 * u
			main.shake(0.4 + 1.6 * u * u)   # o mar ronca crescendo
			if randf() < 18.0 * dt * (0.3 + u):   # espuma estourando nas bases das rochas
				var bx: Array = _bordas(o)
				if not bx.is_empty():
					_estouro(float(bx[randi() % bx.size()]), nivel, 0.35 + 0.4 * u)
		"sobe":
			alvo_amp = 18.0
			if randf() < 30.0 * dt:
				for x in _bordas(o):
					if randf() < 0.3:
						_estouro(float(x), nivel, 0.5)
		"alta":
			alvo_amp = 6.0
			molhado = 1.0
			molhado_y = nivel
		"desce":
			alvo_amp = 9.0
			molhado = 1.0
			molhado_y = minf(molhado_y, nivel) if molhado_y > 0.0 else nivel
			_pinga(s, o, dt)
		_:
			molhado = maxf(molhado - dt / 5.0, 0.0)
			if molhado > 0.4:
				_pinga(s, o, dt)
	if fase == "alta" and fase_ant == "sobe":   # CHEGOU: estoura em todas as bordas
		for x in _bordas(o):
			_estouro(float(x), nivel, 1.2)
		main.shake(5.0)
		Audio.play("agua", 0.7, 0.0)
		Audio.play("explosao", 2.2, -12.0)
	if fase == "sobe" and fase_ant == "aviso":
		Audio.play("agua", 0.5, -2.0)
	fase_ant = fase
	amp = move_toward(amp, alvo_amp, 20.0 * dt)
	var i := bits.size() - 1
	while i >= 0:
		var b: Dictionary = bits[i]
		b["t"] += dt
		if String(b["k"]) == "espuma":
			b["v"] *= pow(0.05, dt)
		else:
			b["v"].y += 1400.0 * dt
		b["p"] += b["v"] * dt
		if b["t"] >= b["life"]:
			bits.remove_at(i)
		i -= 1

## As peças que ficaram embaixo d'água pingam quando a água desce.
func _pinga(s: Dictionary, o: Vector2, dt: float) -> void:
	var ct = main.demo.canteiro
	if ct == null or not is_instance_valid(ct) or randf() > 10.0 * dt:
		return
	var cand := []
	for p in ct.parts:
		if not p["fallen"] and int(p["etapa"]) == int(s.get("etapa", 3)) and (p["rect"] as Rect2).end.y >= molhado_y - 4.0:
			cand.append(p)
	if cand.is_empty():
		return
	var r: Rect2 = cand[randi() % cand.size()]["rect"]
	_gota(Vector2(randf_range(r.position.x + 8.0, r.end.x - 8.0), r.end.y + 4.0), Vector2(0, 30), 3.5, "gota", 0.6)

## Quanto a peça que boia sobe/desce a mais (balanço) no instante t.
func bob(idx: int) -> float:
	return sin(t * 2.2 + idx * 1.7) * minf(amp, 10.0) * 0.6

func _onda(x: float) -> float:
	return sin(t * 2.6 + x * 0.018) * amp * 0.6 + sin(t * 4.1 - x * 0.041) * amp * 0.4

func draw(ci: CanvasItem, s: Dictionary, o: Vector2, nivel: float, alta: float) -> void:
	var x0 := o.x
	var x1 := o.x + 30.0 * 64.0
	# rochas molhadas: faixa escura entre onde a água chegou e o nível atual (seca aos poucos)
	if molhado > 0.0 and molhado_y > 0.0 and nivel > molhado_y + 4.0:
		for i in range(0, _bordas(o).size() - 1, 2):
			var a := float(_bordas(o)[i])
			var b := float(_bordas(o)[i + 1])
			ci.draw_rect(Rect2(a + 6.0, molhado_y, b - a - 12.0, nivel - molhado_y), Color(C_MOLHADO, C_MOLHADO.a * molhado))
	# superfície viva: corpo ondulado por cima do retângulo da zona + faixa clara + espuma nas cristas
	var top := PackedVector2Array()
	var x := x0
	while x <= x1 + 0.1:
		top.append(Vector2(x, nivel + _onda(x)))
		x += 20.0
	var corpo := PackedVector2Array(top)
	corpo.append(Vector2(x1, nivel + amp + 14.0))
	corpo.append(Vector2(x0, nivel + amp + 14.0))
	if not Geometry2D.triangulate_polygon(corpo).is_empty():
		ci.draw_colored_polygon(corpo, C_AGUA)
	ci.draw_polyline(top, C_CLARO, 5.0, true)
	if amp > 7.0:   # cristas espumando
		for k in range(1, top.size() - 1):
			if top[k].y < top[k - 1].y and top[k].y < top[k + 1].y:
				ci.draw_circle(top[k] + Vector2(0, 2), 4.0 + amp * 0.35, C_ESPUMA)
	var fase := String(s.get("fase", ""))
	if fase == "aviso" or fase == "sobe":   # linha da maré alta: "a água vai chegar até aqui"
		var a2 := 0.6 + 0.4 * sin(t * 12.0)
		var xx := x0
		while xx < x1:
			ci.draw_line(Vector2(xx, alta), Vector2(xx + 26.0, alta), Color(1, 1, 1, a2), 5.0)
			xx += 44.0
		for cx in [o.x + 2.5 * 64.0, o.x + 27.5 * 64.0]:   # setas de água subindo nas pontas
			var bb := Vector2(cx, alta + 130.0 - fmod(t * 120.0, 60.0))
			ci.draw_colored_polygon(PackedVector2Array([bb + Vector2(0, -56), bb + Vector2(-28, -18), bb + Vector2(-11, -18), bb + Vector2(-11, 18), bb + Vector2(11, 18), bb + Vector2(11, -18), bb + Vector2(28, -18)]), Color(0.2, 0.75, 0.95, a2))
	for b in bits:
		var w: float = 1.0 - float(b["t"]) / float(b["life"])
		if String(b["k"]) == "espuma":
			ci.draw_circle(b["p"], float(b["r"]) * (0.6 + 0.4 * w), Color(C_ESPUMA, 0.85 * w))
		else:
			var v: Vector2 = b["v"]
			var st := clampf(v.length() / 900.0, 0.0, 0.9)
			ci.draw_set_transform(b["p"], v.angle(), Vector2(1.0 + st, 1.0 - st * 0.3))
			ci.draw_circle(Vector2.ZERO, float(b["r"]), Color(C_CLARO.r, C_CLARO.g, C_CLARO.b, 0.95 * w + 0.05))
			ci.draw_set_transform(Vector2.ZERO)
