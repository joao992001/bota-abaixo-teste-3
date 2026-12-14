## Agrega os registros das simulações nas métricas do laboratório (seção 25).
## Associação estatística não é causalidade; simulação não substitui playtest humano.
extends RefCounted

const TRICKS := ["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "T09", "T10", "T11", "T12"]
const COMPS := ["C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10", "C11", "C12"]


static func _rate(a: float, b: float) -> float:
	return a / b if b > 0.0 else 0.0


static func compute(records: Array) -> Dictionary:
	var adv_n := 0.0
	var c := {"success": 0.0, "bluff": 0.0, "bluff_ok": 0.0, "contested": 0.0, "contest_eff": 0.0, "contest_ok": 0.0,
		"annulled": 0.0, "comp": 0.0, "trick": 0.0, "trick_early": 0.0, "reward": 0.0, "lost": 0.0, "debt": 0.0}
	var card := {}
	for m in TRICKS + COMPS:
		card[m] = {"uses": 0.0, "no_effect": 0.0, "success": 0.0, "delta": 0.0}
	var missions := {}
	var scores: Array = []
	var neg := 0.0
	var t_count := 0.0
	var t_value := 0.0
	var debt_sum := 0.0
	var by_pers := {}
	var by_seat := {}
	var by_n := {}
	var recover_cand := 0.0
	var recover_win := 0.0
	var dur := {"treasure_empty_games": 0.0, "treasure_shortage": 0.0, "action_reshuffles": 0.0, "action_shortage": 0.0}
	var c12 := {"before": 0.0, "after": 0.0}
	var games := 0.0
	var errors := 0
	for r in records:
		games += 1.0
		if not r.errors.is_empty():
			errors += 1
		dur.treasure_empty_games += 1.0 if int(r.treasure_empty_events) > 0 else 0.0
		dur.treasure_shortage += float(r.treasure_shortage)
		dur.action_reshuffles += float(r.action_reshuffles)
		dur.action_shortage += float(r.action_shortage)
		c12.before += float(r.c12_before)
		c12.after += float(r.c12_after)
		for a in r.adventures:
			adv_n += 1.0
			var ok: bool = a.outcome == "success"
			c.success += 1.0 if ok else 0.0
			c.bluff += 1.0 if a.bluff else 0.0
			c.bluff_ok += 1.0 if (a.bluff and ok) else 0.0
			c.contested += 1.0 if a.contested else 0.0
			c.contest_eff += 1.0 if a.contest_effective else 0.0
			c.contest_ok += 1.0 if a.contestor_won else 0.0
			c.annulled += 1.0 if a.contest_annulled else 0.0
			c.comp += 1.0 if a.complication != "" else 0.0
			c.trick += 1.0 if a.trick != "" else 0.0
			c.trick_early += 1.0 if (a.trick != "" and a.trick_early) else 0.0
			c.reward += float(a.reward)
			c.lost += float(a.treasures_lost)
			c.debt += float(a.debt_gained)
			var delta := float(a.reward) * 2.45 - float(a.treasures_lost) * 2.45 - float(a.debt_gained)
			for m in [a.trick, a.complication]:
				if m == "":
					continue
				card[m].uses += 1.0
				card[m].success += 1.0 if ok else 0.0
				card[m].delta += delta
				if a.no_effect.has(m):
					card[m].no_effect += 1.0
			if not missions.has(a.mission):
				missions[a.mission] = {"n": 0.0, "success": 0.0, "bluff": 0.0, "contested": 0.0, "reward": 0.0}
			var ms: Dictionary = missions[a.mission]
			ms.n += 1.0
			ms.success += 1.0 if ok else 0.0
			ms.bluff += 1.0 if a.bluff else 0.0
			ms.contested += 1.0 if a.contested else 0.0
			ms.reward += float(a.reward)
		var n: int = int(r.n)
		if not by_n.has(n):
			by_n[n] = {"games": 0.0, "score": 0.0, "spread": 0.0}
		by_n[n].games += 1.0
		var winners := 0.0
		for row in r.results:
			if row.winner:
				winners += 1.0
		var best := -999
		var worst := 999
		for row in r.results:
			var p: int = int(row.player)
			var pinfo: Dictionary = r.players[p]
			scores.append(float(row.net))
			best = max(best, int(row.net))
			worst = min(worst, int(row.net))
			if int(row.net) < 0:
				neg += 1.0
			t_count += float(row.treasure_count)
			for v in row.treasure_values:
				t_value += float(v)
			debt_sum += float(row.debt_total)
			var share := (1.0 / winners) if row.winner else 0.0
			var key: String = pinfo.personality
			if not by_pers.has(key):
				by_pers[key] = {"n": 0.0, "wins": 0.0, "score": 0.0}
			by_pers[key].n += 1.0
			by_pers[key].wins += share
			by_pers[key].score += float(row.net)
			var sk := "%d/%d" % [int(pinfo.seat) + 1, n]
			if not by_seat.has(sk):
				by_seat[sk] = {"n": 0.0, "wins": 0.0}
			by_seat[sk].n += 1.0
			by_seat[sk].wins += share
			by_n[n].score += float(row.net)
		by_n[n].spread += float(best - worst)
		# recuperação: último colocado após a 1ª rodada que termina vencendo
		if r.round_scores.size() > 1:
			var first: Array = r.round_scores[0]
			var mn: int = first.min()
			for p in first.size():
				if int(first[p]) == mn:
					recover_cand += 1.0
					for row in r.results:
						if int(row.player) == p and row.winner:
							recover_win += 1.0
	var mean := 0.0
	for x in scores:
		mean += x
	mean = _rate(mean, float(scores.size()))
	var var_ := 0.0
	for x in scores:
		var_ += (x - mean) * (x - mean)
	var sd := sqrt(_rate(var_, float(scores.size())))
	var pl_n := float(scores.size())
	var out := {
		"games": games, "adventures": adv_n, "games_with_errors": errors,
		"rates": {
			"success": _rate(c.success, adv_n), "failure": _rate(adv_n - c.success, adv_n),
			"bluff": _rate(c.bluff, adv_n), "bluff_success": _rate(c.bluff_ok, c.bluff),
			"contest": _rate(c.contested, adv_n), "contest_accuracy": _rate(c.contest_ok, c.contest_eff),
			"contest_annulled": _rate(c.annulled, c.contested),
			"complication": _rate(c.comp, adv_n), "trick": _rate(c.trick, adv_n), "trick_early": _rate(c.trick_early, c.trick),
		},
		"per_adventure": {"reward": _rate(c.reward, adv_n), "treasures_lost": _rate(c.lost, adv_n), "debt": _rate(c.debt, adv_n)},
		"players": {"score_mean": mean, "score_sd": sd, "negative_rate": _rate(neg, pl_n),
			"treasures_mean": _rate(t_count, pl_n), "treasure_value_mean": _rate(t_value, t_count), "debt_mean": _rate(debt_sum, pl_n)},
		"decks": {"treasure_empty_game_rate": _rate(dur.treasure_empty_games, games), "treasure_shortage_per_game": _rate(dur.treasure_shortage, games),
			"action_reshuffles_per_game": _rate(dur.action_reshuffles, games), "action_shortage_per_game": _rate(dur.action_shortage, games)},
		"c12": {"info_before_contest": c12.before, "info_after_contest": c12.after},
		"recovery_rate": _rate(recover_win, recover_cand),
		"cards": {}, "missions": {}, "by_personality": {}, "by_seat": {}, "by_players": {},
	}
	for m in card.keys():
		var d: Dictionary = card[m]
		out.cards[m] = {"uses_per_game": _rate(d.uses, games), "use_rate": _rate(d.uses, adv_n), "no_effect_rate": _rate(d.no_effect, d.uses),
			"success_when_used": _rate(d.success, d.uses), "adv_delta_when_used": _rate(d.delta, d.uses)}
	for m in missions.keys():
		var d: Dictionary = missions[m]
		out.missions[m] = {"n": d.n, "success": _rate(d.success, d.n), "bluff": _rate(d.bluff, d.n), "contested": _rate(d.contested, d.n), "reward": _rate(d.reward, d.n)}
	for k in by_pers.keys():
		out.by_personality[k] = {"players": by_pers[k].n, "win_rate": _rate(by_pers[k].wins, by_pers[k].n), "score_mean": _rate(by_pers[k].score, by_pers[k].n)}
	for k in by_seat.keys():
		out.by_seat[k] = {"players": by_seat[k].n, "win_rate": _rate(by_seat[k].wins, by_seat[k].n)}
	for k in by_n.keys():
		out.by_players[str(k)] = {"games": by_n[k].games, "score_mean": _rate(by_n[k].score, by_n[k].games * float(k)), "spread": _rate(by_n[k].spread, by_n[k].games)}
	return out
