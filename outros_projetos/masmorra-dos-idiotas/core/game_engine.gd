## Motor de regras determinístico de Masmorra dos Idiotas.
##
## O motor é uma máquina de passos: `s.queue` guarda operações ({op, ...}); `advance()` executa até
## precisar de uma decisão de algum jogador, que fica em `s.pending`. `submit()` valida a resposta
## e continua. Todo o estado é dados puros (Dictionary/Array), salvável com var_to_str.
## A interface e os bots NUNCA mexem no estado: só leem `pending`/observações e chamam `submit()`.
extends RefCounted

const CardDB := preload("res://core/card_db.gd")
const RandomProvider := preload("res://core/random_provider.gd")
const Destiny := preload("res://core/destiny_manager.gd")
const Resolver := preload("res://core/effect_resolver.gd")
const Scoring := preload("res://core/scoring.gd")
const Integrity := preload("res://core/integrity.gd")
const TrickFx := preload("res://effects/trick_effects.gd")
const CompFx := preload("res://effects/complication_effects.gd")

const STATE_VERSION := 1

signal event_emitted(ev: Dictionary)
signal decision_requested(req: Dictionary)
signal adventure_ended(no: int)
signal game_finished(results: Array)

var db: CardDB
var s: Dictionary = {}
var rng := RandomProvider.new()
var dev_trace := false            # guarda justificativas/detalhes no dev_log
var trick_fx := TrickFx.new()
var comp_fx := CompFx.new()
var resolver := Resolver.new()


func _init(card_db: CardDB = null) -> void:
	db = card_db
	if db == null:
		db = CardDB.new()
		db.load_all()


# ---------------------------------------------------------------- criação / salvamento

## setup: [{name, kind:"human"|"bot", difficulty, personality}]
func new_game(setup: Array, config: Dictionary, seed_value: int) -> void:
	rng.set_seed(seed_value)
	s = {
		"version": STATE_VERSION, "seed": seed_value, "config": config.duplicate(true),
		"debug_tainted": false, "debug": {},
		"players": [], "cards": {}, "treasures": {},
		"action_deck": [], "action_discard": [], "treasure_deck": [],
		"mission_deck": [], "mission_discard": [], "limbo": [],
		"round": 0, "turn_in_round": 0, "adventure_no": 0, "first_adventurer": 0, "adventurer": -1,
		"adv": {}, "queue": [], "pending": {}, "phase": "preparacao", "finished": false,
		"log": [], "dev_log": [], "public_known": {}, "public_revealed": [],
		"history": [], "results": [],
		"metrics": {"adventures": [], "action_reshuffles": 0, "action_shortage": 0,
			"treasure_shortage": 0, "treasure_empty_events": 0, "mission_reuse": 0,
			"integrity_errors": [], "c12_info_before_contest": 0, "c12_info_after_contest": 0,
			"round_scores": []},
		"rng_state": 0, "bot_rng_state": 0,
	}
	var n := setup.size()
	for i in n:
		var p: Dictionary = setup[i]
		s.players.append({
			"id": i, "name": str(p.get("name", "Jogador %d" % (i + 1))),
			"kind": str(p.get("kind", "bot")),
			"difficulty": str(p.get("difficulty", "normal")),
			"personality": str(p.get("personality", "calculista")),
			"hand": [], "treasures": [], "debts": [], "memory": [], "private_log": [], "bot_mem": {},
			"stats": {"missions_ok": 0, "missions_fail": 0, "bluffs": 0, "bluffs_ok": 0,
				"contests": 0, "contests_won": 0, "contests_lost": 0, "tricks": 0, "complications": 0,
				"sabotages_received": 0, "contested_received": 0},
		})
	# 1–6: participantes, primeiro aventureiro, ordem, embaralhar montes
	for inst in db.build_action_instances(s.config):
		s.cards[inst.uid] = inst
		s.action_deck.append(inst.uid)
	for tinst in db.build_treasure_instances(s.config):
		s.treasures[tinst.uid] = tinst
		s.treasure_deck.append(tinst.uid)
	for mid in db.mission_order:
		if not s.config.get("disabled_models", []).has(mid):
			s.mission_deck.append(mid)
	s.first_adventurer = rng.randi_range(0, n - 1)
	rng.shuffle(s.mission_deck)
	rng.shuffle(s.action_deck)
	rng.shuffle(s.treasure_deck)
	# 7–9: cinco Ações e um Tesouro para cada; Dívidas zeradas
	for k in n:
		var pi: int = (int(s.first_adventurer) + k) % n
		for c in int(s.config.hand_size):
			var uid := draw_action()
			if uid != "":
				s.players[pi].hand.append(uid)
		for t in int(s.config.initial_treasures):
			draw_treasures(pi, 1, "inicial", false)
	log_public("Partida criada com %d jogadores. %s começa como aventureiro." % [n, pname(s.first_adventurer)], "setup")
	s.queue = [{"op": "start_round"}]


