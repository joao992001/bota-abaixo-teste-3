## Base dos testes headless: asserções, montagem de cenários e políticas de decisão roteirizadas.
extends RefCounted

const Engine_ := preload("res://core/game_engine.gd")
const CardDB := preload("res://core/card_db.gd")

static var _db: CardDB = null

var failures: Array = []
var checks := 0


func db() -> CardDB:
	if _db == null:
		_db = CardDB.new()
		_db.load_all()
	return _db


func ok(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		failures.append(msg)


func eq(a: Variant, b: Variant, msg: String) -> void:
	checks += 1
	if a != b:
		failures.append("%s (obtido %s, esperado %s)" % [msg, str(a), str(b)])


## Motor com n bots (os bots não decidem nada aqui: as políticas roteirizadas decidem).
func make_engine(n: int = 4, seed_value: int = 1, overrides: Dictionary = {}) -> Engine_:
	var e := Engine_.new(db())
	var setup: Array = []
	for i in n:
		setup.append({"name": "P%d" % i, "kind": "bot"})
	e.new_game(setup, db().make_config(overrides), seed_value)
	e.s.first_adventurer = 0
	return e


## Prepara a 1ª aventura: Missão, papéis e mãos exatas (modelos), antes de começar.
func rig(e: Engine_, mission: String, roles: Dictionary, hands: Dictionary = {}, treasures: Dictionary = {}) -> void:
	e.s.debug["force_mission"] = mission
	var r := {}
	for k in roles.keys():
		r[str(k)] = roles[k]
	e.s.debug["force_roles"] = r
	for p in hands.keys():
		set_hand(e, int(p), hands[p])
	for p in treasures.keys():
		ok(e.debug_set_treasures(int(p), treasures[p]), "rig: Tesouros %s" % str(treasures[p]))


func set_hand(e: Engine_, p: int, models: Array) -> void:
	var s: Dictionary = e.s
	for uid in s.players[p].hand:
		s.action_deck.append(uid)
	s.players[p].hand = []
	for m in models:
		var found := ""
		for uid in s.action_deck:
			if s.cards[uid].model == m:
				found = uid
				break
		if found == "":
			for q in s.players.size():
				if q == p:
					continue
				for uid in s.players[q].hand:
					if s.cards[uid].model == m:
						found = uid
						s.players[q].hand.erase(uid)
						# repõe a mão de q com uma carta neutra do monte
						for d in s.action_deck:
							if not models.has(s.cards[d].model):
								s.players[q].hand.append(d)
								s.action_deck.erase(d)
								break
						break
				if found != "":
					break
		else:
			s.action_deck.erase(found)
		ok(found != "", "set_hand: modelo %s disponível" % m)
		if found != "":
			s.players[p].hand.append(found)


func uid_in_hand(e: Engine_, p: int, model: String) -> String:
	for uid in e.s.players[p].hand:
		if e.s.cards[uid].model == model:
			return uid
	return ""


func hand_models(e: Engine_, p: int) -> Array:
	return e.s.players[p].hand.map(func(u): return e.s.cards[u].model)


func treasure_values(e: Engine_, p: int) -> Array:
	var v: Array = e.s.players[p].treasures.map(func(u): return int(e.s.treasures[u].value))
	v.sort()
	return v


func debt_total(e: Engine_, p: int) -> int:
	var t := 0
	for d in e.s.players[p].debts:
		t += int(d.value)
	return t


const DEFAULT_POLICY := {
	"declare": "@first", "commit": "@first", "early_trick": "none", "late_trick": "none",
	"offer_sabotador": "decline", "offer_contestador": "decline", "complication": "@first", "bet": "@min",
	"t01_swap": "none", "t01_sub": "none", "t03_sub": "none", "t02_target": "@first", "t02_take": "none",
	"t02_give": "@first", "lose_treasure": "@min", "t09_return": "@min", "c11_give": "@min",
	"t12_keep": "@first", "c08_take": "none", "c08_give": "@first", "c12_message": "secret",
}


## Resolve um token de política para um id de opção.
func resolve(e: Engine_, req: Dictionary, token: Variant) -> String:
	var opts: Array = req.options
	if token is Callable:
		return token.call(req, e)
	var t := str(token)
	if t == "@first":
		return str(opts[0].id)
	if t == "@last":
		return str(opts[opts.size() - 1].id)
	if t == "@min" or t == "@max":
		var best = null
		for o in opts:
			if o.has("treasure"):
				var v: int = e.treasure_value(o.treasure)
				if best == null or (t == "@min" and v < e.treasure_value(best.treasure)) or (t == "@max" and v > e.treasure_value(best.treasure)):
					best = o
		return str(best.id) if best != null else str(opts[0].id)
	if t.begins_with("@model:"):
		var m := t.substr(7)
		for o in opts:
			if o.has("card") and e.s.cards[o.card].model == m:
				return str(o.id)
		return "__missing_" + m
	for o in opts:
		if str(o.id) == t:
			return t
	# fallback: "decline"/"none" pedidos mas indisponíveis
	return str(opts[0].id)


## Joga a aventura atual até a próxima começar (ou a partida acabar).
## policy: type -> token | Array de tokens (consumidos em ordem) ; por jogador: "p2:offer_contestador".
func play_adventure(e: Engine_, policy: Dictionary = {}) -> Array:
	var asked: Array = []
	if e.s.queue.size() > 0 and e.s.pending.is_empty() and e.s.adventure_no == 0:
		e.advance()
	var no: int = e.s.adventure_no
	var queues := {}
	for k in policy.keys():
		if policy[k] is Array:
			queues[k] = policy[k].duplicate()
	var guard := 0
	while not e.s.pending.is_empty() and int(e.s.pending.adventure) == no:
		guard += 1
		if guard > 200:
			failures.append("play_adventure: laço")
			break
		var req: Dictionary = e.s.pending
		asked.append(req.type)
		var key_p := "p%d:%s" % [int(req.player), req.type]
		var token: Variant = null
		for key in [key_p, req.type]:
			if queues.has(key) and not queues[key].is_empty():
				token = queues[key].pop_front()
				break
			if policy.has(key) and not (policy[key] is Array):
				token = policy[key]
				break
		if token == null:
			token = DEFAULT_POLICY.get(req.type, "@first")
		var id := resolve(e, req, token)
		var r: Dictionary = e.submit(int(req.player), id)
		if not r.ok:
			failures.append("submit falhou em %s: %s" % [req.type, r.error])
			break
	return asked


func last_adv(e: Engine_) -> Dictionary:
	return e.s.metrics.adventures[e.s.metrics.adventures.size() - 1]


func log_has(e: Engine_, fragment: String) -> bool:
	for ev in e.s.log:
		if ev.t.find(fragment) >= 0:
			return true
	return false
