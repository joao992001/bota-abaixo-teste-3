class_name ArenaAutoteste
extends RefCounted
## Teste sem tela da arena (movimento dos 4 bichos no mapa). Entradas dadas direto ao lutador, tick a tick.
## godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste   → sai com 0 se tudo passou

static var falhas := 0
static var linhas: Array[String] = []

static func ok(cond: bool, nome: String, det: String) -> void:
	linhas.append("%s  %s — %s" % ["PASS" if cond else "FAIL", nome, det])
	if not cond:
		falhas += 1

## Grupos: "regras" = o que tem de valer (derruba o teste): movimento de cada bicho, as rotas e cenas dos vídeos
## aprovados (quem acerta quem, em que ordem, com que %), canais do acerto (J1), perfis de congelada (F6), janelas (J2)
## · "sensacao" = medidas do que o jogador sente contra as metas do plano (sensacao.gd; não derrubam).
## D1 (2026-12-14, usuário: "Sim"): os vídeos são gabarito de desenho e de "como deve parecer", não de física; a
## conferência ao pixel (antigo grupo "paridade", 94/94 até a J2) virou só informação no detalhe das rotas e cenas.
## -- --arena-teste [--grupo=regras|sensacao]   (sem --grupo: os dois)
static func roda(arena: Node) -> void:
	var todos: Array[ArenaLutador] = arena.lutadores.duplicate()
	var grupo := "todos"
	for g in OS.get_cmdline_user_args():
		if g.begins_with("--grupo="):
			grupo = g.substr(8)
	if grupo in ["todos", "regras"]:
		_movimento(arena, todos)
		_regras(arena, todos)
		arena.lutadores = todos
		print("ARENA DE TESTE — grupo REGRAS (movimento; rotas e cenas: quem acerta quem, em que ordem, com que %; " +
			"impacto; F6; janelas)")
		for l in linhas:
			print(l)
	if grupo in ["todos", "sensacao"]:
		ArenaSensacao.roda(arena, todos)
		arena.lutadores = todos
		print("ARENA DE TESTE — grupo SENSAÇÃO (medidas contra as metas do plano; não derrubam o teste)")
		for l in ArenaSensacao.linhas:
			print(l)
		print("SENSAÇÃO: %d de %d na meta (+ %d só medidas)" % [ArenaSensacao.na_meta, ArenaSensacao.com_meta,
			ArenaSensacao.linhas.size() - ArenaSensacao.com_meta])
	if grupo in ["todos", "regras"]:
		print("RESULTADO: %d falha(s) em %d verificações" % [falhas, linhas.size()])
	arena.get_tree().quit(1 if falhas else 0)

static func _movimento(arena: Node, todos: Array[ArenaLutador]) -> void:
	for id in ArenaDados.BICHOS:
		var f: ArenaLutador = todos[0]
		f.configura(id, 0, arena.ctrl)
		arena.lutadores = [f] as Array[ArenaLutador]
		_bicho(arena, f, id)
	# empurrão: dois bichos colados no chão se afastam até a soma das larguras
	var a: ArenaLutador = todos[0]
	var b: ArenaLutador = todos[1]
	a.configura("capivara", 0, arena.ctrl)
	b.configura("tamandua", 1, arena.ctrl)
	arena.lutadores = [a, b] as Array[ArenaLutador]
	a.renasce(Vector2(0, 0))
	b.renasce(Vector2(10, 0))
	_roda(arena, 90, [{}, {}])
	var d := b.position.x - a.position.x
	var alvo := a.largura_empurrao() + b.largura_empurrao()
	ok(absf(d - alvo) < 1.0, "empurrão capivara × tamanduá", "distância %.1f (soma das larguras %.0f)" % [d, alvo])
	# golpes (etapa 4): as rotas garantidas e as cenas de cada vídeo aprovado (D1: quem acerta quem, ordem e %)
	for id in ["capivara", "tatu", "ariranha"]:
		_rotas(arena, todos[0], todos[1], id)
		_cenas(arena, todos, id)

