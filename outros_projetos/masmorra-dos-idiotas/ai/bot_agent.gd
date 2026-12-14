## Agente de um bot: personalidade + dificuldade (de data/bot_profiles.json) sobre o motor de decisão.
extends RefCounted

const DecisionEngine := preload("res://ai/decision_engine.gd")
const Observation := preload("res://ai/player_observation.gd")

var brain: DecisionEngine
var personality_id: String
var difficulty_id: String


func _init(card_db, personality: String, difficulty: String, rng: RandomNumberGenerator) -> void:
	personality_id = personality
	difficulty_id = difficulty
	var profs: Dictionary = card_db.bot_profiles.personalities
	var diffs: Dictionary = card_db.bot_profiles.difficulties
	var pr: Dictionary = profs.get(personality, profs["calculista"])
	var df: Dictionary = diffs.get(difficulty, diffs["normal"])
	brain = DecisionEngine.new(card_db, pr, df, rng)


## Recebe apenas a observação limitada e a requisição sem contexto interno.
func decide(obs: Dictionary, req: Dictionary) -> Dictionary:
	var r: Dictionary = brain.decide(obs, req)
	# segurança: a resposta precisa ser uma opção válida
	var ids: Array = req.options.map(func(o): return str(o.id))
	if not ids.has(str(r.id)):
		r = {"id": ids[0], "why": "fallback (resposta inválida: %s)" % str(r.id)}
	return r
