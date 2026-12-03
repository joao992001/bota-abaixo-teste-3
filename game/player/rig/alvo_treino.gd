extends Node2D
## RC03 P2 — ALVO DE TREINO do laboratório do rig (só teste; não é corpo físico nem robô). Poste com saco numa base de
## mola: o golpe empurra (desliza e volta), inclina (balança), pisca e amassa; o gancho pode PUXAR. Congela junto com o
## hitstop do golpe e só então recebe o impulso — pose, área e reação no mesmo quadro de contato.

const ALT := 70.0
const LARG := 26.0
var base := Vector2.ZERO        # pé do poste (mundo)
var dx := 0.0
var vx := 0.0
var ang := 0.0
var va := 0.0
var flash := 0.0
var amassa := 0.0
var congelado := 0
var pend := {}
var preso := false
var preso_x := 0.0
var t := 0.0

func _ready() -> void:
	process_physics_priority = 110   # depois do rig (que testa o contato), no mesmo quadro
	z_index = 0

func coloca(p: Vector2) -> void:
	base = p
	dx = 0.0
	vx = 0.0
	ang = 0.0
	va = 0.0
	preso = false
	congelado = 0
	pend = {}
	queue_redraw()

func _pe() -> Vector2:
	return base + Vector2(dx, 0)

## Ponto p (mundo) com raio r encosta no saco/poste (no referencial inclinado do alvo)?
func colide(p: Vector2, r: float) -> bool:
	var q := (p - _pe()).rotated(-ang)
	return q.x > -LARG * 0.5 - r and q.x < LARG * 0.5 + r and q.y > -ALT - r and q.y < 4.0 + r

func colide_seg(a: Vector2, b: Vector2, r: float) -> bool:
	for k in 6:   # varre o caminho da ponta neste quadro (golpe rápido não "atravessa")
		if colide(a.lerp(b, k / 5.0), r):
			return true
	return false

func atinge(imp: Vector2, giro: float, congela: int) -> void:
	congelado = congela
	pend = {"v": imp, "a": giro}
	flash = 1.0

func puxa(x: float) -> void:
	preso = true
	preso_x = x

func solta(v: float) -> void:
	if preso:
		vx = v
	preso = false

func _physics_process(dt: float) -> void:
	t += dt
	if congelado > 0:
		congelado -= 1
		queue_redraw()
		return
	if not pend.is_empty():
		vx += float((pend["v"] as Vector2).x)
		va += float(pend["a"])
		amassa = 1.0
		pend = {}
	if preso:
		var alvo := clampf(preso_x - base.x - 6.0 * signf(preso_x - base.x - dx), -70.0, 70.0)
		var ndx := lerpf(dx, alvo, 0.6)
		vx = (ndx - dx) / dt
		dx = ndx
		va += (-vx * 0.002 - va * 0.1)
	else:
		var w := TAU * 1.3   # a base desliza e volta devagar (pesada, com atrito)
		vx += (-w * w * dx - 2.0 * 0.9 * w * vx) * dt
		dx += vx * dt
	var wa := TAU * 2.2      # o poste balança (mola de base, pouco amortecida)
	va += (-wa * wa * ang - 2.0 * 0.22 * wa * va - vx * 0.004) * dt
	ang = clampf(ang + va * dt, -0.9, 0.9)
	flash = maxf(flash - dt * 6.0, 0.0)
	amassa = maxf(amassa - dt * 5.0, 0.0)
	queue_redraw()

func _draw() -> void:
	draw_set_transform(-global_position)
	var pe := _pe()
	draw_rect(Rect2(pe.x - 22, pe.y - 6, 44, 6), Color("#4a505c"))   # base de chapa
	draw_rect(Rect2(pe.x - 14, pe.y - 10, 28, 4), Color("#6b7280"))
	var tr := 0.0
	if congelado > 0:
		tr = 1.5 if congelado % 2 == 0 else -1.5
	draw_set_transform(pe + Vector2(tr, 0) - global_position, ang, Vector2.ONE)
	draw_rect(Rect2(-3, -ALT + 8, 6, ALT - 8), Color("#7d8591"))   # poste
	var sq := 1.0 + amassa * 0.18
	var w := LARG * sq
	var h := (ALT - 22.0) / sq
	var c := Color("#c9a46a").lerp(Color.WHITE, flash * 0.8)
	draw_rect(Rect2(-w * 0.5, -ALT, w, h), c)                       # saco
	draw_rect(Rect2(-w * 0.5, -ALT, w, 5), c.lightened(0.2))
	draw_rect(Rect2(-w * 0.5, -ALT + h * 0.45, w, 6), Color("#b5413a").lerp(Color.WHITE, flash * 0.8))   # faixa-alvo
	draw_set_transform(Vector2.ZERO)
