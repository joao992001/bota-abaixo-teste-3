## Interações entre efeitos (seção 16) e matriz 12 Truques × 12 Complicações.
extends "res://tests/test_base.gd"

const ROLES := {1: "sabotador", 2: "contestador", 3: "reserva"}


func _setup(trick: String, comp: String, treasures := {0: [1, 2], 2: [3]}, seed_value := 61) -> Engine_:
	var e := make_engine(4, seed_value)
	rig(e, "M07", ROLES, {0: [trick, "R01", "R05", "R09", "R13"], 1: [comp, "R02", "R03", "R04", "R06"]}, treasures)
	return e


func _pol(truthful: bool, contest: bool, trick: String, more := {}) -> Dictionary:
	var p := {"declare": "ARM", "commit": "@model:R01" if truthful else "@model:R05",
		"late_trick": "@model:" + trick, "p1:offer_sabotador": "accept"}
	if contest:
		p["p2:offer_contestador"] = "accept"
	for k in more.keys():
		p[k] = more[k]
	return p


func test_T05_vs_complications() -> void:
	for c in ["C02", "C04", "C06", "C10", "C11", "C05"]:
		var e := _setup("T05", c)
		var t1: int = e.s.players[1].treasures.size()
		play_adventure(e, _pol(true, false, "T05"))
		var a := last_adv(e)
		eq(a.comp_nullified, true, c + " anulada")
		eq(a.reward, 3, c + ": recompensa intacta")
		eq(debt_total(e, 0), 0, c + ": sem Dívida")
		eq(e.s.players[1].treasures.size(), t1, c + ": Sabotador não ganhou nada")
		if c == "C10":
			ok(uid_in_hand(e, 0, "R01") != "", "C10 anulada: Recurso volta à mão")


func test_T03_then_C03() -> void:
	var e := _setup("T03", "C03")
	play_adventure(e, _pol(false, false, "T03", {"t03_sub": "@model:R01"}))
	var i_t3 := -1
	var i_c3 := -1
	for i in e.s.log.size():
		var t: String = e.s.log[i].t
		if t.find("substituiu a carta comprometida") >= 0 and i_t3 < 0:
			i_t3 = i
		if t.begins_with("Pânico Repentino"):
			i_c3 = i
	ok(i_t3 >= 0 and i_c3 > i_t3, "T03 resolve antes de C03")
	ok(uid_in_hand(e, 0, "R01") != "", "C03 devolveu à mão a carta posta pelo T03")


func test_T10_with_C06_debts_accumulate() -> void:
	var e := _setup("T10", "C06")
	play_adventure(e, _pol(false, true, "T10"))
	eq(last_adv(e).outcome, "success", "sucesso")
	eq(debt_total(e, 0), -3, "−2 (T10) e −1 (C06)")
	eq(e.s.players[0].debts.size(), 2, "duas Dívidas separadas com origem")


func test_T07_with_C04() -> void:
	var e := _setup("T07", "C04")
	play_adventure(e, _pol(true, false, "T07"))
	eq(last_adv(e).reward, 3, "3 + 1 − 1")
	var e2 := make_engine(4, 61)
	rig(e2, "M02", ROLES, {0: ["T07", "R13", "R05", "R09", "R01"], 1: ["C04", "R02", "R03", "R04", "R06"]}, {0: [1]})
	play_adventure(e2, {"declare": "AGI", "commit": "@model:R13", "late_trick": "@model:T07", "p1:offer_sabotador": "accept"})
	eq(last_adv(e2).reward, 1, "1 + 1 − 1, nunca negativo")


func test_T04_with_C01() -> void:
	var e := _setup("T04", "C01")
	play_adventure(e, _pol(false, true, "T04"))
	eq(treasure_values(e, 0), [1, 2], "C01 não recria penalidade anulada")
	eq(debt_total(e, 0), 0, "sem Dívida")