static func _roda(arena: Node, n: int, e: Array, ate := Callable()) -> int:
	var ent: Array[Dictionary] = []
	for x in e:
		ent.append(x)
	for t in n:
		arena.tick(ent)
		# "apertou" vale só no 1º tick
		for i in ent.size():
			var d: Dictionary = ent[i].duplicate()
			d.erase("pulo")
			d.erase("esquiva")
			d.erase("baixo")
			ent[i] = d
		if ate.is_valid() and ate.call():
			return t + 1
	return n

static func _assenta(arena: Node, f: ArenaLutador, p: Vector2) -> void:
	f.renasce(p + Vector2(0, -2))
	f.protege = 0
	_roda(arena, 20, [{}])

static func _bicho(arena: Node, f: ArenaLutador, id: String) -> void:
	var nome: String = str(f.corpo.get("nome", id))
	# posições tiradas do mapa (data/arena_teste/mapa.json): o teste segue o mapa se ele mudar de tamanho
	var laje: Rect2 = arena.mapa.solidos[0]
	var andaime: Dictionary = {}
	var viga_y := 0.0
	for p in arena.mapa.atravessaveis:
		if p["tipo"] == "viga":
			viga_y = p["y"]
		elif float(p["x1"]) < 0.0:
			andaime = p
	var and_c := (float(andaime["x0"]) + float(andaime["x1"])) / 2.0
	var and_y: float = andaime["y"]
	# 1. corrida
	_assenta(arena, f, Vector2(laje.position.x + 300.0, 0))
	_roda(arena, 40, [{"x": 1}])
	ok(absf(f.vx - f.corrida()) < 1.0, nome + ": corrida", "%.0f px/s (data: %.0f)" % [f.vx, f.corrida()])
	# 2. altura do pulo segurando
	_assenta(arena, f, Vector2(0, 0))
	var y0 := f.position.y
	var topo := [0.0]
	_roda(arena, 80, [{"pulo": true, "pulo_seg": true}], func() -> bool:
		topo[0] = minf(float(topo[0]), f.position.y - y0)
		return f.no_chao and f.vy == 0.0 and float(topo[0]) < -10.0)
	var alt: float = -float(topo[0]) / 64.0
	ok(alt > 3.0 and alt < 6.0, nome + ": altura do pulo", "%.2f blocos (nível = 3)" % alt)
	# 3. sobe no andaime por baixo
	_assenta(arena, f, Vector2(and_c, 0))
	_roda(arena, 120, [{"pulo": true, "pulo_seg": true}], func() -> bool: return f.no_chao and f.position.y < -10.0)
	ok(f.no_chao and absf(f.position.y - and_y) < 0.5, nome + ": sobe no andaime", "pés em y=%.1f" % f.position.y)
	# 4. ▼ desce atravessando
	_roda(arena, 60, [{"baixo": true, "y": 1}], func() -> bool: return f.no_chao and f.position.y > -1.0)
	ok(f.no_chao and absf(f.position.y) < 0.5, nome + ": ▼ desce do andaime", "pés em y=%.1f" % f.position.y)
	# 5. do andaime para a viga (pulo + para a direita)
	_assenta(arena, f, Vector2(float(andaime["x1"]) - 20.0, and_y))
	_roda(arena, 120, [{"pulo": true, "pulo_seg": true, "x": 1}], func() -> bool: return f.no_chao and f.position.y < and_y - 8.0)
	ok(f.no_chao and absf(f.position.y - viga_y) < 0.5, nome + ": andaime → viga", "pés em y=%.1f x=%.0f" % [f.position.y, f.position.x])
	# 6. pulos no ar
	_assenta(arena, f, Vector2(0, 0))
	var ent: Array[Dictionary] = [{"pulo": true, "pulo_seg": true}]
	arena.tick(ent)
	var extras := 0
	for k in 6:
		_roda(arena, 10, [{"pulo_seg": true}])
		if f.no_chao:
			break
		var antes := f.pulos_ar
		_roda(arena, 1, [{"pulo": true, "pulo_seg": true}])
		if f.pulos_ar < antes and f.vy < 0.0 and not f.no_chao:
			extras += 1
	var esperado := int(f.corpo.get("pulos_no_ar", 1))
	ok(extras == esperado, nome + ": pulos no ar", "%d (data: %d)" % [extras, esperado])
	_roda(arena, 120, [{}], func() -> bool: return f.no_chao)
	# 7. cai da beirada → nocaute → volta pelo alto e pousa na laje
	_assenta(arena, f, Vector2(laje.end.x - 56.0, 0))
	var kos := f.kos
	_roda(arena, 200, [{"x": 1}], func() -> bool: return f.kos > kos)
	ok(f.kos == kos + 1, nome + ": nocaute ao cair", "KO %d → %d" % [kos, f.kos])
	_roda(arena, 200, [{}], func() -> bool: return f.no_chao)
	ok(f.no_chao and f.position.y < 0.5, nome + ": volta e pousa", "pés em y=%.1f x=%.0f (andaime fica embaixo do ponto de nascer)" % [f.position.y, f.position.x])
	# 8. esquiva no chão para a frente
	_assenta(arena, f, Vector2(-200, 0))
	var x0 := f.position.x
	_roda(arena, 14, [{"esquiva": true, "x": 1}])
	ok(f.position.x - x0 > 64.0, nome + ": esquiva ►", "andou %.0f px" % (f.position.x - x0))
	# 9. desenho (etapa 3): o quadro de cada estado sai da lista certa de data/arena_teste/quadros.json
	var est: Dictionary = ArenaDados.quadros(f.bicho)["estados"]
	_assenta(arena, f, Vector2(0, 0))
	_roda(arena, 30, [{}])
	ok(f.quadro in est["parado"] and f.sprite.texture != null, nome + ": desenho parado", f.quadro)
	_roda(arena, 30, [{"x": 1}])
	ok(f.quadro in est["corre"] and f.sprite.texture != null, nome + ": desenho corre", f.quadro)
	_assenta(arena, f, Vector2(0, 0))
	_roda(arena, 6, [{"pulo": true, "pulo_seg": true}])
	ok(f.quadro in est["ar"] and f.sprite.texture != null, nome + ": desenho no ar", f.quadro)
	_assenta(arena, f, Vector2(0, 0))
	_roda(arena, 3, [{"esquiva": true, "x": 1}])
	ok(f.quadro in est["esquiva"] and f.sprite.texture != null, nome + ": desenho esquiva", f.quadro)

