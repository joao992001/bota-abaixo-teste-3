## Fundo de madeira envelhecida desenhado em código (tábuas, veios e vinheta).
extends Control

const Style := preload("res://ui/style.gd")


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	draw_rect(r, Style.WOOD)
	var plank := 120.0
	var x := 0.0
	var i := 0
	while x < size.x:
		var c := Style.WOOD.lerp(Style.WOOD_2, 0.35 + 0.25 * sin(i * 1.7))
		draw_rect(Rect2(x, 0, plank - 3, size.y), c)
		for k in 7:
			var gx := x + fmod(k * 37.0 + i * 13.0, plank - 10) + 5
			draw_line(Vector2(gx, 0), Vector2(gx + 6 * sin(k + i), size.y), Color(0, 0, 0, 0.07), 2)
		draw_rect(Rect2(x + plank - 3, 0, 3, size.y), Color(0, 0, 0, 0.35))
		x += plank
		i += 1
	for k in 10:
		var a := 0.05 * (10 - k)
		draw_rect(Rect2(k * 6, k * 6, size.x - k * 12, size.y - k * 12), Color(0, 0, 0, a * 0.25), false, 6)
