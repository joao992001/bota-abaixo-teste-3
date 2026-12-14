## Regras fundamentais (seção 27 — “Regras fundamentais”).
extends "res://tests/test_base.gd"

const H0 := ["R01", "R05", "R09", "R13", "R17"]   # ARM, DEF, FOR, AGI, MAG


func _base(roles := {1: "sabotador", 2: "contestador", 3: "reserva"}) -> Engine_:
	var e := make_engine(4, 11)
	rig(e, "M01", roles, {0: H0}, {0: [1], 1: [2], 2: [3], 3: [1]})
	return e


func test_smoke_full_game_first_options() -> void:
	var e := make_engine(4, 7)
	e.advance()
	var guard := 0
	while not e.s.finished and guard < 5000:
		guard += 1
		var req: Dictionary = e.s.pending
		e.submit(int(req.player), str(req.options[0].id))
	ok(e.s.finished, "partida terminou")
	eq(e.s.metrics.adventures.size(), 16, "16 aventuras com 4 jogadores")
	eq(e.s.metrics.integrity_errors, [], "sem erros de integridade")


func test_true_declaration_no_contest() -> void:
	var e := _base()
	play_adventure(e, {"declare": "ARM", "commit": "@model:R01"})
	var a := last_adv(e)
	eq(a.outcome, "success", "sucesso")
	eq(a.bluff, false, "não foi blefe")
	eq(treasure_values(e, 0).size(), 3, "1 inicial + 2 de recompensa")
	ok(uid_in_hand(e, 0, "R01") != "", "Recurso voltou para a mão")
	ok(not log_has(e, "revelada"), "carta não revelada")


func test_false_declaration_no_contest() -> void:
	var e := _base()
	play_adventure(e, {"declare": "ARM", "commit": "@model:R05"})
	var a := last_adv(e)
	eq(a.outcome, "success", "blefe não contestado é sucesso")
	eq(a.bluff, true, "foi blefe")
	eq(treasure_values(e, 0).size(), 3, "recebeu recompensa normal")
	ok(uid_in_hand(e, 0, "R05") != "", "carta do blefe voltou para a mão")


func test_true_declaration_contested() -> void:
	var e := _base()
	play_adventure(e, {"declare": "ARM", "commit": "@model:R01", "p2:offer_contestador": "accept"})
	var a := last_adv(e)
	eq(a.outcome, "success", "sucesso")
	eq(a.contest_effective, true, "contestação efetiva")
	eq(treasure_values(e, 2), [], "Contestador perdeu a aposta")
	eq(treasure_values(e, 0).size(), 3, "aventureiro recebeu 2")
	ok(uid_in_hand(e, 0, "R01") == "", "Recurso descartado após contestação (hipótese configurável)")
	eq(e.s.treasure_deck.size(), 55, "aposta voltou ao monte (56 + 1 − 2)")


func test_false_declaration_contested() -> void:
	var e := _base()
	play_adventure(e, {"declare": "ARM", "commit": "@model:R05", "p2:offer_contestador": "accept"})
	var a := last_adv(e)
	eq(a.outcome, "failure", "fracasso")
	eq(treasure_values(e, 0), [], "perdeu 1 Tesouro (perda da M01)")
	eq(treasure_values(e, 2).size(), 2, "Contestador recupera aposta + 1")
	ok(treasure_values(e, 2).has(3), "a aposta original voltou")
	eq(debt_total(e, 0), 0, "sem Dívida (tinha Tesouro)")


func test_contestor_without_treasure_passes_to_reserve() -> void:
	var e := make_engine(4, 11)
	rig(e, "M01", {1: "sabotador", 2: "contestador", 3: "reserva"}, {0: H0}, {0: [1], 2: [], 3: [2]})
	var asked := play_adventure(e, {"commit": "@model:R05", "p3:offer_contestador": "accept"})
	var a := last_adv(e)
	eq(a.contestor, 3, "Reserva assumiu a Contestação")
	ok(log_has(e, "P2 recusou o Destino de Contestador"), "P2 recusou automaticamente")


func test_saboteur_without_complication() -> void:
	var e := make_engine(4, 11)
	rig(e, "M01", {1: "sabotador", 2: "contestador", 3: "reserva"}, {0: H0, 1: ["R02", "R03", "R04", "R06", "R07"], 3: ["C06", "R10", "R11", "R12", "R14"]})
	play_adventure(e, {"p3:offer_sabotador": "accept"})
	var a := last_adv(e)
	eq(a.saboteur, 3, "Reserva assumiu a sabotagem")
	eq(a.complication, "C06", "complicação do Reserva")


func test_all_reserves_refuse() -> void:
	var e := make_engine(5, 11)
	rig(e, "M01", {1: "sabotador", 2: "contestador", 3: "reserva", 4: "reserva"}, {0: H0})
	play_adventure(e, {})
	var a := last_adv(e)
	eq(a.saboteur, -1, "ninguém sabotou")
	eq(a.contestor, -1, "ninguém contestou")
	ok(log_has(e, "Ninguém assumiu o papel de Sabotador"), "registrou ninguém sabotador")
	ok(log_has(e, "Ninguém assumiu o papel de Contestador"), "registrou ninguém contestador")