## Rotas garantidas (data/arena_teste/rotas_<bicho>.json, gerado por art/src/personagens/rotas_arena.py a partir da
## simulação do vídeo aprovado): mesmos botões nos mesmos ticks; quem acerta quem, em que ordem, com que golpe e com
## que % (e os choques) têm de ser iguais (D1). Igual ao pixel (ticks e lugar do fim, ±1 px) só é contado, não cobra.
## Andaimes e viga saem durante o teste (o vídeo é chão liso).
static func _rotas(arena: Node, a: ArenaLutador, b: ArenaLutador, id: String) -> void:
	var dados := ArenaDados.ler("data/arena_teste/rotas_%s.json" % id)
	a.configura(id, 0, arena.ctrl)
	b.configura(id, 1, arena.ctrl)
	arena.lutadores = [a, b] as Array[ArenaLutador]
	var atr: Array[Dictionary] = arena.mapa.atravessaveis
	var vazio: Array[Dictionary] = []
	arena.mapa.atravessaveis = vazio
	var dur := int(dados["dur"])
	var x0: float = (arena.mapa.solidos[0] as Rect2).position.x + 132.0     # longe da beirada da direita (quem voa a 150%)
	for r in dados["rotas"]:
		var iguais := 0
		var pixel := 0
		var pior := ""
		var bs: Array = r.get("bichos", [id, id])
		a.configura(bs[0], 0, arena.ctrl)
		b.configura(bs[1], 1, arena.ctrl)
		var nomes := ["Azul", "Rosa"] if r.has("fila") else ["A", "B"]
		for caso in r["casos"]:
			var alts: Array = r["alt"] if r["alt"] is Array else [r["alt"], r["alt"]]     # altura de cada um (no ar)
			var alt := float(alts[0])
			a.renasce(Vector2(x0, alt))
			b.renasce(Vector2(x0 + float(caso["d"]), float(alts[1])))
			a.face = 1
			b.face = -1
			b.dano = float(caso["pct"])
			for f in [a, b]:
				f.protege = 0
				f.no_chao = f.position.y == 0.0
				if r.get("pulos_ar") != null:
					f.pulos_ar = int(r["pulos_ar"])
			ArenaGolpes.t = 0
			ArenaGolpes.eventos = []
			var feitas := {}
			var fila: Array = r.get("fila", []).duplicate()
			var ent: Array[Dictionary] = [{}, {}]
			for tt in dur:
				if not fila.is_empty():          # o jogador perfeito: o próximo botão a cada tick até entrar
					if a.tenta_golpe(String(fila[0][0]), "" if fila[0][1] == null else String(fila[0][1])):
						if fila[0][0] in ["leve", "pesado"]:
							a.lancado = false
						fila.pop_front()
				for rb in r.get("roteiro", []):
					var t0 := int(rb[0])
					var k := "%d|%s|%s" % [t0, rb[2], rb[3]]
					if t0 <= tt and tt < t0 + 8 and not feitas.has(k):
						if a.tenta_golpe(String(rb[2]), "" if rb[3] == null else String(rb[3])):
							feitas[k] = true
							a.lancado = false
				arena.tick(ent)
			var reg := _eventos(nomes)
			var fim: Array = caso["fim"]
			var perto := absf(a.position.x - x0 - float(fim[0])) <= 1.0 and absf(a.position.y - float(fim[1])) <= 1.0 and \
				absf(b.position.x - x0 - float(fim[2])) <= 1.0 and absf(b.position.y - float(fim[3])) <= 1.0
			if JSON.stringify(reg) == JSON.stringify(caso["reg"]) and perto:
				pixel += 1
			if JSON.stringify(_ordem(reg)) == JSON.stringify(_ordem(caso["reg"])):
				iguais += 1
			elif pior == "":
				pior = "%d%% d=%d: godot %s · vídeo %s" % [caso["pct"], caso["d"], JSON.stringify(_ordem(reg)),
					JSON.stringify(_ordem(caso["reg"]))]
		ok(iguais == r["casos"].size(), "%s: rota %s (quem acerta quem, ordem e %%)" % [id, r["nome"]],
			"%d/%d casos (distância × %%) · igual ao vídeo ao pixel: %d%s" % [iguais, r["casos"].size(), pixel,
			"" if pior == "" else " · 1º diferente: " + pior])
	arena.mapa.atravessaveis = atr

