## Heurísticas de decisão dos bots. Recebe só a observação limitada (ai/player_observation.gd).
## Cada decisão devolve {id, why}; `why` é a justificativa (registrada só no modo de desenvolvimento).
extends RefCounted

const AVG_TREASURE := 2.45      # média da distribuição 17/17/13/8/5
const ATTRS := ["ARM", "DEF", "FOR", "AGI", "MAG", "FER", "INT", "COR"]

var db                          # CardDB (dados públicos das cartas)
var prof: Dictionary            # personalidade
var diff: Dictionary            # dificuldade
var rng: RandomNumberGenerator


func _init(card_db, personality: Dictionary, difficulty: Dictionary, r: RandomNumberGenerator) -> void:
	db = card_db
	prof = personality
	diff = difficulty
	rng = r


func noise() -> float:
	return (rng.randf() * 2.0 - 1.0) * float(diff.get("noise", 0.15))


func P(key: String) -> float:
	return float(prof.get(key, 0.0))


# ------------------------------------------------------------------ utilidades de leitura

func attr_of(model: String) -> String:
	return str(db.models.get(model, {}).get("attribute", ""))


func cat_of(model: String) -> String:
	return str(db.models.get(model, {}).get("category", ""))


func matches(obs: Dictionary, attr: String) -> Array:
	var out: Array = []
	for c in obs.hand:
		if c.category == "resource" and c.attribute == attr:
			out.append(c)
	return out


func public_score(obs: Dictionary, q: int) -> float:
	var pl: Dictionary = obs.players[q]
	return float(pl.treasure_count) * AVG_TREASURE + float(pl.debt_total)


func my_score(obs: Dictionary) -> float:
	var t := 0.0
	for x in obs.my_treasures:
		t += float(x.value)
	for d in obs.my_debts:
		t += float(d)
	return t


func is_leader(obs: Dictionary, q: int) -> bool:
	var best := -999.0
	for pl in obs.players:
		if pl.idx != obs.me:
			best = max(best, public_score(obs, pl.idx))
	return public_score(obs, q) >= best - 0.01 and public_score(obs, q) >= my_score(obs) - 1.0


func grudge(obs: Dictionary, q: int) -> float:
	if not diff.get("memory", true):
		return 0.0
	var g := 0.0
	for h in obs.history:
		if int(h.adventurer) == obs.me:
			if int(h.saboteur) == q:
				g += 1.0
			if int(h.contestor) == q and h.outcome == "failure":
				g += 2.0
	return g


func card_keep_value(c: Dictionary) -> float:
	match c.category:
		"trick":
			return 1.6
		"complication":
			return 1.1 + P("sabotage_bias")
		_:
			return 0.6


## Valor de cada carta da mão, considerando atributos repetidos (cartas repetidas valem menos).
func hand_values(obs: Dictionary) -> Dictionary:
	var counts := {}
	for c in obs.hand:
		if c.category == "resource":
			counts[c.attribute] = counts.get(c.attribute, 0) + 1
	var vals := {}
	for c in obs.hand:
		var v := card_keep_value(c)
		if c.category == "resource":
			v += 0.35 / float(counts[c.attribute])
		vals[c.uid] = v
	return vals


func worst_card(obs: Dictionary, exclude: Array = []) -> String:
	var vals := hand_values(obs)
	var best := ""
	var bv := 99.0
	for c in obs.hand:
		if exclude.has(c.uid):
			continue
		if vals[c.uid] < bv:
			bv = vals[c.uid]
			best = c.uid
	return best


# ------------------------------------------------------------------ probabilidade de blefe

