## Ícone vetorial simples de atributo/categoria (desenhado em código: não depende de arte).
extends Control

const Style := preload("res://ui/style.gd")

var kind := "ARM"     # ARM DEF FOR AGI MAG FER INT COR | trick | complication | treasure | mission | back
var ink := Color("2a1c12")


func _init(k: String = "ARM", min_size: float = 40.0) -> void:
	kind = k
	custom_minimum_size = Vector2(min_size, min_size)
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _draw() -> void:
	var s: float = min(size.x, size.y)
	var c := size / 2.0
	var r := s * 0.42
	var col: Color = Style.ATTR_COLORS.get(kind, Style.CAT_COLORS.get(kind, Style.GOLD))
	draw_circle(c, r, col)
	draw_arc(c, r, 0, TAU, 32, ink, max(1.5, s * 0.04), true)
	var w := Color("f4ead2")
	var k := r * 0.62
	match kind:
		"ARM":
			draw_line(c + Vector2(-k, k), c + Vector2(k * 0.8, -k * 0.8), w, s * 0.09, true)
			draw_line(c + Vector2(-k * 0.55, k * 0.05), c + Vector2(-k * 0.05, k * 0.55), w, s * 0.08, true)
		"DEF":
			draw_colored_polygon(PackedVector2Array([c + Vector2(-k, -k * 0.8), c + Vector2(k, -k * 0.8), c + Vector2(k * 0.8, k * 0.2), c + Vector2(0, k), c + Vector2(-k * 0.8, k * 0.2)]), w)
		"FOR":
			draw_rect(Rect2(c + Vector2(-k * 0.8, -k * 0.5), Vector2(k * 1.6, k * 1.1)), w)
			for i in 4:
				draw_circle(c + Vector2(-k * 0.6 + i * k * 0.4, -k * 0.55), k * 0.22, w)
		"AGI":
			draw_colored_polygon(PackedVector2Array([c + Vector2(-k, k * 0.4), c + Vector2(k, -k * 0.9), c + Vector2(k * 0.2, k * 0.2)]), w)
			draw_colored_polygon(PackedVector2Array([c + Vector2(-k * 0.8, k * 0.9), c + Vector2(k * 0.6, -k * 0.1), c + Vector2(0, k * 0.7)]), w)
		"MAG", "mission":
			var pts := PackedVector2Array()
			for i in 10:
				var rr := k if i % 2 == 0 else k * 0.42
				var ang := -PI / 2 + i * PI / 5
				pts.append(c + Vector2(cos(ang), sin(ang)) * rr)
			draw_colored_polygon(pts, w)
		"FER":
			draw_rect(Rect2(c + Vector2(-k * 0.12, -k * 0.4), Vector2(k * 0.24, k * 1.4)), w)
			draw_rect(Rect2(c + Vector2(-k * 0.75, -k * 0.85), Vector2(k * 1.5, k * 0.55)), w)
		"INT":
			draw_colored_polygon(PackedVector2Array([c + Vector2(-k, -k * 0.5), c + Vector2(-k * 0.1, -k * 0.05), c + Vector2(-k * 0.9, k * 0.1)]), w)
			draw_colored_polygon(PackedVector2Array([c + Vector2(k, -k * 0.5), c + Vector2(k * 0.1, -k * 0.05), c + Vector2(k * 0.9, k * 0.1)]), w)
			draw_rect(Rect2(c + Vector2(-k * 0.6, k * 0.4), Vector2(k * 1.2, k * 0.22)), w)
		"COR":
			draw_circle(c + Vector2(-k * 0.42, -k * 0.2), k * 0.48, w)
			draw_circle(c + Vector2(k * 0.42, -k * 0.2), k * 0.48, w)
			draw_colored_polygon(PackedVector2Array([c + Vector2(-k * 0.88, 0), c + Vector2(k * 0.88, 0), c + Vector2(0, k)]), w)
		"trick":
			draw_arc(c, k * 0.8, PI * 0.15, PI * 1.85, 24, w, s * 0.09, true)
			draw_circle(c + Vector2(k * 0.62, -k * 0.45), k * 0.2, w)
		"complication":
			draw_colored_polygon(PackedVector2Array([c + Vector2(0, -k), c + Vector2(k, k * 0.8), c + Vector2(-k, k * 0.8)]), w)
			draw_rect(Rect2(c + Vector2(-k * 0.08, -k * 0.35), Vector2(k * 0.16, k * 0.6)), col)
			draw_circle(c + Vector2(0, k * 0.5), k * 0.1, col)
		"treasure":
			draw_circle(c, k * 0.8, w)
			draw_circle(c, k * 0.55, col)
		_:
			draw_string(ThemeDB.fallback_font, c + Vector2(-s * 0.15, s * 0.15), "?", HORIZONTAL_ALIGNMENT_CENTER, -1, int(s * 0.5), w)