## D1: o que a regra cobra de uma rota ou cena — os acertos (quem em quem, golpe, %) e os choques, na ordem, sem tick.
static func _ordem(reg: Array) -> Array:
	var out := []
	for ev in reg:
		if ev[1] == "acerta":
			out.append(["acerta", ev[2], ev[3], ev[4], snappedf(float(ev[5]), 0.01)])
		elif ev[1] == "choque":
			out.append(["choque", ev[2], ev[3]])
	return out

static func _eventos(nomes: Array) -> Array:
	var reg := []
	for ev in ArenaGolpes.eventos:
		if ev[1] == "comeca":
			reg.append([float(ev[0]), "comeca", nomes[ev[2]], ev[3]])
		elif ev[1] == "choque":
			reg.append([float(ev[0]), "choque", nomes[ev[2]], nomes[ev[3]]])
		else:
			reg.append([float(ev[0]), "acerta", nomes[ev[2]], nomes[ev[3]], ev[4], ev[5]])
	return reg

## As cenas do vídeo aprovado, inteiras (marretada errada, pilão, choque, aríete, esquiva devolvida, festa a 3):
## mesmos botões nos mesmos ticks; acertos (quem em quem, golpe, %) e choques na mesma ordem (D1). Ticks e posições
## a cada 10 ticks (±1 px) iguais ao vídeo só são contados ("ao pixel"), não cobram.
## Andar/virar seguem o roteiro como no vídeo; pulo e esquiva entram pelos botões do jogo.
static func _cenas(arena: Node, todos: Array[ArenaLutador], id: String) -> void:
	var dados := ArenaDados.ler("data/arena_teste/rotas_%s.json" % id)
	var atr: Array[Dictionary] = arena.mapa.atravessaveis
	var vazio: Array[Dictionary] = []
	arena.mapa.atravessaveis = vazio
	for c in dados.get("cenas", []):
		var cena := ArenaCena.prepara(arena, todos, c, id)
		var fs := cena.fs
		var nomes := cena.nomes
		var pos_ok := true
		var pos_det := ""
		var ip := 0
		for tt in int(c["dur"]):
			cena.passo(arena)
			if OS.get_environment("CENA_DBG") == String(c["nome"]).left(1):
				var l := "t%d" % tt
				for f in fs:
					l += "  %.2f %.2f vx%.1f vy%.1f e%d %s%d" % [f.position.x, f.position.y, f.vx, f.vy, f.esq_t, f.golpe, f.gt]
				print(l)
			if (tt + 1) % 10 == 0 and ip < c["pos"].size() and pos_ok:
				var q: Array = c["pos"][ip]
				ip += 1
				for i in fs.size():
					var pp: Array = q[i + 1]
					if absf(fs[i].position.x - float(pp[0])) > 1.0 or absf(fs[i].position.y - float(pp[1])) > 1.0:
						pos_ok = false
						pos_det = " · posição diferente no t%d: %s (%.1f,%.1f) × vídeo %s" % [q[0], nomes[i], fs[i].position.x, fs[i].position.y, pp]
		var reg := _eventos(nomes)
		var pixel := JSON.stringify(reg) == JSON.stringify(c["reg"]) and pos_ok
		var igual := JSON.stringify(_ordem(reg)) == JSON.stringify(_ordem(c["reg"]))
		ok(igual, "%s: cena %s (quem acerta quem, ordem e %%)" % [id, c["nome"]], "%d acertos/choques · ao pixel: %s%s" % [
			_ordem(reg).size(), "sim" if pixel else "não" + pos_det,
			"" if igual else " · godot %s × vídeo %s" % [JSON.stringify(_ordem(reg)), JSON.stringify(_ordem(c["reg"]))]])
	arena.mapa.atravessaveis = atr

