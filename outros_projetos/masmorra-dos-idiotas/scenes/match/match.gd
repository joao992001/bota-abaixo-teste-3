## Tela da partida. Integra a interface ao motor real: lê o estado, mostra SÓ o que o jogador que
## está com o aparelho pode ver e envia as escolhas para engine.submit() (que valida tudo).
extends Control

const Style := preload("res://ui/style.gd")
const CardView := preload("res://ui/card_view.gd")
const AttrIcon := preload("res://ui/attr_icon.gd")
const GameEngine := preload("res://core/game_engine.gd")
const Bots := preload("res://ai/bot_controller.gd")
const CardDB := preload("res://core/card_db.gd")
const Scoring := preload("res://core/scoring.gd")
const PlayerPanel := preload("res://ui/player_panel.gd")
const DebugPanel := preload("res://ui/debug_panel.gd")

const VERBS := {"commit": "Comprometer (virada para baixo)", "early_trick": "Preparar este Truque (oculto)", "late_trick": "Usar este Truque",
	"complication": "Jogar esta Complicação", "t01_swap": "Dar esta carta", "t01_sub": "Colocar no lugar", "t03_sub": "Colocar no lugar",
	"t02_take": "Pegar esta carta", "c08_take": "Pegar esta carta", "t02_give": "Entregar esta carta", "c08_give": "Entregar esta carta",
	"t12_keep": "Manter esta carta"}

var e: GameEngine
var bots := Bots.new()
var meta: Dictionary = {}
var viewer := -1                # jogador cujas informações privadas estão visíveis (-1 = só públicas)
var hotseat := false
var single_human := -1
var waiting := false
var hold_left := 0.0
var bot_delay := 0.0
var seen_private := {}
var snapshots: Array = []       # [[aventura, texto]] para reproduzir no modo de depuração
var fx_queue: Array = []

# nós
var top_label: Label
var players_row: HBoxContainer
var mission_slot: Control
var mission_info: VBoxContainer
var table_row: HBoxContainer
var feed: VBoxContainer
var prompt_label: Label
var options_box: HFlowContainer
var choice_row: HBoxContainer
var choice_scroll: ScrollContainer
var hand_row: HBoxContainer
var treasure_row: HFlowContainer
var private_label: Label
var privacy: Control
var overlay_layer: Control
var debug_banner: Label
var main_split: BoxContainer
var bottom_panel: PanelContainer
var player_panels: Array = []


func setup(p: Dictionary) -> void:
	e = GameEngine.new(App.db)
	e.dev_trace = App.settings.dev_mode
	var fresh := true
	if p.get("load", false):
		var sv := App.read_save()
		if sv.is_empty() or not e.from_text(sv.engine):
			App.goto("menu")
			return
		meta = sv.meta
		fresh = false
	else:
		meta = {"setup": p.setup, "overrides": p.get("overrides", {}), "seed": p.seed, "hotseat": p.get("hotseat", false)}
		e.new_game(p.setup, App.db.make_config(meta.overrides), int(p.seed))
	hotseat = meta.hotseat
	var humans: Array = []
	for i in e.n_players():
		if e.is_human(i):
			humans.append(i)
	if humans.size() == 1:
		single_human = humans[0]
		viewer = single_human
	bots.attach(e)
	e.event_emitted.connect(_on_event)
	e.adventure_ended.connect(_on_adventure_ended)
	_build()
	if fresh:
		snapshots.append([1, e.to_text()])
	if e.s.pending.is_empty() and not e.s.finished:
		e.advance()
	_after_change()


# ---------------------------------------------------------------- construção

