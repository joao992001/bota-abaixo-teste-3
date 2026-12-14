## Gráfico de barras horizontal simples (desenhado em código), com uma ou duas séries (A/B).
extends Control

const Style := preload("res://ui/style.gd")

var rows: Array = []      # [[rótulo, valor_a, valor_b_ou_null]]
var max_value := 1.0
var fmt := "%.0f%%"
var scale_pct := 100.0


func set_data(r: Array, mx: float = -1.0, value_fmt: String = "%.0f%%", mult: float = 100.0) -> void:
	rows = r
	fmt = value_fmt
	scale_pct = mult
	max_value = mx
	if mx <= 0.0:
		max_value = 0.0001
		for row in rows:
			max_value = max(max_value, float(row[1]))
			if row.size() > 2 and row[2] != null:
				max_value = max(max_value, float(row[2]))
	var per := 30 if rows.size() > 0 and rows[0].size() > 2 and rows[0][2] != null else 22
	custom_minimum_size = Vector2(0, rows.size() * (per + 8) + 4)
	queue_redraw()


func _draw() -> void:
	var font := ThemeDB.fallback_font
	var two: bool = rows.size() > 0 and rows[0].size() > 2 and rows[0][2] != null
	var per := 30 if two else 22
	var label_w := 170.0
	var y := 2.0
	for row in rows:
		draw_string(font, Vector2(0, y + 17), str(row[0]), HORIZONTAL_ALIGNMENT_LEFT, label_w - 6, 18, Style.PARCH)
		var w := size.x - label_w - 80
		var va := float(row[1])
		draw_rect(Rect2(label_w, y + 2, max(1.0, w * va / max_value), 14 if two else 18), Style.GOLD)
		draw_string(font, Vector2(label_w + w + 6, y + 15), fmt % (va * scale_pct), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Style.GOLD_LIGHT)
		if two:
			var vb := float(row[2])
			draw_rect(Rect2(label_w, y + 17, max(1.0, w * vb / max_value), 12), Color("7fb0d0"))
			draw_string(font, Vector2(label_w + w + 6, y + 30), fmt % (vb * scale_pct), HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color("a8d0ea"))
		y += per + 8