# ---------------------------------------------------------------- grupo REGRAS
## J1 (impacto): cada acerto dispara som, vibração, tremor e rastro; quem apanha treme e pisca; o pesado dá o coice;
## os perfis de congelada (F6) dão 2/6, 4/9 e 5/12 no Cutucão/Marretada; o perfil "atual" é o número de cada golpe.
static func _regras(arena: Node, todos: Array[ArenaLutador]) -> void:
	var atr: Array[Dictionary] = arena.mapa.atravessaveis
	var vazio: Array[Dictionary] = []
	arena.mapa.atravessaveis = vazio
	var x0: float = (arena.mapa.solidos[0] as Rect2).position.x + 500.0
	var a := todos[0]
	var b := todos[1]
	var imp: ArenaImpacto = arena.imp
	var g: Dictionary = {}
	for bt in ["leve", "pesado"]:
		a.configura("capivara", 0, arena.ctrl)
		b.configura("capivara", 1, arena.ctrl)
		arena.lutadores = [a, b] as Array[ArenaLutador]
		a.renasce(Vector2(x0, -2))
		b.renasce(Vector2(x0 + 100.0, -2))
		a.face = 1
		b.face = -1
		_roda(arena, 12, [{}, {}])
		var c0: Dictionary = imp.cont.duplicate()
		var r0: int = arena.fx.rastro_pontos
		ArenaGolpes.eventos = []
		var hit := -1
		var pos: Array = []
		var clar := -1.0
		for t in 60:
			var n0 := ArenaGolpes.eventos.size()
			_roda(arena, 1, [{bt: t == 0}, {}])
			for ev in ArenaGolpes.eventos.slice(n0):
				if ev[1] == "acerta" and hit < 0:
					hit = t
					clar = float((b.sprite.material as ShaderMaterial).get_shader_parameter("clarao"))
			if hit >= 0 and b.congela > 0 and pos.size() < 2:
				pos.append(b.sprite.position)
		var nome := "Cutucão" if bt == "leve" else "Marretada"
		var dv := {}
		for k in c0:
			dv[k] = int(imp.cont[k]) - int(c0[k])
		ok(hit >= 0 and dv["som"] >= 1 and dv["vibra"] >= 2 and dv["tremor"] >= 1, "impacto: %s acerta → som, vibração dos 2, tremor" % nome,
			"som +%d · vibração +%d · tremor +%d" % [dv["som"], dv["vibra"], dv["tremor"]])
		ok(arena.fx.rastro_pontos > r0, "impacto: %s deixa rastro" % nome, "%d pontos" % (arena.fx.rastro_pontos - r0))
		var tp := float(Data.ctrl["impacto"]["treme_px"])
		ok(pos.size() == 2 and absf((pos[0] - pos[1]).length() - 2.0 * tp) < 0.01, "impacto: quem apanha treme na congelada (%s)" % nome,
			"desenho em %s (no chão de lado, no ar para cima e para baixo)" % str(pos))
		ok(absf(clar - float(Data.ctrl["impacto"]["clarao_forca"])) < 0.001, "impacto: clarão no tick do acerto (%s)" % nome, "clarão %.2f" % clar)
		if bt == "pesado":
			ok(dv["coice"] == 1, "impacto: a Marretada dá o coice na câmera", "coice +%d" % dv["coice"])
		else:
			ok(dv["coice"] == 0, "impacto: o Cutucão não dá coice", "coice +%d" % dv["coice"])
	# pulo e esquiva tocam som
	a.renasce(Vector2(x0, -2))
	b.renasce(Vector2(x0 + 400.0, -2))
	_roda(arena, 12, [{}, {}])
	var s0: int = imp.cont["som"]
	_roda(arena, 30, [{"pulo": true, "pulo_seg": true}, {}])
	_roda(arena, 40, [{}, {}])
	_roda(arena, 20, [{"esquiva": true, "x": 1}, {}])
	ok(int(imp.cont["som"]) - s0 >= 2, "impacto: pulo e esquiva tocam som", "som +%d" % (int(imp.cont["som"]) - s0))
	# perfis de congelada (F6)
	var cut: Dictionary = a.golpes["cutucao"]
	var mar: Dictionary = a.golpes["marretada"]
	var antes := ArenaGolpes.perfil
	for pf in [["atual", int(cut["congela"]), int(mar["congela"])], ["media", 4, 9], ["forte", 5, 12]]:
		ArenaGolpes.perfil = pf[0]
		var cl := ArenaGolpes.congela_de(cut)
		var cm := ArenaGolpes.congela_de(mar)
		ok(cl == pf[1] and cm == pf[2], "F6: perfil %s → Cutucão / Marretada" % pf[0], "%d / %d (esperado %d / %d)" % [cl, cm, pf[1], pf[2]])
	ArenaGolpes.perfil = antes
	_janelas(arena, a, b, x0)
	_j3(arena, a, x0)
	_d3(arena, a, x0)
	_d4(arena, a, x0)
	arena.mapa.atravessaveis = atr