func _build() -> void:
	var root := Style.vbox(8)
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(root)
	var top := Style.hbox(6)
	top_label = Style.label("", 22, Style.GOLD_LIGHT, HORIZONTAL_ALIGNMENT_LEFT, false)
	top_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_label.clip_text = true
	top.add_child(top_label)
	top.add_child(Style.button("Histórico", _show_log, 20, 56))
	if App.settings.dev_mode:
		top.add_child(Style.button("Depurar", _show_debug, 20, 56))
	top.add_child(Style.button("Menu", _show_menu, 20, 56))
	root.add_child(top)
	debug_banner = Style.label("", 18, Style.CAT_COLORS.complication.lightened(0.2), HORIZONTAL_ALIGNMENT_CENTER)
	root.add_child(debug_banner)
	var ps := ScrollContainer.new()
	ps.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	ps.custom_minimum_size = Vector2(0, 128)
	players_row = Style.hbox(6)
	ps.add_child(players_row)
	root.add_child(ps)
	for i in e.n_players():
		var pp := PlayerPanel.new()
		players_row.add_child(pp)
		player_panels.append(pp)
	main_split = VBoxContainer.new()
	main_split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	main_split.add_theme_constant_override("separation", 8)
	root.add_child(main_split)
	# centro: Missão + mesa + acontecimentos
	var center := Style.vbox(8)
	center.size_flags_vertical = Control.SIZE_EXPAND_FILL
	center.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var mrow := Style.hbox(12)
	mission_slot = CenterContainer.new()
	mission_slot.custom_minimum_size = Vector2(150, 210)
	mrow.add_child(mission_slot)
	mission_info = Style.vbox(4)
	mission_info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mrow.add_child(mission_info)
	center.add_child(mrow)
	table_row = Style.hbox(8)
	table_row.alignment = BoxContainer.ALIGNMENT_CENTER
	center.add_child(table_row)
	center.add_child(Style.label("Últimos acontecimentos (mais recente primeiro):", 16, Style.STONE, HORIZONTAL_ALIGNMENT_LEFT, false))
	feed = Style.vbox(2)
	var fs := Style.scroll_v(feed)
	fs.custom_minimum_size = Vector2(0, 90)
	center.add_child(fs)
	main_split.add_child(center)
	# área inferior: instrução, opções, mão e Tesouros privados
	bottom_panel = Style.panel(Style.PARCH_2.darkened(0.55), Style.GOLD, 10)
	var bv := Style.vbox(8)
	bottom_panel.add_child(bv)
	prompt_label = Style.label("", 24, Style.GOLD_LIGHT)
	bv.add_child(prompt_label)
	options_box = HFlowContainer.new()
	options_box.add_theme_constant_override("h_separation", 8)
	options_box.add_theme_constant_override("v_separation", 8)
	bv.add_child(options_box)
	choice_scroll = ScrollContainer.new()
	choice_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	choice_scroll.custom_minimum_size = Vector2(0, 176)
	choice_row = Style.hbox(8)
	choice_scroll.add_child(choice_row)
	bv.add_child(choice_scroll)
	var hs := ScrollContainer.new()
	hs.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	hs.custom_minimum_size = Vector2(0, 180)
	hand_row = Style.hbox(8)
	hand_row.alignment = BoxContainer.ALIGNMENT_CENTER
	hand_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hs.add_child(hand_row)
	bv.add_child(hs)
	private_label = Style.label("", 20, Style.PARCH)
	bv.add_child(private_label)
	treasure_row = HFlowContainer.new()
	treasure_row.add_theme_constant_override("h_separation", 6)
	bv.add_child(treasure_row)
	main_split.add_child(bottom_panel)
	overlay_layer = Control.new()
	overlay_layer.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(overlay_layer)
	resized.connect(_layout)
	_layout()


## Retrato: centro em cima, mão embaixo. Paisagem: lado a lado.
func _layout() -> void:
	if main_split == null:
		return
	var landscape := size.x > size.y * 1.1
	var want_h := landscape
	var is_h := main_split is HBoxContainer
	if want_h == is_h:
		return
	var kids := main_split.get_children()
	var parent := main_split.get_parent()
	var idx := main_split.get_index()
	var nb: BoxContainer = HBoxContainer.new() if want_h else VBoxContainer.new()
	nb.size_flags_vertical = Control.SIZE_EXPAND_FILL
	nb.add_theme_constant_override("separation", 8)
	for k in kids:
		main_split.remove_child(k)
		nb.add_child(k)
		k.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.remove_child(main_split)
	main_split.queue_free()
	parent.add_child(nb)
	parent.move_child(nb, idx)
	main_split = nb


