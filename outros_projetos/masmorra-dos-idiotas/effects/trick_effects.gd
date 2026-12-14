## Efeitos dos 12 Truques. Efeitos imediatos agem na fase “Resolução do Truque”; efeitos
## condicionais só registram um modificador em adv.mods, aplicado por core/effect_resolver.gd.
extends RefCounted


func apply(e, model: String) -> void:
	var a: Dictionary = e.s.adv
	match model:
		"T01":
			e.push_front([{"h": "trick", "op": "t01_start"}])
		"T02":
			e.push_front([{"h": "trick", "op": "t02_start"}])
		"T03":
			e.push_front([{"h": "trick", "op": "t03_ask"}])
		"T04":
			a.mods["t04"] = true
		"T05":
			if a.complication != "":
				a.comp_nullified = true
				e.log_public("Gambiarra Genial anula a Complicação de %s." % e.pname(a.saboteur), "effect")
			else:
				e.note_no_effect("T05", "não havia Complicação")
		"T06":
			a.mods["t06"] = true
		"T07":
			a.mods["t07"] = true
		"T08":
			a.mods["t08"] = true
		"T09":
			a.mods["t09"] = true
		"T10":
			_t10(e)
		"T11":
			a.mods["t11"] = true
		"T12":
			a.mods["t12"] = true
		_:
			push_error("Truque desconhecido: " + model)


