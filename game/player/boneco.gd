extends Node2D
## Boneco greybox do combate novo (C3): o MESMO boneco do animatic aprovado na C2 (esqueleto da capivara, cores
## planas), desenhado com as juntas por tick de data/golpes_quadros.json. Só aparece com main.combate_v2; o desenho
## antigo (robot_visual.gd) continua rodando mas não é renderizado (visibility_layer 0), para nada mais mudar.
## Não é a arte final (C4): serve para calibrar a sensação jogando.

const TINTA := Color("#262320")
const PELO := Color("#a4724a")
const PELO_B := Color("#7d5434")
const FERRO := Color("#5d6470")
const CABO := Color("#8a5a33")
const TINTA_SILH := Color8(150, 132, 104)
const FASE_COR := {"prep": Color("#e9a23b"), "ativo": Color("#d9433b"), "segura": Color("#8e44ad"), "volta": Color("#3b7dd8")}

var r                      # o robô
var pts: Array = []        # quadro desenhado agora (partes de golpes_quadros.json, corpo-local)
var tb := false            # ferramenta atrás do corpo
var ini: Array = []        # pose de quando o golpe começou (emenda os 2 primeiros ticks, como a simulação)
var ini_id := -1
var giro := 0.0
var dist := 0.0
var rastro: Array = []     # [{pos (global), pts, tb, fac}] — mais novo primeiro
var on := false

func setup(robot) -> void:
	r = robot

func _process(_dt: float) -> void:
	var now: bool = r.main.combate_v2
	if now != on:
		on = now
		r.vis.visibility_layer = 0 if on else 1   # o desenho antigo some sem mexer no visible (as spells usam)
		if not on:
			rastro.clear()
	visible = on and r.vis.visible and not (r.main.lab_mode and r.main.lab.rever)
	if visible:
		queue_redraw()

func _physics_process(_dt: float) -> void:
	if not on or r.main.paused or r.main.slow_skip or not r.alive:
		return
	if r.congela <= 0:
		_escolhe()
	var vel: float = r.velocity.length()
	if r.lancado and vel > 600.0:
		rastro.push_front({"pos": r.global_position, "pts": pts, "tb": tb, "fac": r.facing})
		if rastro.size() > 10:
			rastro.pop_back()
	else:
		for i in mini(2, rastro.size()):
			rastro.pop_back()

func silhueta() -> bool:
	return r.preso > 0 or r.semctrl > 0

## Pose do tick: o quadro do golpe ou a pose fora de golpe (mesma escolha do animatic, Cena.pose_livre).
func _escolhe() -> void:
	var L: Dictionary = Data.quadros["livres"]
	var q: Dictionary
	var spin := 0.0
	var jitter := 0.0
	var on_floor: bool = r.is_on_floor()
	var v: Vector2 = r.velocity
	if r.golpe != "":
		var d: Dictionary = r.g_dados()
		var qs: Array = d["quadros"]
		var i: int = clampi(r.gt - 1, 0, qs.size() - 1)
		q = qs[i]
		if r.g_id != ini_id:
			ini_id = r.g_id
			ini = pts
		if i < 2 and ini.size() == q["p"].size():
			pts = _lerp(ini, q["p"], (i + 1) / 3.0)
			tb = q["tb"]
			return
	elif r.travado > 0:
		q = L["travado"][0]
	elif silhueta():
		if on_floor and r.preso > 0:
			q = L["apanha"][0]
			jitter = 1.2 if Engine.get_physics_frames() % 2 else -1.2
		else:
			giro = fmod(giro + (24.0 if v.length() > 700.0 else 8.0), 360.0)
			spin = -giro * (1.0 if v.x * r.facing < 0.0 else -1.0)
			q = L["roda"][0]
	elif r.lancado and not on_floor and v.length() > 300.0:
		giro = fmod(giro + 14.0, 360.0)   # a cor voltou (pode agir), mas ainda rola até agir ou pousar
		spin = -giro * (1.0 if v.x * r.facing < 0.0 else -1.0)
		q = L["roda"][0]
	elif r.dodge_t > 0.0:
		q = L["mergulho"][0] if not on_floor else L["esquiva"][0]
	elif r.pouso_t > 0:
		q = L["pouso"][0]
	elif not on_floor or r.hanging:
		var ar: Array = L["ar"]
		q = ar[clampi(roundi((v.y + 1200.0) / 100.0), 0, ar.size() - 1)] if not r.hanging else ar[12]
	elif absf(v.x) > 60.0:
		dist += absf(v.x) / 60.0
		var cr: Array = L["corre"]
		q = cr[int(dist / 9.0) % cr.size()]
	else:
		q = L["guarda"][0]
	pts = q["p"]
	tb = q["tb"]
	if spin != 0.0 or jitter != 0.0:
		pts = _transforma(pts, spin, jitter)

func _lerp(a: Array, b: Array, k: float) -> Array:
	var out := []
	for i in b.size():
		var pa: Array = a[i]
		var pb: Array = b[i]
		if pa.size() != pb.size():
			out.append(pb)
			continue
		var o := []
		for j in pb.size():
			o.append(lerpf(float(pa[j]), float(pb[j]), k))
		out.append(o)
	return out

