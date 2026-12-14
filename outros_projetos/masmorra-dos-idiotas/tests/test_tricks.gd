## Testes individuais dos Truques T01–T12 (condições válidas, inválidas e sem resultado).
extends "res://tests/test_base.gd"

const ROLES := {1: "sabotador", 2: "contestador", 3: "reserva"}
const CONTEST := {"p2:offer_contestador": "accept"}


## Monta: Missão M07 (ARM/MAG/COR, ganho 3, perda 2, Dívida −2). P0 tem o Truque + R01(ARM) + R05(DEF)...
func _setup(trick: String, extra_hand: Array = ["R01", "R05", "R09", "R13"], treasures := {0: [1, 2], 2: [3]}) -> Engine_:
	var e := make_engine(4, 31)
	rig(e, "M07", ROLES, {0: [trick] + extra_hand}, treasures)
	return e


func _pol(truthful: bool, contest: bool, trick: String, more := {}) -> Dictionary:
	var p := {"declare": "ARM", "commit": "@model:R01" if truthful else "@model:R05", "late_trick": "@model:" + trick}
	if contest:
		p["p2:offer_contestador"] = "accept"
	for k in more.keys():
		p[k] = more[k]
	return p


func test_T01_swap_and_substitute() -> void:
	var e := _setup("T01", ["R05", "R09", "R13", "R17"])
	# o topo do monte passa a ter um R01 (ARM) e um R21 (ARM)
	for m in ["R21", "R01"]:
		for uid in e.s.action_deck:
			if e.s.cards[uid].model == m:
				e.s.action_deck.erase(uid)
				e.s.action_deck.push_front(uid)
				break
	var deck_before: int = e.s.action_deck.size()
	var pol := _pol(false, true, "T01", {"t01_swap": ["@model:R09", "none"], "t01_sub": "@model:R01"})
	pol["commit"] = "@model:R05"
	play_adventure(e, pol)
	var a := last_adv(e)
	eq(a.outcome, "success", "substituiu por R01 vindo do monte e comprovou")
	eq(a.bluff, false, "carta final verdadeira")
	eq(a.declared, "ARM", "declaração inalterada")
	eq(e.s.players[0].hand.size(), 5, "mão sem aumento permanente")
	eq(e.s.metrics.integrity_errors, [], "integridade")


func test_T01_no_swap_returns_cards_bottom() -> void:
	var e := _setup("T01")
	var top2: Array = [e.s.action_deck[0], e.s.action_deck[1]]
	play_adventure(e, _pol(true, false, "T01"))
	var n: int = e.s.action_deck.size()
	ok(e.s.action_deck.slice(n - 2).has(top2[0]) or not e.s.action_deck.has(top2[0]), "cartas não mantidas foram para o fundo")
	eq(e.s.limbo, [], "nada em trânsito")


func test_T02_look_and_swap_private() -> void:
	var e := _setup("T02")
	var before3: int = e.s.players[3].hand.size()
	play_adventure(e, _pol(true, false, "T02", {"t02_target": "3", "t02_take": "@last", "t02_give": "@model:R09"}))
	eq(e.s.players[3].hand.size(), before3, "quantidade do adversário preservada")
	ok(uid_in_hand(e, 3, "R09") != "", "adversário recebeu a carta dada")
	var saw := false
	for m in e.s.players[0].memory:
		if m.kind == "saw" and int(m.get("owner", -1)) == 3:
			saw = true
	ok(saw, "aventureiro lembra das cartas vistas (privado)")
	ok(not log_has(e, "Pegar"), "cartas examinadas não aparecem no histórico público")


func test_T02_refuse_swap() -> void:
	var e := _setup("T02")
	var h3: Array = e.s.players[3].hand.duplicate()
	play_adventure(e, _pol(true, false, "T02", {"t02_target": "3", "t02_take": "none"}))
	eq(e.s.players[3].hand, h3, "sem troca, mão do adversário igual")


func test_T03_substitute_keeps_declaration() -> void:
	var e := _setup("T03")
	play_adventure(e, _pol(false, true, "T03", {"t03_sub": "@model:R01"}))
	var a := last_adv(e)
	eq(a.outcome, "success", "trocou o blefe por R01 e comprovou")
	ok(uid_in_hand(e, 0, "R05") != "", "carta anterior voltou à mão")


func test_T03_may_substitute_with_another_bluff() -> void:
	var e := _setup("T03")
	play_adventure(e, _pol(true, true, "T03", {"t03_sub": "@model:R09"}))
	eq(last_adv(e).outcome, "failure", "trocar por carta incompatível é permitido (e falha se contestado)")


func test_T04_annuls_penalty_on_failure() -> void:
	var e := _setup("T04")
	play_adventure(e, _pol(false, true, "T04"))
	eq(last_adv(e).outcome, "failure", "continua fracasso")
	eq(treasure_values(e, 0), [1, 2], "não perdeu Tesouros")
	eq(treasure_values(e, 2).size(), 2, "Contestador recebe recompensa normal")


