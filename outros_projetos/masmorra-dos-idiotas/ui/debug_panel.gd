## Ferramentas de depuração (só no modo de desenvolvimento). Qualquer uso marca a partida como manipulada.
extends PanelContainer

const Style := preload("res://ui/style.gd")

signal closed

var m                     # tela da partida
var e
var out: TextEdit
var player_ob: OptionButton
var model_ob: OptionButton
var mission_ob: OptionButton
var role_obs: Array = []
var tre_edit: LineEdit
var debt_edit: LineEdit


func open(match_screen) -> void:
	m = match_screen
	e = m.e
	add_theme_stylebox_override("panel", Style.flat(Style.WOOD, Style.CAT_COLORS.complication, 3, 12, 12))
	var v := Style.vbox(8)
	add_child(v)
	v.add_child(Style.title("Depuração", 30))
	v.add_child(Style.label("Alterações marcam a partida como MANIPULADA. Valem para a próxima aventura quando dito.", 18, Style.CAT_COLORS.complication.lightened(0.3)))
	var body := Style.vbox(8)
	v.add_child(Style.scroll_v(body))
	var names: Array = []
	for i in e.n_players():
		names.append(e.pname(i))
	# Missão da próxima aventura
	var mids: Array = e.s.mission_deck.duplicate()
	mission_ob = Style.option_button(mids.map(func(x): return "%s — %s" % [x, App.db.missions[x].name]))
	body.add_child(Style.label("Missão da próxima aventura:", 20))
	var h1 := Style.hbox()
	mission_ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h1.add_child(mission_ob)
	h1.add_child(Style.button("Definir", func():
		if mids.size() > 0:
			e.debug_set("force_mission", mids[mission_ob.selected])
			_say("Próxima Missão: " + mids[mission_ob.selected]), 20, 56))
	body.add_child(h1)
	# Inserir carta
	body.add_child(Style.label("Inserir carta na mão (troca por uma carta da mão):", 20))
	player_ob = Style.option_button(names)
	var models: Array = App.db.resource_ids + App.db.trick_ids + App.db.complication_ids
	model_ob = Style.option_button(models.map(func(x): return "%s — %s" % [x, App.db.models[x].name]))
	var h2 := Style.hbox()
	h2.add_child(player_ob)
	model_ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h2.add_child(model_ob)
	body.add_child(h2)
	body.add_child(Style.button("Inserir carta", func():
		var ok: bool = e.debug_give_card(player_ob.selected, models[model_ob.selected])
		_say("Carta inserida." if ok else "Carta indisponível (já está em jogo na mesa)."), 20, 56))
	# Tesouros e Dívidas
	tre_edit = LineEdit.new()
	tre_edit.placeholder_text = "Tesouros, ex.: 1,3,5"
	tre_edit.custom_minimum_size = Vector2(0, 52)
	debt_edit = LineEdit.new()
	debt_edit.placeholder_text = "Dívidas, ex.: 2,1"
	debt_edit.custom_minimum_size = Vector2(0, 52)
	body.add_child(Style.label("Tesouros / Dívidas do jogador selecionado acima:", 20))
	body.add_child(tre_edit)
	body.add_child(Style.button("Definir Tesouros", func():
		var vals: Array = Array(tre_edit.text.split(",", false)).map(func(x): return int(x))
		_say("Tesouros definidos." if e.debug_set_treasures(player_ob.selected, vals) else "Valores indisponíveis no monte."), 20, 56))
	body.add_child(debt_edit)
	body.add_child(Style.button("Definir Dívidas", func():
		e.debug_set_debts(player_ob.selected, Array(debt_edit.text.split(",", false)).map(func(x): return int(x)))
		_say("Dívidas definidas."), 20, 56))
	# Papéis
	body.add_child(Style.label("Forçar papéis de Destino (próximo sorteio):", 20))
	role_obs = []
	for i in e.n_players():
		var h := Style.hbox()
		h.add_child(Style.label(e.pname(i), 18, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
		var ob := Style.option_button(["(sorteio)", "Sabotador", "Contestador", "Reserva"])
		role_obs.append(ob)
		h.add_child(ob)
		body.add_child(h)
	body.add_child(Style.button("Aplicar papéis", func():
		var r := {}
		for i in role_obs.size():
			var ix: int = role_obs[i].selected
			if ix > 0:
				r[str(i)] = ["", "sabotador", "contestador", "reserva"][ix]
		e.debug_set("force_roles", r)
		_say("Papéis forçados: " + str(r)), 20, 56))
	var fc := CheckButton.new()
	fc.text = "Forçar Contestação (Contestador elegível aceita)"
	fc.button_pressed = e.s.debug.get("force_contest", false)
	fc.toggled.connect(func(on): e.debug_set("force_contest", on))
	body.add_child(fc)
	# Avançar / estado / reproduzir
	body.add_child(Style.button("Avançar uma fase (o bot decide por quem está na vez)", func():
		if not e.s.pending.is_empty():
			e.s.debug_tainted = true
			m.bots.act(e)
			_say("Decisão tomada: " + m.bots.last_why), 20, 64))
	body.add_child(Style.label("Semente: %d" % int(e.s.seed), 20))
	body.add_child(Style.button("Ver estado completo", func(): out.text = JSON.stringify(e.save_state(), "  ").substr(0, 60000), 20, 56))
	body.add_child(Style.label("Reproduzir aventura (volta ao início dela):", 20))
	var snaps := HFlowContainer.new()
	for snap in m.snapshots:
		var no: int = snap[0]
		var txt: String = snap[1]
		snaps.add_child(Style.button("A%d" % no, func():
			e.from_text(txt)
			e.s.debug_tainted = true
			m.bots.attach(e)
			if e.s.pending.is_empty():
				e.advance()
			_say("Estado restaurado para o início da aventura %d." % no), 20, 56))
	body.add_child(snaps)
	out = TextEdit.new()
	out.custom_minimum_size = Vector2(0, 260)
	out.editable = false
	body.add_child(out)
	v.add_child(Style.button("Fechar", func(): closed.emit(), 24, 72))


func _say(t: String) -> void:
	out.text = t
	m._refresh()