func save_state() -> Dictionary:
	s.rng_state = rng.get_state()
	return s.duplicate(true)


func load_state(st: Dictionary) -> void:
	s = st.duplicate(true)
	rng.set_seed(int(s.seed))
	rng.set_state(int(s.rng_state))


func to_text() -> String:
	return var_to_str(save_state())


func from_text(txt: String) -> bool:
	var v: Variant = str_to_var(txt)
	if not (v is Dictionary) or int(v.get("version", 0)) != STATE_VERSION:
		return false
	load_state(v)
	return true


# ---------------------------------------------------------------- laço principal

func advance(max_steps: int = 1000000) -> void:
	var guard := 0
	while s.pending.is_empty() and not s.finished and not s.queue.is_empty():
		guard += 1
		if guard > max_steps:
			push_error("advance: limite de passos atingido (possível laço)")
			s.metrics.integrity_errors.append("step_guard")
			return
		var step: Dictionary = s.queue.pop_front()
		_run_step(step)
	if not s.pending.is_empty():
		decision_requested.emit(s.pending)


func _run_step(step: Dictionary) -> void:
	var h: String = step.get("h", "")
	var op: String = step.op
	if h == "trick":
		trick_fx.call(op, self, step)
	elif h == "comp":
		comp_fx.call(op, self, step)
	elif h == "fx":
		resolver.call(op, self, step)
	else:
		call("_op_" + op, step)


func get_pending() -> Dictionary:
	return s.pending


func is_finished() -> bool:
	return s.finished


## Envia a resposta de `player` para a decisão pendente. Retorna {ok, error}.
func submit(player: int, option_id: String) -> Dictionary:
	if s.pending.is_empty():
		return {"ok": false, "error": "Nenhuma decisão pendente."}
	if int(s.pending.player) != player:
		return {"ok": false, "error": "Não é a vez deste jogador decidir."}
	var found := false
	for o in s.pending.options:
		if str(o.id) == option_id:
			found = true
			break
	if not found:
		return {"ok": false, "error": "Opção inválida: " + option_id}
	var resume: Dictionary = s.pending.resume.duplicate(true)
	resume["answer"] = option_id
	resume["player"] = player
	s.pending = {}
	s.queue.push_front(resume)
	advance()
	return {"ok": true}


# ---------------------------------------------------------------- utilitários usados pelos efeitos

func adv() -> Dictionary:
	return s.adv


func cfg(key: String, default_value: Variant = null) -> Variant:
	return s.config.get(key, default_value)


func n_players() -> int:
	return s.players.size()


func pname(p: int) -> String:
	return s.players[p].name if p >= 0 and p < s.players.size() else "?"


func player(p: int) -> Dictionary:
	return s.players[p]


func card(uid: String) -> Dictionary:
	var inst: Dictionary = s.cards.get(uid, {})
	if inst.is_empty():
		return {}
	var m: Dictionary = db.model(inst.model)
	return {"uid": uid, "model": inst.model, "category": inst.category, "name": m.get("name", "?"),
		"attribute": m.get("attribute", ""), "text": m.get("text", "")}


func card_label(uid: String) -> String:
	var c := card(uid)
	if c.is_empty():
		return "?"
	if c.category == "resource":
		return "%s (%s)" % [c.name, CardDB.ATTR_NAMES[c.attribute]]
	return "%s — %s" % [c.model, c.name]


func treasure_value(uid: String) -> int:
	return int(s.treasures[uid].value)


func proves(uid: String, attr: String) -> bool:
	var c := card(uid)
	return not c.is_empty() and c.category == "resource" and c.attribute == attr


func push_front(steps: Array) -> void:
	for i in range(steps.size() - 1, -1, -1):
		s.queue.push_front(steps[i])


