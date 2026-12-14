## Efeitos das 12 Complicações (aplicados na fase “Resolução da Complicação”, depois do Truque).
extends RefCounted

const TrickFx := preload("res://effects/trick_effects.gd")

const C12_MESSAGES := [
	{"id": "lying", "label": "Acho que ele está mentindo."},
	{"id": "true", "label": "A declaração parece verdadeira."},
	{"id": "distrust", "label": "Não confio nesse aventureiro."},
	{"id": "secret", "label": "Não vou revelar o que vi."},
]


func apply(e, model: String) -> void:
	var a: Dictionary = e.s.adv
	match model:
		"C01":
			a.mods["c01"] = true
		"C02":
			_c02(e)
		"C03":
			_c03(e)
		"C04":
			a.mods["c04"] = true
		"C05":
			a.mods["c05"] = true
		"C06":
			a.mods["c06"] = true
		"C07":
			a.mods["c07"] = true
		"C08":
			e.push_front([{"h": "comp", "op": "c08_start"}])
		"C09":
			_c09(e)
		"C10":
			a.mods["c10"] = true
			e.log_public("Mãos Atadas: a carta comprometida será descartada ao final.", "effect")
		"C11":
			a.mods["c11"] = true
		"C12":
			if not a.c12_seen:
				c12_peek(e)
		_:
			push_error("Complicação desconhecida: " + model)


# C02 — Mochila Rasgada
func _c02(e) -> void:
	var a: Dictionary = e.s.adv
	var hand: Array = e.s.players[a.adventurer].hand
	if hand.is_empty():
		e.note_no_effect("C02", "mão vazia")
		return
	var u: String = e.rng.pick(hand)
	hand.erase(u)
	e.discard_action(u)
	if e.cfg("c02_discard_visibility", "hidden") == "public":
		e.log_public("Mochila Rasgada: %s descartou %s." % [e.pname(a.adventurer), e.card_label(u)], "discard")
		e.s.public_revealed.append(u)
	else:
		e.log_public("Mochila Rasgada: %s descartou uma carta aleatória da mão." % e.pname(a.adventurer), "discard")
	e.log_private(a.adventurer, "Mochila Rasgada levou %s." % e.card_label(u))


# C03 — Pânico Repentino (exclui a carta que estava comprometida)
func _c03(e) -> void:
	var a: Dictionary = e.s.adv
	var hand: Array = e.s.players[a.adventurer].hand
	if hand.is_empty() or a.committed == "":
		e.note_no_effect("C03", "sem carta livre para a troca")
		return
	var pick: String = e.rng.pick(hand)
	hand.erase(pick)
	hand.append(a.committed)
	a.committed = pick
	a.swaps.append("c03")
	e.log_public("Pânico Repentino: a carta comprometida foi trocada por uma carta aleatória da mão (oculta).", "swap")
	e.log_private(a.adventurer, "Pânico! Sua carta comprometida agora é %s." % e.card_label(pick))


