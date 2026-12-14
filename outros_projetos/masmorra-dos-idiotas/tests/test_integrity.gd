## Integridade em partidas completas com decisões aleatórias, quantidades físicas e salvamento.
extends "res://tests/test_base.gd"


func _random_game(n: int, seed_value: int, overrides := {}) -> Engine_:
	var e := make_engine(n, seed_value, overrides)
	var r := RandomNumberGenerator.new()
	r.seed = seed_value * 7 + 3
	e.advance()
	var guard := 0
	while not e.s.finished and guard < 20000:
		guard += 1
		var req: Dictionary = e.s.pending
		var o: Dictionary = req.options[r.randi_range(0, req.options.size() - 1)]
		var res: Dictionary = e.submit(int(req.player), str(o.id))
		if not res.ok:
			failures.append("submit: " + res.error)
			break
		for p in n:
			if e.s.players[p].hand.size() > 5:
				failures.append("mão acima de 5")
	ok(e.s.finished, "partida terminou (n=%d seed=%d)" % [n, seed_value])
	return e


func test_physical_counts() -> void:
	var e := make_engine(4, 1)
	var cats := {}
	for uid in e.s.cards.keys():
		var c: String = e.s.cards[uid].category
		cats[c] = cats.get(c, 0) + 1
	eq(e.s.cards.size(), 136, "136 cartas de Ação")
	eq(cats.get("resource", 0), 80, "80 Recursos")
	eq(cats.get("trick", 0), 28, "28 Truques")
	eq(cats.get("complication", 0), 28, "28 Complicações")
	eq(e.s.treasures.size(), 60, "60 Tesouros")
	eq(e.db.missions.size(), 24, "24 Missões")
	var per_attr := {}
	for rid in e.db.resource_ids:
		var at: String = e.db.models[rid].attribute
		per_attr[at] = per_attr.get(at, 0) + 1
	for at in per_attr.keys():
		eq(per_attr[at], 10, "10 Recursos de " + at)
	var values := {}
	for uid in e.s.treasures.keys():
		var v: int = e.s.treasures[uid].value
		values[v] = values.get(v, 0) + 1
	eq(values, {1: 17, 2: 17, 3: 13, 4: 8, 5: 5}, "distribuição de Tesouros")
	for p in 4:
		eq(e.s.players[p].hand.size(), 5, "5 cartas iniciais")
		eq(e.s.players[p].treasures.size(), 1, "1 Tesouor inicial")
		eq(e.s.players[p].debts, [], "Dívidas zeradas")


func test_random_games_all_player_counts() -> void:
	var count := 0
	for n in [3, 4, 5, 6]:
		for k in 25:
			var e := _random_game(n, 500 + n * 100 + k)
			count += 1
			eq(e.s.metrics.integrity_errors, [], "integridade n=%d k=%d" % [n, k])
			eq(e.s.metrics.adventures.size(), n * 4, "aventuras n=%d" % n)
	eq(count, 100, "100 partidas aleatórias")


func test_random_games_variant_rules() -> void:
	var variants := [{"partial_loss_mode": "debt_instead"}, {"loss_choice": "random"}, {"treasure_return": "bottom"},
		{"t01_return": "shuffle"}, {"discard_committed_on_contest": false}, {"allow_any_card_commit": false},
		{"destiny_timing": "start"}, {"c12_timing": "immediate"}, {"c02_discard_visibility": "public"},
		{"rounds": 5, "reuse_missions_if_needed": true}, {"hand_size": 4}]
	for i in variants.size():
		var e := _random_game(6 if i == 9 else 4, 900 + i, variants[i])
		eq(e.s.metrics.integrity_errors, [], "integridade variante %s" % str(variants[i]))


func test_save_load_resumes_identically() -> void:
	var a := make_engine(5, 4242)
	var r := RandomNumberGenerator.new()
	r.seed = 99
	a.advance()
	var answers: Array = []
	var saved := ""
	while not a.s.finished:
		var req: Dictionary = a.s.pending
		var id := str(req.options[r.randi_range(0, req.options.size() - 1)].id)
		answers.append(id)
		a.submit(int(req.player), id)
		if answers.size() == 37:
			saved = a.to_text()
	var b := Engine_.new(db())
	ok(b.from_text(saved), "carregou o salvamento")
	var idx := 37
	while not b.s.finished and idx < answers.size():
		var res: Dictionary = b.submit(int(b.s.pending.player), answers[idx])
		ok(res.ok, "resposta %d aceita após carregar" % idx)
		idx += 1
	ok(b.s.finished, "partida carregada terminou")
	eq(b.s.results.map(func(x): return [x.name, x.net]), a.s.results.map(func(x): return [x.name, x.net]), "mesmo resultado após salvar/carregar")
	eq(b.s.metrics.adventures.size(), a.s.metrics.adventures.size(), "sem aventura repetida ou recompensa duplicada")
	eq(var_to_str(b.s.treasure_deck), var_to_str(a.s.treasure_deck), "mesmo estado dos montes")


func test_determinism_same_seed() -> void:
	var r1 := _random_game(4, 777)
	var r2 := _random_game(4, 777)
	eq(var_to_str(r1.s.results), var_to_str(r2.s.results), "mesma semente + mesmas decisões = mesmo resultado")