func ask(p: int, type: String, prompt: String, options: Array, resume: Dictionary, extra: Dictionary = {}) -> void:
	var req := {"player": p, "type": type, "prompt": prompt, "options": options, "resume": resume,
		"phase": s.phase, "adventure": s.adventure_no}
	for k in extra.keys():
		req[k] = extra[k]
	s.pending = req


func log_public(text: String, kind: String = "info", data: Dictionary = {}) -> void:
	var ev := {"t": text, "kind": kind, "vis": -1, "round": s.round, "adv": s.adventure_no, "data": data}
	s.log.append(ev)
	event_emitted.emit(ev)


func log_private(p: int, text: String, kind: String = "private", data: Dictionary = {}) -> void:
	var ev := {"t": text, "kind": kind, "vis": p, "round": s.round, "adv": s.adventure_no, "data": data}
	s.players[p].private_log.append(ev)
	event_emitted.emit(ev)


func log_dev(text: String) -> void:
	if dev_trace:
		s.dev_log.append("[A%d] %s" % [s.adventure_no, text])


## Memória privada de um jogador (o que ele viu legitimamente).
func remember(p: int, entry: Dictionary) -> void:
	entry["adv"] = s.adventure_no
	s.players[p].memory.append(entry)


func set_phase(ph: String) -> void:
	s.phase = ph


func draw_action() -> String:
	if s.action_deck.is_empty():
		if s.action_discard.is_empty():
			s.metrics.action_shortage += 1
			log_public("O monte de Ações acabou e não há descartes para reembaralhar.", "warn")
			return ""
		s.action_deck = s.action_discard.duplicate()
		s.action_discard = []
		rng.shuffle(s.action_deck)
		s.metrics.action_reshuffles += 1
		log_public("Monte de Ações reembaralhado a partir dos descartes.", "deck")
	return s.action_deck.pop_front()


func discard_action(uid: String) -> void:
	if uid == "" or s.action_discard.has(uid):
		return
	s.action_discard.append(uid)


func return_action_to_deck(uid: String) -> void:
	if cfg("t01_return", "bottom") == "shuffle":
		s.action_deck.append(uid)
		rng.shuffle(s.action_deck)
	else:
		s.action_deck.append(uid)


## Compra até n Tesouros para p. Nunca cria cartas fictícias.
func draw_treasures(p: int, n: int, reason: String, announce: bool = true) -> Array:
	var got: Array = []
	for i in n:
		if s.treasure_deck.is_empty():
			s.metrics.treasure_shortage += n - i
			s.metrics.treasure_empty_events += 1
			log_public("O monte de Tesouros está vazio: %s recebeu só %d de %d." % [pname(p), got.size(), n], "warn")
			break
		var uid: String = s.treasure_deck.pop_front()
		s.players[p].treasures.append(uid)
		got.append(uid)
	if announce and got.size() > 0:
		log_public("%s recebeu %d Tesouro(s) (%s)." % [pname(p), got.size(), reason], "treasure_gain", {"player": p, "count": got.size()})
	for uid in got:
		log_private(p, "Você recebeu um Tesouro de +%d (%s)." % [treasure_value(uid), reason], "treasure_private", {"uid": uid})
	return got


func return_treasure(uid: String) -> void:
	if cfg("treasure_return", "shuffle") == "bottom":
		s.treasure_deck.append(uid)
	else:
		s.treasure_deck.append(uid)
		rng.shuffle(s.treasure_deck)


func remove_treasure_from(p: int, uid: String) -> void:
	s.players[p].treasures.erase(uid)


func add_debt(p: int, value: int, source: String) -> void:
	var mag: int = clampi(absi(value), 0, int(cfg("max_debt_value", 5)))
	if mag == 0:
		return
	s.players[p].debts.append({"value": -mag, "source": source, "adventure": s.adventure_no})
	log_public("%s adquiriu uma Dívida de −%d (%s)." % [pname(p), mag, source], "debt", {"player": p, "value": -mag})


func note_no_effect(model: String, reason: String) -> void:
	s.adv.no_effect.append(model)
	log_public("%s não produziu efeito (%s)." % [model, reason], "no_effect")


func hand_options(p: int, filter: String = "") -> Array:
	var out: Array = []
	for uid in s.players[p].hand:
		var c := card(uid)
		if filter == "" or c.category == filter:
			out.append({"id": uid, "label": card_label(uid), "card": uid})
	return out


