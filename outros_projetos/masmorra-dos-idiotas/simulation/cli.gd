## Simulação em lote sem interface:
##   godot --headless --path . --script res://simulation/cli.gd -- --games 1000 --players 3-6 --out ./relatorios
##   opções: --games N --players N|A-B --difficulty facil|normal|dificil|misto --seed N
##           --overrides '{"copies_override":{"T10":2}}' --label B --compare (roda oficial e a variante com as mesmas sementes)
extends SceneTree

const Runner := preload("res://simulation/simulation_runner.gd")
const Stats := preload("res://simulation/statistics.gd")
const Exporter := preload("res://simulation/report_exporter.gd")


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var opt := {"games": "100", "players": "4", "difficulty": "misto", "seed": "1000", "overrides": "{}", "label": "", "out": "user://lab", "compare": "0"}
	var i := 0
	while i < args.size():
		var k: String = args[i].trim_prefix("--")
		if k == "compare":
			opt.compare = "1"
		elif i + 1 < args.size():
			opt[k] = args[i + 1]
			i += 1
		i += 1
	var ov: Variant = JSON.parse_string(opt.overrides)
	if not (ov is Dictionary):
		print("overrides inválido")
		quit(2)
		return
	var stamp := Time.get_datetime_string_from_system().replace(":", "-")
	var out_dir: String = opt.out
	if not out_dir.begins_with("user://") and not out_dir.begins_with("/"):
		out_dir = ProjectSettings.globalize_path("res://").path_join(out_dir)
	var sets: Array = []
	if opt.compare == "1":
		sets = [["A_oficial", {}], ["B_variante", ov]]
	else:
		sets = [[opt.label if opt.label != "" else ("oficial" if ov.is_empty() else "variante"), ov]]
	var all_stats := []
	for st in sets:
		var r := Runner.new()
		r.games_total = int(opt.games)
		var pr: PackedStringArray = str(opt.players).split("-")
		r.players_min = int(pr[0])
		r.players_max = int(pr[pr.size() - 1])
		r.difficulty = opt.difficulty
		r.seed_base = int(opt.seed)
		r.overrides = st[1]
		var t0 := Time.get_ticks_msec()
		r.run_batch(r.games_total)
		var stats := Stats.compute(r.records)
		all_stats.append(stats)
		var res := Exporter.export_all(out_dir.path_join(stamp), st[0], st[1], stats, r.records)
		print("[%s] %d partidas em %.1f s; erros em %d partidas" % [st[0], r.done, (Time.get_ticks_msec() - t0) / 1000.0, r.errors.size()])
		print("  sucesso %.1f%%  blefe %.1f%%  blefe ok %.1f%%  contestação %.1f%%  acerto %.1f%%" % [
			stats.rates.success * 100, stats.rates.bluff * 100, stats.rates.bluff_success * 100, stats.rates.contest * 100, stats.rates.contest_accuracy * 100])
		print("  pontuação média %.2f (dp %.2f), negativa %.1f%%, Tesouros %.2f, monte de Tesouros vazio em %.1f%% das partidas" % [
			stats.players.score_mean, stats.players.score_sd, stats.players.negative_rate * 100, stats.players.treasures_mean, stats.decks.treasure_empty_game_rate * 100])
		var wins: Array = []
		for k in stats.by_personality.keys():
			wins.append("%s %.1f%%" % [k, stats.by_personality[k].win_rate * 100])
		print("  vitórias por personalidade: ", ", ".join(wins))
		print("  arquivos: ", ProjectSettings.globalize_path(res.dir))
		if not r.errors.is_empty():
			print("  ERROS: ", r.errors.slice(0, 3))
	if all_stats.size() == 2:
		print("\nComparação (B − A):")
		for row in Exporter.compare(all_stats[0], all_stats[1]):
			if absf(row.diff) > 0.005:
				print("  %-40s A=%.3f  B=%.3f  Δ=%+.3f" % [row.metric, row.a, row.b, row.diff])
	quit(0)
