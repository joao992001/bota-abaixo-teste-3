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
