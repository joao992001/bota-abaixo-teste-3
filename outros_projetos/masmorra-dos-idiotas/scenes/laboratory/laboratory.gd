## Laboratório de balanceamento: simula partidas só de bots (sem renderização das cartas),
## mostra métricas, compara duas configurações com as mesmas sementes e exporta CSV/JSON.
## Nunca altera os arquivos oficiais: a configuração B é aplicada só em memória.
extends Control

const Style := preload("res://ui/style.gd")
const Runner := preload("res://simulation/simulation_runner.gd")
const Stats := preload("res://simulation/statistics.gd")
const Exporter := preload("res://simulation/report_exporter.gd")
const BarChart := preload("res://ui/bar_chart.gd")

const PRESETS := [
	["Oficial", "{}"],
	["2 cópias de T10", "{\"copies_override\": {\"T10\": 2}}"],
	["Recurso volta após Contestação", "{\"discard_committed_on_contest\": false}"],
	["Sem Tesouros +5", "{\"treasure_distribution_override\": [{\"value\":1,\"count\":19},{\"value\":2,\"count\":19},{\"value\":3,\"count\":14},{\"value\":4,\"count\":8}]}"],
	["Mão de 4 cartas", "{\"hand_size\": 4}"],
	["Insuficiente vira Dívida", "{\"partial_loss_mode\": \"debt_instead\"}"],
]

var games_edit: LineEdit
var players_ob: OptionButton
var diff_ob: OptionButton
var seed_edit: LineEdit
var ov_edit: TextEdit
var compare_cb: CheckBox
var progress: ProgressBar
var status: Label
var results_box: VBoxContainer
var run_btn: Button

var queue: Array = []          # [[rótulo, overrides]]
var runner: Runner = null
var finished_sets: Array = []  # [[rótulo, overrides, stats, records]]
var t0 := 0


