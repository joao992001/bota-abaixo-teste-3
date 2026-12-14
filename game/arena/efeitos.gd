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
			"onda":
				var a := 1.0 - k
				for s in [-1, 1]:
					var x: float = p.x + s * (30.0 + 160.0 * k)
					draw_circle(Vector2(x, p.y - 10.0), 18.0 * (1.0 - k * 0.5), Color(0.75, 0.68, 0.58, a * 0.8))