## P(o aventureiro está blefando), estimada só com informação permitida.
func estimate_bluff(obs: Dictionary) -> Dictionary:
	var a: Dictionary = obs.adv
	var adv_p: int = obs.adventurer
	var declared: String = a.declared
	var attrs: Array = a.mission.attributes
	var k: int = attrs.size()
	if not diff.get("history", true):
		return {"p": clampf(0.38 + noise(), 0.05, 0.95), "why": "palpite simples"}
	# informação conhecida sobre a mão do aventureiro
	var known_match := false
	var known_in_adv := 0
	for uid in obs.public_known.keys():
		var pk: Dictionary = obs.public_known[uid]
		if int(pk.owner) == adv_p:
			known_in_adv += 1
			if attr_of(pk.model) == declared:
				known_match = true
	for m in obs.memory:
		if m.get("where", "") == "hand" and int(m.get("owner", -1)) == adv_p and int(m.adv) >= int(obs.adventure_no) - 1:
			known_in_adv += 1
			if attr_of(m.model) == declared:
				known_match = true
		if m.get("where", "") == "committed" and int(m.adv) == int(obs.adventure_no):
			return {"p": 0.02 if attr_of(m.model) == declared else 0.98, "why": "eu vi a carta comprometida"}
	# contagem de cartas não vistas
	var pool := 136.0
	var unseen := {}
	for at in ATTRS:
		unseen[at] = 10.0
	if diff.get("card_counting", false):
		for c in obs.hand:
			pool -= 1.0
			if c.category == "resource":
				unseen[c.attribute] -= 1.0
		for model in obs.public_revealed:
			pool -= 1.0
			if cat_of(model) == "resource":
				unseen[attr_of(model)] = max(0.0, unseen[attr_of(model)] - 1.0)
	var h: int = max(1, int(obs.hand_size) - known_in_adv)
	var k_any := 0.0
	for at in attrs:
		k_any += unseen.get(at, 10.0)
	var p_none_any := _p_none(pool, k_any, h)
	var p_has_x := 1.0 - _p_none(pool, unseen.get(declared, 10.0), h)
	if known_match:
		p_has_x = 1.0
		p_none_any = 0.0
	var num := p_none_any / float(k)
	var p: float = num / max(0.0001, num + p_has_x * 0.75)
	# histórico de blefes revelados desse jogador
	var rev := 0
	var bl := 0
	for hh in obs.history:
		if int(hh.adventurer) == adv_p and hh.revealed_truthful != null:
			rev += 1
			if not hh.revealed_truthful:
				bl += 1
	if rev > 0:
		var rate := (float(bl) + 0.5) / (float(rev) + 1.5)
		p = lerp(p, rate, min(0.5, float(rev) * 0.12))
	if a.trick_hidden:
		p += 0.06
	return {"p": clampf(p + noise() * 0.5, 0.02, 0.98), "why": "P(sem carta)=%.2f, P(tem %s)=%.2f, histórico %d/%d" % [p_none_any, declared, p_has_x, bl, rev]}


func _p_none(n: float, k: float, draws: int) -> float:
	var pr := 1.0
	for i in draws:
		var denom := n - float(i)
		if denom <= 0.0:
			return 0.0
		pr *= max(0.0, (n - k - float(i))) / denom
	return pr


# ------------------------------------------------------------------ decisões

func decide(obs: Dictionary, req: Dictionary) -> Dictionary:
	var t: String = req.type
	match t:
		"declare": return _declare(obs, req)
		"commit": return _commit(obs, req)
		"early_trick": return _early_trick(obs, req)
		"late_trick": return _late_trick(obs, req)
		"offer_sabotador": return _offer_sab(obs, req)
		"offer_contestador": return _offer_con(obs, req)
		"complication": return _complication(obs, req)
		"bet", "lose_treasure", "t09_return", "c11_give": return _min_treasure(obs, req, t)
		"t01_swap": return _t01_swap(obs, req)
		"t01_sub", "t03_sub": return _substitute(obs, req)
		"t02_target": return _t02_target(obs, req)
		"t02_take", "c08_take": return _take_best(obs, req)
		"t02_give", "c08_give": return _give_worst(obs, req)
		"t12_keep": return _keep_best(obs, req)
		"c12_message": return _c12_message(obs, req)
	return {"id": str(req.options[0].id), "why": "padrão"}


func _ids(req: Dictionary) -> Array:
	return req.options.map(func(o): return str(o.id))


func _declare(obs: Dictionary, req: Dictionary) -> Dictionary:
	var best := ""
	var bc := 0
	var opts := _ids(req)
	for at in opts:
		var n := matches(obs, at).size()
		if n > bc or (n == bc and n > 0 and rng.randf() < 0.5):
			bc = n
			best = at
	var plan_bluff := bc == 0
	if bc > 0 and rng.randf() < P("bluff_when_match"):
		plan_bluff = true
	if best == "":
		# sem carta compatível: blefe; o difícil escolhe o atributo mais “plausível” (mais cartas não vistas)
		if diff.get("card_counting", false):
			var most := -1.0
			for at in opts:
				var seen := 0.0
				for model in obs.public_revealed:
					if attr_of(model) == at:
						seen += 1.0
				var score := -seen + rng.randf() * 0.5
				if score > most:
					most = score
					best = at
		else:
			best = opts[rng.randi_range(0, opts.size() - 1)]
	obs.bot_mem["plan_bluff"] = plan_bluff
	return {"id": best, "why": ("blefe planejado" if plan_bluff else "tenho %d carta(s) de %s" % [bc, best])}