## J2: uma janela nova se cria só com dados. A esquiva do tatu hoje não cancela a Estocada que acertou; com
## regras_golpe.janelas.padrao.esquiva = segura/volta (só no acerto), cancela. Sem acertar, continua não cancelando.
static func _janelas(arena: Node, a: ArenaLutador, b: ArenaLutador, x0: float) -> void:
	var res := {}
	for caso in ["hoje", "janela nova", "janela nova, errando"]:
		a.configura("tatu", 0, arena.ctrl)
		b.configura("capivara", 1, arena.ctrl)
		var r0: Dictionary = a.regras
		if caso != "hoje":
			a.regras = r0.duplicate(true)
			a.regras["janelas"]["padrao"]["esquiva"] = {"fases": ["segura", "volta"], "so_acerto": true}
		a.renasce(Vector2(x0, -2))
		b.renasce(Vector2(x0 + (90.0 if caso != "janela nova, errando" else 600.0), -2))
		a.face = 1
		b.face = -1
		_roda(arena, 12, [{}, {}])
		var saiu := false
		var viu := ""
		for t in 80:
			# cancelar = a esquiva começa num tick em que a Estocada ainda estava no meio (não a que sai depois dela)
			var no_golpe: bool = t > 0 and a.golpe_atual() == "estocada"
			var na_janela: bool = no_golpe and a.fase_atual() in ["segura", "volta"]
			if na_janela and viu == "":
				viu = "%s, %s" % [a.fase_atual(), "acertou" if a.acertou_atual() else "errou"]
			var esq0: int = a.esq_t
			_roda(arena, 1, [{"leve": t == 0, "esquiva": na_janela, "x": 1 if na_janela else 0}, {}])
			if no_golpe and esq0 == 0 and a.esq_t > 0:
				saiu = true
				break
		a.regras = r0
		res[caso] = [saiu, viu]
	ok(not res["hoje"][0] and res["hoje"][1] != "", "J2: tatu, esquiva na Estocada que acertou (hoje não cancela)",
		"cancelou: %s (%s)" % [res["hoje"][0], res["hoje"][1]])
	ok(res["janela nova"][0], "J2: janela nova só nos dados → a esquiva cancela a Estocada que acertou",
		"cancelou: %s (%s)" % [res["janela nova"][0], res["janela nova"][1]])
	ok(not res["janela nova, errando"][0] and res["janela nova, errando"][1] != "", "J2: a mesma janela não vale quando a Estocada erra (só no acerto)",
		"cancelou: %s (%s)" % [res["janela nova, errando"][0], res["janela nova, errando"][1]])

