## Exporta resultados do laboratório em JSON e CSV.
extends RefCounted


static func export_all(dir_path: String, label: String, config: Dictionary, stats: Dictionary, records: Array) -> Dictionary:
	DirAccess.make_dir_recursive_absolute(dir_path)
	var files: Array = []
	var meta := {"label": label, "created": Time.get_datetime_string_from_system(), "config_overrides": config,
		"note": "Associação estatística não prova causalidade. Simulação de bots não substitui playtest humano.", "stats": stats}
	files.append(_write(dir_path + "/%s_resumo.json" % label, JSON.stringify(meta, "  ")))
	# por jogador
	var rows: Array = ["seed,jogadores,jogador,personalidade,dificuldade,posicao,pontuacao,tesouros,valor_tesouros,dividas,colocacao,vencedor,blefes,contestacoes_ok,contestacoes_erradas,truques,complicacoes"]
	for r in records:
		for row in r.results:
			var p: int = int(row.player)
			var tv := 0
			for v in row.treasure_values:
				tv += int(v)
			var st: Dictionary = row.stats
			rows.append("%d,%d,%d,%s,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d" % [r.seed, r.n, p, r.players[p].personality, r.players[p].difficulty,
				int(r.players[p].seat) + 1, row.net, row.treasure_count, tv, row.debt_total, row.rank, 1 if row.winner else 0,
				st.bluffs, st.contests_won, st.contests_lost, st.tricks, st.complications])
	files.append(_write(dir_path + "/%s_jogadores.csv" % label, "\n".join(rows)))
	# por aventura
	var ar: Array = ["seed,aventura,rodada,missao,aventureiro,declarado,blefe,contestada,anulada,contestador_venceu,resultado,truque,truque_antecipado,complicacao,complicacao_anulada,recompensa,tesouros_perdidos,divida,sem_efeito"]
	for r in records:
		for a in r.adventures:
			ar.append("%d,%d,%d,%s,%d,%s,%d,%d,%d,%d,%s,%s,%d,%s,%d,%d,%d,%d,%s" % [r.seed, a.no, a.round, a.mission, a.adventurer, a.declared,
				int(a.bluff), int(a.contested), int(a.contest_annulled), int(a.contestor_won), a.outcome, a.trick, int(a.trick_early),
				a.complication, int(a.comp_nullified), a.reward, a.treasures_lost, a.debt_gained, "|".join(a.no_effect)])
	files.append(_write(dir_path + "/%s_aventuras.csv" % label, "\n".join(ar)))
	# por carta
	var cr: Array = ["carta,usos_por_partida,taxa_uso,taxa_sem_efeito,sucesso_quando_usada,delta_aventureiro"]
	for m in stats.cards.keys():
		var d: Dictionary = stats.cards[m]
		cr.append("%s,%.3f,%.3f,%.3f,%.3f,%.3f" % [m, d.uses_per_game, d.use_rate, d.no_effect_rate, d.success_when_used, d.adv_delta_when_used])
	files.append(_write(dir_path + "/%s_cartas.csv" % label, "\n".join(cr)))
	var mr: Array = ["missao,aventuras,sucesso,blefe,contestada,recompensa_media"]
	var keys: Array = stats.missions.keys()
	keys.sort()
	for m in keys:
		var d: Dictionary = stats.missions[m]
		mr.append("%s,%d,%.3f,%.3f,%.3f,%.3f" % [m, d.n, d.success, d.bluff, d.contested, d.reward])
	files.append(_write(dir_path + "/%s_missoes.csv" % label, "\n".join(mr)))
	return {"dir": dir_path, "files": files}


static func _write(path: String, text: String) -> String:
	var f := FileAccess.open(path, FileAccess.WRITE)
	if f == null:
		push_error("Não foi possível gravar " + path)
		return ""
	f.store_string(text)
	f.close()
	return path


## Diferenças entre duas configurações (B − A) nas métricas principais.
static func compare(a: Dictionary, b: Dictionary) -> Array:
	var rows: Array = []
	for group in ["rates", "per_adventure", "players", "decks"]:
		for k in a[group].keys():
			rows.append({"metric": group + "." + k, "a": float(a[group][k]), "b": float(b[group].get(k, 0.0)), "diff": float(b[group].get(k, 0.0)) - float(a[group][k])})
	for k in a.by_personality.keys():
		if b.by_personality.has(k):
			rows.append({"metric": "vitoria." + k, "a": a.by_personality[k].win_rate, "b": b.by_personality[k].win_rate, "diff": b.by_personality[k].win_rate - a.by_personality[k].win_rate})
	return rows
