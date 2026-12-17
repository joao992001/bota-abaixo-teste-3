class_name ArenaBotoes
extends Control
const Kit := preload("res://ui/kit.gd")
## Botões na tela (processo do movimento, passo 6: julgar movimento vendo o botão): embaixo, as teclas do P1 acendem no
## tick em que são apertadas (e apagam devagar, para dar para ver); à esquerda, o histórico como nos modos de treino de
## jogo de luta: cada linha é o que estava apertado e por quantos ticks (1 tick = 1/60 s). Liga sozinho nas
## demonstrações (-- --arena-demo=...); F8 liga e desliga no jogo.

const TECLAS := [["esq", "◀"], ["dir", "▶"], ["cima", "▲"], ["baixo_d", "▼"], ["pulo", "PULO"], ["leve", "LEVE"],
	["pesado", "PESADO"], ["esquiva", "ESQUIVA"], ["especial", "ESPECIAL"]]
const APAGA := 14                     # ticks até uma tecla de toque único apagar na tela
const LINHAS := 10

var arena: Node
var lutador := 0
var _aceso := {}                      # tecla → ticks desde o último aperto (0 = neste tick)
var _hist: Array = []                 # [texto, ticks] do mais novo para o mais velho

func _ready() -> void:
	size = Vector2(1920, 1080)
	mouse_filter = Control.MOUSE_FILTER_IGNORE

## Chamado pela arena a cada tick com o que o lutador recebeu.
func registra(e: Dictionary) -> void:
	var seg := {"esq": int(e.get("x", 0)) < 0, "dir": int(e.get("x", 0)) > 0, "cima": int(e.get("y", 0)) < 0,
		"baixo_d": int(e.get("y", 0)) > 0, "pulo": bool(e.get("pulo_seg", e.get("pulo", false))),
		"leve": bool(e.get("leve", false)), "pesado": bool(e.get("pesado", false)),
		"esquiva": bool(e.get("esquiva", false)), "especial": bool(e.get("especial_seg", e.get("especial", false)))}
	var partes: Array[String] = []
	for t in TECLAS:
		var k: String = t[0]
		if seg[k]:
			_aceso[k] = 0
			partes.append(String(t[1]))
		elif _aceso.has(k):
			_aceso[k] = int(_aceso[k]) + 1
	var txt := " ".join(partes) if not partes.is_empty() else "·"
	if not _hist.is_empty() and _hist[0][0] == txt:
		_hist[0][1] = int(_hist[0][1]) + 1
	else:
		_hist.push_front([txt, 1])
		if _hist.size() > LINHAS:
			_hist.pop_back()
	queue_redraw()

func _draw() -> void:
	var cor: Color = Color("#3f8ee0")
	if arena != null and lutador < arena.lutadores.size():
		cor = arena.lutadores[lutador].cor
	# teclas
	var larg := 0.0
	var ws: Array[float] = []
	for t in TECLAS:
		var w := 64.0 if String(t[1]).length() <= 1 else 30.0 + 19.0 * String(t[1]).length()
		ws.append(w)
		larg += w + 10.0
	var x := 960.0 - larg / 2.0
	var y := 892.0
	Kit.chunk(self, Rect2(x - 18.0, y - 16.0, larg + 26.0, 92.0), Color("#fffaf0"), 22, 5, 7.0)
	for i in TECLAS.size():
		var k: String = TECLAS[i][0]
		var idade := int(_aceso.get(k, 99))
		var luz := 1.0 if idade == 0 else clampf(1.0 - float(idade) / APAGA, 0.0, 1.0) * 0.75
		var fundo := Color("#3a3340").lerp(cor, luz)
		var r := Rect2(x, y, ws[i], 60.0)
		Kit.chunk(self, r, fundo, 14, 4, 4.0 if idade != 0 else 1.0)
		var tam := 30 if String(TECLAS[i][1]).length() <= 1 else 24
		Kit.text(self, Vector2(r.position.x, y + 41.0), String(TECLAS[i][1]), tam, Color.WHITE, HORIZONTAL_ALIGNMENT_CENTER, ws[i])
		x += ws[i] + 10.0
	# histórico (o mais novo em cima)
	var hx := 36.0
	var hy := 560.0
	Kit.chunk(self, Rect2(hx - 14.0, hy - 50.0, 330.0, 48.0 + LINHAS * 36.0), Color("#fffaf0"), 18, 5, 6.0)
	Kit.text(self, Vector2(hx, hy - 16.0), "BOTÕES (ticks)" if lutador == 0 else "BOTÕES DO P%d" % (lutador + 1), 22, Kit.INK)
	for i in _hist.size():
		var h: Array = _hist[i]
		var yy := hy + 26.0 + i * 36.0
		var a := 1.0 - 0.07 * i
		Kit.text(self, Vector2(hx, yy), "%3d" % int(h[1]), 24, Color(0.35, 0.3, 0.38, a))
		Kit.text(self, Vector2(hx + 64.0, yy), String(h[0]), 24, Color(Kit.INK, a) if h[0] != "·" else Color(0.55, 0.5, 0.58, a))
