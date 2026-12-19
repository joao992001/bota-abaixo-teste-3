class_name ArenaHud
extends Control
const Kit := preload("res://ui/kit.gd")   # mesmo kit visual do HUD do jogo
## HUD da arena de teste: o MESMO cartão do jogo (ui/hud.gd → Kit.chunk na cor do jogador, nome, % de dano na cor
## do perigo), adaptado ao combate novo: embaixo do nome, os 3 especiais (▼ ► ▲) com a recarga em volta e a
## barrinha do SUPER. Sem estrelas, vidas, spells ou itens (fora do laboratório de combate).
## Os números de recarga/barrinha vêm do lutador (etapa 4); até lá os especiais aparecem prontos e a barrinha vazia.

const CARD_W := 330.0
const CARD_H := 84.0
const CARD_Y := 12.0
const ESPECIAIS := ["baixo", "lado", "cima"]
const SETA := {"baixo": "▼", "lado": "►", "cima": "▲"}

var arena: Node

static func fonte() -> Font:
	return Kit.font()

func _ready() -> void:
	size = Vector2(1920, 1080)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

## Mesma distribuição do jogo: 2 cartões à esquerda, 2 à direita (o meio fica livre para a viga).
func slots(n: int) -> Array:
	var l0 := 14.0
	var l1 := l0 + CARD_W + 10.0
	var r1 := 1920.0 - 14.0 - CARD_W
	var r0 := r1 - CARD_W - 10.0
	match n:
		1: return [l0]
		2: return [l0, r1]
		3: return [l0, l1, r1]
	return [l0, l1, r0, r1]

static func cor_dano(d: float) -> Color:   # igual a main.dmg_color
	if d < 50.0:
		return Color("#ffffff").lerp(Color("#f2c84b"), d / 50.0)
	if d < 100.0:
		return Color("#f2c84b").lerp(Color("#f08a3d"), (d - 50.0) / 50.0)
	return Color("#f08a3d").lerp(Color("#d42035"), clampf((d - 100.0) / 60.0, 0.0, 1.0))

func _draw() -> void:
	if arena == null:
		return
	var n: int = arena.lutadores.size()
	var xs := slots(n)
	for i in n:
		_cartao(arena.lutadores[i], Rect2(xs[i], CARD_Y, CARD_W, CARD_H))
	Kit.text(self, Vector2(0, 62), "ARENA DE TESTE", 30, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 1920.0, 8)
	var ajuda := "CONTROLE: ✕ pula · □ leve · △ pesado · ○ especial (▲ Gêiser · ► Redemoinho · ▼ Tchibum) · R1/R2 esquiva · " \
		+ "L1/L2 SUPER · SELECT sai   |   TECLADO: espaço · F · R · G · shift · F+R · esc"
	Kit.text(self, Vector2(0, 1030), ajuda, 20, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 1920.0, 7)
	var pf: Dictionary = ArenaGolpes.perfis().get(ArenaGolpes.perfil_atual(), {})
	var ferr := "F1 caixas · F2 câmera lenta (1/%d) · F3 boneco: %s · F4 zera · F5 recarrega os números · F6 congelada: %s · F7 capivara: %s · F8 botões · F9 borda: %s · %d quadros/s · pior %d ms · engasgos %d" % [
		arena.lento, arena.boneco, String(pf.get("nome", ArenaGolpes.perfil_atual())),
		"em partes" if ArenaCapivaraRig.ligado else "quadros", "sim" if ArenaCapivaraRig.adesivo else "não",
		Engine.get_frames_per_second(), int(arena.diag_pior), arena.diag_eng]
	Kit.text(self, Vector2(0, 1060), ferr, 18, Color("#ffe9a8"), HORIZONTAL_ALIGNMENT_CENTER, 1920.0, 6)
	if arena.titulo != "":
		Kit.text(self, Vector2(0, 160), arena.titulo, 40, Color("#ffe9a8"), HORIZONTAL_ALIGNMENT_CENTER, 1920.0, 9)
	if arena.aviso_t > 0:
		Kit.text(self, Vector2(0, 150), arena.aviso, 30, Color("#ffe9a8"), HORIZONTAL_ALIGNMENT_CENTER, 1920.0, 8)
	if arena.debug:
		Kit.text(self, Vector2(0, 186), "F1: vermelho = corpo 48×72 · azul = empurrão · laranja = caixa de acerto · zoom %.2f" % arena.cam.zoom.x,
			18, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, 1920.0, 6)

