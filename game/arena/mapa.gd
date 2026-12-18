class_name ArenaMapa
extends Node2D
## Mapa puro da arena de teste: laje sólida + plataformas atravessáveis (sobe por baixo, desce com ▼).
## Desenho: as camadas da prancha aprovada (art/out/cenarios/arena_teste_prancha.png); as colisões vêm do mapa.json.

var solidos: Array[Rect2] = []
var atravessaveis: Array[Dictionary] = []   # {x0, x1, y, tipo}
var ko := Rect2()
var spawns: Array[Vector2] = []
var cam := {}

var dados := {}     # o mapa.json inteiro (o boneco de treino lê "boneco" daqui)

func carrega(m: Dictionary) -> void:
	dados = m
	solidos.clear()
	atravessaveis.clear()
	spawns.clear()
	for s in m.get("solidos", []):
		solidos.append(Rect2(float(s["x0"]), float(s["y"]), float(s["x1"]) - float(s["x0"]), float(s["esp"])))
	for p in m.get("atravessaveis", []):
		atravessaveis.append({"x0": float(p["x0"]), "x1": float(p["x1"]), "y": float(p["y"]), "tipo": str(p["tipo"])})
	var k: Dictionary = m["ko"]
	ko = Rect2(float(k["esq"]), float(k["cima"]), float(k["dir"]) - float(k["esq"]), float(k["baixo"]) - float(k["cima"]))
	for sp in m.get("spawns", []):
		spawns.append(Vector2(float(sp[0]), float(sp[1])))
	cam = m.get("camera", {})
	queue_redraw()

## Etapa 3 (prancha aprovada): as 2 camadas desenhadas (art/src/cenarios/arena_teste.py camadas → assets/arena/), em px
## de jogo a partir do canto de cima à esquerda do retângulo de nocaute. Sem elas, as formas provisórias abaixo.
func _draw() -> void:
	draw_rect(ko.grow(2000.0), Color("#a9e4ec"))
	var fundo := Data.tex("arena/fundo")
	var desenho := Data.tex("arena/mapa")
	if fundo != null and desenho != null:
		draw_texture(fundo, ko.position)
		draw_texture(desenho, ko.position)
		return
	for s in solidos:
		for k in 5:   # pilares do prédio (só enfeite), espalhados pela laje
			var px := s.position.x + 64.0 + k * (s.size.x - 168.0) / 4.0
			draw_rect(Rect2(px, s.end.y, 40.0, 360.0), Color("#cbb893", 0.55))
	for p in atravessaveis:
		var x0: float = p["x0"]
		var x1: float = p["x1"]
		var y: float = p["y"]
		if p["tipo"] == "viga":
			var cx := (x0 + x1) / 2.0
			draw_line(Vector2(cx, ko.position.y), Vector2(cx, y - 190.0), Color("#4a5660"), 5.0)
			draw_line(Vector2(cx, y - 160.0), Vector2(x0 + 40.0, y), Color("#4a5660"), 5.0)
			draw_line(Vector2(cx, y - 160.0), Vector2(x1 - 40.0, y), Color("#4a5660"), 5.0)
			draw_rect(Rect2(cx - 26.0, y - 216.0, 52.0, 48.0), Color("#f2c84b"))
			draw_rect(Rect2(x0, y, x1 - x0, 12.0), Color("#f2c84b"))
			draw_rect(Rect2(x0 + 10.0, y + 12.0, x1 - x0 - 20.0, 16.0), Color("#c99a26"))
			draw_rect(Rect2(x0, y + 28.0, x1 - x0, 10.0), Color("#f2c84b"))
		else:
			var chao := _chao_abaixo((x0 + x1) / 2.0, y)
			for tx in [x0 + 22.0, x1 - 22.0]:
				draw_rect(Rect2(tx - 5.0, y, 10.0, chao - y), Color("#7f97a6"))
			draw_line(Vector2(x0 + 22.0, chao - 10.0), Vector2(x1 - 22.0, y + 22.0), Color("#5f7684"), 7.0)
			draw_rect(Rect2(x0, y, x1 - x0, 18.0), Color("#e3a95c"))
			draw_rect(Rect2(x0, y + 12.0, x1 - x0, 6.0), Color("#bf8440"))
	for s in solidos:
		draw_rect(s, Color("#d8c6a2"))
		draw_rect(Rect2(s.position.x, s.position.y - 3.0, s.size.x, 12.0), Color("#efe4cd"))
		var bx := s.position.x + 64.0
		while bx < s.end.x:
			draw_rect(Rect2(bx - 1.5, s.position.y + 12.0, 3.0, s.size.y - 18.0), Color("#bfa982"))
			bx += 64.0
		for lado in [s.position.x, s.end.x - 128.0]:
			draw_rect(Rect2(lado, s.end.y - 14.0, 128.0, 14.0), Color("#f2c84b"))
			for k in 5:
				var xs: float = lado + 4.0 + k * 28.0
				draw_colored_polygon(PackedVector2Array([Vector2(xs, s.end.y - 14.0), Vector2(xs + 14.0, s.end.y - 14.0),
					Vector2(xs + 6.0, s.end.y), Vector2(xs - 8.0, s.end.y)]), Color("#3a2a3e"))

## Há chão (laje ou plataforma) sob o ponto x na altura y (± tol)? Usado pelo Redemoinho para cair da beirada.
func tem_chao(x: float, y: float, tol := 3.0) -> bool:
	for s in solidos:
		if x >= s.position.x and x <= s.end.x and absf(s.position.y - y) <= tol:
			return true
	for p in atravessaveis:
		if x >= p["x0"] and x <= p["x1"] and absf(float(p["y"]) - y) <= tol:
			return true
	return false

func _chao_abaixo(x: float, y: float) -> float:
	var best := y + 400.0
	for s in solidos:
		if x >= s.position.x and x <= s.end.x and s.position.y > y:
			best = minf(best, s.position.y)
	return best
