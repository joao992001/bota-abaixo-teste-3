## Laboratório: roda partidas completas só de bots, sem renderização, em lotes (para a UI não travar).
extends RefCounted

const GameEngine := preload("res://core/game_engine.gd")
const Bots := preload("res://ai/bot_controller.gd")
const CardDB := preload("res://core/card_db.gd")

const PERSONALITIES := ["honesto", "mentiroso", "covarde", "ganancioso", "vingativo", "calculista"]
const DIFFICULTIES := ["facil", "normal", "dificil"]

var db: CardDB
var label := "A"
var games_total := 100
var players_min := 4
var players_max := 4
var personalities: Array = []      # vazio = sorteadas entre as 6
var difficulty := "normal"         # "misto" = sorteada
var overrides: Dictionary = {}
var seed_base := 1000
var integrity_each_adventure := false

var done := 0
var records: Array = []
var errors: Array = []


func _init(card_db: CardDB = null) -> void:
	db = card_db
	if db == null:
		db = CardDB.new()
		db.load_all()


func reset() -> void:
	done = 0
	records = []
	errors = []


func finished() -> bool:
	return done >= games_total


## Roda até `count` partidas (ou até `budget_ms`). Retorna quantas rodou.
func run_batch(count: int, budget_ms: int = 0) -> int:
	var t0 := Time.get_ticks_msec()
	var k := 0
	while k < count and done < games_total:
		records.append(run_one(seed_base + done))
		done += 1
		k += 1
		if budget_ms > 0 and Time.get_ticks_msec() - t0 > budget_ms:
			break
	return k


## A mesma semente gera os mesmos jogadores/personalidades em A e B (comparação justa).
func setup_for(seed_value: int) -> Array:
	var r := RandomNumberGenerator.new()
	r.seed = seed_value * 31 + 7
	var n := r.randi_range(players_min, players_max)
	var setup: Array = []
	for i in n:
		var pers: String = personalities[i % personalities.size()] if not personalities.is_empty() else PERSONALITIES[r.randi_range(0, 5)]
		var dif: String = DIFFICULTIES[r.randi_range(0, 2)] if difficulty == "misto" else difficulty
		setup.append({"name": "%s-%d" % [pers.substr(0, 4), i + 1], "kind": "bot", "personality": pers, "difficulty": dif})
	return setup


func run_one(seed_value: int) -> Dictionary:
	var e := GameEngine.new(db)
	var cfg := db.make_config(overrides)
	cfg["integrity_checks"] = integrity_each_adventure
	e.new_game(setup_for(seed_value), cfg, seed_value)
	var bots := Bots.new()
	bots.attach(e)
	e.advance()
	bots.run_until_human(e, 20000)
	const Integrity := preload("res://core/integrity.gd")
	var errs: Array = e.s.metrics.integrity_errors.duplicate()
	errs += Integrity.check(e, true)
	if not e.s.finished:
		errs.append("partida não terminou")
	if not errs.is_empty():
		errors.append({"seed": seed_value, "errors": errs})
	var players: Array = []
	for p in e.n_players():
		players.append({"personality": e.s.players[p].personality, "difficulty": e.s.players[p].difficulty,
			"seat": (p - int(e.s.first_adventurer) + e.n_players()) % e.n_players()})
	return {
		"seed": seed_value, "n": e.n_players(), "finished": e.s.finished, "results": e.s.results,
		"players": players, "adventures": e.s.metrics.adventures, "round_scores": e.s.metrics.round_scores,
		"action_reshuffles": e.s.metrics.action_reshuffles, "action_shortage": e.s.metrics.action_shortage,
		"treasure_shortage": e.s.metrics.treasure_shortage, "treasure_empty_events": e.s.metrics.treasure_empty_events,
		"c12_before": e.s.metrics.c12_info_before_contest, "c12_after": e.s.metrics.c12_info_after_contest,
		"debug_tainted": e.s.debug_tainted, "errors": errs,
	}
