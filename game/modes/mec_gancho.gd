extends RefCounted
## M2 GANCHO BALANÇA (Fase 2 · Alto-Mar) — pêndulo FÍSICO + animação procedural (manual docs/manuais/animacao.md).
##   aviso   (aviso_s)  a grua range e PUXA o contêiner para trás (antecipação lenta, tremendo, cabo esticado);
##                      o arco tracejado mostra por onde ele vai varrer
##   balança            solto lá de trás: pêndulo de verdade (θ'' = −ω²·sen θ − c·θ'), acelera na descida e desacelera
##                      nas pontas; o cabo VERGA contra a aceleração e o contêiner inclina atrasado (ação secundária)
##   pancada            acerta quem está no caminho: hitstop no robô e no contêiner, faíscas, tremor, robô arremessado
##   assenta            o balanço amortece até parar e volta a ser plataforma (um último balancinho)
## A plataforma de colisão continua reta (pisar em cima é justo); só o DESENHO inclina, e pouco.

const INK := Color("#2a2a35")
const ACO := Color("#8a909c")
const ACO_L := Color("#d9dce4")

var mc
var main
var d: Dictionary

func setup(m, dd: Dictionary) -> void:
	mc = m
	main = m.main
	d = dd

func w0() -> float:
	return TAU / float(d["periodo_s"])

func amp() -> float:
	return float(d["amplitude"])

