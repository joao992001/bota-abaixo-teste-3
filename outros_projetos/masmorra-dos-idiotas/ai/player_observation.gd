## Observação limitada de um jogador: SÓ o que ele poderia saber numa mesa real.
## Os bots recebem apenas isto (cópia), nunca o estado global do motor.
##   - a própria mão e os valores dos próprios Tesouros;
##   - informação pública (contagens, Dívidas, Missão, declaração, cartas abertas, histórico público);
##   - a própria memória privada (cartas que viu legitimamente: T01, T02, C08, C12...).
## Não inclui: mãos alheias, valores de Tesouros alheios, ordem dos montes, carta comprometida alheia,
## resultado de blefe não revelado.
extends RefCounted


static func build(e, p: int) -> Dictionary:
	var s: Dictionary = e.s
	var me: Dictionary = s.players[p]
	var hand: Array = []
	for uid in me.hand:
		var c: Dictionary = e.card(uid)
		hand.append({"uid": uid, "model": c.model, "category": c.category, "attribute": c.attribute})
	var my_t: Array = []
	for uid in me.treasures:
		my_t.append({"uid": uid, "value": int(s.treasures[uid].value)})
	var players: Array = []
	for q in s.players.size():
		var pl: Dictionary = s.players[q]
		var dt := 0
		for d in pl.debts:
			dt += int(d.value)
		players.append({"idx": q, "name": pl.name, "hand_count": pl.hand.size(),
			"treasure_count": pl.treasures.size(), "debt_total": dt})
	var obs := {
		"me": p, "n": s.players.size(), "round": s.round, "rounds": int(e.cfg("rounds", 4)),
		"adventure_no": s.adventure_no, "adventurer": s.adventurer, "hand_size": int(e.cfg("hand_size", 5)),
		"hand": hand, "my_treasures": my_t, "my_debts": me.debts.map(func(d): return int(d.value)),
		"players": players,
		"memory": me.memory.duplicate(true),
		"public_known": {},
		"public_revealed": [],
		"history": s.history.duplicate(true),
		"deck": {"action": s.action_deck.size(), "treasure": s.treasure_deck.size(), "missions": s.mission_deck.size()},
		"talk": [],
		"bot_mem": me.bot_mem,   # memória de trabalho do próprio bot (escrita só por ele)
		"adv": {},
	}
	for uid in s.public_known.keys():
		obs.public_known[uid] = {"owner": int(s.public_known[uid]), "model": s.cards[uid].model}
	for uid in s.public_revealed:
		obs.public_revealed.append(s.cards[uid].model)
	for ev in s.log:
		if ev.kind == "talk" and int(ev.adv) == int(s.adventure_no):
			obs.talk.append(ev.data.duplicate())
	var a: Dictionary = s.adv
	if not a.is_empty() and a.mission != "":
		var m: Dictionary = e.mission_data()
		var my_role: String = "aventureiro" if p == a.adventurer else str(a.roles.get(str(p), ""))
		obs.adv = {
			"mission": {"id": m.id, "attributes": m.attributes.duplicate(), "gain": int(m.gain), "loss": int(m.loss), "debt": int(m.debt)},
			"declared": a.declared, "has_committed": a.committed != "",
			"trick_present": a.trick != "",
			"trick_model": e.card(a.trick).model if (a.trick != "" and (a.trick_revealed or p == a.adventurer)) else "",
			"trick_hidden": a.trick != "" and not a.trick_revealed,
			"complication_model": e.card(a.complication).model if a.complication != "" else "",
			"saboteur": a.saboteur, "contestor": a.contestor, "bet_placed": a.bet != "",
			"roles": a.roles.duplicate(), "my_role": my_role,
			"contest_annulled": a.contest_annulled,
		}
		if p == a.adventurer and a.committed != "":
			var cc: Dictionary = e.card(a.committed)
			obs.adv["my_committed"] = {"uid": a.committed, "model": cc.model, "category": cc.category, "attribute": cc.attribute}
		if p == a.contestor and a.bet != "":
			obs.adv["my_bet_value"] = e.treasure_value(a.bet)
	return obs


## Remove da requisição o que não é do jogador (o contexto interno de retomada).
static func sanitize_request(req: Dictionary) -> Dictionary:
	var out := {}
	for k in req.keys():
		if k != "resume":
			out[k] = req[k]
	return out.duplicate(true)