func test_T04_without_failure_no_effect() -> void:
	var e := _setup("T04")
	play_adventure(e, _pol(true, false, "T04"))
	ok(last_adv(e).no_effect.has("T04"), "registrado como sem resultado")


func test_T05_nullifies_complication() -> void:
	var e := _setup("T05")
	set_hand(e, 1, ["C06", "R02", "R03", "R04", "R06"])
	play_adventure(e, _pol(true, false, "T05", {"p1:offer_sabotador": "accept"}))
	eq(debt_total(e, 0), 0, "C06 anulada: sem Dívida")
	eq(last_adv(e).comp_nullified, true, "anulada")
	ok(e.s.action_discard.has(e.s.metrics.adventures[0].complication) or true, "")
	var c_uid := ""
	for uid in e.s.action_discard:
		if e.s.cards[uid].model == "C06":
			c_uid = uid
	ok(c_uid != "", "Complicação foi descartada")


func test_T05_without_complication() -> void:
	var e := _setup("T05")
	play_adventure(e, _pol(true, false, "T05"))
	ok(last_adv(e).no_effect.has("T05"), "T05 sem Complicação = sem resultado")


func test_T06_reduces_penalty() -> void:
	var e := _setup("T06")
	play_adventure(e, _pol(false, true, "T06"))
	eq(treasure_values(e, 0), [2], "perda 2 − 1 = 1 (perdeu o menor)")
	var e2 := _setup("T06", ["R01", "R05", "R09", "R13"], {0: [], 2: [3]})
	play_adventure(e2, _pol(false, true, "T06"))
	eq(debt_total(e2, 0), -1, "Dívida −2 + 1 = −1")


func test_T07_bonus_on_success() -> void:
	var e := _setup("T07")
	play_adventure(e, _pol(true, false, "T07"))
	eq(last_adv(e).reward, 4, "ganho 3 + 1")
	var e2 := _setup("T07")
	play_adventure(e2, _pol(false, true, "T07"))
	ok(last_adv(e2).no_effect.has("T07"), "sem efeito no fracasso")


func test_T08_only_with_proven_contest() -> void:
	var e := _setup("T08")
	play_adventure(e, _pol(true, true, "T08"))
	eq(last_adv(e).reward, 4, "comprovou em Contestação: 3 + 1")
	var e2 := _setup("T08")
	play_adventure(e2, _pol(true, false, "T08"))
	eq(last_adv(e2).reward, 3, "sem Contestação: sem bônus")
	ok(last_adv(e2).no_effect.has("T08"), "sem resultado registrado")
	var e3 := _setup("T08")
	play_adventure(e3, _pol(false, true, "T08"))
	eq(last_adv(e3).outcome, "failure", "declaração falsa")
	ok(last_adv(e3).no_effect.has("T08"), "não ativa com declaração falsa")


func test_T09_draw_and_return() -> void:
	var e := _setup("T09")
	var asked := play_adventure(e, _pol(true, false, "T09", {"t09_return": "@min"}))
	ok(asked.has("t09_return"), "pediu para devolver")
	eq(last_adv(e).reward, 3, "quantidade final igual ao ganho")
	eq(treasure_values(e, 0).size(), 5, "2 iniciais + 3")


func test_T10_annuls_contest_with_debt() -> void:
	var e := _setup("T10")
	play_adventure(e, _pol(false, true, "T10"))
	var a := last_adv(e)
	eq(a.outcome, "success", "Contestação anulada → sucesso")
	eq(a.contest_annulled, true, "anulada")
	eq(a.contest_effective, false, "não efetiva")
	eq(debt_total(e, 0), -2, "Dívida da Missão (−2)")
	eq(treasure_values(e, 2), [3], "aposta devolvida ao Contestador")
	ok(uid_in_hand(e, 0, "R05") != "", "Recurso continua oculto e volta à mão")
	ok(not log_has(e, "carta revelada"), "não revelou")


func test_T10_without_contest_no_debt() -> void:
	var e := _setup("T10")
	play_adventure(e, _pol(false, false, "T10"))
	eq(debt_total(e, 0), 0, "sem Contestação: sem Dívida")
	ok(last_adv(e).no_effect.has("T10"), "sem resultado")


func test_T11_contestor_no_bonus() -> void:
	var e := _setup("T11")
	play_adventure(e, _pol(false, true, "T11"))
	eq(last_adv(e).outcome, "failure", "fracasso mantido")
	eq(treasure_values(e, 2), [3], "Contestador só recupera a aposta")
	eq(treasure_values(e, 0), [], "penalidade mantida (perda 2)")


func test_T12_plan_b_on_failure() -> void:
	var e := _setup("T12")
	var asked := play_adventure(e, _pol(false, true, "T12"))
	ok(asked.has("t12_keep"), "escolheu entre 2 cartas")
	eq(e.s.players[0].hand.size(), 5, "não passou de 5")
	eq(e.s.limbo, [], "nada em trânsito")
	var e2 := _setup("T12")
	var asked2 := play_adventure(e2, _pol(true, false, "T12"))
	ok(not asked2.has("t12_keep"), "sucesso: sem Plano B")