static func _ease_io(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x * (3.0 - 2.0 * x)

## Aviso: puxa para trás (lado oposto ao balanço) até ~85% da amplitude, devagar e tremendo.
func puxa(s: Dictionary, aviso_k: float, t: float) -> void:
	var alvo := -float(s["dir"]) * amp() * 0.85
	var e := _ease_io(aviso_k / 0.85)   # chega lá atrás e SEGURA um instante antes de soltar
	var ang0 := float(s["ang"])
	s["ang"] = alvo * e + sin(t * 34.0) * 0.012 * aviso_k
	s["om"] = (float(s["ang"]) - ang0) / maxf(main.get_physics_process_delta_time(), 0.001)
	s["alfa"] = 0.0

## Balanço: integra o pêndulo; devolve true quando assentou.
func balanca(s: Dictionary, dt: float) -> bool:
	if float(s.get("congela", 0.0)) > 0.0:   # hitstop do contêiner na pancada
		s["congela"] = float(s["congela"]) - dt
		return false
	var bt := float(s["bt"]) + dt
	s["bt"] = bt
	var dur := float(d["balanco_s"])
	var c := 2.0 * log(12.0) / dur            # amortece ~1/12 da amplitude em balanco_s
	if bt > dur:
		c *= 3.0                                 # termina de assentar rápido
	var ang := float(s["ang"])
	var om := float(s["om"])
	var w := w0()
	var alfa := -w * w * sin(ang) - c * om
	om += alfa * dt
	ang += om * dt
	s["alfa"] = alfa
	s["om"] = om
	s["ang"] = ang
	return bt > dur and absf(ang) < 0.01 and absf(om) < 0.08

## Marretada: invertido o sentido (balançando) ou empurrão para longe de quem bateu (parado/aviso).
func marretada(s: Dictionary, lado: float) -> void:
	if String(s["fase"]) == "balanca":
		var om := -float(s["om"])
		if absf(om) < amp() * w0() * 0.35:
			om = signf(om if om != 0.0 else lado) * amp() * w0() * 0.45
		s["om"] = om
	else:
		s["om"] = lado * amp() * w0() * 0.8
		s["dir"] = lado

## Pancada no robô (chamado por mecanismos.gd depois do take_hit).
func pancada(s: Dictionary, rb, ponto: Vector2, dir: int) -> void:
	rb.hitstop = 0.09
	rb.vis.hurt(0.8, dir)
	s["congela"] = 0.05
	main.shake(6.0)
	main.spark(ponto, 8)
	main.dust(ponto + Vector2(0, 20), 1.0)
	Audio.play("caixote_pancada", 1.1, -2.0)

# ------------------------------------------------------------------ desenho
## Cabo de aço que VERGA: curva de Bézier com a barriga contra a aceleração (o cabo atrasa).
func cabo(ci: CanvasItem, a: Vector2, b: Vector2, verga: float) -> void:
	var meio := (a + b) * 0.5
	var perp := (b - a).orthogonal().normalized()
	var ctrl := meio + perp * verga
	var pts := PackedVector2Array()
	for i in 13:
		var u := float(i) / 12.0
		pts.append(a.lerp(ctrl, u).lerp(ctrl.lerp(b, u), u))
	ci.draw_polyline(pts, INK, 8.0, true)
	ci.draw_polyline(pts, ACO, 4.0, true)
	for i in range(0, 12, 2):
		ci.draw_line(pts[i], pts[i + 1], ACO_L, 1.5, true)

func draw(ci: CanvasItem, s: Dictionary, g: Dictionary, r: Rect2, ctx: Texture2D, t: float) -> void:
	var pv: Vector2 = g["pivo"]
	var L: float = g["L"]
	var th := float(s.get("ang", 0.0))
	var om := float(s.get("om", 0.0))
	var alfa := float(s.get("alfa", 0.0))
	var fase := String(s["fase"])
	if fase == "aviso":   # ARCO TRACEJADO: por onde o contêiner vai varrer (do lado puxado até o outro)
		var a := amp()
		var n := 18
		for k in n:
			if k % 2 == 1:
				continue
			var a0 := -a + 2.0 * a * k / n
			var rr := L + float(g["h"]) * 0.5
			ci.draw_circle(pv + Vector2(sin(a0), cos(a0)) * rr, 7.0, Color(0.83, 0.13, 0.21, 0.5 + 0.5 * float(k % 4 == 0)))
	var topo := Vector2(r.get_center().x, r.position.y)
	var mt := topo - Vector2(sin(th), cos(th)) * 96.0   # topo do moitão
	var verga := clampf(alfa * 2.2, -38.0, 38.0) if fase == "balanca" else 0.0
	cabo(ci, pv, mt, verga)
	var mx: Texture2D = Data.tex("cargueiro/moitao")
	if mx != null:   # moitão + gancho (sprite 100×110, topo em (56,4)), gira com o cabo
		ci.draw_set_transform(mt, -th, Vector2(0.8, 0.8))
		ci.draw_texture_rect(mx, Rect2(Vector2(-56, -4), Vector2(100, 110)), false)
		ci.draw_set_transform(Vector2.ZERO)
	var olho := mt + Vector2(sin(th), cos(th)) * 72.0
	# o contêiner inclina um pouco, atrasado em relação ao cabo (ação secundária); a colisão continua reta
	var incl := clampf(-0.28 * th + 0.05 * om, -0.22, 0.22)
	var piv := topo
	var q0 := piv + (r.position + Vector2(8, 0) - piv).rotated(incl)
	var q1 := piv + (Vector2(r.end.x - 8.0, r.position.y) - piv).rotated(incl)
	ci.draw_line(olho, q0, INK, 4.0, true)   # lingas do gancho às quinas
	ci.draw_line(olho, q1, INK, 4.0, true)
	if fase == "aviso":   # a roldana range: estalos vermelhos no pivô
		for k in 3:
			var a2 := -0.6 + k * 0.6 + sin(t * 20.0) * 0.1
			ci.draw_line(pv + Vector2.from_angle(a2 - PI / 2.0) * 14.0, pv + Vector2.from_angle(a2 - PI / 2.0) * 28.0, Color("#d42035"), 4.0, true)
	ci.draw_set_transform(piv, incl, Vector2.ONE)
	var rl := Rect2(r.position - piv, r.size)
	ci.draw_rect(Rect2(rl.position + Vector2(4, 6), rl.size), Color(0.12, 0.06, 0.05, 0.25))   # sombra de papel
	if ctx != null:
		ci.draw_texture_rect(ctx, rl, false)
	else:
		ci.draw_rect(rl, Color("#8a63d2"))
	ci.draw_set_transform(Vector2.ZERO)
	if fase == "balanca" and absf(om) > 1.2:   # traços de velocidade atrás, mais longos quanto mais rápido
		var sg := signf(om)
		var comp := clampf(absf(om) * 14.0, 10.0, 48.0)
		for k in 3:
			var x := (r.position.x - 14.0 - k * 12.0) if sg > 0.0 else (r.end.x + 14.0 + k * 12.0)
			var y := r.position.y + 12.0 + k * 16.0
			ci.draw_line(Vector2(x, y), Vector2(x - sg * comp, y), Color(1, 1, 1, 0.65), 4.0, true)
