## Testes individuais das Complicações C01–C12.
extends "res://tests/test_base.gd"

const ROLES := {1: "sabotador", 2: "contestador", 3: "reserva"}


func _setup(comp: String, treasures := {0: [1, 2], 2: [3]}) -> Engine_:
	var e := make_engine(4, 51)
	rig(e, "M07", ROLES, {0: ["R01", "R05", "R09", "R13", "R17"], 1: [comp, "R02", "R03", "R04", "R06"]}, treasures)
	return e


func _pol(truthful: bool, contest: bool, more := {}) -> Dictionary:
	var p := {"declare": "ARM", "commit": "@model:R01" if truthful else "@model:R05", "p1:offer_sabotador": "accept"}
	if contest:
		p["p2:offer_contestador"] = "accept"
	for k in more.keys():
		p[k] = more[k]
	return p


func test_C01_increases_penalty() -> void:
	var e := _setup("C01", {0: [1, 2, 3, 4], 2: [3]})
	play_adventure(e, _pol(false, true))
	eq(treasure_values(e, 0), [4], "perda 2 + 1 = 3")
	var e2 := _setup("C01", {0: [], 2: [3]})
	play_adventure(e2, _pol(false, true))
	eq(debt_total(e2, 0), -3, "Dívida −2 − 1")
	var e3 := _setup("C01")
	play_adventure(e3, _pol(true, false))
	ok(last_adv(e3).no_effect.has("C01"), "sem efeito no sucesso")


func test_C02_random_discard_no_immediate_refill() -> void:
	var e := _setup("C02")
	var seen := []
	e.event_emitted.connect(func(ev):
		if ev.vis == -1 and ev.t.begins_with("Mochila Rasgada"):
			seen.append(e.s.players[0].hand.size()))
	play_adventure(e, _pol(true, false))
	eq(seen, [3], "5 − comprometida − descartada = 3 na hora do efeito")
	ok(true, "descartou 1 da mão livre, sem repor na hora")
	eq(e.s.players[0].hand.size(), 5, "reposição só no fim")
	ok(e.s.action_discard.size() >= 2, "carta foi para o descarte")


func test_C03_random_substitution() -> void:
	var e := _setup("C03")
	play_adventure(e, _pol(true, true))
	var a := last_adv(e)
	eq(a.outcome, "failure", "a carta aleatória (sem ARM na mão livre) não comprova")
	eq(a.declared, "ARM", "declaração mantida")


func test_C04_reduces_reward() -> void:
	var e := _setup("C04")
	play_adventure(e, _pol(true, false))
	eq(last_adv(e).reward, 2, "3 − 1")


func test_C05_saboteur_gains_on_success() -> void:
	var e := _setup("C05")
	var before: int = e.s.players[1].treasures.size()
	play_adventure(e, _pol(true, false))
	eq(e.s.players[1].treasures.size(), before + 1, "Sabotador +1")
	eq(last_adv(e).reward, 3, "aventureiro mantém recompensa")


func test_C06_fixed_debt_on_success() -> void:
	var e := _setup("C06")
	play_adventure(e, _pol(true, false))
	eq(debt_total(e, 0), -1, "Dívida fixa −1")
	var e2 := _setup("C06")
	play_adventure(e2, _pol(false, true))
	eq(debt_total(e2, 0), 0, "fracasso: C06 sem efeito")


func test_C07_contestor_bonus() -> void:
	var e := _setup("C07")
	play_adventure(e, _pol(false, true))
	eq(treasure_values(e, 2).size(), 3, "aposta + 1 normal + 1 C07")
	var e2 := _setup("C07")
	play_adventure(e2, _pol(true, true))
	ok(last_adv(e2).no_effect.has("C07"), "Contestador perdeu: sem efeito")


func test_C08_saboteur_swaps() -> void:
	var e := _setup("C08")
	play_adventure(e, _pol(true, false, {"c08_take": "@last", "c08_give": "@model:R02"}))
	ok(uid_in_hand(e, 0, "R02") != "", "aventureiro recebeu R02")
	eq(e.s.players[1].hand.size(), 5, "Sabotador com 5 após reposição")
	var committed_seen := false
	for m in e.s.players[1].memory:
		if m.where == "committed":
			committed_seen = true
	ok(not committed_seen, "C08 nunca mostra a carta comprometida")


func test_C09_reveals_hand_card() -> void:
	var e := _setup("C09")
	play_adventure(e, _pol(true, false))
	eq(e.s.public_known.size(), 1, "uma carta revelada publicamente")
	var uid: String = e.s.public_known.keys()[0]
	ok(e.s.players[0].hand.has(uid), "carta continua na mão")


func test_C10_discards_without_contest() -> void:
	var e := _setup("C10")
	play_adventure(e, _pol(true, false))
	eq(uid_in_hand(e, 0, "R01"), "", "Recurso descartado mesmo sem Contestação")
	ok(log_has(e, "sem ser revelada"), "continua oculto")


func test_C11_adventurer_chooses_treasure() -> void:
	var e := _setup("C11")
	var before: int = e.s.players[1].treasures.size()
	var asked := play_adventure(e, _pol(true, false, {"c11_give": "@min"}))
	ok(asked.has("c11_give"), "aventureiro escolhe")
	eq(e.s.players[1].treasures.size(), before + 1, "Sabotador recebe 1")
	eq(treasure_values(e, 0).size(), 4, "2 antigos + 3 − 1")


func test_C11_single_treasure_and_zero() -> void:
	var e := make_engine(4, 51)
	rig(e, "M02", ROLES, {0: ["R13", "R05", "R09", "R01", "R17"], 1: ["C11", "R02", "R03", "R04", "R06"]}, {0: [5]})
	var asked := play_adventure(e, {"declare": "AGI", "commit": "@model:R13", "p1:offer_sabotador": "accept"})
	ok(not asked.has("c11_give"), "recompensa de 1 é entregue sem escolha")
	eq(treasure_values(e, 0), [5], "Tesouro antigo não é tocado")


func test_C12_private_peek_and_message() -> void:
	var e := _setup("C12")
	var asked := play_adventure(e, _pol(false, false, {"c12_message": "lying"}))
	var seen := false
	for m in e.s.players[1].memory:
		if m.where == "committed" and m.model == "R05":
			seen = true
	ok(seen, "Sabotador viu a carta comprometida")
	ok(asked.has("c12_message"), "pôde falar com a mesa")
	ok(log_has(e, "opinião, não confirmada"), "mensagem marcada como opinião")
	ok(not log_has(e, "Espada") and not log_has(e, "Escudo Furado"), "conteúdo não revelado publicamente")
	eq(e.s.metrics.c12_info_after_contest, 1, "registrado: informação chegou depois da janela de Contestação")
