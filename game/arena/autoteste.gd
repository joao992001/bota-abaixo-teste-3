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
	# D2 (2026-12-16): os corpos se atravessam; parados um em cima do outro se afastam devagar (corpo.separa_parado)
	var a: ArenaLutador = todos[0]
	var b: ArenaLutador = todos[1]
	a.configura("capivara", 0, arena.ctrl)
	b.configura("tamandua", 1, arena.ctrl)
	arena.lutadores = [a, b] as Array[ArenaLutador]
	a.renasce(Vector2(0, 0))
	b.renasce(Vector2(10, 0))
	_roda(arena, 30, [{}, {}])
	var d30 := b.position.x - a.position.x
	var sep := float(arena.ctrl["corpo"]["separa_parado"])
	ok(absf(d30 - (10.0 + 30.0 * sep)) < 1.5, "D2: parados um em cima do outro se afastam devagar",
		"de 10 para %.1f px em 30 ticks (%.1f px/tick)" % [d30, sep])
	a.renasce(Vector2(0, 0))                      # como a sensação (plano §5): colados a 100 px, anda até passar 48 px
	b.renasce(Vector2(100, 0))
	a.face = 1
	var bx := b.position.x
	var t_atravessa := _roda(arena, 60, [{"x": 1}, {}], func(): return a.position.x - b.position.x >= 48.0)
	ok(t_atravessa <= 20 and absf(b.position.x - bx) < 0.5, "D2: anda através de um boneco parado em ≤ 20 t, sem arrastá-lo",
		"%d t · boneco andou %.1f px" % [t_atravessa, b.position.x - bx])
	# golpes (etapa 4): as rotas garantidas e as cenas de cada vídeo aprovado (D1: quem acerta quem, ordem e %)
	# D5 (2026-12-16): o jogo usa o perfil "media" de congelada; os vídeos foram gravados com a congelada de cada golpe
	# (perfil "atual") e as cenas apertam os botões nos ticks do vídeo. A conferência com o vídeo usa a congelada dele.
	var pf0 := ArenaGolpes.perfil
	ArenaGolpes.perfil = "atual"
	# Ritmo C (2026-12-17): os vídeos foram gravados com os golpes no ritmo da bíblia (1×); a conferência com o vídeo
	# usa o ritmo dele (como a congelada acima). O ritmo 2× tem as suas verificações próprias (_ritmo_c).
	var rt0 := ArenaGolpes.ritmo
	ArenaGolpes.ritmo = 1.0
	ArenaGolpes.recarrega()
	# golpes (etapa 4): as rotas garantidas e as cenas de cada vídeo aprovado (D1: quem acerta quem, ordem e %)
	for id in ["capivara", "tatu", "ariranha"]:
		_rotas(arena, todos[0], todos[1], id)
		_cenas(arena, todos, id)
	ArenaGolpes.perfil = pf0
	ArenaGolpes.ritmo = rt0
	ArenaGolpes.recarrega()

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
		var pela_regra := {}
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
			if OS.get_environment("ROTA_DBG") != "":
				print("ROTA|", JSON.stringify([id, r["nome"], caso["d"], caso["pct"], _ordem(reg), _ordem(caso["reg"])] if OS.get_environment("ROTA_DBG") == "1" else [id, r["nome"], caso["d"], caso["pct"], reg, caso["reg"]]))
			var cf := _confere(reg, caso["reg"])
			if cf != "":
				iguais += 1
				if cf != "igual":
					pela_regra[cf] = int(pela_regra.get(cf, 0)) + 1
			elif pior == "":
				pior = "%d%% d=%d: godot %s · vídeo %s" % [caso["pct"], caso["d"], JSON.stringify(_ordem(reg)),
					JSON.stringify(_ordem(caso["reg"]))]
		ok(iguais == r["casos"].size(), "%s: rota %s (quem acerta quem, ordem e %%)" % [id, r["nome"]],
			"%d/%d casos (distância × %%) · igual ao vídeo ao pixel: %d%s%s" % [iguais, r["casos"].size(), pixel,
			"" if pela_regra.is_empty() else " · pela regra nova: " + JSON.stringify(pela_regra),
			"" if pior == "" else " · 1º diferente: " + pior])
	arena.mapa.atravessaveis = atr