func test_T06_with_C01() -> void:
	var e := _setup("T06", "C01", {0: [1, 2, 3], 2: [3]})
	play_adventure(e, _pol(false, true, "T06"))
	eq(treasure_values(e, 0), [3], "2 − 1 + 1 = 2 perdidos")
	var e2 := _setup("T06", "C01", {0: [], 2: [3]})
	play_adventure(e2, _pol(false, true, "T06"))
	eq(debt_total(e2, 0), -2, "Dívida: 2 − 1 + 1")


func test_T11_with_C07() -> void:
	var e := _setup("T11", "C07")
	play_adventure(e, _pol(false, true, "T11"))
	eq(treasure_values(e, 2).size(), 2, "aposta + C07, sem o adicional normal")


func test_T09_with_C11() -> void:
	var e := _setup("T09", "C11")
	var returned := [""]
	var c11_opts := []
	var pol := _pol(true, false, "T09", {
		"t09_return": func(req, eng):
			var best = req.options[0]
			for o in req.options:
				if eng.treasure_value(o.treasure) < eng.treasure_value(best.treasure):
					best = o
			returned[0] = best.id
			return best.id,
		"c11_give": func(req, _eng):
			c11_opts.append_array(req.options.map(func(o): return o.id))
			return req.options[0].id,
	})
	play_adventure(e, pol)
	ok(returned[0] != "", "T09 devolveu")
	ok(not c11_opts.has(returned[0]), "C11 não oferece o Tesouro já devolvido")
	eq(c11_opts.size(), 3, "C11 escolhe entre os 3 restantes da recompensa")


func test_C10_without_contest_stays_hidden() -> void:
	var e := _setup("T07", "C10")
	play_adventure(e, _pol(false, false, "T07"))
	eq(uid_in_hand(e, 0, "R05"), "", "descartado")
	eq(last_adv(e).contest_effective, false, "sem revelação")


func test_T12_with_C02() -> void:
	var e := _setup("T12", "C02")
	var asked := play_adventure(e, _pol(false, true, "T12"))
	ok(asked.has("t12_keep"), "Plano B na reposição")
	eq(e.s.players[0].hand.size(), 5, "mão volta a 5, nunca 6")
	eq(e.s.metrics.integrity_errors, [], "integridade")


## Matriz completa: 12 × 12 × 3 cenários (sem Contestação; verdadeira contestada; falsa contestada).
func test_matrix_144_combinations() -> void:
	var tricks := ["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10", "T11", "T12"]
	var comps := ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10", "C11", "C12"]
	var scen := [[true, false], [true, true], [false, true]]
	var runs := 0
	for t in tricks:
		for c in comps:
			for sc in scen:
				var e := _setup(t, c, {0: [1, 2], 2: [3]}, 1000 + runs)
				play_adventure(e, _pol(sc[0], sc[1], t))
				runs += 1
				var tag := "%s×%s %s/%s" % [t, c, "V" if sc[0] else "F", "cont" if sc[1] else "livre"]
				eq(e.s.metrics.adventures.size(), 1, tag + ": aventura concluída")
				eq(e.s.metrics.integrity_errors, [], tag + ": integridade")
				var a := last_adv(e)
				eq(a.trick, t, tag + ": Truque usado")
				eq(a.complication, c, tag + ": Complicação usada")
				for p in 4:
					eq(e.s.players[p].hand.size(), 5, tag + ": mão de P%d" % p)
				# Resultado esperado quando nenhuma troca de carta acontece
				if c != "C03" and t != "T10":
					var expect := "failure" if (sc[1] and not sc[0]) else "success"
					eq(a.outcome, expect, tag + ": resultado")
				if t == "T10" and sc[1]:
					eq(a.outcome, "success", tag + ": T10 anula a Contestação")
				if t == "T05":
					eq(a.comp_nullified, true, tag + ": T05 anula")
	eq(runs, 432, "432 aventuras na matriz")
