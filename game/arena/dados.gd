class_name ArenaDados
extends RefCounted
## ARENA DE TESTE (2026-12-14): números lidos de data/ — nunca fixos no código.
##   data/arena_teste/mapa.json   geometria do mapa, nocaute, câmera
##   data/bichos/<id>.json        corpo de cada bicho (corrida, pulo, pulos no ar, empurrão)
##   data/controller.json         física comum (gravidade, aceleração, esquiva) — a mesma dos vídeos aprovados
##   data/golpes_quadros.json     caixa de empurrão (empurra_vel)
##   data/modos.json              pulo no ar (recuperacao.pulo_duplo)
##   data/arena_teste/quadros.json quadros de movimento de cada bicho (gerado por art/src/personagens/quadros_arena.py)

const BICHOS := ["capivara", "ariranha", "tatu", "tamandua"]
const CORES := [Color("#2f8ff0"), Color("#5fd35f"), Color("#ff6fb5"), Color("#ffd23f")]

static var primeiro_dev := ""

## Redesenho uma vez por QUADRO mostrado (arena._process), não a cada passo da física: queue_redraw no passo
## desenhava de novo a cada passo, e com o jogo lento (vários passos por quadro) virava uma bola de neve (2026-12-18).
static var _redesenhar := {}
static func redesenha(n: CanvasItem) -> void:
	_redesenhar[n.get_instance_id()] = n

static func redesenha_agora() -> void:
	for k in _redesenhar:
		var n = _redesenhar[k]
		if is_instance_valid(n):
			(n as CanvasItem).queue_redraw()
	_redesenhar.clear()

## Sala de teste (menu → ARENA DE TESTE): data/arena_teste/sala.json, lido UMA vez (cache) — nunca a cada tick.
## Desligada nos testes e nas demos (ligada = false): eles usam os 4 bichos.
static var ligada := true
static var _sala = null
static func exe() -> Dictionary:
	if not ligada:
		return {}
	if _sala == null:
		_sala = ler("data/arena_teste/sala.json")
	return _sala

## Quem entra em campo: o elenco da sala de teste (ex.: 4 capivaras) ou os 4 bichos.
static func elenco() -> Array:
	var e: Array = exe().get("elenco", [])
	return e if e.size() == BICHOS.size() else BICHOS   # quem confirmou no menu (vira o jogador 1)

static func ler(rel: String) -> Dictionary:
	var d = Data.read_json(rel)
	return d if d is Dictionary else {}

static func mapa() -> Dictionary:
	return ler("data/arena_teste/mapa.json")

static func corpo(id: String) -> Dictionary:
	return ler("data/bichos/%s.json" % id).get("corpo", {})

static func ctrl() -> Dictionary:
	return Data.ctrl

static func empurra_vel() -> float:
	return float(Data.quadros.get("empurra_vel", 4.0))

static var _pulo_ar := -1.0

## Pulo no ar = 82% do pulo do chão (data/modos.json, recuperacao.pulo_duplo — o mesmo 0,82 dos vídeos).
static func pulo_ar_mult() -> float:
	if _pulo_ar < 0.0:
		_pulo_ar = float(ler("data/modos.json").get("recuperacao", {}).get("pulo_duplo", 0.82))
	return _pulo_ar

static var _quadros := {}

## Quadros de movimento do bicho (parado, corre, ar, pouso, esquivas; ariranha: salto), tirados dos vídeos aprovados.
static func quadros(id: String) -> Dictionary:
	if _quadros.is_empty():
		_quadros = ler("data/arena_teste/quadros.json")
	return _quadros.get(id, {})

## F5 (etapa 5): esquece o que leu, para reler data/ com o jogo aberto.
static func recarrega() -> void:
	_quadros = {}
	_pulo_ar = -1.0
