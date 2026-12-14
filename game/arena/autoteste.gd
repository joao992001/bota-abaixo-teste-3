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

static func roda(arena: Node) -> void:
	var todos: Array[ArenaLutador] = arena.lutadores.duplicate()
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
	# golpes (etapa 4): as rotas garantidas de cada vídeo aprovado, caso a caso, iguais às do Python
	for id in ["capivara", "tatu", "ariranha"]:
		_rotas(arena, todos[0], todos[1], id)
		_cenas(arena, todos, id)
	arena.lutadores = todos
	print("ARENA DE TESTE — autoteste do movimento")
	for l in linhas:
		print(l)
	print("RESULTADO: %d falha(s) em %d verificações" % [falhas, linhas.size()])
	arena.get_tree().quit(1 if falhas else 0)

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
## simulação do vídeo aprovado): mesmos botões nos mesmos ticks; os começos e acertos (tick, golpe, %) têm de ser
## iguais e os dois têm de terminar no mesmo lugar (±1 px). Andaimes e viga saem durante o teste (o vídeo é chão liso).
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
				iguais += 1
			elif pior == "":
				pior = "%d%% d=%d: godot %s fim (%.1f,%.1f)(%.1f,%.1f) · python %s fim %s" % [caso["pct"], caso["d"],
					JSON.stringify(reg), a.position.x - x0, a.position.y, b.position.x - x0, b.position.y, JSON.stringify(caso["reg"]), fim]
		ok(iguais == r["casos"].size(), "%s: rota %s igual ao vídeo" % [id, r["nome"]],
			"%d/%d casos (distância × %%)%s" % [iguais, r["casos"].size(), "" if pior == "" else " · 1º diferente: " + pior])
	arena.mapa.atravessaveis = atr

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
## mesmos botões nos mesmos ticks; começos, choques e acertos iguais; posições a cada 10 ticks (±1 px).
## Andar/virar seguem o roteiro como no vídeo; pulo e esquiva entram pelos botões do jogo.
static func _cenas(arena: Node, todos: Array[ArenaLutador], id: String) -> void:
	var dados := ArenaDados.ler("data/arena_teste/rotas_%s.json" % id)
	var atr: Array[Dictionary] = arena.mapa.atravessaveis
	var vazio: Array[Dictionary] = []
	arena.mapa.atravessaveis = vazio
	for c in dados.get("cenas", []):
		var nomes := []
		var fs: Array[ArenaLutador] = []
		for i in c["lutadores"].size():
			var li: Dictionary = c["lutadores"][i]
			var f := todos[i]
			f.configura(String(li.get("bicho", id)), i, arena.ctrl)
			f.renasce(Vector2(float(li["x"]), float(li["y"])))
			f.face = int(li["face"])
			f.dano = float(li["pct"])
			f.barra = float(li.get("barra", 0.0))
			f.protege = 0
			f.no_chao = true
			nomes.append(li["nome"])
			fs.append(f)
		arena.lutadores = fs
		ArenaGolpes.t = 0
		ArenaGolpes.eventos = []
		var anda := {}
		var segura := {}        # índice → ticks segurando PULAR
		var feitas := {}
		var pos_ok := true
		var pos_det := ""
		var ip := 0
		for tt in int(c["dur"]):
			var ent: Array[Dictionary] = []
			for f in fs:
				ent.append({"x": int(anda.get(f.num, 0))})
			for rb in c["roteiro"]:
				var t0 := int(rb[0])
				var k := "%d|%s|%s|%s" % [t0, rb[1], rb[2], rb[3]]
				if not (t0 <= tt and tt < t0 + 8) or feitas.has(k):
					continue
				var i: int = nomes.find(rb[1])
				var f: ArenaLutador = fs[i]
				var tipo := String(rb[2])
				if tipo in ["leve", "pesado", "especial", "super"]:
					var tinha := f.golpe
					var gt0 := f.gt
					var uid0: int = f.esp.get("uid", -1)
					var dr := "" if rb[3] == null or String(rb[3]) == "frente" else String(rb[3])
					if f.tenta_golpe(tipo, dr):
						feitas[k] = true
						if tipo in ["leve", "pesado"]:
							f.lancado = false
						if f.golpe != tinha or f.gt != gt0 or f.esp.get("uid", -1) != uid0:      # o roteiro do vídeo solta a direção ao começar um golpe
							anda[f.num] = 0
							ent[i]["x"] = 0
					continue
				if f.congela > 0 or f.travado > 0 or f.preso > 0 or f.semctrl > 0 or f.pouso > 0:
					continue
				feitas[k] = true
				match tipo:
					"anda":
						anda[f.num] = int(rb[3])
						ent[i]["x"] = int(rb[3])
					"vira":
						f.face = -f.face
					"pulo":
						ent[i]["pulo"] = true
						segura[i] = int(rb[3]) if rb[3] != null else 10
					"esquiva":
						var d: Vector2 = {"tras": Vector2(-1, 0), "frente": Vector2(1, 0), "cima": Vector2(0, -1), "baixo": Vector2(0, 1),
							"baixo-frente": Vector2(1, 1), "baixo-tras": Vector2(-1, 1), "cima-frente": Vector2(1, -1)}[String(rb[3])]
						ent[i]["esquiva"] = true
						ent[i]["x"] = int(d.x) * f.face
						ent[i]["y"] = int(d.y)
			var hold0 := []
			for i in fs.size():
				hold0.append(fs[i].pulo_hold)
				if segura.get(i, 0) > 0:
					ent[i]["pulo_seg"] = true
			arena.tick(ent)
			for i in fs.size():          # o vídeo segura PULAR por N ticks de subida, contados do tick em que pulou
				if segura.get(i, 0) > 0 and fs[i].pulo_hold != hold0[i]:
					segura[i] -= 1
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
		var igual := JSON.stringify(reg) == JSON.stringify(c["reg"])
		ok(igual and pos_ok, "%s: cena %s igual ao vídeo" % [id, c["nome"]], "%d eventos%s%s" % [reg.size(),
			"" if igual else " · godot %s × vídeo %s" % [JSON.stringify(reg), JSON.stringify(c["reg"])], pos_det])
	arena.mapa.atravessaveis = atr
