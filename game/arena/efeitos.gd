class_name ArenaEfeitos
extends Node2D
## Textos e efeitos dos golpes na arena (etapa 4): estrela do acerto na cor de quem bateu, faísca do choque,
## poeira da onda do Pilão e textos curtos ("recarregando", "quica!", o dano). Tudo dura poucos ticks.

const INK := Color("#2a1a2e")
const CREME := Color("#fffaf0")
var itens: Array = []        # {tipo, p, t, dur, ...}

func passo() -> void:
	for it in itens:
		it["t"] += 1
		if it.get("acaba", false) and not it.has("t_fim"):     # a faixa do Bando: some em 8 ticks depois do fim
			it["t_fim"] = it["t"]
			it["dur"] = it["t"] + 8
	itens = itens.filter(func(it): return it["t"] < it["dur"])
	queue_redraw()

func texto(p: Vector2, txt: String, cor: Color, chave := "") -> void:
	if chave != "":            # um texto por chave (o % de cada alvo): o novo substitui o anterior
		itens = itens.filter(func(it): return it.get("chave", "") != chave)
	itens.append({"tipo": "texto", "p": p, "t": 0, "dur": 40, "txt": txt, "cor": cor, "chave": chave})

func acerto(p: Vector2, cor: Color, pesado: bool) -> void:
	itens.append({"tipo": "estrela", "p": p, "t": 0, "dur": 14 if pesado else 9, "cor": cor, "r": 46.0 if pesado else 30.0})

func choque(p: Vector2, pesado: bool) -> void:
	itens.append({"tipo": "choque", "p": p, "t": 0, "dur": 16, "r": 60.0 if pesado else 40.0})

func onda(p: Vector2, face: int) -> void:
	itens.append({"tipo": "onda", "p": p, "t": 0, "dur": 18, "face": face})

func _estrela(c: Vector2, r: float, pontas: int, giro: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in pontas * 2:
		var a := giro + PI * i / pontas
		pts.append(c + Vector2(cos(a), sin(a)) * (r if i % 2 == 0 else r * 0.45))
	return pts

func _draw() -> void:
	var f := ThemeDB.fallback_font
	for it in itens:
		var k: float = float(it["t"]) / float(it["dur"])
		var p: Vector2 = it["p"]
		match it["tipo"]:
			"texto":
				var y := p + Vector2(-120, -30.0 * k)
				var a := 1.0 - k * k
				draw_string_outline(f, y, it["txt"], HORIZONTAL_ALIGNMENT_CENTER, 240, 26, 8, Color(CREME, a))
				draw_string(f, y, it["txt"], HORIZONTAL_ALIGNMENT_CENTER, 240, 26, Color(it["cor"], a))
			"estrela":
				var r: float = it["r"] * (0.6 + 0.6 * sqrt(k))
				var a := 1.0 - k
				draw_colored_polygon(_estrela(p, r + 6.0, 8, 0.2), Color(CREME, a))
				draw_colored_polygon(_estrela(p, r, 8, 0.2), Color(it["cor"], a))
				draw_colored_polygon(_estrela(p, r * 0.45, 8, 0.6), Color(INK, a))
			"choque":
				var r: float = it["r"] * (0.5 + k)
				var a := 1.0 - k
				for i in 10:
					var ang := TAU * i / 10.0 + 0.3
					var d := Vector2(cos(ang), sin(ang))
					draw_line(p + d * r * 0.4, p + d * r, Color(INK, a), 6.0)
					draw_line(p + d * r * 0.4, p + d * r, Color(CREME, a), 3.0)
			"berro":      # ariranha: 3 arcos brancos saindo da boca (um lado ou os dois)
				var idade: int = it["t"]
				var lados: Array = [it["face"]] if it["lado"] else [1, -1]
				for sd in lados:
					for i in 3:
						var r := 16.0 + idade * 6.5 + i * 13.0
						var op := maxf(0.0, 0.95 - idade / 16.0 - i * 0.18)
						var a0 := 0.0 if sd > 0 else PI
						draw_arc(p + Vector2(1.2, 1.4), r, a0 - deg_to_rad(50), a0 + deg_to_rad(50), 16, Color(INK, op * 0.35), 0.8)
						draw_arc(p, r, a0 - deg_to_rad(50), a0 + deg_to_rad(50), 16, Color(CREME, op), 4.2 - i)
			"faixa":      # O Bando: faixa amarela no chão com setas, piscando enquanto a família corre
				var x0: float = minf(it["x0"], it["x1"])
				var x1: float = maxf(it["x0"], it["x1"])
				var op := 1.0 if (not it.has("t_fim") and (int(it["t"]) / 4) % 2 == 0) else 0.55
				if it.has("t_fim"):
					op *= maxf(0.0, 1.0 - float(it["t"] - it["t_fim"]) / 8.0)
				var y: float = it["y"] + 1.0
				draw_rect(Rect2(x0, y - 2.0, x1 - x0, 5.0), Color(Color("#f2c84b"), op))
				var sd: float = it["face"]
				var x := x0 + 4.0
				while x < x1 - 4.0:
					var b := x + (0.0 if sd > 0 else 5.0)
					draw_polyline(PackedVector2Array([Vector2(b, y - 2.0), Vector2(b + 5.0 * sd, y + 0.5), Vector2(b, y + 3.0)]), Color(INK, op), 1.4)
					x += 14.0
			"onda":
				var a := 1.0 - k
				for s in [-1, 1]:
					var x: float = p.x + s * (30.0 + 160.0 * k)
					draw_circle(Vector2(x, p.y - 10.0), 18.0 * (1.0 - k * 0.5), Color(0.75, 0.68, 0.58, a * 0.8))
