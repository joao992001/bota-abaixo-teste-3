## Resolução de uma aventura e sistema explícito de interação entre efeitos.
##
## Truques e Complicações NÃO aplicam recompensas/penalidades diretamente: eles registram
## modificadores em adv.mods (t04, t06, t07, ...). Esta classe aplica os modificadores numa
## ordem fixa e documentada — é o único lugar onde as interações entre cartas são decididas.
##
## Interações (ver docs/rules.md §Interações):
##  - T05 anula a Complicação inteira (adv.comp_nullified) antes de ela resolver.
##  - T10 anula a Contestação antes de ela resolver (aposta volta, Dívida da Missão).
##  - Recompensa = ganho + T07 + T08(se comprovou numa Contestação efetiva) − C04, mínimo 0.
##  - T09 resolve antes de C11; C11 só escolhe entre Tesouros ainda em adv.reward.
##  - Penalidade: T04 anula (C01 não recria); senão base − T06 + C01, mínimo 0.
##  - Contestador vencedor: recupera aposta; +1 se não houver T11; +1 por C07 (independente de T11).
extends RefCounted

const CardDB := preload("res://core/card_db.gd")


func resolve_trick(e, _st: Dictionary) -> void:
	e.set_phase("resolucao_truque")
	var a: Dictionary = e.s.adv
	a.mods = {}
	if a.trick == "":
		return
	if a.trick_early and not a.trick_revealed:
		a.trick_revealed = true
		e.log_public("O Truque preparado por %s é revelado: %s." % [e.pname(a.adventurer), e.card_label(a.trick)], "trick", {"uid": a.trick})
	e.trick_fx.apply(e, e.card(a.trick).model)


func resolve_complication(e, _st: Dictionary) -> void:
	e.set_phase("resolucao_complicacao")
	var a: Dictionary = e.s.adv
	if a.complication == "":
		return
	var model: String = e.card(a.complication).model
	if a.comp_nullified:
		e.log_public("A Complicação %s foi anulada por Gambiarra Genial." % model, "nullified")
		return
	e.comp_fx.apply(e, model)


func resolve_contest(e, _st: Dictionary) -> void:
	e.set_phase("resolucao_contestacao")
	var a: Dictionary = e.s.adv
	var adv_p: int = a.adventurer
	a.truthful = e.proves(a.committed, a.declared) if a.committed != "" else false
	if a.contestor < 0 or a.contest_annulled:
		a.contest_effective = false
		a.outcome = "success"
		e.log_public("Sem Contestação: a declaração de %s é aceita. A carta continua oculta." % e.pname(adv_p), "no_contest")
		return
	a.contest_effective = true
	a.revealed = true
	var label: String = e.card_label(a.committed) if a.committed != "" else "(nenhuma carta)"
	if a.committed != "" and not e.s.public_revealed.has(a.committed):
		e.s.public_revealed.append(a.committed)
	e.s.players[adv_p].stats.contested_received += 1
	if a.truthful:
		a.outcome = "success"
		e.log_public("Contestação! A carta revelada é %s — a declaração era VERDADEIRA." % label, "reveal_true", {"uid": a.committed})
	else:
		a.outcome = "failure"
		a.contestor_won = true
		e.log_public("Contestação! A carta revelada é %s — era BLEFE." % label, "reveal_false", {"uid": a.committed})