func setup(_p: Dictionary) -> void:
	var v := Style.vbox(10)
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(v)
	var top := Style.hbox()
	top.add_child(Style.button("‹ Voltar", func(): App.goto("menu"), 24, 64))
	var t := Style.title("Laboratório de testes", 34)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)
	v.add_child(top)
	var body := Style.vbox(10)
	v.add_child(Style.scroll_v(body))
	body.add_child(Style.label("Simulações usam bots e NÃO substituem playtests humanos. Associação estatística não prova causalidade.", 18, Style.STONE))
	var g := Style.hbox()
	g.add_child(Style.label("Partidas:", 22, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
	for n in [100, 1000, 10000]:
		g.add_child(Style.button(str(n), func(): games_edit.text = str(n), 20, 56))
	games_edit = LineEdit.new()
	games_edit.text = "100"
	games_edit.custom_minimum_size = Vector2(120, 56)
	g.add_child(games_edit)
	body.add_child(g)
	var h := Style.hbox()
	h.add_child(Style.label("Jogadores:", 22, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
	players_ob = Style.option_button(["3", "4", "5", "6", "3 a 6"], 1)
	h.add_child(players_ob)
	h.add_child(Style.label("Bots:", 22, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
	diff_ob = Style.option_button(["Fácil", "Normal", "Difícil", "Misto"], 3)
	h.add_child(diff_ob)
	body.add_child(h)
	var sh := Style.hbox()
	sh.add_child(Style.label("Semente base:", 22, Style.PARCH, HORIZONTAL_ALIGNMENT_LEFT, false))
	seed_edit = LineEdit.new()
	seed_edit.text = "1000"
	seed_edit.custom_minimum_size = Vector2(160, 56)
	sh.add_child(seed_edit)
	body.add_child(sh)
	body.add_child(Style.label("Configuração experimental (B) — alterações em JSON sobre a oficial:", 20, Style.PARCH_2))
	var pf := HFlowContainer.new()
	for pr in PRESETS:
		var txt: String = pr[1]
		pf.add_child(Style.button(pr[0], func(): ov_edit.text = txt, 18, 52))
	body.add_child(pf)
	ov_edit = TextEdit.new()
	ov_edit.text = "{}"
	ov_edit.custom_minimum_size = Vector2(0, 110)
	body.add_child(ov_edit)
	body.add_child(Style.label("Chaves: copies_override, disabled_models, treasure_distribution_override, mission_overrides, rounds, hand_size, partial_loss_mode, loss_choice, discard_committed_on_contest, allow_any_card_commit, treasure_return, destiny_timing, c12_timing.", 16, Style.STONE))
	compare_cb = CheckBox.new()
	compare_cb.text = "Comparar com a configuração oficial (A) usando as mesmas sementes"
	compare_cb.add_theme_font_size_override("font_size", 20)
	body.add_child(compare_cb)
	run_btn = Style.button("Executar simulação", _start, 28, 84)
	body.add_child(run_btn)
	progress = ProgressBar.new()
	progress.custom_minimum_size = Vector2(0, 30)
	body.add_child(progress)
	status = Style.label("", 20, Style.PARCH_2)
	body.add_child(status)
	results_box = Style.vbox(10)
	body.add_child(results_box)


func _start() -> void:
	if runner != null:
		return
	var ov: Variant = JSON.parse_string(ov_edit.text)
	if not (ov is Dictionary):
		status.text = "JSON inválido na configuração B."
		return
	queue = []
	finished_sets = []
	if compare_cb.button_pressed:
		queue.append(["A_oficial", {}])
		queue.append(["B_experimental", ov])
	else:
		queue.append(["oficial" if ov.is_empty() else "experimental", ov])
	for c in results_box.get_children():
		c.queue_free()
	run_btn.disabled = true
	_next_set()


func _next_set() -> void:
	if queue.is_empty():
		runner = null
		run_btn.disabled = false
		_show_results()
		return
	var st: Array = queue.pop_front()
	runner = Runner.new(App.db)
	runner.label = st[0]
	runner.overrides = st[1]
	runner.games_total = max(1, int(games_edit.text))
	var ranges := [[3, 3], [4, 4], [5, 5], [6, 6], [3, 6]]
	runner.players_min = ranges[players_ob.selected][0]
	runner.players_max = ranges[players_ob.selected][1]
	runner.difficulty = ["facil", "normal", "dificil", "misto"][diff_ob.selected]
	runner.seed_base = int(seed_edit.text) if seed_edit.text.is_valid_int() else 1000
	t0 = Time.get_ticks_msec()


func _process(_d: float) -> void:
	if runner == null:
		return
	runner.run_batch(100000, 24)
	progress.value = 100.0 * runner.done / runner.games_total
	status.text = "[%s] %d / %d partidas (%.1f s)" % [runner.label, runner.done, runner.games_total, (Time.get_ticks_msec() - t0) / 1000.0]
	if runner.finished():
		var stats := Stats.compute(runner.records)
		finished_sets.append([runner.label, runner.overrides, stats, runner.records, runner.errors])
		_next_set()


func _show_results() -> void:
	for c in results_box.get_children():
		c.queue_free()
	if finished_sets.is_empty():
		return
	var a: Dictionary = finished_sets[0][2]
	var b: Variant = finished_sets[1][2] if finished_sets.size() > 1 else null
	var errs: int = 0
	for fs in finished_sets:
		errs += fs[4].size()
	status.text = "Concluído. Partidas com erro de integridade: %d." % errs
	results_box.add_child(Style.title("Resultados" + (" (A = oficial, B = experimental)" if b != null else ""), 28))
	var rows := [["Sucesso", "rates", "success"], ["Blefe", "rates", "bluff"], ["Blefe bem-sucedido", "rates", "bluff_success"],
		["Contestação", "rates", "contest"], ["Acerto da Contestação", "rates", "contest_accuracy"], ["Complicação", "rates", "complication"],
		["Truque", "rates", "trick"], ["Pontuação negativa", "players", "negative_rate"], ["Monte de Tesouros esgotado", "decks", "treasure_empty_game_rate"]]
	var ch := BarChart.new()
	ch.set_data(rows.map(func(r): return [r[0], a[r[1]][r[2]], (b[r[1]][r[2]] if b != null else null)]), 1.0)
	results_box.add_child(ch)
	var txt := "[b]Pontuação média[/b] %.2f (desvio %.2f) · [b]Tesouros por jogador[/b] %.2f (valor médio %.2f) · [b]Dívida média[/b] %.2f · [b]Recuperação[/b] (último após a 1ª rodada que vence) %.1f%%" % [
		a.players.score_mean, a.players.score_sd, a.players.treasures_mean, a.players.treasure_value_mean, a.players.debt_mean, a.recovery_rate * 100]
	if b != null:
		txt += "\n[color=#a8d0ea]B: pontuação %.2f (dp %.2f) · Tesouros %.2f · Dívida %.2f · recuperação %.1f%%[/color]" % [
			b.players.score_mean, b.players.score_sd, b.players.treasures_mean, b.players.debt_mean, b.recovery_rate * 100]
	txt += "\nC12: informação antes da Contestação %d vezes, depois %d vezes." % [a.c12.info_before_contest, a.c12.info_after_contest]
	results_box.add_child(_rich(txt))
	results_box.add_child(Style.label("Vitórias por personalidade", 24, Style.GOLD_LIGHT))
	var pc := BarChart.new()
	var pk: Array = a.by_personality.keys()
	pk.sort()
	pc.set_data(pk.map(func(k): return [App.db.bot_profiles.personalities[k].name, a.by_personality[k].win_rate, (b.by_personality[k].win_rate if b != null and b.by_personality.has(k) else null)]))
	results_box.add_child(pc)
	results_box.add_child(Style.label("Vitórias por posição na mesa (1 = primeiro aventureiro)", 24, Style.GOLD_LIGHT))
	var sc := BarChart.new()
	var sk: Array = a.by_seat.keys()
	sk.sort()
	sc.set_data(sk.map(func(k): return ["posição " + k, a.by_seat[k].win_rate, (b.by_seat[k].win_rate if b != null and b.by_seat.has(k) else null)]))
	results_box.add_child(sc)
	results_box.add_child(Style.label("Cartas: uso por aventura · sem efeito · sucesso quando usada · saldo do aventureiro", 22, Style.GOLD_LIGHT))
	var ct := "[table=5][cell][b]Carta[/b]  [/cell][cell][b]Uso[/b]  [/cell][cell][b]Sem efeito[/b]  [/cell][cell][b]Sucesso[/b]  [/cell][cell][b]Saldo[/b][/cell]"
	var cards: Array = a.cards.keys()
	cards.sort()
	for m in cards:
		var d: Dictionary = a.cards[m]
		ct += "[cell]%s %s  [/cell][cell]%.1f%%  [/cell][cell]%.0f%%  [/cell][cell]%.0f%%  [/cell][cell]%+.2f[/cell]" % [m, App.db.models[m].name.substr(0, 14), d.use_rate * 100, d.no_effect_rate * 100, d.success_when_used * 100, d.adv_delta_when_used]
	ct += "[/table]"
	results_box.add_child(_rich(ct))
	results_box.add_child(Style.label("Missões: sucesso · blefe · contestada · recompensa média", 22, Style.GOLD_LIGHT))
	var mt := "[table=5]"
	var ms: Array = a.missions.keys()
	ms.sort()
	for m in ms:
		var d: Dictionary = a.missions[m]
		mt += "[cell]%s %s  [/cell][cell]%.0f%%  [/cell][cell]%.0f%%  [/cell][cell]%.0f%%  [/cell][cell]%.2f[/cell]" % [m, App.db.missions[m].name.substr(0, 16), d.success * 100, d.bluff * 100, d.contested * 100, d.reward]
	mt += "[/table]"
	results_box.add_child(_rich(mt))
	if b != null:
		results_box.add_child(Style.label("Diferenças B − A", 24, Style.GOLD_LIGHT))
		var dt := ""
		for row in Exporter.compare(a, b):
			if absf(row.diff) > 0.004:
				dt += "%s: %.3f -> %.3f (%+.3f)\n" % [row.metric, row.a, row.b, row.diff]
		results_box.add_child(_rich(dt if dt != "" else "Sem diferenças relevantes."))
	var hb := Style.hbox()
	hb.add_child(Style.button("Exportar CSV + JSON", _export, 22, 72))
	hb.add_child(Style.button("Copiar resumo", func():
		DisplayServer.clipboard_set(JSON.stringify(finished_sets.map(func(f): return {"label": f[0], "overrides": f[1], "stats": f[2]}), "  "))
		status.text = "Resumo copiado para a área de transferência.", 22, 72))
	results_box.add_child(hb)


func _rich(text: String) -> RichTextLabel:
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.fit_content = true
	rt.text = text
	rt.add_theme_font_size_override("normal_font_size", 18)
	rt.add_theme_font_size_override("bold_font_size", 18)
	return rt


func _export() -> void:
	var stamp := Time.get_datetime_string_from_system().replace(":", "-")
	var dir := "user://laboratorio/" + stamp
	var paths: Array = []
	for fs in finished_sets:
		var r := Exporter.export_all(dir, fs[0], fs[1], fs[2], fs[3])
		paths += r.files
	status.text = "Exportado em:\n" + ProjectSettings.globalize_path(dir)