func test_reserve_takes_at_most_one_role() -> void:
	var e := make_engine(4, 11)
	rig(e, "M01", {1: "sabotador", 2: "contestador", 3: "reserva"}, {0: H0, 3: ["C06", "R10", "R11", "R12", "R14"]}, {3: [2]})
	var asked := play_adventure(e, {"p3:offer_sabotador": "accept", "p3:offer_contestador": "accept"})
	var a := last_adv(e)
	eq(a.saboteur, 3, "P3 sabota")
	eq(a.contestor, -1, "P3 não pode também contestar")
	eq(asked.count("offer_contestador"), 1, "só P2 recebeu oferta de contestação")


func test_one_trick_limit() -> void:
	var e := make_engine(4, 11)
	rig(e, "M01", {1: "sabotador", 2: "contestador", 3: "reserva"}, {0: ["T07", "T09", "R01", "R05", "R09"]})
	var asked := play_adventure(e, {"commit": "@model:R01", "early_trick": "@model:T07"})
	ok(not asked.has("late_trick"), "sem segunda janela de Truque")
	eq(last_adv(e).trick, "T07", "Truque antecipado registrado")
	ok(uid_in_hand(e, 0, "T09") != "", "segundo Truque continua na mão")


func test_one_complication_one_contest() -> void:
	var e := make_engine(4, 11)
	rig(e, "M01", {1: "sabotador", 2: "contestador", 3: "reserva"},
		{0: H0, 1: ["C06", "C04", "R10", "R11", "R12"], 3: ["C01", "R14", "R15", "R16", "R18"]}, {2: [2], 3: [2]})
	var asked := play_adventure(e, {"p1:offer_sabotador": "accept", "p2:offer_contestador": "accept", "complication": "@model:C06"})
	eq(asked.count("complication"), 1, "uma Complicação")
	eq(asked.count("bet"), 1, "uma aposta")
	eq(asked.count("offer_sabotador"), 1, "Reserva não recebe oferta de sabotagem já ocupada")


func test_refill_to_five() -> void:
	var e := make_engine(4, 3)
	e.advance()
	for k in 5:
		play_adventure(e, {"p1:offer_sabotador": "accept", "offer_contestador": "accept", "late_trick": "@first"})
		for p in 4:
			eq(e.s.players[p].hand.size(), 5, "mão de P%d com 5 após aventura %d" % [p, k + 1])


func test_game_ends_after_four_rounds() -> void:
	for n in [3, 4, 5, 6]:
		var e := make_engine(n, 100 + n)
		e.advance()
		while not e.s.finished:
			play_adventure(e, {"offer_sabotador": "accept", "offer_contestador": "accept"})
		eq(e.s.metrics.adventures.size(), n * 4, "%d jogadores → %d aventuras" % [n, n * 4])
		eq(e.s.round, 4, "4 rodadas")
		var counts := {}
		for ad in e.s.metrics.adventures:
			counts[ad.adventurer] = counts.get(ad.adventurer, 0) + 1
		for p in n:
			eq(counts.get(p, 0), 4, "P%d foi aventureiro 4 vezes" % p)
		var ms := {}
		for ad in e.s.metrics.adventures:
			ms[ad.mission] = true
		eq(ms.size(), n * 4, "nenhuma Missão repetida")
		eq(e.s.metrics.integrity_errors, [], "integridade")


func test_three_players_no_reserves() -> void:
	var e := make_engine(3, 5)
	e.advance()
	var roles: Dictionary = e.s.adv.roles
	if roles.is_empty():
		play_adventure(e, {})
		roles = last_adv(e).roles
	var vals: Array = roles.values()
	vals.sort()
	eq(vals, ["contestador", "sabotador"], "3 jogadores: 1 Sabotador, 1 Contestador, 0 Reservas")


func test_destiny_distribution_counts() -> void:
	for n in [3, 4, 5, 6]:
		var e := make_engine(n, 40 + n)
		e.advance()
		play_adventure(e, {})
		var r: Dictionary = last_adv(e).roles
		eq(r.size(), n - 1, "papéis para N−1")
		ok(not r.has(str(last_adv(e).adventurer)), "aventureiro fora do sorteio")
		eq(r.values().count("reserva"), n - 3, "%d reservas" % (n - 3))


func test_declare_only_accepted_attributes() -> void:
	var e := _base()
	e.advance()
	var ids: Array = e.s.pending.options.map(func(o): return o.id)
	eq(ids, ["ARM", "FOR", "INT"], "opções = atributos aceitos")
	var r: Dictionary = e.submit(0, "MAG")
	eq(r.ok, false, "atributo não aceito é rejeitado")
	r = e.submit(1, "ARM")
	eq(r.ok, false, "outro jogador não pode decidir")


func test_tricks_never_prove() -> void:
	var e := make_engine(4, 11)
	rig(e, "M01", {1: "sabotador", 2: "contestador", 3: "reserva"}, {0: ["T07", "C06", "R05", "R09", "R13"]}, {2: [2]})
	play_adventure(e, {"declare": "ARM", "commit": "@model:T07", "p2:offer_contestador": "accept"})
	eq(last_adv(e).outcome, "failure", "Truque comprometido não comprova atributo")
