## Teste de fumaça da interface (roda o jogo de verdade, com autoload):
##   godot --headless --path . -- --ui-smoke
## Percorre todas as telas, joga partidas pela interface (decisões humanas tomadas por um bot
## através de match._choose, o mesmo caminho do toque), verifica a privacidade no hotseat,
## salvar/carregar e o laboratório. Sai com código 0 se tudo deu certo.
extends Node

const BotAgent := preload("res://ai/bot_agent.gd")
const Observation := preload("res://ai/player_observation.gd")

var fails: Array = []
var log_lines: Array = []


func _ready() -> void:
	App.settings.animations = false
	App.settings.speed = 4.0
	App.settings.vol_music = 0.0
	App.settings.pause_after_adventure = false
	_run()


func say(t: String) -> void:
	print("[ui-smoke] ", t)


func check(cond: bool, msg: String) -> void:
	if not cond:
		fails.append(msg)
		say("FALHA: " + msg)


func frames(n: int = 2) -> void:
	for i in n:
		await get_tree().process_frame


func _run() -> void:
	await frames(3)
	for sc in [["menu", {}], ["setup", {"mode": "bots"}], ["setup", {"mode": "custom"}], ["setup", {"mode": "local"}],
			["library", {}], ["rules", {}], ["settings", {}], ["lab", {}]]:
		App.goto(sc[0], sc[1])
		await frames(3)
		check(App.main.current != null and App.main.current_name == sc[0], "tela " + sc[0])
		say("tela ok: " + sc[0])
	# Biblioteca: trocar abas e ampliar
	App.goto("library")
	await frames(2)
	for cat in ["resource", "trick", "complication", "treasure", "mission"]:
		App.main.current._show(cat)
		await frames(1)
	check(App.main.current.grid.get_child_count() == 24, "biblioteca mostra 24 Missões")
	# Laboratório com 6 partidas e comparação
	App.goto("lab")
	await frames(2)
	var lab = App.main.current
	lab.games_edit.text = "6"
	lab.compare_cb.button_pressed = true
	lab.ov_edit.text = "{\"copies_override\": {\"T10\": 2}}"
	lab._start()
	var guard := 0
	while lab.runner != null and guard < 3000:
		await frames(1)
		guard += 1
	check(lab.finished_sets.size() == 2, "laboratório rodou A e B")
	lab._export()
	await frames(1)
	check(lab.status.text.begins_with("Exportado"), "laboratório exportou")
	say("laboratório ok")
	# Partida 1 humano × 3 bots pela interface
	await _play_match([_h("Ana"), _b("calculista"), _b("mentiroso"), _b("covarde")], false, true)
	# Hotseat: 3 humanos + 1 bot, verificando a tela de passagem
	await _play_match([_h("Ana"), _h("Bruno"), _h("Carla"), _b("vingativo")], true, false)
	say("concluído: %d falha(s)" % fails.size())
	get_tree().quit(1 if fails.size() > 0 else 0)


func _h(n: String) -> Dictionary:
	return {"name": n, "kind": "human", "personality": "calculista", "difficulty": "normal"}


func _b(p: String) -> Dictionary:
	return {"name": "Bot " + p, "kind": "bot", "personality": p, "difficulty": "normal"}


func _play_match(setup: Array, hotseat: bool, test_save: bool) -> void:
	App.goto("match", {"setup": setup, "overrides": {}, "seed": 4321, "hotseat": hotseat})
	await frames(2)
	var m = App.main.current
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var agents := {}
	for i in setup.size():
		agents[i] = BotAgent.new(App.db, "calculista", "normal", rng)
	var decisions := 0
	var privacy_seen := 0
	var saved := false
	var guard := 0
	while App.main.current_name == "match" and guard < 20000:
		guard += 1
		await frames(1)
		if App.main.current_name != "match":
			break
		m = App.main.current
		if m.e == null or m.e.s.finished:
			continue
		if m.privacy != null:
			privacy_seen += 1
			check(m.viewer == -1, "tela de passagem: nenhum jogador visível")
			check(m.hand_row.get_child_count() == 0, "tela de passagem: mão oculta")
			check(m.treasure_row.get_child_count() == 0, "tela de passagem: Tesouros ocultos")
			# toca no botão de confirmação
			var btn: Button = _find_button(m.privacy)
			btn.pressed.emit()
			await frames(1)
			continue
		var req: Dictionary = m.e.s.pending
		if req.is_empty() or not m.e.is_human(int(req.player)):
			continue
		var p := int(req.player)
		check(m.viewer == p, "o jogador que decide é quem vê")
		# outros humanos nunca têm a mão exibida
		if decisions == 3:
			m._show_log()
			await frames(1)
			m._close_overlays()
			if m.hand_row.get_child_count() > 0:
				m._zoom(m.hand_row.get_child(0).info, {}, "")
				await frames(1)
				m._close_overlays()
		var obs := Observation.build(m.e, p)
		var r: Dictionary = agents[p].decide(obs, Observation.sanitize_request(req))
		m.e.s.players[p].bot_mem = obs.bot_mem
		m._choose(str(r.id))
		decisions += 1
		if test_save and not saved and m.e.s.adventure_no >= 3 and m.e.s.pending.is_empty() == false:
			saved = true
			m._save()
			var before: int = m.e.s.adventure_no
			App.goto("menu")
			await frames(2)
			check(App.has_save(), "partida salva")
			App.goto("match", {"load": true})
			await frames(2)
			check(App.main.current.e.s.adventure_no == before, "continuou na mesma aventura")
			say("salvar/carregar ok")
	await frames(3)
	check(App.main.current_name == "results", "partida terminou na tela de resultados")
	if hotseat:
		check(privacy_seen > 5, "tela de passagem apareceu (%d vezes)" % privacy_seen)
	say("partida ok (%d decisões humanas, hotseat=%s, passagens=%d)" % [decisions, str(hotseat), privacy_seen])


func _find_button(n: Node) -> Button:
	if n is Button:
		return n
	for c in n.get_children():
		var b := _find_button(c)
		if b != null:
			return b
	return null
