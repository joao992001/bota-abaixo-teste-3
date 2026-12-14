## Pontuação final: soma dos Tesouros − soma dos valores absolutos das Dívidas. Desempate configurável.
extends RefCounted


static func net_score(e, p: int) -> int:
	var total := 0
	for uid in e.s.players[p].treasures:
		total += int(e.s.treasures[uid].value)
	for d in e.s.players[p].debts:
		total -= absi(int(d.value))
	return total


static func rank(e) -> Array:
	var rows: Array = []
	for p in e.n_players():
		var pl: Dictionary = e.s.players[p]
		var tv: Array = []
		for uid in pl.treasures:
			tv.append(int(e.s.treasures[uid].value))
		tv.sort()
		tv.reverse()
		var dv: Array = []
		for d in pl.debts:
			dv.append(int(d.value))
		rows.append({"player": p, "name": pl.name, "net": net_score(e, p), "treasure_count": tv.size(),
			"treasure_values": tv, "debt_values": dv, "debt_total": dv.reduce(func(acc, x): return acc + x, 0),
			"stats": pl.stats.duplicate(), "kind": pl.kind, "personality": pl.personality, "difficulty": pl.difficulty})
	var tb: Array = e.cfg("tiebreak", ["net_score", "treasure_count", "shared"])
	rows.sort_custom(func(x, y): return _better(x, y, tb) > 0)
	var r := 0
	for i in rows.size():
		if i == 0 or _better(rows[i - 1], rows[i], tb) != 0:
			r = i + 1
		rows[i]["rank"] = r
		rows[i]["winner"] = r == 1
	return rows


## >0 se x vence y, <0 se perde, 0 empate total.
static func _better(x: Dictionary, y: Dictionary, tb: Array) -> int:
	for k in tb:
		if k == "net_score" and x.net != y.net:
			return 1 if x.net > y.net else -1
		if k == "treasure_count" and x.treasure_count != y.treasure_count:
			return 1 if x.treasure_count > y.treasure_count else -1
		if k == "fewer_debts" and x.debt_total != y.debt_total:
			return 1 if x.debt_total > y.debt_total else -1
	return 0