func _commit(obs: Dictionary, req: Dictionary) -> Dictionary:
	var declared: String = obs.adv.declared
	var m := matches(obs, declared)
	var plan_bluff: bool = obs.bot_mem.get("plan_bluff", m.is_empty())
	if not m.is_empty() and not plan_bluff:
		return {"id": m[0].uid, "why": "carta verdadeira"}
	# blefe: comprometer o Recurso de menor valor (nunca um compatível, se for blefe planejado)
	var excl: Array = m.map(func(c): return c.uid)
	var vals := hand_values(obs)
	var best := ""
	var bv := 99.0
	for c in obs.hand:
		if excl.has(c.uid):
			continue
		var v: float = vals[c.uid] + (1.0 if c.category != "resource" else 0.0)
		if v < bv:
			bv = v
			best = c.uid
	if best == "":
		best = str(req.options[0].id)
	return {"id": best, "why": "blefe com a carta menos útil"}


func _committed_proves(obs: Dictionary) -> bool:
	var mc: Dictionary = obs.adv.get("my_committed", {})
	return mc.get("category", "") == "resource" and mc.get("attribute", "") == obs.adv.declared


func _early_trick(obs: Dictionary, req: Dictionary) -> Dictionary:
	var bluff := not _committed_proves(obs)
	if bluff and rng.randf() < P("early_trick"):
		for pref in ["T10", "T04", "T03", "T01", "T06", "T11"]:
			for o in req.options:
				if o.has("card") and _model_of_option(obs, o) == pref:
					return {"id": str(o.id), "why": "Truque escondido para intimidar Contestadores"}
	return {"id": "none", "why": "esperar as intervenções"}


func _model_of_option(obs: Dictionary, o: Dictionary) -> String:
	for c in obs.hand:
		if c.uid == str(o.get("card", "")):
			return c.model
	return ""


func _late_trick(obs: Dictionary, req: Dictionary) -> Dictionary:
	var a: Dictionary = obs.adv
	var m: Dictionary = a.mission
	var contested: bool = int(a.contestor) >= 0
	var truthful := _committed_proves(obs)
	var have_match := not matches(obs, a.declared).is_empty()
	var comp: String = a.complication_model
	var reward_v := float(m.gain) * AVG_TREASURE
	var has_t: bool = obs.my_treasures.size() > 0
	var loss_v: float = float(min(int(m.loss), obs.my_treasures.size())) * AVG_TREASURE if has_t else float(absi(int(m.debt)))
	var comp_harm := {"C01": 0.0, "C02": 0.6, "C03": 0.8 if truthful else 0.1, "C04": AVG_TREASURE, "C05": 1.0, "C06": 1.0,
		"C07": 0.0, "C08": 0.8, "C09": 0.3, "C10": 0.7, "C11": AVG_TREASURE * 0.8, "C12": 0.3}
	if contested and not truthful:
		comp_harm["C01"] = AVG_TREASURE
		comp_harm["C07"] = 0.8
	var best := "none"
	var bv := 0.55 + noise()
	var why := "nenhum Truque vale a pena agora"
	for o in req.options:
		if not o.has("card"):
			continue
		var model := _model_of_option(obs, o)
		var v := 0.0
		match model:
			"T01":
				v = (reward_v + loss_v) * (0.9 if have_match else 0.15) if (contested and not truthful) else 0.2
			"T02":
				v = 0.5
			"T03":
				v = (reward_v + loss_v) if (contested and not truthful and have_match) else 0.0
			"T04":
				v = loss_v if (contested and not truthful) else 0.0
			"T05":
				v = comp_harm.get(comp, 0.0) if comp != "" else 0.0
			"T06":
				v = (AVG_TREASURE if has_t else 1.0) if (contested and not truthful) else 0.0
			"T07":
				v = AVG_TREASURE if (not contested or truthful) else 0.0
			"T08":
				v = AVG_TREASURE if (contested and truthful) else 0.0
			"T09":
				v = 0.9 if (not contested or truthful) else 0.0
			"T10":
				v = (reward_v + loss_v + AVG_TREASURE * 0.5 - float(absi(int(m.debt)))) if (contested and not truthful) else 0.0
			"T11":
				v = 0.7 if (contested and not truthful) else 0.0
			"T12":
				v = 0.6 if (contested and not truthful) else 0.0
		v *= 0.8 + 0.4 * P("greed")
		if v > bv:
			bv = v
			best = str(o.id)
			why = "%s vale ≈%.1f nesta situação" % [model, v]
	return {"id": best, "why": why}


