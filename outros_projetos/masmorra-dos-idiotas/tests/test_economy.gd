## Economia (Tesouros, Dívidas, montes).
extends "res://tests/test_base.gd"

const ROLES := {1: "sabotador", 2: "contestador", 3: "reserva"}
const HAND := ["R01", "R05", "R09", "R13", "R17"]
const LIE := {"declare": "ARM", "commit": "@model:R05", "p2:offer_contestador": "accept"}


func test_fail_without_treasure_gets_mission_debt() -> void:
	var e := make_engine(4, 2)
	rig(e, "M06", ROLES, {0: HAND}, {0: [], 2: [1]})     # M06: FOR, AGI; perda 3; Dívida −3
	play_adventure(e, {"declare": "FOR", "commit": "@model:R05", "p2:offer_contestador": "accept"})
	eq(debt_total(e, 0), -3, "Dívida da Missão")
	eq(e.s.players[0].debts[0].source, "fracasso em Bola de Pedra", "origem registrada")


func test_fail_with_enough_treasures_owner_chooses() -> void:
	var e := make_engine(4, 2)
	rig(e, "M06", ROLES, {0: HAND}, {0: [1, 2, 4, 5], 2: [1]})
	play_adventure(e, {"declare": "FOR", "commit": "@model:R05", "p2:offer_contestador": "accept", "lose_treasure": "@min"})
	eq(treasure_values(e, 0), [5], "perdeu 3 cartas, escolhendo as menores")
	eq(debt_total(e, 0), 0, "sem Dívida")


func test_fail_with_insufficient_treasures() -> void:
	var e := make_engine(4, 2)
	rig(e, "M06", ROLES, {0: HAND}, {0: [2, 3], 2: [1]})
	play_adventure(e, {"declare": "FOR", "commit": "@model:R05", "p2:offer_contestador": "accept"})
	eq(treasure_values(e, 0), [], "perde só os disponíveis")
	eq(debt_total(e, 0), 0, "sem Dívida (lose_available)")
	var e2 := make_engine(4, 2, {"partial_loss_mode": "debt_instead"})
	rig(e2, "M06", ROLES, {0: HAND}, {0: [2, 3], 2: [1]})
	play_adventure(e2, {"declare": "FOR", "commit": "@model:R05", "p2:offer_contestador": "accept"})
	eq(treasure_values(e2, 0), [2, 3], "debt_instead: mantém os Tesouros")
	eq(debt_total(e2, 0), -3, "debt_instead: recebe a Dívida")


func test_random_loss_choice() -> void:
	var e := make_engine(4, 2, {"loss_choice": "random"})
	rig(e, "M06", ROLES, {0: HAND}, {0: [1, 2, 4, 5], 2: [1]})
	var asked := play_adventure(e, {"declare": "FOR", "commit": "@model:R05", "p2:offer_contestador": "accept"})
	ok(not asked.has("lose_treasure"), "perda aleatória não pergunta")
	eq(treasure_values(e, 0).size(), 1, "perdeu 3")


func test_reward_reduced_to_zero_is_success() -> void:
	var e := make_engine(4, 2)
	rig(e, "M02", ROLES, {0: ["R13", "R05", "R09", "R01", "R17"], 1: ["C04", "R02", "R03", "R04", "R06"]}, {0: [1]})
	play_adventure(e, {"declare": "AGI", "commit": "@model:R13", "p1:offer_sabotador": "accept"})
	var a := last_adv(e)
	eq(a.outcome, "success", "ainda é sucesso")
	eq(a.reward, 0, "recompensa zero")
	eq(treasure_values(e, 0), [1], "nada recebido")


func test_debts_accumulate_and_negative_score() -> void:
	var e := make_engine(3, 9)
	e.s.first_adventurer = 0
	rig(e, "M20", {1: "sabotador", 2: "contestador"}, {0: HAND}, {0: [], 2: [1]})  # M20 Dívida −4
	play_adventure(e, {"declare": "FER", "commit": "@model:R05", "p2:offer_contestador": "accept"})
	eq(debt_total(e, 0), -4, "primeira Dívida")
	e.debug_set_debts(0, [4, 2, 1])
	eq(debt_total(e, 0), -7, "Dívidas acumulam além de 5 no total")
	const Scoring := preload("res://core/scoring.gd")
	eq(Scoring.net_score(e, 0), -7 + treasure_values(e, 0).reduce(func(x, y): return x + y, 0), "pontuação líquida pode ser negativa")
	for d in e.s.players[0].debts:
		ok(absi(int(d.value)) <= 5, "Dívida individual ≤ 5")


func test_treasure_deck_empty() -> void:
	var e := make_engine(4, 2)
	rig(e, "M03", ROLES, {0: ["R26", "R05", "R09", "R01", "R17"]})   # M03: ganho 3
	# deixa só 1 Tesouro no monte (move o resto para P3)
	while e.s.treasure_deck.size() > 1:
		e.s.players[3].treasures.append(e.s.treasure_deck.pop_front())
	play_adventure(e, {"declare": "FER", "commit": "@model:R26"})
	eq(last_adv(e).reward, 1, "recebeu só o disponível")
	eq(e.s.metrics.treasure_shortage, 2, "falta registrada")
	ok(e.s.metrics.treasure_empty_events >= 1, "evento de monte vazio")
	eq(e.s.metrics.integrity_errors, [], "nada fictício")


func test_action_deck_reshuffle() -> void:
	var e := make_engine(4, 2)
	rig(e, "M01", ROLES, {0: HAND}, {2: [1]})
	# esvazia o monte para o descarte
	e.s.action_discard += e.s.action_deck
	e.s.action_deck = []
	play_adventure(e, LIE)
	ok(e.s.metrics.action_reshuffles >= 1, "reembaralhou descartes")
	eq(e.s.players[0].hand.size(), 5, "mão reposta")
	eq(e.s.metrics.integrity_errors, [], "integridade")


func test_no_negative_treasures_and_public_counts() -> void:
	var e := make_engine(5, 21)
	e.advance()
	while not e.s.finished:
		play_adventure(e, {"offer_sabotador": "accept", "offer_contestador": "accept", "late_trick": "@first"})
	for uid in e.s.treasures.keys():
		ok(int(e.s.treasures[uid].value) > 0, "Tesouro positivo")
	eq(e.s.metrics.integrity_errors, [], "integridade")