## J3 (itens sem regra): "recarregando" não gasta o aperto (pesado e especial dos 3 bichos saem quando a recarga acaba
## dentro do buffer); o analógico só conta cima/baixo até 45° da vertical; um toque curto (aperta e solta entre dois
## ticks) não se perde no PlayerInput.
static func _j3(arena: Node, a: ArenaLutador, x0: float) -> void:
	arena.lutadores = [a] as Array[ArenaLutador]
	for id in ["capivara", "tatu", "ariranha"]:
		var res := []
		for bt in ["pesado", "especial"]:
			a.configura(id, 0, arena.ctrl)
			a.renasce(Vector2(x0, -2))
			a.face = 1
			_roda(arena, 12, [{}])
			var esp_nome: String = {"capivara": "redemoinho", "tatu": "boliche", "ariranha": "zigue"}[id]
			if bt == "pesado":
				if a.motor == null or id == "capivara":
					a.cd_pesado = 4
				if a.cd.has("pesado"):
					a.cd["pesado"] = 4
			else:
				a.cd[esp_nome] = 4
			var t_com := -1
			for t in 12:
				_roda(arena, 1, [{bt: t == 0}])
				if a.golpe != "" or not a.esp.is_empty():
					t_com = t + 1
					break
			res.append(t_com)
		ok(res[0] > 0 and res[0] <= 6 and res[1] > 0 and res[1] <= 6, "J3: %s, pesado e especial apertados 4 t antes da recarga acabar saem" % id,
			"pesado no t%d · especial no t%d (antes: \"recarregando\" gastava o aperto)" % res)
	var casos := [[0.87, -0.5, 0], [0.5, -0.87, -1], [0.70, -0.72, -1], [0.72, -0.70, 0], [0.0, 0.3, 0], [0.0, 1.0, 1], [-0.6, 0.8, 1]]
	var certos := 0
	var det := ""
	for cs in casos:
		var r: int = arena.pelo_angulo(float(cs[0]), float(cs[1]))
		if r == int(cs[2]):
			certos += 1
		det += " (%.2f,%.2f)→%d" % [cs[0], cs[1], r]
	ok(certos == casos.size(), "J3: analógico conta cima/baixo só até 45° da vertical", "%d/%d:%s" % [certos, casos.size(), det])
	# toque curto: aperta e solta o PULAR do teclado A antes do tick → a leitura vê o aperto uma vez
	var pi: Node = PlayerInput
	var ev := InputEventKey.new()
	ev.physical_keycode = KEY_SPACE
	ev.pressed = true
	pi._physics_process(0.0)
	pi._input(ev)
	var ev2: InputEventKey = ev.duplicate()
	ev2.pressed = false
	pi._input(ev2)
	pi._physics_process(0.0)
	var viu: bool = pi.dev_pressed("kb_a", "jump")
	pi._physics_process(0.0)
	var depois: bool = pi.dev_held("kb_a", "jump")
	var jb := InputEventJoypadButton.new()
	jb.device = 7
	jb.button_index = JOY_BUTTON_X
	jb.pressed = true
	pi.fake_joys.append(7)
	pi._physics_process(0.0)
	pi._input(jb)
	var jb2: InputEventJoypadButton = jb.duplicate()
	jb2.pressed = false
	pi._input(jb2)
	pi._physics_process(0.0)
	var viu_j: bool = pi.dev_pressed("joy7", "hammer")
	pi._physics_process(0.0)
	var depois_j: bool = pi.dev_held("joy7", "hammer")
	pi.fake_joys.erase(7)
	ok(viu and not depois and viu_j and not depois_j, "J3: toque curto entre dois ticks não se perde (teclado e controle)",
		"teclado: viu %s, solto depois %s · controle: viu %s, solto depois %s" % [viu, not depois, viu_j, not depois_j])

