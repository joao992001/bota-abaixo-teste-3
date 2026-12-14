## Verificações de integridade: cada instância existe em exatamente um lugar, quantidades
## físicas corretas, sem Tesouros negativos, mãos dentro do limite.
extends RefCounted


static func check(e, at_boundary: bool = false) -> Array:
	var errs: Array = []
	var s: Dictionary = e.s
	var seen: Dictionary = {}
	var zones: Array = [["action_deck", s.action_deck], ["action_discard", s.action_discard], ["limbo", s.limbo]]
	for p in s.players.size():
		zones.append(["hand%d" % p, s.players[p].hand])
	var a: Dictionary = s.adv
	if not a.is_empty():
		for k in ["committed", "trick", "complication"]:
			if a.get(k, "") != "":
				zones.append(["adv." + k, [a[k]]])
	for z in zones:
		for uid in z[1]:
			if seen.has(uid):
				errs.append("carta %s duplicada (%s e %s)" % [uid, seen[uid], z[0]])
			seen[uid] = z[0]
	if seen.size() != s.cards.size():
		errs.append("cartas de Ação: %d localizadas de %d" % [seen.size(), s.cards.size()])
	if s.cards.size() != e.db.expected_action_total(s.config):
		errs.append("total de Ações %d ≠ esperado %d" % [s.cards.size(), e.db.expected_action_total(s.config)])
	var tseen: Dictionary = {}
	var tz: Array = [["treasure_deck", s.treasure_deck]]
	for p in s.players.size():
		tz.append(["treasures%d" % p, s.players[p].treasures])
	if not a.is_empty() and a.get("bet", "") != "":
		tz.append(["bet", [a.bet]])
	for z in tz:
		for uid in z[1]:
			if tseen.has(uid):
				errs.append("Tesouro %s duplicado" % uid)
			tseen[uid] = z[0]
	if tseen.size() != s.treasures.size():
		errs.append("Tesouros: %d localizados de %d" % [tseen.size(), s.treasures.size()])
	for uid in s.treasures.keys():
		if int(s.treasures[uid].value) < 0:
			errs.append("Tesouro negativo " + uid)
	var hs: int = int(e.cfg("hand_size", 5))
	for p in s.players.size():
		if s.players[p].hand.size() > hs:
			errs.append("mão de %s com %d cartas" % [s.players[p].name, s.players[p].hand.size()])
		for d in s.players[p].debts:
			if int(d.value) > 0 or absi(int(d.value)) > int(e.cfg("max_debt_value", 5)):
				errs.append("Dívida inválida %s" % str(d))
	if at_boundary and not s.limbo.is_empty():
		errs.append("cartas presas em trânsito: %s" % str(s.limbo))
	return errs