func _offer_sab(obs: Dictionary, req: Dictionary) -> Dictionary:
	if not _ids(req).has("accept"):
		return {"id": "decline", "why": "sem Complicação"}
	var target: int = obs.adventurer
	var best := _best_complication(obs)
	var v: float = best.value + 0.35 * (1.0 if is_leader(obs, target) else 0.0) + P("vengeance") * 0.4 * grudge(obs, target)
	v += P("sabotage_bias") + noise()
	if diff.get("noise", 0.15) > 0.3:
		v += rng.randf() * 0.4 - 0.2
	if v > 0.45:
		return {"id": "accept", "why": "%s contra %s (valor %.2f)" % [best.model, obs.players[target].name, v]}
	return {"id": "decline", "why": "sabotar não compensa (%.2f)" % v}


func _best_complication(obs: Dictionary) -> Dictionary:
	var a: Dictionary = obs.adv
	var m: Dictionary = a.mission
	var pb: float = estimate_bluff(obs).p if not a.is_empty() else 0.4
	var p_contest: float = 1.0 if int(a.contestor) >= 0 else 0.35
	var p_fail: float = pb * p_contest
	var p_ok: float = 1.0 - p_fail
	var vals := {
		"C01": p_fail * 1.5, "C02": 0.7, "C03": 0.5 * p_contest * (1.0 - pb), "C04": p_ok * AVG_TREASURE * 0.8,
		"C05": p_ok * AVG_TREASURE * (0.6 + P("greed")), "C06": p_ok * 0.9, "C07": p_fail * AVG_TREASURE * (1.0 if int(a.contestor) >= 0 else 0.3),
		"C08": 0.8, "C09": 0.45, "C10": 0.7 * (1.0 - pb), "C11": p_ok * (1.2 + P("greed")) * (1.0 if int(m.gain) > 0 else 0.0), "C12": 0.6,
	}
	var best := {"model": "", "uid": "", "value": -1.0}
	for c in obs.hand:
		if c.category == "complication":
			var v: float = vals.get(c.model, 0.3) + noise() * 0.5
			if v > best.value:
				best = {"model": c.model, "uid": c.uid, "value": v}
	return best


func _complication(obs: Dictionary, req: Dictionary) -> Dictionary:
	var b := _best_complication(obs)
	for o in req.options:
		if str(o.id) == b.uid:
			return {"id": b.uid, "why": "%s é a mais útil agora" % b.model}
	return {"id": str(req.options[0].id), "why": "única opção"}


func _offer_con(obs: Dictionary, req: Dictionary) -> Dictionary:
	if not _ids(req).has("accept"):
		return {"id": "decline", "why": "sem Tesouro para apostar"}
	var est := estimate_bluff(obs)
	var p: float = est.p
	var a: Dictionary = obs.adv
	var bet_v := 99.0
	for t in obs.my_treasures:
		bet_v = min(bet_v, float(t.value))
	var gain := AVG_TREASURE
	if a.complication_model == "C07":
		gain += AVG_TREASURE
	var harm := float(a.mission.loss) * AVG_TREASURE * 0.35 * (1.5 if is_leader(obs, obs.adventurer) else 1.0)
	harm += P("vengeance") * 0.5 * grudge(obs, obs.adventurer)
	var ev := p * (gain + harm) - (1.0 - p) * bet_v
	var threshold := 0.6 * P("risk_aversion") - P("contest_bias") * 2.0 + noise()
	if ev > threshold:
		return {"id": "accept", "why": "P(blefe)=%.2f, EV=%.2f > %.2f (%s)" % [p, ev, threshold, est.why]}
	return {"id": "decline", "why": "P(blefe)=%.2f, EV=%.2f ≤ %.2f (%s)" % [p, ev, threshold, est.why]}


func _min_treasure(obs: Dictionary, req: Dictionary, t: String) -> Dictionary:
	if diff.get("noise", 0.15) > 0.3 and t == "bet" and rng.randf() < 0.3:
		var o: Dictionary = req.options[rng.randi_range(0, req.options.size() - 1)]
		return {"id": str(o.id), "why": "aposta impulsiva"}
	var vals := {}
	for x in obs.my_treasures:
		vals[x.uid] = int(x.value)
	var best: Dictionary = req.options[0]
	for o in req.options:
		if vals.get(str(o.id), 99) < vals.get(str(best.id), 99):
			best = o
	return {"id": str(best.id), "why": "menor Tesouro (+%d)" % vals.get(str(best.id), 0)}


