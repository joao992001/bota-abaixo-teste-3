## Configuração da partida: jogadores (humanos/bots), dificuldade, personalidade, velocidade e regras experimentais.
extends Control

const Style := preload("res://ui/style.gd")

const PERS := ["honesto", "mentiroso", "covarde", "ganancioso", "vingativo", "calculista"]
const DIFFS := ["facil", "normal", "dificil"]
const NAMES := ["Ana", "Bruno", "Carla", "Davi", "Elisa", "Fábio"]
const RULE_OPTIONS := [
	["partial_loss_mode", "Tesouros insuficientes no fracasso", ["lose_available", "debt_instead"], ["perde só os que tem", "recebe a Dívida da Missão"]],
	["loss_choice", "Quem escolhe os Tesouros perdidos", ["owner", "random"], ["o dono", "sorteio"]],
	["discard_committed_on_contest", "Recurso após Contestação efetiva", [true, false], ["descartado", "volta à mão"]],
	["allow_any_card_commit", "Pode comprometer Truque/Complicação como blefe", [true, false], ["sim", "não (só Recursos)"]],
	["treasure_return", "Tesouros devolvidos ao monte", ["shuffle", "bottom"], ["reembaralhar", "fundo do monte"]],
	["destiny_timing", "Momento do sorteio de Destino", ["after_commit", "start"], ["após comprometer", "após revelar a Missão"]],
	["c12_timing", "Fiscalização Surpresa (C12)", ["resolution", "immediate"], ["na Resolução", "ao jogar (experimental)"]],
]

var mode := "bots"
var count := 4
var rows_box: VBoxContainer
var count_label: Label
var rows: Array = []      # [{name, kind, pers, diff}]
var rounds := 4
var seed_edit: LineEdit
var rounds_label: Label
var rule_pickers := {}
var disabled := {}


