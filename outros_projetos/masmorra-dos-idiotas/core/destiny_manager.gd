## Sistema de Destino: sorteio dos papéis temporários (Sabotador, Contestador, Reservas universais)
## entre os N−1 adversários do aventureiro, e passagem de oportunidades recusadas aos Reservas.
extends RefCounted


## Jogadores em ordem de mesa a partir do jogador seguinte a `from_p` (sem incluí-lo),
## ou incluindo-o primeiro se include_self.
static func table_order_from(e, from_p: int, include_self: bool = false) -> Array:
	var n: int = e.n_players()
	var out: Array = []
	if include_self:
		out.append(from_p)
	for k in range(1, n):
		out.append((from_p + k) % n)
	return out


static func draw(e) -> void:
	var a: Dictionary = e.s.adv
	var opp: Array = table_order_from(e, a.adventurer)
	var forced: Dictionary = e.s.debug.get("force_roles", {})
	var roles: Dictionary = {}
	if not forced.is_empty():
		for k in forced.keys():
			roles[str(k)] = forced[k]
		for p in opp:
			if not roles.has(str(p)):
				roles[str(p)] = "reserva"
	else:
		var pool := opp.duplicate()
		e.rng.shuffle(pool)
		for i in pool.size():
			var role := "reserva"
			if i == 0:
				role = "sabotador"
			elif i == 1:
				role = "contestador"
			roles[str(pool[i])] = role
	a.roles = roles
	var parts: Array = []
	for p in opp:
		var r: String = roles[str(p)]
		parts.append("%s: %s" % [e.pname(p), {"sabotador": "Sabotador", "contestador": "Contestador", "reserva": "Reserva"}[r]])
	e.log_public("Destino sorteado — " + ", ".join(parts) + ".", "destiny", {"roles": roles})


static func eligible(e, p: int, role: String) -> bool:
	if role == "sabotador":
		for uid in e.s.players[p].hand:
			if e.s.cards[uid].category == "complication":
				return true
		return false
	return e.s.players[p].treasures.size() > 0


## Próximo Reserva (ordem da mesa a partir de quem recusou) que ainda pode assumir um papel.
static func next_reserve(e, from_p: int, tried: Array) -> int:
	var a: Dictionary = e.s.adv
	var max_roles: int = int(e.cfg("reserve_max_roles", 1))
	for p in table_order_from(e, from_p):
		if p == a.adventurer or tried.has(p):
			continue
		if a.roles.get(str(p), "") != "reserva":
			continue
		if a.reserves_used.count(p) >= max_roles:
			continue
		return p
	return -1