func treasure_options(p: int, pool: Array = []) -> Array:
	var out: Array = []
	var src: Array = pool if not pool.is_empty() else s.players[p].treasures
	for uid in src:
		out.append({"id": uid, "label": "Tesouro +%d" % treasure_value(uid), "treasure": uid})
	return out


func is_human(p: int) -> bool:
	return s.players[p].kind == "human"


# ---------------------------------------------------------------- fluxo da partida

func _snapshot_scores() -> void:
	var row: Array = []
	for p in n_players():
		row.append(Scoring.net_score(self, p))
	s.metrics.round_scores.append(row)


func _op_start_round(_st: Dictionary) -> void:
	if s.round > 0:
		_snapshot_scores()
	s.round += 1
	s.turn_in_round = 0
	set_phase("inicio_rodada")
	log_public("— Rodada %d de %d —" % [s.round, int(cfg("rounds", 4))], "round")
	push_front([{"op": "start_adventure"}])


func _op_start_adventure(_st: Dictionary) -> void:
	var n := n_players()
	s.adventurer = (int(s.first_adventurer) + int(s.turn_in_round)) % n
	s.adventure_no += 1
	s.adv = {
		"mission": "", "adventurer": s.adventurer, "declared": "",
		"committed": "", "original_committed": "", "commit_truthful_initial": false,
		"trick": "", "trick_early": false, "trick_revealed": false,
		"complication": "", "comp_nullified": false,
		"roles": {}, "saboteur": -1, "contestor": -1, "reserves_used": [], "bet": "",
		"contest_annulled": false, "contest_effective": false, "truthful": false, "revealed": false,
		"outcome": "", "reward": [], "mods": {}, "no_effect": [], "t12_pending": false,
		"treasures_lost": 0, "debt_gained": 0, "contestor_won": false, "c12_seen": false,
		"swaps": [],
	}
	var steps: Array = [{"op": "reveal_mission"}]
	if cfg("destiny_timing", "after_commit") == "start":
		steps.append({"op": "draw_destiny"})
	steps += [{"op": "ask_declare"}, {"op": "ask_commit"}, {"op": "ask_early_trick"}]
	if cfg("destiny_timing", "after_commit") != "start":
		steps.append({"op": "draw_destiny"})
	steps += [{"op": "offer_roles"}, {"op": "ask_late_trick"}, {"op": "resolve"}]
	push_front(steps)


func _op_reveal_mission(_st: Dictionary) -> void:
	set_phase("revelacao_missao")
	var forced: String = s.debug.get("force_mission", "")
	var mid := ""
	if forced != "" and s.mission_deck.has(forced):
		s.mission_deck.erase(forced)
		mid = forced
		s.debug.erase("force_mission")
	else:
		if s.mission_deck.is_empty():
			# Só acontece em partidas experimentais (mais rodadas que Missões).
			s.metrics.mission_reuse += 1
			s.mission_deck = s.mission_discard.duplicate()
			s.mission_discard = []
			rng.shuffle(s.mission_deck)
			log_public("Missões esgotadas: missões resolvidas foram reembaralhadas (regra experimental).", "warn")
		mid = s.mission_deck.pop_front()
	s.adv.mission = mid
	var m := db.mission(mid, s.config)
	var attrs: Array = []
	for a in m.attributes:
		attrs.append(CardDB.ATTR_NAMES[a])
	log_public("Aventura %d — %s é o aventureiro. Missão: %s (aceita %s; ganho %d, perda %d, Dívida %d)." % [
		s.adventure_no, pname(s.adventurer), m.name, " / ".join(attrs), m.gain, m.loss, m.debt], "mission", {"mission": mid})


func mission_data() -> Dictionary:
	return db.mission(s.adv.mission, s.config)


func _op_ask_declare(_st: Dictionary) -> void:
	set_phase("declaracao")
	var opts: Array = []
	for a in mission_data().attributes:
		opts.append({"id": a, "label": CardDB.ATTR_NAMES[a]})
	ask(s.adventurer, "declare", "Declare um atributo aceito pela Missão.", opts, {"op": "on_declare"})


func _op_on_declare(st: Dictionary) -> void:
	s.adv.declared = st.answer
	log_public("%s declarou %s." % [pname(s.adventurer), CardDB.ATTR_NAMES[st.answer]], "declare", {"attr": st.answer})