## Confere os acertos do jogo com os do vídeo (D1: quem em quem, golpe, %, choques, na ordem). Devolve "" se não
## confere; "igual"; ou o motivo de uma diferença que vem de regra aprovada depois do vídeo:
## · "D9 rajada": enquanto os golpes acertam, a ordem é a do vídeo; depois de um golpe no vazio (ou no fim da rota),
##   a rajada (leve → leve mesmo errando) segue apertando — os acertos daí em diante são da regra nova;
## · "D8 troca" etc.: a cena tem gabarito próprio em data/arena_teste/gabarito_regras.json (com a nota da decisão).
## · "x" no gabarito: a cena começa com aqueles lutadores em outro x (ação 7: o alcance novo da Marretada).
static func _confere(reg: Array, video: Array, chave := "") -> String:
	var g := _ordem(reg)
	var v := _ordem(video)
	if JSON.stringify(g) == JSON.stringify(v):
		return "igual"
	# 2026-12-18 (usuário): o Aríete (leve correndo) saiu da luta; a cena do vídeo que tinha ele não dá mais para repetir
	for ev in v:
		if "Aríete" in ev:
			return "o Aríete saiu da luta (2026-12-18)"
	var gab: Dictionary = ArenaDados.ler("data/arena_teste/gabarito_regras.json").get(chave, {})
	if not gab.is_empty() and gab.has("ordem") and JSON.stringify(g) == JSON.stringify(gab["ordem"]):
		return String(gab["decisao"])
	# acertos antes do 1º golpe no vazio (um "comeca" sem "acerta" do mesmo lutador antes do próximo "comeca" dele)
	var n := 0
	var vazio := false
	var acertou := {}                        # lutador → o golpe atual dele já acertou?
	for ev in reg:
		if ev[1] == "comeca":
			if acertou.get(ev[2], true) == false:
				vazio = true
				break
			acertou[ev[2]] = false
		elif ev[1] == "acerta":
			acertou[ev[2]] = true
			n += 1
		elif ev[1] == "choque":
			acertou[ev[2]] = true
			acertou[ev[3]] = true
			n += 1
	if not vazio and false in acertou.values():
		vazio = true                         # o último golpe de alguém acabou no vazio
	if not vazio:
		n = v.size()                         # nenhum no vazio: o vídeo inteiro tem de vir primeiro
	n = mini(n, v.size())                    # mais acertos que o vídeo antes do 1º vazio: a rajada seguiu acertando
	if n > g.size():
		return ""
	return "D9 rajada" if JSON.stringify(g.slice(0, n)) == JSON.stringify(v.slice(0, n)) else ""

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
	var gabs: Dictionary = ArenaDados.ler("data/arena_teste/gabarito_regras.json")
	for c0 in dados.get("cenas", []):
		var c: Dictionary = c0
		# ação 7 (2026-12-17): a cena com "x" no gabarito começa com esses lutadores em outro lugar (o alcance novo da
		# Marretada acertaria quem no vídeo estava fora dela; afastado, o erro continua sendo punido como no vídeo)
		var ajx: Dictionary = gabs.get("%s|%s" % [id, c0["nome"]], {}).get("x", {})
		if not ajx.is_empty():
			c = c0.duplicate(true)
			for l in c["lutadores"]:
				if ajx.has(l["nome"]):
					l["x"] = float(ajx[l["nome"]])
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
					l += "  %.2f %.2f vx%.1f vy%.1f e%d %s%d %s p%d" % [f.position.x, f.position.y, f.vx, f.vy, f.esq_t, f.golpe, f.gt, f.golpe_atual() + ":" + f.fase_atual(), f.pouso]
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
		var cf := _confere(reg, c["reg"], "%s|%s" % [id, c["nome"]])
		var igual := cf != ""
		ok(igual, "%s: cena %s (quem acerta quem, ordem e %%)" % [id, c["nome"]], "%d acertos/choques · ao pixel: %s%s%s" % [
			_ordem(reg).size(), "sim" if pixel else "não" + pos_det,
			"" if cf in ["", "igual"] else " · pela regra nova (%s)" % cf,
			"" if cf == "igual" else " · godot %s × vídeo %s" % [JSON.stringify(_ordem(reg)), JSON.stringify(_ordem(c["reg"]))]])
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
	_fluidez(arena, a, x0)
	_pacote(arena, a, b, x0)
	arena.mapa.atravessaveis = atr