# ---------------------------------------------------------------- laço

func _process(delta: float) -> void:
	if e == null or privacy != null:
		return
	if hold_left > 0.0:
		hold_left -= delta
		return
	if e.s.finished:
		return
	if bots.pending_is_bot(e):
		bot_delay -= delta
		if bot_delay <= 0.0:
			bots.act(e)
			_after_change()


func _after_change() -> void:
	if e.s.finished:
		App.delete_save()
		App.play("victory")
		_refresh()
		hold_left = 999.0
		await get_tree().create_timer(max(0.6, App.anim_time(1.2))).timeout
		App.goto("results", {"results": e.s.results, "meta": meta, "tainted": e.s.debug_tainted, "official": e.s.config.get("official", true)})
		return
	var req: Dictionary = e.s.pending
	if req.is_empty():
		_refresh()
		return
	var p: int = int(req.player)
	if e.is_human(p):
		if hotseat and viewer != p:
			viewer = -1
			_refresh()
			_show_privacy(p)
			return
		viewer = p
	else:
		if hotseat:
			viewer = -1
		bot_delay = _bot_delay_for(req.type)
	_refresh()


func _bot_delay_for(t: String) -> float:
	if not App.settings.animations:
		return 0.05
	var base := 0.9
	if t.begins_with("offer"):
		base = 0.55
	elif t in ["lose_treasure", "t09_return", "c11_give", "c12_message"]:
		base = 0.6
	return base / App.speed()


func _choose(option_id: String) -> void:
	var req: Dictionary = e.s.pending
	if req.is_empty():
		return
	var p: int = int(req.player)
	if p != viewer:
		return
	App.play("click")
	var r: Dictionary = e.submit(p, option_id)
	if not r.ok:
		prompt_label.text = "Ação inválida: " + r.error
		return
	_close_overlays()
	if hotseat and not e.s.pending.is_empty() and int(e.s.pending.player) != p:
		viewer = -1
	_after_change()


# ---------------------------------------------------------------- privacidade (passar o aparelho)

func _show_privacy(p: int) -> void:
	_close_overlays()
	privacy = ColorRect.new()
	(privacy as ColorRect).color = Style.WOOD
	privacy.set_anchors_preset(Control.PRESET_FULL_RECT)
	privacy.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(privacy)
	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	privacy.add_child(cc)
	var v := Style.vbox(24)
	v.custom_minimum_size = Vector2(min(600, size.x - 40), 0)
	cc.add_child(v)
	v.add_child(Style.title("Passe o aparelho", 46))
	v.add_child(Style.label("Entregue o aparelho para", 26, Style.PARCH_2, HORIZONTAL_ALIGNMENT_CENTER))
	v.add_child(Style.title(e.pname(p), 60))
	v.add_child(Style.label("Os outros jogadores não devem olhar a tela.", 22, Style.STONE, HORIZONTAL_ALIGNMENT_CENTER))
	var b := Style.button("Sou %s — mostrar minhas cartas" % e.pname(p), func():
		viewer = p
		privacy.queue_free()
		privacy = null
		_refresh(), 28, 100)
	v.add_child(b)


# ---------------------------------------------------------------- atualização da tela