func _op_ask_commit(_st: Dictionary) -> void:
	set_phase("comprometimento")
	var opts := hand_options(s.adventurer)
	if not cfg("allow_any_card_commit", true):
		var only_res := hand_options(s.adventurer, "resource")
		if not only_res.is_empty():
			opts = only_res
	if opts.is_empty():
		log_public("%s não tem cartas para comprometer." % pname(s.adventurer), "warn")
		return
	ask(s.adventurer, "commit", "Escolha a carta que fica virada para baixo como sua alegação (%s). Pode ser um blefe." % CardDB.ATTR_NAMES[s.adv.declared], opts, {"op": "on_commit"})


func _op_on_commit(st: Dictionary) -> void:
	var uid: String = st.answer
	s.players[s.adventurer].hand.erase(uid)
	s.adv.committed = uid
	s.adv.original_committed = uid
	s.adv.commit_truthful_initial = proves(uid, s.adv.declared)
	log_public("%s comprometeu uma carta virada para baixo." % pname(s.adventurer), "commit")
	log_private(s.adventurer, "Você comprometeu: %s." % card_label(uid))


func _op_ask_early_trick(_st: Dictionary) -> void:
	set_phase("truque_antecipado")
	var opts := hand_options(s.adventurer, "trick")
	if opts.is_empty():
		return
	opts.append({"id": "none", "label": "Aguardar (não usar agora)"})
	ask(s.adventurer, "early_trick", "Quer preparar um Truque virado para baixo agora?", opts, {"op": "on_early_trick"})


func _op_on_early_trick(st: Dictionary) -> void:
	if st.answer == "none":
		return
	s.players[s.adventurer].hand.erase(st.answer)
	s.adv.trick = st.answer
	s.adv.trick_early = true
	log_public("%s preparou um Truque virado para baixo." % pname(s.adventurer), "trick_hidden")


func _op_draw_destiny(_st: Dictionary) -> void:
	set_phase("destino")
	Destiny.draw(self)


func _op_offer_roles(_st: Dictionary) -> void:
	set_phase("intervencoes")
	var steps: Array = []
	for p in Destiny.table_order_from(self, s.adventurer):
		var role: String = s.adv.roles.get(str(p), "")
		if role == "sabotador" or role == "contestador":
			steps.append({"op": "offer", "role": role, "candidate": p, "tried": [p], "reserve": false})
	push_front(steps)


func _op_offer(st: Dictionary) -> void:
	var p: int = int(st.candidate)
	var role: String = st.role
	var eligible := Destiny.eligible(self, p, role)
	var role_name := "Sabotador" if role == "sabotador" else "Contestador"
	if eligible and role == "contestador" and s.debug.get("force_contest", false):
		push_front([{"op": "on_offer", "role": role, "candidate": p, "tried": st.tried, "reserve": st.reserve, "answer": "accept", "auto": true}])
		return
	if not eligible and not (is_human(p) and cfg("ask_ineligible_humans", true)):
		push_front([{"op": "on_offer", "role": role, "candidate": p, "tried": st.tried, "reserve": st.reserve, "answer": "decline", "auto": true}])
		return
	var opts: Array = []
	if eligible:
		opts.append({"id": "accept", "label": "Aceitar (%s)" % role_name})
	opts.append({"id": "decline", "label": "Recusar"})
	var why := "" if eligible else (" Você não tem Complicação." if role == "sabotador" else " Você não tem Tesouro para apostar.")
	var prompt := ("Você recebeu o direito de Sabotar (usar uma Complicação)." if role == "sabotador" else "Você recebeu o direito de Contestar (apostar um Tesouro).") + why
	ask(p, "offer_" + role, prompt, opts, {"op": "on_offer", "role": role, "candidate": p, "tried": st.tried, "reserve": st.reserve})


func _op_on_offer(st: Dictionary) -> void:
	var p: int = int(st.candidate)
	var role: String = st.role
	var role_name := "Sabotador" if role == "sabotador" else "Contestador"
	if st.answer == "accept":
		if st.reserve:
			s.adv.reserves_used.append(p)
		log_public("%s aceitou o Destino de %s%s." % [pname(p), role_name, " (como Reserva)" if st.reserve else ""], "accept_" + role, {"player": p})
		if role == "sabotador":
			s.adv.saboteur = p
			push_front([{"op": "ask_complication"}])
		else:
			s.adv.contestor = p
			push_front([{"op": "ask_bet"}])
		return
	log_public("%s recusou o Destino de %s." % [pname(p), role_name], "decline", {"player": p})
	var nxt := Destiny.next_reserve(self, p, st.tried)
	if nxt >= 0:
		var tried: Array = st.tried.duplicate()
		tried.append(nxt)
		log_public("A oportunidade de %s passa para %s (Reserva)." % [role_name, pname(nxt)], "pass_role")
		push_front([{"op": "offer", "role": role, "candidate": nxt, "tried": tried, "reserve": true}])
	else:
		log_public("Ninguém assumiu o papel de %s nesta aventura." % role_name, "nobody")


