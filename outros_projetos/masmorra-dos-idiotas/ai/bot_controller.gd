## Faz os bots responderem às decisões pendentes do motor, com RNG próprio salvo no estado.
extends RefCounted

const BotAgent := preload("res://ai/bot_agent.gd")
const Observation := preload("res://ai/player_observation.gd")

var agents: Dictionary = {}
var rng := RandomNumberGenerator.new()
var last_why := ""


func attach(e) -> void:
	agents = {}
	rng.seed = int(e.s.seed) * 7919 + 17
	if int(e.s.get("bot_rng_state", 0)) != 0:
		rng.state = int(e.s.bot_rng_state)
	for p in e.n_players():
		var pl: Dictionary = e.s.players[p]
		agents[p] = BotAgent.new(e.db, pl.personality, pl.difficulty, rng)


func pending_is_bot(e) -> bool:
	return not e.s.pending.is_empty() and e.s.players[int(e.s.pending.player)].kind == "bot"


## Decide e envia a resposta do bot. Retorna {ok, id, why}.
func act(e) -> Dictionary:
	var req: Dictionary = e.s.pending
	var p: int = int(req.player)
	var obs := Observation.build(e, p)
	var r: Dictionary = agents[p].decide(obs, Observation.sanitize_request(req))
	e.s.players[p].bot_mem = obs.bot_mem
	last_why = r.why
	e.log_dev("%s [%s/%s] %s → %s: %s" % [e.pname(p), e.s.players[p].personality, e.s.players[p].difficulty, req.type, r.id, r.why])
	e.s.bot_rng_state = rng.state
	var res: Dictionary = e.submit(p, str(r.id))
	res["id"] = r.id
	res["why"] = r.why
	return res


## Roda até a partida acabar ou até uma decisão humana.
func run_until_human(e, max_decisions: int = 100000) -> void:
	var k := 0
	while pending_is_bot(e) and k < max_decisions:
		var r := act(e)
		k += 1
		if not r.ok:
			push_error("Bot enviou resposta inválida: " + str(r))
			break