func _refresh() -> void:
	var s: Dictionary = e.s
	var a: Dictionary = s.adv
	var tag := "" if s.config.get("official", true) else " · REGRAS EXPERIMENTAIS"
	top_label.text = "Rodada %d/%d · Aventura %d%s" % [max(1, s.round), int(e.cfg("rounds", 4)), max(1, s.adventure_no), tag]
	debug_banner.text = "PARTIDA MANIPULADA (depuração) — não conta como partida normal" if s.debug_tainted else ""
	debug_banner.visible = s.debug_tainted
	var deciding: int = int(s.pending.player) if not s.pending.is_empty() else -1
	for i in player_panels.size():
		var role := ""
		if not a.is_empty():
			if i == int(a.adventurer):
				role = "aventureiro"
			else:
				role = str(a.roles.get(str(i), ""))
				if i == int(a.saboteur):
					role = "sabotador ✓"
				elif i == int(a.contestor):
					role = "contestador ✓"
		player_panels[i].show_player(e, i, role, i == deciding, i == viewer)
	_refresh_mission(a)
	_refresh_table(a)
	_refresh_feed()
	_refresh_bottom()


func _refresh_mission(a: Dictionary) -> void:
	for c in mission_slot.get_children():
		c.queue_free()
	for c in mission_info.get_children():
		c.queue_free()
	if a.is_empty() or a.mission == "":
		var back := CardView.new()
		back.setup(CardView.back_info("mission"), "m")
		mission_slot.add_child(back)
		mission_info.add_child(Style.label("Preparando a próxima aventura…", 22, Style.PARCH_2))
		return
	var m: Dictionary = e.mission_data()
	var cv := CardView.new()
	cv.setup(CardView.info_for_model(App.db, m.id), "m")
	cv.tapped.connect(func(v): _zoom(v.info))
	mission_slot.add_child(cv)
	mission_info.add_child(Style.label(m.name, 28, Style.GOLD_LIGHT))
	mission_info.add_child(Style.label("Aventureiro: %s" % e.pname(int(a.adventurer)), 22))
	var ah := HFlowContainer.new()
	for at in m.attributes:
		var chip := Style.hbox(4)
		chip.add_child(AttrIcon.new(at, 32))
		var declared: bool = a.declared == at
		chip.add_child(Style.label(CardDB.ATTR_NAMES[at] + (" (declarado)" if declared else ""), 20, Style.GOLD_LIGHT if declared else Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
		ah.add_child(chip)
	mission_info.add_child(ah)
	mission_info.add_child(Style.label("Sucesso: +%d Tesouro(s)   Fracasso: −%d Tesouro(s)   Sem Tesouros: Dívida %d" % [m.gain, m.loss, m.debt], 19, Style.PARCH_2))


func _slot(title: String, card_info: Dictionary, note: String = "") -> Control:
	var v := Style.vbox(2)
	v.add_child(Style.label(title, 16, Style.PARCH_2, HORIZONTAL_ALIGNMENT_CENTER, false))
	if card_info.is_empty():
		var ph := Style.panel(Color(0, 0, 0, 0.25), Color(Style.GOLD, 0.25))
		ph.custom_minimum_size = CardView.SIZES.xs
		v.add_child(ph)
	else:
		var cv := CardView.new()
		cv.setup(card_info, "xs")
		if not card_info.get("back", false):
			cv.tapped.connect(func(vv): _zoom(vv.info))
		v.add_child(cv)
	if note != "":
		v.add_child(Style.label(note, 15, Style.GOLD_LIGHT, HORIZONTAL_ALIGNMENT_CENTER))
	v.custom_minimum_size.x = 96
	return v


func _refresh_table(a: Dictionary) -> void:
	for c in table_row.get_children():
		c.queue_free()
	if a.is_empty():
		return
	var adv_p: int = int(a.adventurer)
	# Recurso comprometido: verso para todos; face para o próprio aventureiro ou após revelação.
	var ci := {}
	var note := ""
	if a.committed != "":
		var c := e.card(a.committed)
		if a.revealed:
			ci = CardView.info_for_model(App.db, c.model, a.committed)
			note = "verdadeira" if a.truthful else "BLEFE"
		elif viewer == adv_p:
			ci = CardView.info_for_model(App.db, c.model, a.committed)
			note = "oculta p/ outros"
		else:
			ci = CardView.back_info("action")
	table_row.add_child(_slot("Alegação", ci, note))
	var ti := {}
	var tnote := ""
	if a.trick != "":
		var tc := e.card(a.trick)
		if a.trick_revealed or viewer == adv_p:
			ti = CardView.info_for_model(App.db, tc.model, a.trick)
			tnote = "" if a.trick_revealed else "oculto p/ outros"
		else:
			ti = CardView.back_info("action")
			tnote = "Truque oculto"
	table_row.add_child(_slot("Truque", ti, tnote))
	var cinfo := {}
	var cnote := ""
	if a.complication != "":
		cinfo = CardView.info_for_model(App.db, e.card(a.complication).model, a.complication)
		cnote = "por " + e.pname(int(a.saboteur)) + (" (anulada)" if a.comp_nullified else "")
	table_row.add_child(_slot("Complicação", cinfo, cnote))
	var bet := {}
	var bnote := ""
	if int(a.contestor) >= 0:
		bnote = e.pname(int(a.contestor))
		if a.contest_annulled:
			bnote += " (anulada)"
		if a.bet != "":
			bet = CardView.back_info("treasure", "Aposta")
			if viewer == int(a.contestor):
				bnote += " · +%d" % e.treasure_value(a.bet)
	table_row.add_child(_slot("Contestação", bet, bnote))


func _refresh_feed() -> void:
	for c in feed.get_children():
		c.queue_free()
	var lg: Array = e.s.log
	var start: int = max(0, lg.size() - 7)
	for i in range(lg.size() - 1, start - 1, -1):
		var ev: Dictionary = lg[i]
		var col := Style.PARCH if i == lg.size() - 1 else Style.PARCH_2
		if ev.kind in ["success", "reveal_true", "contest_win"]:
			col = Color("9fd28a")
		elif ev.kind in ["failure", "reveal_false", "debt"]:
			col = Color("f0a080")
		feed.add_child(Style.label("• " + ev.t, 19 if i == lg.size() - 1 else 17, col))


func _refresh_bottom() -> void:
	for c in options_box.get_children():
		c.queue_free()
	for c in choice_row.get_children():
		c.queue_free()
	for c in hand_row.get_children():
		c.queue_free()
	for c in treasure_row.get_children():
		c.queue_free()
	choice_scroll.visible = false
	var req: Dictionary = e.s.pending
	var mine: bool = not req.is_empty() and int(req.player) == viewer and viewer >= 0
	if viewer < 0:
		prompt_label.text = "Aguardando %s…" % e.pname(int(req.player)) if not req.is_empty() else ""
		private_label.text = "Tela pública: nenhuma informação secreta visível."
		return
	if mine:
		prompt_label.text = req.prompt
	elif not req.is_empty():
		prompt_label.text = "Aguardando %s…" % e.pname(int(req.player))
	else:
		prompt_label.text = ""
	var hand_opts := {}
	var my_hand: Array = e.s.players[viewer].hand
	if mine:
		for o in req.options:
			if o.has("card"):
				if my_hand.has(o.card):
					hand_opts[o.card] = o
				else:
					_add_choice_card(o.card, o, req.type)
			elif o.has("treasure"):
				var b := Style.button("Tesouro +%d" % e.treasure_value(o.treasure), _choose.bind(str(o.id)), 24, 72)
				b.add_theme_stylebox_override("normal", Style.flat(Style.CAT_COLORS.treasure.darkened(0.3), Style.GOLD_LIGHT, 2, 30, 12))
				options_box.add_child(b)
			else:
				options_box.add_child(_option_button(o, req.type))
		for uid in req.get("show_cards", []):
			var already := false
			for o in req.options:
				if str(o.get("card", "")) == uid:
					already = true
			if not already:
				_add_choice_card(uid, {}, req.type)
	for uid in my_hand:
		var c := e.card(uid)
		var cv := CardView.new()
		cv.setup(CardView.info_for_model(App.db, c.model, uid), "s")
		if hand_opts.has(uid):
			cv.set_selectable(true)
		var o: Dictionary = hand_opts.get(uid, {})
		cv.tapped.connect(func(v): _zoom(v.info, o, req.type if mine else ""))
		if e.s.public_known.has(uid):
			cv.tooltip_text = "Revelada publicamente"
		hand_row.add_child(cv)
	var tv: Array = []
	var total := 0
	for uid in e.s.players[viewer].treasures:
		tv.append(e.treasure_value(uid))
	tv.sort()
	tv.reverse()
	for v in tv:
		total += v
		var chip := Style.label(" +%d " % v, 22, Style.INK, HORIZONTAL_ALIGNMENT_CENTER, false)
		var pan := Style.panel(Style.GOLD, Style.GOLD_LIGHT, 4)
		pan.add_child(chip)
		treasure_row.add_child(pan)
	var debts: int = 0
	for d in e.s.players[viewer].debts:
		debts += int(d.value)
	private_label.text = "%s — seus Tesouros (secretos): %d carta(s), soma %d · Dívidas %d · líquido %d" % [e.pname(viewer), tv.size(), total, debts, total + debts]
	_show_private_news()


func _option_button(o: Dictionary, type: String) -> Button:
	var text: String = o.label
	var b := Style.button(text, _choose.bind(str(o.id)), 24, 72)
	if type == "declare":
		b.icon = null
		b.add_theme_stylebox_override("normal", Style.flat(Style.ATTR_COLORS.get(str(o.id), Style.WOOD_3).darkened(0.35), Style.GOLD, 2, 12, 12))
	if str(o.id) in ["accept"]:
		b.add_theme_stylebox_override("normal", Style.flat(Color("3f6b35"), Style.GOLD_LIGHT, 2, 12, 12))
	return b


func _add_choice_card(uid: String, o: Dictionary, type: String) -> void:
	choice_scroll.visible = true
	var c := e.card(uid)
	var cv := CardView.new()
	cv.setup(CardView.info_for_model(App.db, c.model, uid), "s")
	cv.set_selectable(not o.is_empty())
	cv.tapped.connect(func(v): _zoom(v.info, o, type))
	choice_row.add_child(cv)


func _show_private_news() -> void:
	if viewer < 0:
		return
	var plog: Array = e.s.players[viewer].private_log
	var from: int = int(seen_private.get(viewer, 0))
	if plog.size() > from:
		var lines: Array = []
		for i in range(from, plog.size()):
			lines.append("• " + plog[i].t)
		seen_private[viewer] = plog.size()
		_toast("Só para você (%s):\n%s" % [e.pname(viewer), "\n".join(lines.slice(max(0, lines.size() - 6)))], 3.0)


# ---------------------------------------------------------------- sobreposições

func _overlay(close_on_tap := true) -> Control:
	var bg := ColorRect.new()
	bg.color = Color(0, 0, 0, 0.72)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	if close_on_tap:
		bg.gui_input.connect(func(ev):
			if ev is InputEventMouseButton and ev.pressed and ev.button_index == MOUSE_BUTTON_LEFT:
				bg.queue_free())
	overlay_layer.add_child(bg)
	return bg


func _close_overlays() -> void:
	for c in overlay_layer.get_children():
		c.queue_free()


## Ampliar carta; se for opção da decisão atual, oferece o botão de escolha (nunca confirma no toque).
func _zoom(info: Dictionary, option: Dictionary = {}, type: String = "") -> void:
	var bg := _overlay()
	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.add_child(cc)
	var v := Style.vbox(16)
	cc.add_child(v)
	var cv := CardView.new()
	cv.setup(info, "l")
	var sc: float = min(1.0, min((size.x - 40) / CardView.SIZES.l.x, (size.y - 260) / CardView.SIZES.l.y))
	cv.custom_minimum_size = CardView.SIZES.l * sc
	v.add_child(cv)
	if not info.get("text", "").is_empty() and info.category in ["trick", "complication"]:
		pass
	var h := Style.hbox()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	if not option.is_empty():
		var verb: String = VERBS.get(type, "Escolher")
		if type in ["t01_swap"]:
			verb = option.label
		h.add_child(Style.button(verb, _choose.bind(str(option.id)), 26, 84))
	h.add_child(Style.button("Voltar", func(): bg.queue_free(), 26, 84))
	v.add_child(h)
	App.play("card")


func _toast(text: String, secs: float) -> void:
	var p := Style.panel(Color(Style.WOOD, 0.95), Style.GOLD_LIGHT, 14)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := Style.label(text, 20, Style.PARCH)
	l.custom_minimum_size = Vector2(min(640, size.x - 40), 0)
	p.add_child(l)
	overlay_layer.add_child(p)
	p.position = Vector2(20, 150)
	var tw := create_tween()
	tw.tween_interval(max(1.2, secs / App.speed()))
	tw.tween_property(p, "modulate:a", 0.0, 0.4)
	tw.tween_callback(p.queue_free)


func _show_log() -> void:
	var bg := _overlay(false)
	var pan := Style.panel(Style.WOOD, Style.GOLD, 14)
	pan.set_anchors_preset(Control.PRESET_FULL_RECT)
	pan.offset_left = 16
	pan.offset_right = -16
	pan.offset_top = 40
	pan.offset_bottom = -40
	bg.add_child(pan)
	var v := Style.vbox(8)
	pan.add_child(v)
	v.add_child(Style.title("Histórico público", 32))
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.size_flags_vertical = Control.SIZE_EXPAND_FILL
	rt.scroll_following = true
	var txt := ""
	for ev in e.s.log:
		var c := "#efe0bf"
		if ev.kind == "round":
			c = "#f0d27a"
		elif ev.kind in ["success", "reveal_true", "contest_win"]:
			c = "#9fd28a"
		elif ev.kind in ["failure", "reveal_false", "debt"]:
			c = "#f0a080"
		txt += "[color=%s]%s[/color]\n" % [c, ev.t]
	if viewer >= 0:
		txt += "\n[color=#f0d27a]— Suas anotações privadas (%s) —[/color]\n" % e.pname(viewer)
		for ev in e.s.players[viewer].private_log:
			txt += "[color=#c9b98f]%s[/color]\n" % ev.t
	if App.settings.dev_mode and e.dev_trace:
		txt += "\n[color=#c46a1e]— Justificativas dos bots (modo dev) —[/color]\n"
		for line in e.s.dev_log.slice(max(0, e.s.dev_log.size() - 120)):
			txt += "[color=#c46a1e]%s[/color]\n" % line
	rt.text = txt
	v.add_child(rt)
	v.add_child(Style.button("Fechar", func(): bg.queue_free(), 24, 72))


func _show_menu() -> void:
	var bg := _overlay()
	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	cc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.add_child(cc)
	var v := Style.vbox(14)
	v.custom_minimum_size = Vector2(min(560, size.x - 40), 0)
	cc.add_child(v)
	v.add_child(Style.title("Pausa", 40))
	v.add_child(Style.button("Continuar", func(): bg.queue_free(), 26, 80))
	v.add_child(Style.button("Salvar e sair para o menu", func():
		_save()
		App.goto("menu"), 26, 80))
	v.add_child(Style.button("Reiniciar (mesmos jogadores)", func():
		App.delete_save()
		App.goto("match", {"setup": meta.setup, "overrides": meta.overrides, "seed": randi(), "hotseat": meta.hotseat}), 26, 80))
	v.add_child(Style.button("Abandonar (sem salvar)", func():
		App.delete_save()
		App.goto("menu"), 26, 80))
	var spd := Style.hbox()
	spd.add_child(Style.label("Velocidade", 22, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
	var sl := HSlider.new()
	sl.min_value = 0.5
	sl.max_value = 3.0
	sl.step = 0.25
	sl.value = App.speed()
	sl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sl.custom_minimum_size = Vector2(0, 48)
	sl.value_changed.connect(func(val):
		App.settings.speed = val
		App.save_settings())
	spd.add_child(sl)
	v.add_child(spd)
	var an := CheckButton.new()
	an.text = "Animações"
	an.button_pressed = App.settings.animations
	an.toggled.connect(func(on):
		App.settings.animations = on
		App.save_settings())
	v.add_child(an)


func _show_debug() -> void:
	var bg := _overlay(false)
	var dp := DebugPanel.new()
	dp.set_anchors_preset(Control.PRESET_FULL_RECT)
	dp.offset_left = 12
	dp.offset_right = -12
	dp.offset_top = 30
	dp.offset_bottom = -30
	bg.add_child(dp)
	dp.open(self)
	dp.closed.connect(func():
		bg.queue_free()
		_after_change())


func _save() -> void:
	if e.s.finished:
		return
	App.write_save(meta, e.to_text())


func on_back() -> void:
	if overlay_layer.get_child_count() > 0:
		_close_overlays()
	else:
		_show_menu()


# ---------------------------------------------------------------- eventos e animações leves

func _on_event(ev: Dictionary) -> void:
	if ev.vis != -1:
		return
	var kind: String = ev.kind
	var d: Dictionary = ev.data
	match kind:
		"commit", "trick_hidden":
			App.play("card")
		"draw":
			App.play("draw")
		"contest":
			App.play("contest")
		"reveal_true", "reveal_false", "trick", "complication":
			App.play("reveal")
		"treasure_gain":
			App.play("coin")
			_float_at(int(d.player), "+%d Tesouro" % int(d.count), Color("f0d27a"))
		"treasure_loss":
			App.play("loss")
			_float_at(int(d.player), "−%d Tesouro" % int(d.count), Color("f0a080"))
		"debt":
			App.play("debt")
			_float_at(int(d.player), "Dívida %d" % int(d.value), Color("f07060"))
		"success":
			App.play("success")
			_banner("SUCESSO!", Color("7fbf6a"))
		"failure":
			App.play("failure")
			_banner("FRACASSO!", Color("d0583c"))


func _float_at(p: int, text: String, col: Color) -> void:
	if not App.settings.animations or p < 0 or p >= player_panels.size():
		return
	var l := Style.label(text, 26, col, HORIZONTAL_ALIGNMENT_CENTER, false)
	l.add_theme_color_override("font_outline_color", Style.INK)
	l.add_theme_constant_override("outline_size", 6)
	overlay_layer.add_child(l)
	var pp: Control = player_panels[p]
	l.global_position = pp.global_position + Vector2(10, 40)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(l, "position:y", l.position.y - 60, App.anim_time(1.0))
	tw.tween_property(l, "modulate:a", 0.0, App.anim_time(1.0)).set_delay(App.anim_time(0.5))
	tw.chain().tween_callback(l.queue_free)


func _banner(text: String, col: Color) -> void:
	if not App.settings.animations:
		return
	var l := Style.title(text, 72)
	l.add_theme_color_override("font_color", col)
	l.set_anchors_preset(Control.PRESET_CENTER)
	l.pivot_offset = Vector2(200, 40)
	overlay_layer.add_child(l)
	l.position = Vector2(size.x / 2 - 200, size.y * 0.35)
	l.custom_minimum_size = Vector2(400, 80)
	l.scale = Vector2(0.6, 0.6)
	var tw := create_tween()
	tw.tween_property(l, "scale", Vector2.ONE, App.anim_time(0.25)).set_trans(Tween.TRANS_BACK)
	tw.tween_interval(App.anim_time(0.8))
	tw.tween_property(l, "modulate:a", 0.0, App.anim_time(0.3))
	tw.tween_callback(l.queue_free)
	hold_left = max(hold_left, App.anim_time(1.2))


func _on_adventure_ended(no: int) -> void:
	snapshots.append([no + 1, e.to_text()])
	if snapshots.size() > 30:
		snapshots.pop_front()
	if single_human >= 0 or hotseat:
		_save()
	if App.settings.pause_after_adventure and App.settings.animations:
		hold_left = max(hold_left, 1.6 / App.speed())