func _op_ask_complication(_st: Dictionary) -> void:
	var p: int = s.adv.saboteur
	ask(p, "complication", "Escolha a Complicação (fica aberta; efeito aplicado na Resolução).", hand_options(p, "complication"), {"op": "on_complication"})


func _op_on_complication(st: Dictionary) -> void:
	var p: int = s.adv.saboteur
	s.players[p].hand.erase(st.answer)
	s.adv.complication = st.answer
	s.players[p].stats.complications += 1
	log_public("%s jogou a Complicação %s." % [pname(p), card_label(st.answer)], "complication", {"uid": st.answer})
	if card(st.answer).model == "C12" and cfg("c12_timing", "resolution") == "immediate":
		comp_fx.c12_peek(self)


func _op_ask_bet(_st: Dictionary) -> void:
	var p: int = s.adv.contestor
	ask(p, "bet", "Escolha o Tesouro que vai apostar (o valor fica secreto).", treasure_options(p), {"op": "on_bet"})


func _op_on_bet(st: Dictionary) -> void:
	var p: int = s.adv.contestor
	remove_treasure_from(p, st.answer)
	s.adv.bet = st.answer
	s.players[p].stats.contests += 1
	log_public("%s contestou a declaração e apostou um Tesouro." % pname(p), "contest", {"player": p})
	log_private(p, "Você apostou o Tesouro de +%d." % treasure_value(st.answer))


func _op_ask_late_trick(_st: Dictionary) -> void:
	set_phase("truque_tardio")
	if s.adv.trick != "":
		return
	var opts := hand_options(s.adventurer, "trick")
	if opts.is_empty():
		return
	opts.append({"id": "none", "label": "Não usar Truque"})
	ask(s.adventurer, "late_trick", "Conhecendo as intervenções, quer usar um Truque (aberto)?", opts, {"op": "on_late_trick"})


func _op_on_late_trick(st: Dictionary) -> void:
	if st.answer == "none":
		return
	s.players[s.adventurer].hand.erase(st.answer)
	s.adv.trick = st.answer
	s.adv.trick_early = false
	s.adv.trick_revealed = true
	log_public("%s usou o Truque %s (aberto)." % [pname(s.adventurer), card_label(st.answer)], "trick", {"uid": st.answer})


func _op_resolve(_st: Dictionary) -> void:
	# Ordem obrigatória: TRUQUE → COMPLICAÇÃO → CONTESTAÇÃO → resultado → encerramento.
	push_front([
		{"h": "fx", "op": "resolve_trick"},
		{"h": "fx", "op": "resolve_complication"},
		{"h": "fx", "op": "resolve_contest"},
		{"h": "fx", "op": "apply_outcome"},
		{"op": "cleanup"},
		{"op": "refill_start"},
		{"op": "end_adventure"},
	])


func _op_cleanup(_st: Dictionary) -> void:
	set_phase("encerramento_aventura")
	var a: Dictionary = s.adv
	var ap: int = a.adventurer
	# 5. Recurso comprometido
	if a.committed != "":
		if a.contest_effective and cfg("discard_committed_on_contest", true):
			discard_action(a.committed)
			log_public("A carta comprometida foi descartada (houve Contestação).", "discard")
		elif a.mods.get("c10", false):
			discard_action(a.committed)
			log_public("Mãos Atadas: a carta comprometida foi descartada sem ser revelada.", "discard")
		else:
			s.players[ap].hand.append(a.committed)
			log_private(ap, "Sua carta comprometida voltou para a mão.")
		a.committed = ""
	# 6–7. Truque e Complicação usados
	if a.trick != "":
		discard_action(a.trick)
		s.players[ap].stats.tricks += 1
		if not s.public_revealed.has(a.trick):
			s.public_revealed.append(a.trick)
	if a.complication != "":
		discard_action(a.complication)
		if not s.public_revealed.has(a.complication):
			s.public_revealed.append(a.complication)
	# Aposta que ainda estiver separada (segurança: nunca deveria sobrar)
	if a.bet != "":
		s.players[a.contestor].treasures.append(a.bet)
		s.metrics.integrity_errors.append("bet_left_A%d" % s.adventure_no)
		a.bet = ""