func apply_outcome(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var m: Dictionary = e.mission_data()
	var adv_p: int = a.adventurer
	var steps: Array = []
	if a.outcome == "success":
		e.set_phase("recompensas")
		e.s.players[adv_p].stats.missions_ok += 1
		e.log_public("%s concluiu a Missão %s com SUCESSO." % [e.pname(adv_p), m.name], "success", {"player": adv_p})
		var n: int = int(m.gain)
		if a.mods.get("t07", false):
			n += 1
		if a.mods.get("t08", false) and a.contest_effective and a.truthful:
			n += 1
		if a.mods.get("c04", false):
			n -= 1
		n = max(0, n)
		steps.append({"h": "fx", "op": "give_reward", "count": n})
		if a.mods.get("t09", false):
			steps.append({"h": "trick", "op": "t09_draw"})
		if a.mods.get("c11", false):
			steps.append({"h": "comp", "op": "c11_start"})
		if a.mods.get("c05", false):
			steps.append({"h": "comp", "op": "c05_apply"})
		if a.mods.get("c06", false):
			steps.append({"h": "comp", "op": "c06_apply"})
		steps.append({"h": "fx", "op": "settle_bet"})
	else:
		e.set_phase("penalidades")
		e.s.players[adv_p].stats.missions_fail += 1
		e.log_public("%s FRACASSOU na Missão %s." % [e.pname(adv_p), m.name], "failure", {"player": adv_p})
		steps.append({"h": "fx", "op": "apply_penalty"})
		steps.append({"h": "fx", "op": "settle_bet"})
		if a.mods.get("t12", false):
			a.t12_pending = true
	e.push_front(steps)


func give_reward(e, st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var n: int = int(st.count)
	if n == 0:
		e.log_public("%s teve sucesso, mas a recompensa foi reduzida a zero." % e.pname(a.adventurer), "reward_zero")
		return
	a.reward = e.draw_treasures(a.adventurer, n, "recompensa da Missão")


## Penalidade de fracasso (Missão + T04/T06/C01).
func apply_penalty(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var m: Dictionary = e.mission_data()
	var p: int = a.adventurer
	if a.mods.get("t04", false):
		e.log_public("Milagre de Última Hora: a penalidade da Missão foi anulada.", "penalty_annulled")
		return
	var mod: int = 0
	if a.mods.get("t06", false):
		mod -= 1
	if a.mods.get("c01", false):
		mod += 1
	var have: int = e.s.players[p].treasures.size()
	if have > 0:
		var loss: int = max(0, int(m.loss) + mod)
		if loss > have and e.cfg("partial_loss_mode", "lose_available") == "debt_instead":
			var dv: int = max(0, absi(int(m.debt)) + mod)
			e.log_public("%s não tem Tesouros suficientes: recebe a Dívida da Missão." % e.pname(p), "penalty")
			if dv > 0:
				e.add_debt(p, dv, "fracasso em " + m.name)
				a.debt_gained += dv
			return
		loss = min(loss, have)
		if loss == 0:
			e.log_public("A penalidade de %s foi reduzida a zero." % e.pname(p), "penalty")
			return
		e.log_public("%s perde %d Tesouro(s)." % [e.pname(p), loss], "penalty")
		var steps: Array = []
		for i in loss:
			steps.append({"h": "fx", "op": "lose_one", "left": loss - i})
		e.push_front(steps)
	else:
		var dv2: int = max(0, absi(int(m.debt)) + mod)
		if dv2 == 0:
			e.log_public("A Dívida de %s foi reduzida a zero." % e.pname(p), "penalty")
			return
		e.add_debt(p, dv2, "fracasso em " + m.name)
		a.debt_gained += dv2


func lose_one(e, st: Dictionary) -> void:
	var p: int = e.s.adv.adventurer
	if e.s.players[p].treasures.is_empty():
		return
	if e.cfg("loss_choice", "owner") == "random":
		on_lose_one(e, {"answer": e.rng.pick(e.s.players[p].treasures)})
		return
	e.ask(p, "lose_treasure", "Escolha um Tesouro para perder (faltam %d)." % int(st.left), e.treasure_options(p), {"h": "fx", "op": "on_lose_one"})


func on_lose_one(e, st: Dictionary) -> void:
	var p: int = e.s.adv.adventurer
	var uid: String = st.answer
	e.remove_treasure_from(p, uid)
	e.return_treasure(uid)
	e.s.adv.treasures_lost += 1
	e.log_public("%s devolveu um Tesouro ao monte." % e.pname(p), "treasure_loss", {"player": p, "count": 1})
	e.log_private(p, "Você perdeu o Tesouro de +%d." % e.treasure_value(uid))


## Resolve a aposta da Contestação (se houve uma efetiva).
func settle_bet(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	if a.bet == "" or not a.contest_effective:
		return
	var c: int = a.contestor
	if a.outcome == "success":
		e.return_treasure(a.bet)
		e.log_public("%s errou a Contestação e perdeu o Tesouro apostado." % e.pname(c), "treasure_loss", {"player": c, "count": 1})
		e.log_private(c, "Você perdeu a aposta de +%d." % e.treasure_value(a.bet))
		e.s.players[c].stats.contests_lost += 1
		a.bet = ""
		return
	e.s.players[c].treasures.append(a.bet)
	e.log_public("%s acertou a Contestação e recupera a aposta." % e.pname(c), "contest_win", {"player": c})
	a.bet = ""
	e.s.players[c].stats.contests_won += 1
	if a.mods.get("t11", false):
		e.log_public("Pra Ninguém Sair Feliz: o Contestador não recebe o Tesouro adicional.", "effect")
	else:
		e.draw_treasures(c, 1, "Contestação correta")
	if a.mods.get("c07", false):
		e.draw_treasures(c, 1, "Pulga Atrás da Orelha")


## Registra métricas da aventura (para o laboratório) e “efeitos sem resultado”.
func record_metrics(e) -> void:
	var a: Dictionary = e.s.adv
	var ok: bool = a.outcome == "success"
	var trick_model: String = e.s.cards[a.trick].model if a.trick != "" else ""
	var comp_model: String = e.s.cards[a.complication].model if a.complication != "" else ""
	# Efeitos condicionais que não dispararam
	if trick_model != "" and not a.no_effect.has(trick_model):
		var cond_fail := {"T04": not ok, "T06": not ok, "T12": not ok, "T07": ok, "T09": ok,
			"T08": ok and a.contest_effective, "T11": a.contestor_won}
		if cond_fail.has(trick_model) and not cond_fail[trick_model]:
			a.no_effect.append(trick_model)
	if comp_model != "" and not a.comp_nullified and not a.no_effect.has(comp_model):
		var cond_c := {"C01": not ok, "C04": ok, "C05": ok, "C06": ok, "C07": a.contestor_won, "C11": ok and a.reward.size() > 0}
		if cond_c.has(comp_model) and not cond_c[comp_model]:
			a.no_effect.append(comp_model)
	var bluff: bool = not a.truthful
	var p: Dictionary = e.s.players[a.adventurer]
	if bluff:
		p.stats.bluffs += 1
		if ok:
			p.stats.bluffs_ok += 1
	if a.saboteur >= 0:
		p.stats.sabotages_received += 1
	var entry := {
		"no": e.s.adventure_no, "round": e.s.round, "mission": a.mission, "adventurer": a.adventurer,
		"declared": a.declared, "bluff": bluff, "bluff_initial": not a.commit_truthful_initial,
		"contested": a.contestor >= 0, "contest_annulled": a.contest_annulled,
		"contest_effective": a.contest_effective, "contestor_won": a.contestor_won,
		"outcome": a.outcome, "trick": trick_model, "trick_early": a.trick_early,
		"complication": comp_model, "comp_nullified": a.comp_nullified,
		"reward": a.reward.size(), "treasures_lost": a.treasures_lost, "debt_gained": a.debt_gained,
		"no_effect": a.no_effect.duplicate(), "saboteur": a.saboteur, "contestor": a.contestor,
		"roles": a.roles.duplicate(),
	}
	e.s.metrics.adventures.append(entry)
	# Histórico PÚBLICO (o que qualquer jogador poderia anotar na mesa)
	e.s.history.append({
		"no": e.s.adventure_no, "adventurer": a.adventurer, "mission": a.mission, "declared": a.declared,
		"contested": a.contestor >= 0, "contest_annulled": a.contest_annulled,
		"revealed_truthful": (a.truthful if a.contest_effective else null),
		"outcome": a.outcome, "saboteur": a.saboteur, "contestor": a.contestor,
		"trick": trick_model if a.trick_revealed else "", "complication": comp_model,
		"reward_count": a.reward.size(), "treasures_lost": a.treasures_lost, "debt_gained": a.debt_gained,
	})