## D3 (aprovada): SUPER com folga de 4 t em qualquer ordem. Pesado e depois leve 3 t depois = SUPER, e a recarga do
## pesado volta; com 6 t de diferença não é SUPER; com a barra vazia o leve sai e nada quebra.
static func _d3(arena: Node, a: ArenaLutador, x0: float) -> void:
	arena.lutadores = [a] as Array[ArenaLutador]
	var sup := {"capivara": "marretao", "tatu": "terremoto", "ariranha": "bando"}
	for id in ["capivara", "tatu", "ariranha"]:
		var res := {}
		for caso in [["pesado", "leve", 3, 1.0], ["leve", "pesado", 6, 1.0], ["leve", "pesado", 2, 0.0]]:
			a.configura(id, 0, arena.ctrl)
			a.renasce(Vector2(x0, -2))
			a.face = 1
			_roda(arena, 12, [{}])
			a.barra = float(caso[3])
			var viu_super := false
			var cdp := -1
			for t in 12:
				_roda(arena, 1, [{caso[0]: t == 0, caso[1]: t == int(caso[2])}])
				if a.golpe_atual() == sup[id] and not viu_super:
					viu_super = true
					cdp = a.cd_pesado if id == "capivara" else int(a.cd.get("pesado", 0))
			res[caso] = [viu_super, cdp, a.golpe_atual()]
		var c1: Array = res[res.keys()[0]]
		var c2: Array = res[res.keys()[1]]
		var c3: Array = res[res.keys()[2]]
		ok(c1[0] and c1[1] == 0 and not c2[0] and not c3[0],
			"D3: %s, pesado e leve 3 t depois = SUPER (recarga do pesado volta); 6 t depois não; barra vazia não" % id,
			"3 t: %s (recarga do pesado %d) · 6 t: %s · barra vazia: %s (golpe agora: %s)" % [
				"SUPER" if c1[0] else "não", c1[1], "SUPER" if c2[0] else "não", "SUPER" if c3[0] else "não", c3[2]])

## D4 (aprovada): no chão, correndo para a direita, segurar para a esquerda + golpe vira e bate para a esquerda.
## No ar não vira. Com entrada.vira_no_aperto = false, bate para o lado de antes (como era).
static func _d4(arena: Node, a: ArenaLutador, x0: float) -> void:
	arena.lutadores = [a] as Array[ArenaLutador]
	for id in ["capivara", "tatu", "ariranha"]:
		var res := {}
		for caso in ["chão", "ar", "desligado"]:
			a.configura(id, 0, arena.ctrl)
			var c0: Dictionary = a.c
			if caso == "desligado":
				a.c = c0.duplicate(true)
				a.c["entrada"]["vira_no_aperto"] = false
			a.renasce(Vector2(x0, -2))
			a.face = 1
			_roda(arena, 12, [{}])
			if caso == "ar":
				_roda(arena, 6, [{"pulo": true, "pulo_seg": true, "x": 1}])
			else:
				_roda(arena, 20, [{"x": 1}])
			_roda(arena, 1, [{"leve": true, "x": -1}])
			res[caso] = [a.golpe_atual(), a.face]
			a.c = c0
		var ch: Array = res["chão"]
		var ar: Array = res["ar"]
		var dl: Array = res["desligado"]
		ok(ch[0] != "" and ch[1] == -1 and ar[0] != "" and ar[1] == 1 and dl[0] != "" and dl[1] == 1,
			"D4: %s correndo para a direita, ◄ + leve vira e bate para a esquerda (no ar não vira)" % id,
			"chão: %s olhando %d · ar: %s olhando %d · desligado: %s olhando %d" % [ch[0], ch[1], ar[0], ar[1], dl[0], dl[1]])