## J2: uma janela nova se cria só com dados. A esquiva do tatu hoje não cancela a Estocada que acertou; com
## regras_golpe.janelas.padrao.esquiva = segura/volta (só no acerto), cancela. Sem acertar, continua não cancelando.
static func _janelas(arena: Node, a: ArenaLutador, b: ArenaLutador, x0: float) -> void:
	var res := {}
	for caso in ["sem a janela", "janela nova", "janela nova, errando"]:
		a.configura("tatu", 0, arena.ctrl)
		b.configura("capivara", 1, arena.ctrl)
		var r0: Dictionary = a.regras
		if caso == "sem a janela":                # como era até a J5: a esquiva do tatu não saía do golpe
			a.regras = r0.duplicate(true)
			a.regras["janelas"]["padrao"]["esquiva"] = false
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
	ok(not res["sem a janela"][0] and res["sem a janela"][1] != "", "J2: tatu sem a janela da esquiva nos dados → não cancela a Estocada que acertou",
		"cancelou: %s (%s)" % [res["sem a janela"][0], res["sem a janela"][1]])
	ok(res["janela nova"][0], "J5: com a janela nos dados (a mesma da capivara) → a esquiva cancela a Estocada que acertou",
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
## Fluidez (2026-12-18, usuário: "o boneco fica travado, não consegue cancelar, pular, virar, sair de perto"; "tira o
## Aríete"; "controle mais direto"). Golpe no vazio: a esquiva sai no preparo, o pulo na volta, segurar o lado contrário
## na volta sai andando e vira; leve correndo = Cutucão; o botão de SUPER (L1/L2) solta o Marretão com a barra cheia.
static func _fluidez(arena: Node, a: ArenaLutador, x0: float) -> void:
	arena.lutadores = [a] as Array[ArenaLutador]
	var ini := func() -> void:
		a.configura("capivara", 0, arena.ctrl)
		a.renasce(Vector2(x0, -2))
		a.face = 1
		_roda(arena, 12, [{}])
	ini.call()
	_roda(arena, 1, [{"leve": true}])
	_roda(arena, 120, [{}], func(): return a.fase_atual() == "prep")
	_roda(arena, 1, [{"esquiva": true, "x": -1}])
	ok(a.golpe_atual() == "" and a.esq_t > 0, "Fluidez: Cutucão no vazio, a esquiva sai no preparo",
		"golpe '%s' · esquiva %d" % [a.golpe_atual(), a.esq_t])
	ini.call()
	_roda(arena, 1, [{"leve": true}])
	_roda(arena, 120, [{}], func(): return a.fase_atual() == "volta")
	_roda(arena, 1, [{"pulo": true, "pulo_seg": true}])
	ok(a.golpe_atual() == "" and a.vy < 0.0, "Fluidez: Cutucão no vazio, o pulo sai na volta", "golpe '%s' · vy %.0f" % [a.golpe_atual(), a.vy])
	ini.call()
	_roda(arena, 1, [{"leve": true}])
	_roda(arena, 120, [{}], func(): return a.fase_atual() == "volta")
	_roda(arena, 1, [{"x": 1}])
	var segue := a.golpe_atual() != ""
	_roda(arena, 1, [{"x": -1}])
	ok(segue and a.golpe_atual() == "" and a.face == -1, "Fluidez: na volta, segurar para trás sai andando e vira (para a frente não corta)",
		"para a frente seguiu: %s · golpe '%s' · face %d" % [segue, a.golpe_atual(), a.face])
	ini.call()
	_roda(arena, 40, [{"x": 1}])
	_roda(arena, 1, [{"leve": true, "x": 1}])
	ok(a.golpe_atual() == "cutucao", "Aríete fora: leve correndo = Cutucão", "golpe '%s'" % a.golpe_atual())
	ini.call()
	a.barra = 1.0
	_roda(arena, 1, [{"super": true}])
	ok(a.golpe_atual() == "marretao", "Controle: o botão de SUPER (L1/L2) solta o Marretão", "golpe '%s'" % a.golpe_atual())
	# Redemoinho no andaime: passa da beirada → o giro acaba e ela cai; sem lâmina d'água no ar
	var atr_salvo: Array[Dictionary] = arena.mapa.atravessaveis
	var com_andaimes: Array[Dictionary] = []     # com os andaimes de verdade (os testes de cima tiram as plataformas)
	for p in arena.mapa.dados.get("atravessaveis", []):
		com_andaimes.append({"x0": float(p["x0"]), "x1": float(p["x1"]), "y": float(p["y"]), "tipo": str(p["tipo"])})
	arena.mapa.atravessaveis = com_andaimes
	a.configura("capivara", 0, arena.ctrl)
	a.renasce(Vector2(560, -300))
	a.face = 1
	_roda(arena, 40, [{}])
	var y_and := a.position.y
	_roda(arena, 1, [{"especial": true, "x": 1}])
	var saiu := a.golpe_atual() == "redemoinho"
	_roda(arena, 90, [{}], func(): return a.golpe_atual() == "")
	_roda(arena, 20, [{}])
	ok(saiu and absf(y_and + 192.0) < 3.0 and a.golpe_atual() == "" and a.position.y > y_and + 20.0, "Redemoinho: no andaime, passa da beirada e cai",
		"saiu %s · golpe '%s' · y %.0f (andaime %.0f)" % [saiu, a.golpe_atual(), a.position.y, y_and])
	arena.mapa.atravessaveis = atr_salvo
	a.configura("capivara", 0, arena.ctrl)
	a.renasce(Vector2(0, -2))
	a.face = 1
	_roda(arena, 12, [{}])
	_roda(arena, 1, [{"pulo": true, "pulo_seg": true}])
	_roda(arena, 10, [{"pulo_seg": true}])
	_roda(arena, 1, [{"especial": true, "x": 1}])
	var no_ar := a.golpe_atual() == "redemoinho"
	_roda(arena, 6, [{}])
	ok(no_ar and not a.esp.has("lam"), "Redemoinho no ar: sai, sem lâmina d'água", "saiu %s · lâmina %s" % [no_ar, a.esp.has("lam")])
	a.configura("capivara", 0, arena.ctrl)
	a.renasce(Vector2(0, -2))
	_roda(arena, 12, [{}])
	_roda(arena, 1, [{"pulo": true, "pulo_seg": true}])
	_roda(arena, 10, [{"pulo_seg": true}])
	_roda(arena, 1, [{"especial": true, "y": 1}])
	ok(a.golpe_atual() != "tchibum", "Tchibum: não sai no ar", "golpe '%s'" % a.golpe_atual())
	_roda(arena, 1, [{"especial": true, "y": -1}])
	ok(a.golpe_atual() == "geiser" and a.esp.get("poca", {}).get("tipo", "") == "", "Gêiser: sai no ar, sem poça",
		"golpe '%s'" % a.golpe_atual())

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

## Pacote de combate (2026-12-16, usuário: "Sim, pode fazer as duas coisas juntas"): D6, D7, D8, D9 e os itens da J5.
static func _pacote(arena: Node, a: ArenaLutador, b: ArenaLutador, x0: float) -> void:
	var ids := ["capivara", "tatu", "ariranha"]
	arena.lutadores = [a] as Array[ArenaLutador]
	# D6: pesado errado mais curto (até poder agir) e recarga 40 na capivara
	var metas := {"tatu": [54, "britadeira"]}           # a capivara saiu daqui na ação 7 (Marretada 2×, abaixo)
	for id in metas:
		a.configura(id, 0, arena.ctrl)
		a.renasce(Vector2(x0, -2))
		_roda(arena, 12, [{}])
		var t_livre := _roda(arena, 120, [{"pesado": true}], func(): return a.livre_total())
		ok(t_livre <= int(metas[id][0]), "D6: %s errado, do botão até poder agir ≤ %d t" % [metas[id][1], metas[id][0]],
			"%d t" % t_livre)
	# Ação 7 (2026-12-17, usuário: o pesado prepara e libera; errou, fica mais vulnerável): a Marretada no ritmo 2×;
	# errando, nem esquiva nem pulo tiram ela do golpe
	a.configura("capivara", 0, arena.ctrl)
	a.renasce(Vector2(x0, -2))
	_roda(arena, 12, [{}])
	_roda(arena, 1, [{"pesado": true}])
	var t_segura := _roda(arena, 120, [{}], func(): return a.fase_atual() == "segura")
	_roda(arena, 1, [{"esquiva": true, "x": 1}])
	var preso_esq := a.golpe_atual() == "marretada"
	var t_erro := 2 + t_segura + _roda(arena, 200, [{}], func(): return a.livre_total())
	ok(a.erro or preso_esq, "Ação 7: errou a Marretada, a esquiva não tira ela do golpe", "golpe depois da esquiva: %s" % preso_esq)
	ok(t_erro >= 90, "Ação 7: Marretada errada, do botão até poder agir ≥ 90 t (ritmo 2×)", "%d t" % t_erro)
	a.configura("capivara", 0, arena.ctrl)
	ok(int(a.golpes["marretada"]["recarga"]) == 40 and a.recarga_pesado() == 40, "D6: recarga do pesado da capivara 40 t",
		"Marretada %s · regra %d" % [a.golpes["marretada"]["recarga"], a.recarga_pesado()])
	# Ritmo C + corpo inteiro (2026-12-17): os golpes da capivara 2× mais longos (a Marretada também, desde a ação 7);
	# o golpe anda para a frente com o corpo (corpo_capivara.py)
	var bruto: Dictionary = ArenaDados.ler("data/arena_teste/golpes_capivara.json")["golpes"]
	var lin: Dictionary = ArenaGolpes.linhas("capivara")["golpes"]
	var kr := ArenaGolpes.ritmo_de("capivara")
	a.renasce(Vector2(x0, -2))
	_roda(arena, 12, [{}])
	var px0 := a.position.x
	_roda(arena, 1, [{"leve": true}])
	var t_caixa := 1 + _roda(arena, 40, [{}], func(): return not a.caixas_mundo().is_empty())
	_roda(arena, 80, [{}], func(): return a.livre_total())
	var andou := (a.position.x - px0) * float(a.face)
	ok(absf(kr - 2.0) < 0.001 and (lin["cutucao"]["ticks"] as Array).size() == 2 * (bruto["cutucao"]["ticks"] as Array).size()
		and (lin["marretada"]["ticks"] as Array).size() == 2 * (bruto["marretada"]["ticks"] as Array).size()
		and t_caixa >= 6 and t_caixa <= 8,
		"Ritmo C: golpes da capivara 2× (Cutucão do botão à caixa ~6 t); a Marretada também (ação 7)",
		"ritmo %.1f · Cutucão %d → %d ticks · Marretada %d → %d · caixa em %d t" % [kr,
		(bruto["cutucao"]["ticks"] as Array).size(), (lin["cutucao"]["ticks"] as Array).size(),
		(bruto["marretada"]["ticks"] as Array).size(), (lin["marretada"]["ticks"] as Array).size(), t_caixa])
	ok(andou >= 15.0, "Corpo inteiro: o Cutucão anda para a frente com o corpo (≥ 15 px)", "%.1f px" % andou)
	# Ações 10, 8, 9 e 11 (2026-12-17): Aríete, Gancho, Rasteira e Meteoro desenhados tick a tick; no ativo a cabeça da marreta (com o pulinho,
	# air) fica dentro da caixa de acerto (a linha do golpe não mudou); a meia-lua do vento só no ativo do Aríete
	var por_tick: Array = ArenaDados.ler("data/arena_teste/capivara_rig.json")["por_tick"]
	for gn in ["ariete", "gancho", "rasteira", "meteoro", "pilao"]:
		var rig_g: Array = ArenaDados.ler("data/arena_teste/capivara_golpes_rig.json")["golpes"].get(gn, [])
		var lt_g: Array = bruto[gn]["ticks"]
		var fora_caixa := []
		var vento_ruim := []
		for t in mini(rig_g.size(), lt_g.size()):
			var kk: Dictionary = rig_g[t]
			var hb: Array = lt_g[t].get("hb", [])
			var tl: Array = kk["tool"]
			var cab := Vector2(float(tl[0]), float(tl[1]) + float(kk.get("air", 0.0))) + \
				Vector2(37.0 * float(kk["tsx"]), 0.0).rotated(deg_to_rad(float(tl[2])))
			if bool(kk.get("vento", false)) != (gn == "ariete" and String(lt_g[t]["f"]) == "ativo"):
				vento_ruim.append(t)
			if hb.is_empty() or String(hb[0][4]) == "pilao_onda":
				continue                      # a onda do Pilão sai dos dois lados no chão (não é a marreta)
			var dentro := false
			for r in hb:
				dentro = dentro or Rect2(float(r[0]), float(r[1]), float(r[2]) - float(r[0]), float(r[3]) - float(r[1])).has_point(cab)
			if not dentro:
				fora_caixa.append(t)
		ok(gn in por_tick and rig_g.size() == lt_g.size() and fora_caixa.is_empty() and vento_ruim.is_empty(),
			"Ação %s: %s por tick; no ativo a marreta fica dentro da caixa%s" % [{"ariete": "10", "gancho": "8", "rasteira": "9", "meteoro": "11", "pilao": "12"}[gn], gn,
			"; vento só no ativo" if gn == "ariete" else ""],
			"%d desenhos / %d ticks · fora da caixa %s · vento errado %s" % [rig_g.size(), lt_g.size(), str(fora_caixa), str(vento_ruim)])
	# Ação 12 (2026-12-17): no ritmo 2× o pouso do Pilão vai para o 1º tick da onda (a linha esticada leva o "pousa" junto)
	var pz: Dictionary = lin["pilao"].get("pousa", {})
	var lp: Array = lin["pilao"]["ticks"]
	var vai := int(pz.get("vai", -1))
	var onda_ok := vai > 0 and vai < lp.size() and not (lp[vai]["hb"] as Array).is_empty() and \
		String(lp[vai]["hb"][0][4]) == "pilao_onda" and ((lp[vai - 1].get("hb", []) as Array).is_empty() or \
		String(lp[vai - 1]["hb"][0][4]) != "pilao_onda") and int(pz.get("ate", -1)) >= vai
	ok(onda_ok, "Ação 12: Pilão no ritmo — pousou vai para o 1º tick da onda", "pousa %s · %d ticks" % [str(pz), lp.size()])
	# Ação 13 (2026-12-17): o kit (Tchibum, Redemoinho, Gêiser, Marretão) com o desenho do vídeo do kit (kit_anim.py),
	# um desenho por tick de cada trilha; no Tchibum só a cabeça fora d'água; no Marretão a marreta cresce
	var kit_rig: Dictionary = ArenaDados.ler("data/arena_teste/capivara_golpes_rig.json").get("kit", {})
	var trilhas_k: Dictionary = ArenaDados.ler("data/arena_teste/golpes_capivara.json")["trilhas"]
	var kit_ruim := []
	for tn in trilhas_k:
		if not kit_rig.has(tn) or (kit_rig[tn] as Array).size() != (trilhas_k[tn] as Array).size():
			kit_ruim.append(tn)
	var sub_ok := kit_rig.has("tch_sub") and (kit_rig["tch_sub"] as Array).all(func(k): return k.has("sub"))
	var gig_max := 1.0
	for k in kit_rig.get("mar_prep", []):
		gig_max = maxf(gig_max, float(k.get("gig", 1.0)))
	a.renasce(Vector2(x0, -2))
	_roda(arena, 12, [{}])
	_roda(arena, 1, [{"especial": true, "y": 1, "especial_seg": true}])
	_roda(arena, 20, [{"especial_seg": true}])
	var trilha_jogo := a.kit_trilha
	_roda(arena, 200, [{}], func(): return a.livre_total())
	ok(kit_ruim.is_empty() and sub_ok and gig_max > 2.0 and trilha_jogo == "tch_sub",
		"Ação 13: kit da capivara por tick (as 12 trilhas do vídeo do kit); Tchibum só com a cabeça fora d'água; marreta do Marretão cresce",
		"trilhas erradas %s · cabeça na água %s · marreta ×%.1f · no jogo, 20 t depois de mergulhar: %s" % [str(kit_ruim), sub_ok, gig_max, trilha_jogo])
	# D7: pulo comum pousa sem trava e pula de novo no tick do pouso; golpe aéreo acaba ao pousar com trava curta
	for id in ids:
		a.configura(id, 0, arena.ctrl)
		a.renasce(Vector2(x0, -2))
		_roda(arena, 12, [{}])
		_roda(arena, 2, [{"pulo": true, "pulo_seg": true}])
		_roda(arena, 120, [{}], func(): return a.no_chao)
		var trava := a.pouso
		_roda(arena, 1, [{"pulo": true, "pulo_seg": true}])
		ok(trava <= 1 and not a.no_chao and a.vy < 0.0, "D7: %s pousa do pulo comum sem trava e já pula de novo" % id,
			"trava %d t · no tick seguinte: %s" % [trava, "subindo" if (not a.no_chao and a.vy < 0.0) else "parado"])
	for id in ids:
		a.configura(id, 0, arena.ctrl)
		a.renasce(Vector2(x0, -2))
		_roda(arena, 12, [{}])
		_roda(arena, 14, [{"pulo": true, "pulo_seg": true}])
		_roda(arena, 120, [{}], func(): return a.vy > 0.0 and a.position.y > -60.0)   # caindo, perto do chão
		var gar := ""
		var trava := -1
		for t in 120:
			_roda(arena, 1, [{"leve": t == 0}])
			if t == 0:
				gar = a.golpe_atual()
			if a.no_chao:
				trava = a.pouso
				break
		ok(gar != "" and a.golpe_atual() == "" and trava >= 4 and trava <= 6, "D7: %s, golpe aéreo (%s) acaba ao pousar com trava curta" % [id, gar],
			"golpe agora: '%s' · trava %d t" % [a.golpe_atual(), trava])
	# D9: 3 leves no ar, sem alvo, em ≤ 36 t (martelando a cada 4 t); Emenda no vazio não sai
	for id in ids:
		a.configura(id, 0, arena.ctrl)
		a.renasce(Vector2(x0, -300))
		a.pulos_ar = 0
		_roda(arena, 1, [{}])
		a.position.y = -300.0
		a.vy = -900.0                            # bem alto: tempo de sobra no ar
		ArenaGolpes.eventos = []
		var t3 := -1
		var n := 0
		for t in 40:
			var n0 := ArenaGolpes.eventos.size()
			_roda(arena, 1, [{"leve": t % 4 == 0}])
			for ev in ArenaGolpes.eventos.slice(n0):
				if ev[1] == "comeca" and ev[2] == 0:
					n += 1
					if n == 3 and t3 < 0:
						t3 = t + 1
		ok(t3 > 0 and t3 <= 36, "D9: %s, 3 leves no ar sem alvo em ≤ 36 t (rajada)" % id,
			"%s · golpes começados em 40 t: %d" % [("3º no t%d" % t3) if t3 > 0 else "não saíram 3", n])
	a.configura("capivara", 0, arena.ctrl)
	a.renasce(Vector2(x0, -2))
	_roda(arena, 12, [{}])
	var viu := []
	for t in 40:
		_roda(arena, 1, [{"leve": t == 0 or t == 4, "pesado": t >= 8 and t % 2 == 0}])
		if a.golpe_atual() != "" and not a.golpe_atual() in viu:
			viu.append(a.golpe_atual())
	ok("batida" in viu and not "emenda" in viu, "D9: Cutucão → Batida no vazio; a Emenda (pesado) no vazio não sai",
		"golpes: %s" % str(viu))
	# D8: leve × leve = troca (os dois apanham, sem choque); pesado × pesado choca; pesado × leve atropela
	arena.lutadores = [a, b] as Array[ArenaLutador]
	var casos := [["leve", "leve"], ["pesado", "pesado"], ["pesado", "leve"]]
	var res := {}
	for cs in casos:
		a.configura("capivara", 0, arena.ctrl)
		b.configura("capivara", 1, arena.ctrl)
		for dist in [90.0, 100.0, 110.0, 120.0, 130.0, 140.0]:
			a.renasce(Vector2(x0, -2))
			b.renasce(Vector2(x0 + dist, -2))
			a.face = 1
			b.face = -1
			a.dano = 0.0
			b.dano = 0.0
			_roda(arena, 12, [{}, {}])
			ArenaGolpes.eventos = []
			# o leve sai a tempo de as caixas se encontrarem no ativo do outro (pesado: preparo 16 t; leve: 3 t)
			# (no ritmo de cada golpe: desde a ação 7 a Marretada também é 2×)
			var ga := a.resolve(cs[0], "")
			var gb := b.resolve(cs[1], "")
			var tb: int = maxi(0, int(round(float(a.golpes[ga]["prep"]) * ArenaGolpes.ritmo_de("capivara", ga))) -
				int(round(float(b.golpes[gb]["prep"]) * ArenaGolpes.ritmo_de("capivara", gb))))
			for t in 40:
				_roda(arena, 1, [{cs[0]: t == 0}, {cs[1]: t == tb}])
			var ch := 0
			for ev in ArenaGolpes.eventos:
				if ev[1] == "choque":
					ch += 1
			if ch > 0 or a.dano > 0.0 or b.dano > 0.0:
				res[cs] = [ch, a.dano, b.dano, dist]
				break
	var ll: Array = res.get(casos[0], [0, 0.0, 0.0, 0])
	var pp: Array = res.get(casos[1], [0, 0.0, 0.0, 0])
	var pl: Array = res.get(casos[2], [0, 0.0, 0.0, 0])
	ok(ll[0] == 0 and ll[1] > 0.0 and ll[2] > 0.0, "D8: Cutucão × Cutucão = troca (os dois apanham, sem choque)",
		"choques %d · dano %.0f%% / %.0f%% (a %d px)" % [ll[0], ll[1], ll[2], ll[3]])
	ok(pp[0] >= 1, "D8: Marretada × Marretada continua chocando", "choques %d (a %d px)" % [pp[0], pp[3]])
	ok(pl[1] == 0.0 and pl[2] > 0.0, "D8: Marretada × Cutucão: o pesado atropela", "dano %.0f%% / %.0f%% (a %d px)" % [pl[1], pl[2], pl[3]])
	# Ação 7 (2026-12-17): acertou a Marretada, não fica vulnerável (sai pela esquiva, que não é finta), mas o próximo
	# golpe prepara de novo (o leve não encadeia)
	a.configura("capivara", 0, arena.ctrl)
	b.configura("capivara", 1, arena.ctrl)
	a.renasce(Vector2(x0, -2))
	b.renasce(Vector2(x0 + 100.0, -2))
	a.face = 1
	b.face = -1
	a.dano = 0.0
	b.dano = 0.0
	_roda(arena, 12, [{}, {}])
	_roda(arena, 1, [{"pesado": true}, {}])
	_roda(arena, 120, [{}, {}], func(): return a.acertou_atual() and a.fase_atual() == "segura")
	var g_acerto := a.golpe_atual()
	_roda(arena, 1, [{"leve": true}, {}])
	var g_leve := a.golpe_atual()
	_roda(arena, 1, [{"esquiva": true, "x": -1}, {}])
	ok(g_acerto == "marretada" and g_leve == "marretada" and a.golpe_atual() == "" and a.esq_t > 0 and a.finta_de.is_empty(),
		"Ação 7: acertou a Marretada → o leve não encadeia; a esquiva sai (não é finta)",
		"no acerto: %s · depois do leve: %s · depois da esquiva: '%s' (esquiva %d, finta %s)" % [g_acerto, g_leve,
		a.golpe_atual(), a.esq_t, str(a.finta_de)])
	arena.lutadores = [a] as Array[ArenaLutador]
	# J5 finta: a esquiva no preparo do pesado cancela e paga metade da recarga
	for id in metas:
		a.configura(id, 0, arena.ctrl)
		a.renasce(Vector2(x0, -2))
		_roda(arena, 12, [{}])
		_roda(arena, 5, [{"pesado": true}])
		var g0 := a.golpe_atual()
		var f0 := a.fase_atual()
		_roda(arena, 1, [{"esquiva": true, "x": -1}])
		var cdp: int = a.cd_pesado if id == "capivara" else int(a.cd["pesado"])
		var cheia: int = a.recarga_pesado() if id == "capivara" else int(a.regras["esp"]["recarga"]["pesado"])
		ok(g0 != "" and f0 == "prep" and a.golpe_atual() == "" and a.esq_t > 0 and absi(cdp - int(round(cheia * 0.5))) <= 1,
			"J5: finta do %s (esquiva no preparo do %s) paga metade da recarga" % [id, g0],
			"golpe agora: '%s' · esquivando: %s · recarga %d de %d" % [a.golpe_atual(), a.esq_t > 0, cdp, cheia])
	# J5: o leve no chão não freia seco (correndo, o embalo cai pelo atrito)
	for id in ids:
		a.configura(id, 0, arena.ctrl)
		a.renasce(Vector2(x0 - 100.0, -2))
		a.face = 1
		_roda(arena, 12, [{}])
		_roda(arena, 3, [{"x": 1}])                # andando (abaixo da velocidade do golpe correndo)
		var v0 := a.vx
		_roda(arena, 1, [{"leve": true}])
		var nome := a.golpe_atual()
		var v1 := a.vx
		ok(nome != "" and v1 > v0 * 0.5, "J5: %s, leve correndo (%s) não freia seco" % [id, nome],
			"vx %.0f → %.0f px/s no 1º tick do golpe" % [v0, v1])