func _cartao(f: ArenaLutador, r: Rect2) -> void:
	var a := 1.0
	var tela: Vector2 = arena.get_viewport().get_canvas_transform() * (f.position + Vector2(0, -36))
	for o in arena.lutadores:   # translúcido quando um bicho passa por trás (como no jogo)
		var p: Vector2 = arena.get_viewport().get_canvas_transform() * (o.position + Vector2(0, -36))
		if r.grow(26).has_point(p):
			a = 0.35
	Kit.chunk(self, r, Color(f.cor, a * 0.95), 18, 4, 4.0)
	# retrato provisório: círculo do pelo do bicho com a inicial (o retrato desenhado entra com a arte, etapa 3)
	var rc := r.position + Vector2(38, r.size.y / 2.0)
	draw_circle(rc, 29, Color(Kit.INK, a))
	draw_circle(rc, 26, Color(Kit.CREAM, a))
	draw_circle(rc, 21, Color(ArenaLutador.PELO.get(f.bicho, Color.GRAY), a))
	Kit.text(self, rc + Vector2(-30, 9), str(ArenaLutador.LETRA.get(f.bicho, "?")).substr(0, 1), 26, Color(Kit.CREAM, a),
		HORIZONTAL_ALIGNMENT_CENTER, 60.0)
	var tc := Color(1, 1, 1, a)
	var nome := "P%d  %s" % [f.num + 1, str(f.corpo.get("nome", f.bicho)).to_upper()]
	Kit.text(self, r.position + Vector2(76, 28), nome, 20, tc, HORIZONTAL_ALIGNMENT_LEFT, -1, 5, Color(Kit.INK, a))
	var quem := PlayerInput.label(f.dono) if f.dono != "" else "boneco · PULAR entra"
	Kit.text(self, r.position + Vector2(76, 48), quem, 14, Color(Kit.INK, 0.8 * a))
	# % de dano (grande, à direita) e nocautes
	Kit.text(self, Vector2(r.position.x, r.position.y + 46), "%d%%" % int(f.dano), 34, Color(cor_dano(f.dano), a),
		HORIZONTAL_ALIGNMENT_RIGHT, r.size.x - 12, 8, Color(Kit.INK, a))
	Kit.text(self, Vector2(r.position.x, r.position.y + 74), "KO %d" % f.kos, 15, tc, HORIZONTAL_ALIGNMENT_RIGHT, r.size.x - 14, 4,
		Color(Kit.INK, a))
	# especiais ▼ ► ▲: pronto = cheio; recarregando = arco em volta
	for k in ESPECIAIS.size():
		var c := r.position + Vector2(88 + k * 34.0, 68)
		var frac: float = f.recarga_frac(ESPECIAIS[k])
		draw_circle(c, 14, Color(Kit.INK, a))
		draw_circle(c, 11.5, Color(Kit.CREAM if frac >= 1.0 else Color("#b8aeb4"), a))
		if frac < 1.0:
			draw_arc(c, 14.5, -PI / 2.0, -PI / 2.0 + TAU * frac, 24, Color(1, 1, 1, a), 3.0, true)
		Kit.text(self, c + Vector2(-14, 6), SETA[ESPECIAIS[k]], 15, Color(Kit.INK, a), HORIZONTAL_ALIGNMENT_CENTER, 28.0)
	# barrinha do SUPER (cheia = leve + pesado juntos)
	var b := Rect2(r.position.x + 192, r.position.y + 62, 70, 12)
	draw_rect(b.grow(2), Color(Kit.INK, a))
	draw_rect(b, Color(Kit.CREAM, a * 0.6))
	var cheia: bool = f.barra >= 1.0
	draw_rect(Rect2(b.position, Vector2(b.size.x * clampf(f.barra, 0.0, 1.0), b.size.y)), Color(Kit.YEL if cheia else Color("#f08a3d"), a))
	if cheia:
		Kit.text(self, b.position + Vector2(0, 10), "★", 14, Color(Kit.INK, a), HORIZONTAL_ALIGNMENT_CENTER, b.size.x)