func _op_refill_start(_st: Dictionary) -> void:
	set_phase("reposicao")
	var steps: Array = []
	if s.adv.t12_pending:
		steps.append({"h": "trick", "op": "t12_draw"})
	steps.append({"op": "refill_all"})
	push_front(steps)


func _op_refill_all(_st: Dictionary) -> void:
	var hs := int(cfg("hand_size", 5))
	for p in Destiny.table_order_from(self, s.adventurer, true):
		var got := 0
		while s.players[p].hand.size() < hs:
			var uid := draw_action()
			if uid == "":
				break
			s.players[p].hand.append(uid)
			got += 1
		if got > 0:
			log_public("%s repôs %d carta(s)." % [pname(p), got], "draw", {"player": p, "count": got})


func _op_end_adventure(_st: Dictionary) -> void:
	var a: Dictionary = s.adv
	s.mission_discard.append(a.mission)
	resolver.record_metrics(self)
	var no: int = s.adventure_no
	s.adv = {}
	if cfg("integrity_checks", true):
		var errs := Integrity.check(self, true)
		for e in errs:
			s.metrics.integrity_errors.append("A%d: %s" % [no, e])
			push_error("Integridade: " + e)
	s.turn_in_round += 1
	var n := n_players()
	if s.turn_in_round >= n:
		if s.round >= int(cfg("rounds", 4)):
			push_front([{"op": "end_game"}])
		else:
			push_front([{"op": "start_round"}])
	else:
		push_front([{"op": "start_adventure"}])
	adventure_ended.emit(no)


func _op_end_game(_st: Dictionary) -> void:
	set_phase("fim_partida")
	_snapshot_scores()
	s.results = Scoring.rank(self)
	for r in s.results:
		var vals: Array = []
		for v in r.treasure_values:
			vals.append("+%d" % v)
		var dvals: Array = []
		for d in r.debt_values:
			dvals.append(str(d))
		log_public("%s: Tesouros [%s] Dívidas [%s] = %d pontos (%dº)." % [r.name, ", ".join(vals), ", ".join(dvals), r.net, r.rank], "final")
	s.finished = true
	game_finished.emit(s.results)


# ---------------------------------------------------------------- depuração (marca a partida)

func debug_set(key: String, value: Variant) -> void:
	s.debug[key] = value
	s.debug_tainted = true


## Coloca uma instância do modelo na mão de p, trocando por uma carta da mão (preserva a integridade).
func debug_give_card(p: int, model_id: String) -> bool:
	var uid := ""
	for zone in ["action_deck", "action_discard"]:
		for u in s[zone]:
			if s.cards[u].model == model_id:
				uid = u
				s[zone].erase(u)
				break
		if uid != "":
			break
	if uid == "":
		for q in n_players():
			if q == p:
				continue
			for u in s.players[q].hand:
				if s.cards[u].model == model_id:
					uid = u
					s.players[q].hand.erase(u)
					s.players[q].hand.append(s.action_deck.pop_front())
					break
			if uid != "":
				break
	if uid == "":
		return false
	var hand: Array = s.players[p].hand
	if hand.size() >= int(cfg("hand_size", 5)):
		var out: String = hand.pop_front()
		s.action_deck.append(out)
	hand.append(uid)
	s.debug_tainted = true
	return true


## Define os Tesouros de p com os valores pedidos (troca com o monte; nunca cria cartas).
func debug_set_treasures(p: int, values: Array) -> bool:
	for uid in s.players[p].treasures:
		s.treasure_deck.append(uid)
	s.players[p].treasures = []
	for v in values:
		var found := ""
		for uid in s.treasure_deck:
			if int(s.treasures[uid].value) == int(v):
				found = uid
				break
		if found == "":
			return false
		s.treasure_deck.erase(found)
		s.players[p].treasures.append(found)
	s.debug_tainted = true
	return true


func debug_set_debts(p: int, values: Array) -> void:
	s.players[p].debts = []
	for v in values:
		s.players[p].debts.append({"value": -absi(int(v)), "source": "depuração", "adventure": s.adventure_no})
	s.debug_tainted = true