func setup(p: Dictionary) -> void:
	mode = p.get("mode", "bots")
	var outer := Style.vbox(12)
	outer.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(outer)
	var top := Style.hbox()
	top.add_child(Style.button("‹ Voltar", func(): App.goto("menu"), 24, 64))
	var t := Style.title({"bots": "Jogar contra bots", "custom": "Partida personalizada", "local": "Multiplayer local"}[mode], 36)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)
	outer.add_child(top)
	var body := Style.vbox(14)
	outer.add_child(Style.scroll_v(body))
	# quantidade
	var cnt := Style.hbox()
	cnt.add_child(Style.label("Jogadores:", 26, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
	cnt.add_child(Style.button("−", func(): _set_count(count - 1), 32, 64))
	count_label = Style.label(str(count), 34, Style.GOLD_LIGHT, HORIZONTAL_ALIGNMENT_CENTER, false)
	count_label.custom_minimum_size = Vector2(60, 0)
	cnt.add_child(count_label)
	cnt.add_child(Style.button("+", func(): _set_count(count + 1), 32, 64))
	body.add_child(cnt)
	rows_box = Style.vbox(8)
	body.add_child(rows_box)
	for i in 6:
		var kind := "bot"
		if mode == "local" or i == 0:
			kind = "human"
		rows.append({"name": NAMES[i] if kind == "human" else "Bot " + NAMES[i], "kind": kind, "pers": PERS[(i + 4) % 6], "diff": "normal"})
	_set_count(4)
	# velocidade
	body.add_child(Style.label("Velocidade das animações e dos bots", 22, Style.PARCH_2))
	var sp := HSlider.new()
	sp.min_value = 0.5
	sp.max_value = 3.0
	sp.step = 0.25
	sp.value = App.speed()
	sp.custom_minimum_size = Vector2(0, 48)
	sp.value_changed.connect(func(v):
		App.settings.speed = v
		App.save_settings())
	body.add_child(sp)
	# experimental
	var exp := Style.panel(Style.WOOD, Color(Style.CAT_COLORS.complication, 0.6))
	var ev := Style.vbox(8)
	exp.add_child(ev)
	ev.add_child(Style.label("Regras experimentais (fora do padrão oficial ficam marcadas)", 22, Style.CAT_COLORS.complication.lightened(0.3)))
	var rr := Style.hbox()
	rr.add_child(Style.label("Rodadas:", 22, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
	rr.add_child(Style.button("−", func(): _set_rounds(rounds - 1), 26, 56))
	rounds_label = Style.label("4 (oficial)", 24, Style.GOLD_LIGHT, HORIZONTAL_ALIGNMENT_CENTER, false)
	rr.add_child(rounds_label)
	rr.add_child(Style.button("+", func(): _set_rounds(rounds + 1), 26, 56))
	ev.add_child(rr)
	var sr := Style.hbox()
	sr.add_child(Style.label("Semente (opcional):", 22, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
	seed_edit = LineEdit.new()
	seed_edit.placeholder_text = "aleatória"
	seed_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	seed_edit.custom_minimum_size = Vector2(0, 56)
	sr.add_child(seed_edit)
	ev.add_child(sr)
	for ro in RULE_OPTIONS:
		ev.add_child(Style.label(ro[1], 20, Style.PARCH_2))
		var ob := Style.option_button(ro[3], 0)
		rule_pickers[ro[0]] = ob
		ev.add_child(ob)
	ev.add_child(Style.label("Desativar cartas para teste:", 20, Style.PARCH_2))
	var grid := GridContainer.new()
	grid.columns = 4
	for m in App.db.trick_ids + App.db.complication_ids:
		var cb := CheckBox.new()
		cb.text = m
		cb.add_theme_font_size_override("font_size", 20)
		cb.tooltip_text = App.db.models[m].name
		cb.toggled.connect(func(on): disabled[m] = on)
		grid.add_child(cb)
	ev.add_child(grid)
	body.add_child(exp)
	outer.add_child(Style.button("Começar partida", _start, 32, 90))


func _set_count(n: int) -> void:
	count = clampi(n, 3, 6)
	count_label.text = str(count)
	for c in rows_box.get_children():
		c.queue_free()
	for i in count:
		rows_box.add_child(_row(i))


func _set_rounds(n: int) -> void:
	rounds = clampi(n, 1, 8)
	rounds_label.text = "%d%s" % [rounds, " (oficial)" if rounds == 4 else " (EXPERIMENTAL)"]


func _row(i: int) -> Control:
	var r: Dictionary = rows[i]
	var pan := Style.panel(Style.WOOD_3 if r.kind == "human" else Style.WOOD_2)
	var v := Style.vbox(6)
	pan.add_child(v)
	var h := Style.hbox()
	var ne := LineEdit.new()
	ne.text = r.name
	ne.custom_minimum_size = Vector2(0, 56)
	ne.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ne.text_changed.connect(func(t): r.name = t)
	h.add_child(ne)
	var kb := Style.button("Humano" if r.kind == "human" else "Bot", func(): pass, 22, 56)
	kb.custom_minimum_size.x = 130
	kb.pressed.connect(func():
		r.kind = "bot" if r.kind == "human" else "human"
		if r.kind == "bot" and not r.name.begins_with("Bot"):
			r.name = "Bot " + NAMES[i]
		elif r.kind == "human" and r.name.begins_with("Bot "):
			r.name = NAMES[i]
		_set_count(count))
	kb.disabled = mode == "bots" or mode == "local"
	h.add_child(kb)
	v.add_child(h)
	if r.kind == "bot":
		var h2 := Style.hbox()
		var pnames: Array = PERS.map(func(k): return App.db.bot_profiles.personalities[k].name)
		var po := Style.option_button(pnames, PERS.find(r.pers))
		po.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		po.item_selected.connect(func(ix): r.pers = PERS[ix])
		h2.add_child(po)
		var dnames: Array = DIFFS.map(func(k): return App.db.bot_profiles.difficulties[k].name)
		var dob := Style.option_button(dnames, DIFFS.find(r.diff))
		dob.item_selected.connect(func(ix): r.diff = DIFFS[ix])
		h2.add_child(dob)
		v.add_child(h2)
	return pan


func _start() -> void:
	var setup: Array = []
	var humans := 0
	for i in count:
		var r: Dictionary = rows[i]
		var nm: String = r.name.strip_edges()
		if nm == "":
			nm = NAMES[i]
		setup.append({"name": nm, "kind": r.kind, "personality": r.pers, "difficulty": r.diff})
		humans += 1 if r.kind == "human" else 0
	var ov := {}
	if rounds != 4:
		ov["rounds"] = rounds
		if rounds * count > 24:
			ov["reuse_missions_if_needed"] = true
	for ro in RULE_OPTIONS:
		var ix: int = rule_pickers[ro[0]].selected
		if ix != 0:
			ov[ro[0]] = ro[2][ix]
	var dis: Array = []
	for m in disabled.keys():
		if disabled[m]:
			dis.append(m)
	if not dis.is_empty():
		ov["disabled_models"] = dis
	var sd := int(seed_edit.text) if seed_edit.text.strip_edges().is_valid_int() else randi()
	App.goto("match", {"setup": setup, "overrides": ov, "seed": sd, "hotseat": humans > 1})
