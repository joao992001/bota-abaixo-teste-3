extends Node2D
## Retrato redondo do robô (a cabeça, recortada num círculo com clip_children), com aro de contorno.
## O HUD posiciona estes nós a cada quadro (ver hud.gd: _head); fora de uso ficam invisíveis.

const RobotVis := preload("res://player/robot_visual.gd")
const Kit := preload("res://ui/kit.gd")
const RigMa02 := preload("res://player/rig/rig_ma02.gd")

var look := {}
var radius := 50.0
var ring := Kit.INK
var bg := Kit.CREAM
var expr := "normal"
var dy := 0.0      # HUD vivo (2026-11-27): o robô se mexendo dentro do retrato
var rot := 0.0
var olhar := 0.0
var t := 0.0
var robo := Node2D.new()
var _ma02 = null   # DV08 (--ma02): rig só de desenho para a cabeça do Marretão V2.0 no retrato

func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _ma02 != null:
		_ma02.free()

func _init() -> void:
	clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	add_child(robo)
	robo.draw.connect(_draw_robo)

func _process(dt: float) -> void:
	t += dt
	queue_redraw()
	robo.queue_redraw()

func _draw() -> void:
	draw_circle(Vector2.ZERO, radius, bg)

func _draw_robo() -> void:
	var _pf := Perf.t0()
	_draw_robo_perf()
	Perf.add("draw_retratos", _pf)

func _draw_robo_perf() -> void:
	if look.is_empty() or Data.robot_meta.is_empty():
		return
	if bool(look.get("ma02", false)):
		_cabeca_ma02()
		_aro()
		return
	var g: Dictionary = Data.model_meta(look["model"])
	var ey: Array = g["eyes"]
	var ec := (Vector2(float(ey[0][0]), float(ey[0][1])) + Vector2(float(ey[1][0]), float(ey[1][1]))) / 2.0 - RobotVis.ORIGIN
	var s := radius / 21.0
	var pose: Dictionary = RobotVis.idle_pose(t)
	pose["expr"] = expr if expr != "normal" else pose["expr"]
	RobotVis.draw_robot(robo, look, pose, Transform2D(rot, Vector2(s, s), 0.0, (-ec * s).rotated(rot) + Vector2(olhar, radius * 0.18 + dy)))
	_aro()

func _aro() -> void:
	robo.draw_set_transform(Vector2.ZERO)
	var w := maxf(4.0, radius * 0.1)
	robo.draw_arc(Vector2.ZERO, radius - w / 2.0, 0, TAU, 48, ring, w, true)

## DV08: cabeça da MA02 (capacete-TV na cor do jogador, rosto do pacote, antena balançando), mesmo "retrato vivo".
func _cabeca_ma02() -> void:
	if _ma02 == null:
		_ma02 = RigMa02.new()
		_ma02.setup(null)
		robo.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS   # arte MA02 em 6×: reduz sem serrilhar
	var cor := int(look.get("color", 0))
	if _ma02.cor_idx != cor:
		_ma02.usa_cor(cor)
	var k := expr
	if k == "normal" and fmod(t, 3.3) < 0.12:
		k = "piscar"
	var s := radius * 1.5 / 50.7
	_ma02.desenha_cabeca(robo, Transform2D(rot, Vector2(s, s), 0.0, Vector2(olhar, radius * 0.1 + dy)), k, sin(t * 3.0) * 0.12 - rot * 0.6)
