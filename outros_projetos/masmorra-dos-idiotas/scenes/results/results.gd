## Resultado final: classificação, Tesouros revelados, Dívidas, pontuação líquida e estatísticas.
extends Control

const Style := preload("res://ui/style.gd")


func setup(p: Dictionary) -> void:
	var v := Style.vbox(12)
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(v)
	v.add_child(Style.title("Fim da partida", 48))
	if p.get("tainted", false):
		v.add_child(Style.label("Partida MANIPULADA pela depuração — não use como resultado normal.", 20, Style.CAT_COLORS.complication.lightened(0.3), HORIZONTAL_ALIGNMENT_CENTER))
	if not p.get("official", true):
		v.add_child(Style.label("Jogada com REGRAS EXPERIMENTAIS.", 20, Style.CAT_COLORS.complication.lightened(0.3), HORIZONTAL_ALIGNMENT_CENTER))
	var body := Style.vbox(10)
	v.add_child(Style.scroll_v(body))
	var res: Array = p.get("results", [])
	var winners: Array = res.filter(func(r): return r.winner).map(func(r): return r.name)
	body.add_child(Style.label(("Vitória compartilhada: " if winners.size() > 1 else "Vencedor: ") + ", ".join(winners), 30, Style.GOLD_LIGHT, HORIZONTAL_ALIGNMENT_CENTER))
	for r in res:
		var pan := Style.panel(Style.CAT_COLORS.treasure.darkened(0.55) if r.winner else Style.WOOD_2, Style.GOLD if r.winner else Color(Style.GOLD, 0.3))
		var pv := Style.vbox(4)
		pan.add_child(pv)
		pv.add_child(Style.label("%dº  %s  —  %d pontos" % [r.rank, r.name, r.net], 28, Style.GOLD_LIGHT))
		var tv: Array = r.treasure_values.map(func(x): return "+%d" % x)
		var dv: Array = r.debt_values.map(func(x): return str(x))
		pv.add_child(Style.label("Tesouros (%d): %s" % [r.treasure_count, ", ".join(tv) if not tv.is_empty() else "nenhum"], 21))
		pv.add_child(Style.label("Dívidas: %s" % (", ".join(dv) if not dv.is_empty() else "nenhuma"), 21))
		var st: Dictionary = r.stats
		pv.add_child(Style.label("Missões concluídas %d · fracassos %d · blefes %d (%d deram certo)\nContestações certas %d · erradas %d · Truques %d · Complicações %d" % [
			st.missions_ok, st.missions_fail, st.bluffs, st.bluffs_ok, st.contests_won, st.contests_lost, st.tricks, st.complications], 18, Style.PARCH_2))
		body.add_child(pan)
	var h := Style.hbox()
	var meta: Dictionary = p.get("meta", {})
	if not meta.is_empty():
		var again := Style.button("Jogar de novo", func(): App.goto("match", {"setup": meta.setup, "overrides": meta.overrides, "seed": randi(), "hotseat": meta.hotseat}), 26, 84)
		again.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(again)
	var mb := Style.button("Menu", func(): App.goto("menu"), 26, 84)
	mb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(mb)
	v.add_child(h)