## Giro do corpo inteiro em volta de spin_c (graus; positivo = horário na tela) e tremor de lado.
func _transforma(src: Array, spin: float, dx: float) -> Array:
	var sc: Array = Data.quadros["spin_c"]
	var c := Vector2(float(sc[0]), float(sc[1]))
	var ang := deg_to_rad(spin)
	var out := []
	for part in src:
		var o := []
		for j in range(0, part.size(), 2):
			var p := (Vector2(float(part[j]), float(part[j + 1])) - c).rotated(ang) + c
			o.append(p.x + dx)
			o.append(p.y)
		out.append(o)
	return out

# ---------------------------------------------------------------- desenho

func _draw() -> void:
	if pts.is_empty():
		return
	var col: Color = Data.COLORS[r.color_idx]
	# rastro na cor do jogador (3 fantasmas, como o animatic)
	for j in [3, 2, 1]:
		if rastro.size() > j * 3:
			var s: Dictionary = rastro[j * 3]
			var cc := col
			cc.a = [0.0, 0.33, 0.2, 0.1][j]
			_figura(s["pos"] - global_position, s["pts"], s["tb"], s["fac"], cc, true)
	_figura(Vector2.ZERO, pts, tb, r.facing, col, false)
	if r.main.ver_caixas:
		_caixas()

func _figura(off: Vector2, p: Array, toolb: bool, fac: int, col: Color, plana: bool) -> void:
	figura(self, off, p, toolb, fac, col, plana, silhueta() and not plana, r.size_k)

## Desenha o boneco em qualquer CanvasItem (o Laboratório usa para REVER tick a tick).
static func figura(ci: CanvasItem, off: Vector2, p: Array, toolb: bool, fac: int, col: Color, plana: bool, silh: bool, k: float) -> void:
	var sil := Color(Data.golpes["silhueta"])
	var tin := col if plana else (TINTA_SILH if silh else TINTA)
	var fill := func(c: Color) -> Color:
		return col if plana else (sil if silh else c)
	var P := func(i: int) -> PackedVector2Array:
		var a: Array = p[i]
		var out := PackedVector2Array()
		for j in range(0, a.size(), 2):
			out.append(off + Vector2(float(a[j]) * fac, float(a[j + 1])) * k)
		return out
	var w := 5.2 * k
	if toolb:
		_ferramenta(ci, P.call(7), P.call(8), tin, fill.call(CABO), fill.call(FERRO), k)
	_membro(ci, P.call(0), w, tin, fill.call(PELO_B))
	_membro(ci, P.call(1), w, tin, fill.call(PELO_B))
	_poligono(ci, P.call(2), fill.call(PELO), tin, 1.8 * k)
	_poligono(ci, P.call(3), col if not silh else sil, Color(0, 0, 0, 0), 0.0)
	_membro(ci, P.call(4), w, tin, fill.call(PELO))
	_poligono(ci, P.call(5), fill.call(PELO), tin, 1.8 * k)
	var olho: PackedVector2Array = P.call(6)
	ci.draw_circle(olho[0], maxf(1.5, 2.6 * k), tin)
	if not toolb:
		_ferramenta(ci, P.call(7), P.call(8), tin, fill.call(CABO), fill.call(FERRO), k)
	_membro(ci, P.call(9), w, tin, fill.call(PELO))

static func _membro(ci: CanvasItem, q: PackedVector2Array, w: float, tin: Color, c: Color) -> void:
	ci.draw_polyline(q, tin, w + 2.4, true)
	for p in q:
		ci.draw_circle(p, (w + 2.4) / 2.0, tin)
	ci.draw_polyline(q, c, w, true)
	for p in q:
		ci.draw_circle(p, w * 0.55, c)

static func _ferramenta(ci: CanvasItem, cabo: PackedVector2Array, ferro: PackedVector2Array, tin: Color, c_cabo: Color, c_ferro: Color, k: float) -> void:
	ci.draw_line(cabo[0], cabo[1], tin, 4.4 * k, true)
	ci.draw_line(cabo[0], cabo[1], c_cabo, 2.6 * k, true)
	_poligono(ci, ferro, c_ferro, tin, 1.6 * k)

static func _poligono(ci: CanvasItem, q: PackedVector2Array, c: Color, borda: Color, w: float) -> void:
	if q.size() >= 3 and not Geometry2D.triangulate_polygon(q).is_empty():
		ci.draw_colored_polygon(q, c)
	if w > 0.0:
		var fechado := q.duplicate()
		fechado.append(q[0])
		ci.draw_polyline(fechado, borda, w, true)

## Laboratório: corpo (azul), hitbox da marreta neste tick (vermelho) e a fase do golpe.
func _caixas() -> void:
	var hb: Array = r.c["hitbox"]
	var k: float = r.size_k
	draw_rect(Rect2(-hb[0] * k / 2.0, -hb[1] * k, hb[0] * k, hb[1] * k), Color("#3b7dd8"), false, 2.0)
	if r.golpe == "" or r.gt <= 0:
		return
	var cx: Array = r.g_dados()["caixas"]
	var i: int = r.gt - 1
	if i < cx.size():
		for qq in cx[i]:
			var x0: float = float(qq[0]) * k
			var x1: float = float(qq[2]) * k
			var a: float = x0 if r.facing > 0 else -x1
			var rc := Rect2(a, float(qq[1]) * k, x1 - x0, (float(qq[3]) - float(qq[1])) * k)
			draw_rect(rc, Color(0.85, 0.26, 0.23, 0.35))
			draw_rect(rc, Color("#d9433b"), false, 2.0)
	var fz: String = r.g_fase(r.gt - 1)
	draw_rect(Rect2(-30, -112, 60, 8), FASE_COR.get(fz, Color.GRAY))