# C08 — Confusão Generalizada
func c08_start(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var sab: int = a.saboteur
	var hand: Array = e.s.players[a.adventurer].hand
	if hand.is_empty():
		e.note_no_effect("C08", "aventureiro sem cartas livres")
		return
	var seen: Array = e.rng.sample(hand, 2)
	a["c08"] = {"seen": seen}
	e.log_public("Confusão Generalizada: %s examina %d carta(s) da mão de %s." % [e.pname(sab), seen.size(), e.pname(a.adventurer)], "effect")
	for u in seen:
		e.remember(sab, {"kind": "saw", "uid": u, "model": e.s.cards[u].model, "where": "hand", "owner": a.adventurer})
	e.log_private(a.adventurer, "%s viu: %s." % [e.pname(sab), ", ".join(seen.map(func(u): return e.card_label(u)))])
	if e.s.players[sab].hand.is_empty():
		return
	var opts: Array = [{"id": "none", "label": "Não trocar"}]
	for u in seen:
		opts.append({"id": u, "label": "Pegar %s" % e.card_label(u), "card": u})
	e.ask(sab, "c08_take", "Cartas de %s: escolha uma para pegar (você dará uma sua)." % e.pname(a.adventurer), opts,
		{"h": "comp", "op": "on_c08_take"}, {"show_cards": seen})


func on_c08_take(e, st: Dictionary) -> void:
	var sab: int = e.s.adv.saboteur
	if st.answer == "none":
		e.log_public("%s não fez troca." % e.pname(sab), "effect")
		return
	e.ask(sab, "c08_give", "Escolha a carta da sua mão que vai entregar.", e.hand_options(sab),
		{"h": "comp", "op": "on_c08_give", "take": st.answer})


func on_c08_give(e, st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	TrickFx.swap_cards(e, a.saboteur, st.answer, a.adventurer, st.take)


# C09 — Silêncio Constrangedor
func _c09(e) -> void:
	var a: Dictionary = e.s.adv
	var hand: Array = e.s.players[a.adventurer].hand
	if hand.is_empty():
		e.note_no_effect("C09", "mão vazia")
		return
	var u: String = e.rng.pick(hand)
	e.s.public_known[u] = a.adventurer
	e.log_public("Silêncio Constrangedor: %s tem %s na mão." % [e.pname(a.adventurer), e.card_label(u)], "reveal_hand", {"uid": u})


# C12 — Fiscalização Surpresa
func c12_peek(e) -> void:
	var a: Dictionary = e.s.adv
	var sab: int = a.saboteur
	a.c12_seen = true
	if a.committed == "":
		e.note_no_effect("C12", "nenhuma carta comprometida")
		return
	e.remember(sab, {"kind": "saw", "uid": a.committed, "model": e.s.cards[a.committed].model, "where": "committed", "owner": a.adventurer})
	e.log_private(sab, "Fiscalização Surpresa: a carta comprometida é %s (declarou %s)." % [e.card_label(a.committed), e.db.ATTR_NAMES[a.declared]])
	e.log_public("%s fiscalizou secretamente a carta comprometida." % e.pname(sab), "effect")
	# Registro para análise: a informação chegou antes ou depois da decisão de Contestar?
	var contest_done: bool = a.contestor >= 0 or e.s.phase.begins_with("resolucao")
	if contest_done:
		e.s.metrics.c12_info_after_contest += 1
	else:
		e.s.metrics.c12_info_before_contest += 1
	e.push_front([{"h": "comp", "op": "c12_message"}])


func c12_message(e, _st: Dictionary) -> void:
	var sab: int = e.s.adv.saboteur
	e.ask(sab, "c12_message", "Quer dizer algo à mesa? (pode ser verdade ou mentira)", C12_MESSAGES.duplicate(true),
		{"h": "comp", "op": "on_c12_message"})


func on_c12_message(e, st: Dictionary) -> void:
	var sab: int = e.s.adv.saboteur
	for m in C12_MESSAGES:
		if m.id == st.answer:
			e.log_public("%s diz: “%s” (opinião, não confirmada)" % [e.pname(sab), m.label], "talk", {"player": sab, "msg": m.id})


# C11 — Divisão Injusta (depois de T09)
func c11_start(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	if a.reward.is_empty():
		e.note_no_effect("C11", "sem recompensa")
		return
	if a.reward.size() == 1:
		on_c11_give(e, {"answer": a.reward[0]})
		return
	e.ask(a.adventurer, "c11_give", "Divisão Injusta: escolha qual Tesouro desta recompensa entregar a %s." % e.pname(a.saboteur),
		e.treasure_options(a.adventurer, a.reward), {"h": "comp", "op": "on_c11_give"})


func on_c11_give(e, st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var uid: String = st.answer
	a.reward.erase(uid)
	e.remove_treasure_from(a.adventurer, uid)
	e.s.players[a.saboteur].treasures.append(uid)
	e.log_public("Divisão Injusta: %s entregou um Tesouro a %s." % [e.pname(a.adventurer), e.pname(a.saboteur)], "treasure_transfer",
		{"from": a.adventurer, "to": a.saboteur})
	e.log_private(a.adventurer, "Você entregou o Tesouro de +%d." % e.treasure_value(uid))
	e.log_private(a.saboteur, "Você recebeu um Tesouro de +%d (Divisão Injusta)." % e.treasure_value(uid))


func c05_apply(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	e.draw_treasures(a.saboteur, 1, "Glória Roubada")


func c06_apply(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	e.add_debt(a.adventurer, 1, "Taxa Inesperada")
	a.debt_gained += 1
