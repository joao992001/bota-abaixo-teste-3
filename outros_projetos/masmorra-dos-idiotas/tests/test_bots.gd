## Bots: partidas completas, limites de informação e personalidades.
extends "res://tests/test_base.gd"

const Bots := preload("res://ai/bot_controller.gd")
const Observation := preload("res://ai/player_observation.gd")
const PERS := ["honesto", "mentiroso", "covarde", "ganancioso", "vingativo", "calculista"]
const DIFFS := ["facil", "normal", "dificil"]


func bot_engine(n: int, seed_value: int, overrides := {}) -> Engine_:
	var e := Engine_.new(db())
	var setup: Array = []
	for i in n:
		setup.append({"name": "Bot%d" % i, "kind": "bot", "personality": PERS[(i + seed_value) % 6], "difficulty": DIFFS[(i + seed_value) % 3]})
	e.new_game(setup, db().make_config(overrides), seed_value)
	return e


func test_bot_games_complete() -> void:
	var t0 := Time.get_ticks_msec()
	var games := 0
	for n in [3, 4, 5, 6]:
		for k in 15:
			var e := bot_engine(n, 2000 + n * 50 + k)
			var bots := Bots.new()
			bots.attach(e)
			e.advance()
			bots.run_until_human(e)
			games += 1
			ok(e.s.finished, "partida de bots terminou (n=%d k=%d)" % [n, k])
			eq(e.s.metrics.integrity_errors, [], "integridade")
	print("    60 partidas de bots em %.1f s" % ((Time.get_ticks_msec() - t0) / 1000.0))


func test_bots_make_varied_decisions() -> void:
	var bluffs := 0
	var contests := 0
	var sabot := 0
	var tricks := 0
	var advs := 0
	for k in 20:
		var e := bot_engine(5, 3000 + k)
		var bots := Bots.new()
		bots.attach(e)
		e.advance()
		bots.run_until_human(e)
		for a in e.s.metrics.adventures:
			advs += 1
			bluffs += int(a.bluff)
			contests += int(a.contested)
			sabot += int(a.saboteur >= 0)
			tricks += int(a.trick != "")
	ok(bluffs > advs * 0.1 and bluffs < advs * 0.9, "blefes em frequência plausível (%d/%d)" % [bluffs, advs])
	ok(contests > advs * 0.05 and contests < advs * 0.9, "contestações plausíveis (%d/%d)" % [contests, advs])
	ok(sabot > advs * 0.2, "sabotagens acontecem (%d/%d)" % [sabot, advs])
	ok(tricks > advs * 0.1, "Truques usados (%d/%d)" % [tricks, advs])


## Os bots NUNCA recebem informação oculta: verifica a observação a cada decisão.
func test_observation_hides_secrets() -> void:
	var e := bot_engine(5, 4242)
	var bots := Bots.new()
	bots.attach(e)
	e.advance()
	var checked := 0
	while not e.s.finished:
		var p: int = int(e.s.pending.player)
		var obs := Observation.build(e, p)
		var txt := var_to_str(obs) + var_to_str(Observation.sanitize_request(e.s.pending))
		var allowed := {}
		for m in e.s.players[p].memory:
			allowed[m.uid] = true
		for uid in e.s.public_known.keys():
			allowed[uid] = true
		for uid in e.s.players[p].hand:
			allowed[uid] = true
		if not e.s.adv.is_empty() and p == int(e.s.adv.adventurer) and e.s.adv.committed != "":
			allowed[e.s.adv.committed] = true
		for opt in e.s.pending.options:
			if opt.has("card"):
				allowed[opt.card] = true
		for q in e.s.players.size():
			if q == p:
				continue
			for uid in e.s.players[q].hand:
				if not allowed.has(uid) and txt.find('"%s"' % uid) >= 0:
					failures.append("P%d vê carta %s da mão de P%d" % [p, uid, q])
			for tuid in e.s.players[q].treasures:
				if txt.find('"%s"' % tuid) >= 0:
					failures.append("P%d vê Tesouro %s de P%d" % [p, tuid, q])
		if not e.s.adv.is_empty() and p != int(e.s.adv.adventurer) and e.s.adv.committed != "" and not allowed.has(e.s.adv.committed):
			ok(txt.find('"%s"' % e.s.adv.committed) < 0, "carta comprometida alheia oculta")
		for uid in e.s.action_deck.slice(0, 5):
			if not allowed.has(uid) and txt.find('"%s"' % uid) >= 0:
				failures.append("P%d vê a ordem do monte" % p)
		checked += 1
		bots.act(e)
	ok(checked > 50, "verificou %d decisões" % checked)


func test_personalities_differ() -> void:
	# Mentirosos blefam mais que honestos (com as mesmas mãos/sementes)
	var rate := {}
	for pers in ["honesto", "mentiroso"]:
		var bl := 0
		var tot := 0
		for k in 25:
			var e := Engine_.new(db())
			var setup: Array = []
			for i in 4:
				setup.append({"name": "B%d" % i, "kind": "bot", "personality": pers, "difficulty": "normal"})
			e.new_game(setup, db().make_config(), 5000 + k)
			var bots := Bots.new()
			bots.attach(e)
			e.advance()
			bots.run_until_human(e)
			for a in e.s.metrics.adventures:
				tot += 1
				bl += int(a.bluff_initial)
		rate[pers] = float(bl) / tot
	ok(rate.mentiroso > rate.honesto, "mentiroso blefa mais (%.2f vs %.2f)" % [rate.mentiroso, rate.honesto])


func test_bot_justifications_logged_only_in_dev() -> void:
	var e := bot_engine(4, 77)
	e.dev_trace = true
	var bots := Bots.new()
	bots.attach(e)
	e.advance()
	bots.run_until_human(e)
	ok(e.s.dev_log.size() > 20, "justificativas registradas no modo dev")
	for ev in e.s.log:
		ok(ev.t.find("P(blefe)") < 0, "justificativas não vão ao histórico público")
	var e2 := bot_engine(4, 77)
	var b2 := Bots.new()
	b2.attach(e2)
	e2.advance()
	b2.run_until_human(e2)
	eq(e2.s.dev_log.size(), 0, "sem modo dev, nada registrado")
	eq(var_to_str(e2.s.results), var_to_str(e.s.results), "modo dev não altera o jogo")