# T01 — Sorte de Principiante ------------------------------------------------------------
func t01_start(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var p: int = a.adventurer
	var seen: Array = []
	for i in 2:
		var u: String = e.draw_action()
		if u != "":
			seen.append(u)
			e.s.limbo.append(u)
	if seen.is_empty():
		e.note_no_effect("T01", "monte de Ações vazio")
		return
	e.log_public("%s observa %d carta(s) do monte de Ações." % [e.pname(p), seen.size()], "effect")
	for u in seen:
		e.remember(p, {"kind": "saw", "uid": u, "model": e.s.cards[u].model, "where": "deck"})
		e.log_private(p, "Sorte de Principiante: você viu %s." % e.card_label(u))
	var steps: Array = []
	for u in seen:
		steps.append({"h": "trick", "op": "t01_swap", "uid": u})
	steps.append({"h": "trick", "op": "t01_sub"})
	steps.append({"h": "trick", "op": "t01_finish"})
	e.push_front(steps)


func t01_swap(e, st: Dictionary) -> void:
	var p: int = e.s.adv.adventurer
	if e.s.players[p].hand.is_empty():
		return
	var uid: String = st.uid
	var opts: Array = [{"id": "none", "label": "Não pegar esta carta"}]
	for h in e.s.players[p].hand:
		opts.append({"id": h, "label": "Dar %s" % e.card_label(h), "card": h})
	e.ask(p, "t01_swap", "Carta do monte: %s. Quer ficar com ela dando uma carta da sua mão?" % e.card_label(uid), opts,
		{"h": "trick", "op": "on_t01_swap", "uid": uid}, {"show_cards": [uid]})


func on_t01_swap(e, st: Dictionary) -> void:
	if st.answer == "none":
		return
	var p: int = e.s.adv.adventurer
	var take: String = st.uid
	var give: String = st.answer
	var hand: Array = e.s.players[p].hand
	hand.erase(give)
	hand.append(take)
	e.s.limbo.erase(take)
	e.s.limbo.append(give)
	e.log_public("%s trocou uma carta da mão com o monte." % e.pname(p), "swap")


func t01_sub(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var p: int = a.adventurer
	if e.s.players[p].hand.is_empty() or a.committed == "":
		return
	var opts: Array = [{"id": "none", "label": "Manter a carta comprometida"}]
	opts += e.hand_options(p)
	e.ask(p, "t01_sub", "Quer substituir a carta comprometida (%s) por uma carta da mão? A declaração (%s) não muda." % [
		e.card_label(a.committed), e.db.ATTR_NAMES[a.declared]], opts, {"h": "trick", "op": "on_sub"})


func t01_finish(e, _st: Dictionary) -> void:
	var back: Array = e.s.limbo.duplicate()
	e.s.limbo = []
	for u in back:
		e.return_action_to_deck(u)
	if back.size() > 0:
		e.log_public("%d carta(s) voltaram ao monte de Ações." % back.size(), "deck")


## Substituição do Recurso comprometido (usada por T01 e T03). Sempre oculta.
func on_sub(e, st: Dictionary) -> void:
	if st.answer == "none":
		return
	var a: Dictionary = e.s.adv
	var p: int = a.adventurer
	var hand: Array = e.s.players[p].hand
	hand.erase(st.answer)
	hand.append(a.committed)
	a.committed = st.answer
	a.swaps.append("sub")
	e.log_public("%s substituiu a carta comprometida (continua oculta)." % e.pname(p), "swap")
	e.log_private(p, "Agora a carta comprometida é %s." % e.card_label(st.answer))


# T02 — Mão Leve -------------------------------------------------------------------------
func t02_start(e, _st: Dictionary) -> void:
	var p: int = e.s.adv.adventurer
	var opts: Array = []
	for q in e.n_players():
		if q != p and e.s.players[q].hand.size() > 0:
			opts.append({"id": str(q), "label": e.pname(q), "player": q})
	if opts.is_empty():
		e.note_no_effect("T02", "nenhum adversário com cartas")
		return
	e.ask(p, "t02_target", "Mão Leve: escolha o adversário cuja mão você vai espiar.", opts, {"h": "trick", "op": "on_t02_target"})


func on_t02_target(e, st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var p: int = a.adventurer
	var q: int = int(st.answer)
	var seen: Array = e.rng.sample(e.s.players[q].hand, 2)
	a["t02"] = {"target": q, "seen": seen}
	e.log_public("%s examinou %d carta(s) aleatória(s) da mão de %s." % [e.pname(p), seen.size(), e.pname(q)], "effect")
	for u in seen:
		e.remember(p, {"kind": "saw", "uid": u, "model": e.s.cards[u].model, "where": "hand", "owner": q})
	e.log_private(q, "%s viu estas cartas da sua mão: %s." % [e.pname(p), ", ".join(seen.map(func(u): return e.card_label(u)))])
	var opts: Array = [{"id": "none", "label": "Não trocar"}]
	for u in seen:
		opts.append({"id": u, "label": "Pegar %s" % e.card_label(u), "card": u})
	if e.s.players[p].hand.is_empty():
		return
	e.ask(p, "t02_take", "Cartas de %s: escolha uma para pegar (você dará uma sua em troca)." % e.pname(q), opts,
		{"h": "trick", "op": "on_t02_take"}, {"show_cards": seen})


func on_t02_take(e, st: Dictionary) -> void:
	if st.answer == "none":
		e.log_public("%s não fez troca." % e.pname(e.s.adv.adventurer), "effect")
		return
	var p: int = e.s.adv.adventurer
	e.ask(p, "t02_give", "Escolha a carta da sua mão que vai entregar.", e.hand_options(p),
		{"h": "trick", "op": "on_t02_give", "take": st.answer})


func on_t02_give(e, st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var q: int = int(a.t02.target)
	swap_cards(e, a.adventurer, st.answer, q, st.take)


## Troca privada: `from_p` entrega `give` e recebe `take` de `to_p`. Quantidades preservadas.
static func swap_cards(e, from_p: int, give: String, to_p: int, take: String) -> void:
	var hp: Array = e.s.players[from_p].hand
	var hq: Array = e.s.players[to_p].hand
	if not hp.has(give) or not hq.has(take):
		push_error("Troca inválida")
		return
	hp.erase(give)
	hq.erase(take)
	hp.append(take)
	hq.append(give)
	e.remember(from_p, {"kind": "gave", "uid": give, "model": e.s.cards[give].model, "where": "hand", "owner": to_p})
	e.remember(to_p, {"kind": "got_from", "uid": give, "model": e.s.cards[give].model, "from": from_p})
	e.log_public("%s trocou uma carta com %s." % [e.pname(from_p), e.pname(to_p)], "swap")
	e.log_private(from_p, "Você deu %s e pegou %s." % [e.card_label(give), e.card_label(take)])
	e.log_private(to_p, "%s pegou %s e lhe deu %s." % [e.pname(from_p), e.card_label(take), e.card_label(give)])


# T03 — Era Essa Aqui! -------------------------------------------------------------------
func t03_ask(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var p: int = a.adventurer
	if e.s.players[p].hand.is_empty() or a.committed == "":
		e.note_no_effect("T03", "sem carta para substituir")
		return
	var opts: Array = [{"id": "none", "label": "Manter a carta comprometida"}]
	opts += e.hand_options(p)
	e.ask(p, "t03_sub", "Era Essa Aqui!: troque a carta comprometida (%s) por outra da mão. A declaração (%s) não muda." % [
		e.card_label(a.committed), e.db.ATTR_NAMES[a.declared]], opts, {"h": "trick", "op": "on_sub"})


# T09 — Olho de Mercador ------------------------------------------------------------------
func t09_draw(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var p: int = a.adventurer
	var got: Array = e.draw_treasures(p, 1, "Olho de Mercador")
	a.reward += got
	if got.is_empty():
		e.note_no_effect("T09", "monte de Tesouros vazio")
		return
	e.ask(p, "t09_return", "Olho de Mercador: devolva um dos Tesouros recém-recebidos.", e.treasure_options(p, a.reward),
		{"h": "trick", "op": "on_t09_return"})


func on_t09_return(e, st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var p: int = a.adventurer
	a.reward.erase(st.answer)
	e.remove_treasure_from(p, st.answer)
	e.return_treasure(st.answer)
	e.log_public("%s devolveu um dos Tesouros recém-recebidos ao monte." % e.pname(p), "treasure_loss", {"player": p, "count": 1})
	e.log_private(p, "Você devolveu o Tesouro de +%d." % e.treasure_value(st.answer))


# T10 — Ninguém Viu Nada! -----------------------------------------------------------------
func _t10(e) -> void:
	var a: Dictionary = e.s.adv
	if a.contestor < 0 or a.bet == "":
		e.note_no_effect("T10", "não havia Contestação a anular")
		return
	var c: int = a.contestor
	e.s.players[c].treasures.append(a.bet)
	a.bet = ""
	a.contest_annulled = true
	e.log_public("Ninguém Viu Nada!: a Contestação de %s é anulada e a aposta volta para ele." % e.pname(c), "effect")
	var m: Dictionary = e.mission_data()
	e.add_debt(a.adventurer, int(m.debt), "Ninguém Viu Nada!")
	a.debt_gained += absi(int(m.debt))


# T12 — Plano B (executado na reposição da mão) --------------------------------------------
func t12_draw(e, _st: Dictionary) -> void:
	var a: Dictionary = e.s.adv
	var p: int = a.adventurer
	var space: int = int(e.cfg("hand_size", 5)) - e.s.players[p].hand.size()
	if space <= 0:
		e.note_no_effect("T12", "mão sem espaço")
		return
	var got: Array = []
	for i in 2:
		var u: String = e.draw_action()
		if u != "":
			got.append(u)
			e.s.limbo.append(u)
	if got.is_empty():
		e.note_no_effect("T12", "monte de Ações vazio")
		return
	if got.size() == 1:
		on_t12_keep(e, {"answer": got[0]})
		return
	var opts: Array = []
	for u in got:
		opts.append({"id": u, "label": "Manter %s" % e.card_label(u), "card": u})
	e.ask(p, "t12_keep", "Plano B: escolha qual carta manter (a outra é descartada).", opts,
		{"h": "trick", "op": "on_t12_keep"}, {"show_cards": got})


func on_t12_keep(e, st: Dictionary) -> void:
	var p: int = e.s.adv.adventurer
	for u in e.s.limbo.duplicate():
		e.s.limbo.erase(u)
		if u == st.answer:
			e.s.players[p].hand.append(u)
		else:
			e.discard_action(u)
	e.log_public("Plano B: %s ficou com uma carta e descartou a outra." % e.pname(p), "effect")
	e.log_private(p, "Plano B: você manteve %s." % e.card_label(st.answer))
