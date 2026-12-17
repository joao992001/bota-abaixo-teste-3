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

## Executável de teste (tools/exportar.sh capivaras): data/arena_teste/executavel.json só existe na cópia do build.
static func exe() -> Dictionary:
	if not FileAccess.file_exists("res://data/arena_teste/executavel.json"):
		return {}
	return ler("data/arena_teste/executavel.json")

## Quem entra em campo: os 4 bichos, ou o elenco do executável (ex.: 4 capivaras).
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