func _t01_swap(obs: Dictionary, req: Dictionary) -> Dictionary:
	var shown: Array = req.get("show_cards", [])
	if shown.is_empty():
		return {"id": "none", "why": ""}
	var deck_uid: String = shown[0]
	var deck_model := ""
	for m in obs.memory:
		if m.get("uid", "") == deck_uid:
			deck_model = m.model
	var declared: String = obs.adv.declared
	var dv := card_keep_value({"category": cat_of(deck_model)})
	if cat_of(deck_model) == "resource" and attr_of(deck_model) == declared and not _committed_proves(obs):
		dv += 3.0
	var w := worst_card(obs)
	var wv: float = hand_values(obs).get(w, 9.0)
	if w != "" and dv > wv + 0.2:
		return {"id": w, "why": "pegar %s do monte" % deck_model}
	return {"id": "none", "why": "carta do monte não ajuda"}


func _substitute(obs: Dictionary, req: Dictionary) -> Dictionary:
	if _committed_proves(obs):
		return {"id": "none", "why": "já é verdadeira"}
	if int(obs.adv.contestor) < 0 or obs.adv.contest_annulled:
		return {"id": "none", "why": "sem Contestação, trocar não muda nada"}
	for c in matches(obs, obs.adv.declared):
		for o in req.options:
			if str(o.id) == c.uid:
				return {"id": c.uid, "why": "troca o blefe por uma carta verdadeira"}
	return {"id": "none", "why": "sem carta compatível"}


func _t02_target(obs: Dictionary, req: Dictionary) -> Dictionary:
	var best := str(req.options[0].id)
	var bv := -999.0
	for o in req.options:
		var q := int(o.player)
		var v := public_score(obs, q) + P("vengeance") * 2.0 * grudge(obs, q) + rng.randf()
		if v > bv:
			bv = v
			best = str(o.id)
	return {"id": best, "why": "mirar quem está melhor"}


func _seen_model(obs: Dictionary, uid: String) -> String:
	for m in obs.memory:
		if m.get("uid", "") == uid:
			return m.model
	return ""


func _take_best(obs: Dictionary, req: Dictionary) -> Dictionary:
	var best := "none"
	var bv := 0.0
	var w := worst_card(obs)
	var wv: float = hand_values(obs).get(w, 9.0)
	for o in req.options:
		if not o.has("card"):
			continue
		var model := _seen_model(obs, str(o.card))
		var v := card_keep_value({"category": cat_of(model)}) - wv
		if v > bv:
			bv = v
			best = str(o.id)
	return {"id": best, "why": "pegar a melhor carta vista" if best != "none" else "nada melhor que minha pior carta"}


func _give_worst(obs: Dictionary, req: Dictionary) -> Dictionary:
	var w := worst_card(obs)
	for o in req.options:
		if str(o.id) == w:
			return {"id": w, "why": "entregar a pior carta"}
	return {"id": str(req.options[0].id), "why": "padrão"}


func _keep_best(obs: Dictionary, req: Dictionary) -> Dictionary:
	var best := str(req.options[0].id)
	var bv := -1.0
	for o in req.options:
		var model := _seen_model(obs, str(o.card))
		var v := card_keep_value({"category": cat_of(model)}) + rng.randf() * 0.1
		if v > bv:
			bv = v
			best = str(o.id)
	return {"id": best, "why": "manter a melhor"}


func _c12_message(obs: Dictionary, _req: Dictionary) -> Dictionary:
	var saw_bluff := false
	var saw := false
	for m in obs.memory:
		if m.get("where", "") == "committed" and int(m.adv) == int(obs.adventure_no):
			saw = true
			saw_bluff = not (cat_of(m.model) == "resource" and attr_of(m.model) == obs.adv.declared)
	if not saw:
		return {"id": "secret", "why": "nada visto"}
	var honest := rng.randf() < P("honest_talk")
	if honest:
		return {"id": "lying" if saw_bluff else "true", "why": "falar a verdade"}
	var lies := ["true", "distrust", "secret"] if saw_bluff else ["lying", "distrust", "secret"]
	return {"id": lies[rng.randi_range(0, lies.size() - 1)], "why": "despistar"}
