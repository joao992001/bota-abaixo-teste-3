extends RefCounted
## KIT DA CAPIVARA na arena (etapa 4): ▼ Tchibum, ► Redemoinho, ▲ Gêiser e ★ Marretão (SUPER), portados linha a linha
## de art/src/personagens/kit_anim.py (CenaKit: tenta_, comeca_esp, fim_esp, _tchibum, _redemoinho, _geiser, _marretao,
## acerta, empurra). A matriz (leve/pesado) continua na linha do tempo de golpes.gd (lutador.tenta_matriz).
## Desenhos de cada tick: data/arena_teste/golpes_capivara.json → trilhas. Números: data/bichos/capivara.json →
## golpes (tchibum, redemoinho, redemoinho_fim, geiser, marretao) e regras_golpe.esp.

static func N(f: ArenaLutador) -> Dictionary:
	return f.regras["esp"]

static func _fx(f: ArenaLutador, d: Dictionary) -> Dictionary:
	if f.arena_ref != null and f.arena_ref.has_method("efeito"):
		f.arena_ref.efeito(d)
	return d

static func _fim_fx(e: Dictionary) -> void:
	for k in ["poca", "lam", "zona", "jato", "giro", "giro_a", "espuma", "riscos", "racha"]:
		var d: Dictionary = e.get(k, {})
		if not d.is_empty() and not d.has("acaba"):
			d["acaba"] = true

# ---------------------------------------------------------------- botões
static func tenta(f: ArenaLutador, botao: String, dir: String) -> bool:
	if botao == "solta":                          # soltou o botão do Tchibum: estoura (depois do mínimo)
		if not f.esp.is_empty() and f.esp["golpe"] == "tchibum":
			f.esp["solta"] = true
			return true
		return false
	if botao == "especial":                     # J2: quem decide se dá para sair do golpe atual é o lutador (janelas)
		if f.congela > 0 or f.travado > 0 or f.preso > 0 or f.semctrl > 0 or f.pouso > 0 or not f.pode_agir("especial"):
			return false
		var nome: String = {"baixo": "tchibum", "cima": "geiser"}.get(dir, "redemoinho")
		if int(f.cd[nome]) > 0:
			return f.recarregando()          # J3: não gasta o aperto
		if not f.no_chao:
			if not f.esp_ar or nome == "tchibum":
				return false
			f.esp_ar = false
		if f.golpe_atual() != "":           # saindo de um golpe pela janela dele
			f.cancela_golpe()
		comeca(f, nome)
		return true
	if botao == "super":
		if f.congela > 0 or f.preso > 0 or f.semctrl > 0 or not f.pode_agir("super") or not f.no_chao:
			return false
		if f.barra < 1.0:
			f.texto("barra vazia", Color("#262320"))
			return true
		f.barra = 0.0
		f.texto("SUPER!", Color("#c98a00"))
		if f.golpe_atual() != "":           # saindo de um golpe pela janela dele
			f.cancela_golpe()
		comeca(f, "marretao")
		return true
	return f.tenta_matriz(botao, dir)

## J2: o lutador cancela um golpe do kit (pulo, esquiva ou golpe novo, se a janela deixar): os efeitos acabam junto.
static func cancela(f: ArenaLutador) -> void:
	_fim_fx(f.esp)
	f.fim_esp()

static func comeca(f: ArenaLutador, nome: String) -> void:
	# ninguém empurra quem está no kit (kit_anim.py: CenaKit.empurra); o Marretão empurra os outros (parede)
	f.comeca_esp(nome, {"x0": f.position.x, "y0": f.position.y, "atravessa": true, "solta": false, "encheu": false,
		"intangivel": false, "fase_k": "prep", "ar": not f.no_chao})   # ar: saiu no ar (sem água no chão)
	f.vx = 0.0
	if nome != "marretao":
		f.cd[nome] = int(N(f)["recarga"][nome])

static func _fim(f: ArenaLutador, ar := false) -> void:
	_fim_fx(f.esp)
	var vx0 := f.vx
	f.fim_esp()
	if ar:
		f.esp_ar = false
		f.vx = vx0
	else:
		f.vx = 0.0

# ---------------------------------------------------------------- um tick
static func tick(f: ArenaLutador, e: Dictionary) -> void:
	match String(e["golpe"]):
		"tchibum":
			_tchibum(f, e)
		"redemoinho":
			_redemoinho(f, e)
		"geiser":
			_geiser(f, e)
		"marretao":
			_marretao(f, e)

## ▼ Tchibum: mergulha, nada escondida (golpe não pega) enquanto segura, estoura para cima.
static func _tchibum(f: ArenaLutador, e: Dictionary) -> void:
	var q: Dictionary = N(f)["tchibum"]
	var t: int = e["t"]
	var y0: float = e["y0"]
	if not f.seg_especial and e["fase_k"] == "sub":
		e["solta"] = true                          # jogador de verdade: soltou o botão
	match String(e["fase_k"]):
		"prep":
			e["fase"] = "prep"
			f.mostra("tch_prep", t)
			f.position.x += f.face * float(N(f)["tch_prep_passo"])
			if t == 2:
				e["poca"] = _fx(f, {"tipo": "poca", "t": 0, "dur": 100000, "x": f.position.x + f.face * 24.0, "y": y0, "cor": f.num,
					"papel": true, "atras": true})
			if t == int(q["prep"]) - 1:
				e["fase_k"] = "sub"
				e["t0"] = t + 1
				# TCHIBUM! (prancha aprovada em 2026-12-17): a coroa de papel e o balão na entrada da água
				_fx(f, {"tipo": "coroa", "t": 0, "dur": 18, "p": Vector2(f.position.x + f.face * 4.0, y0), "seed": t, "papel": true, "atras": true})
				var bl: Array = N(f)["tch_balao"]
				_fx(f, {"tipo": "balao", "t": 0, "dur": 16, "p": Vector2(f.position.x + f.face * float(bl[0]), y0 + float(bl[1])),
					"cor": Data.COLORS[f.num % Data.COLORS.size()], "txt": "TCHIBUM!", "r": 30.0, "face": f.face, "quem": f.num,
					"s": int(absf(f.position.x) * 13.0) % 997})
		"sub":
			e["fase"] = "ativo"
			var u: int = t - int(e["t0"])
			f.position.x += f.face * float(q["vel"])
			e["poca"]["x"] = f.position.x
			e["poca"]["nada"] = f.face                 # a esteira de giz atrás da cabeça
			f.mostra("tch_sub", u)
			if u % 6 == 0:
				_fx(f, {"tipo": "anel", "t": 0, "dur": 16, "p": Vector2(f.position.x, y0), "papel": true, "atras": true})
			if (e["solta"] and u >= int(q["min"])) or u >= int(q["max"]) - 1:
				e["fase_k"] = "estouro"
				e["t1"] = t + 1
				e["poca"].erase("nada")
				_fx(f, {"tipo": "coluna", "t": -1, "dur": 26, "p": Vector2(f.position.x, y0), "seed": t, "papel": true, "atras": true})
		"estouro":
			e["fase"] = "ativo"
			var u: int = t - int(e["t1"])
			f.mostra("tch_est", u)
			if u < int(q["ativo"]):
				var cx: Array = N(f)["caixa_tchibum"]
				f.esp_hbs.append([Rect2(f.position.x + float(cx[0]), y0 + float(cx[1]), float(cx[2]) - float(cx[0]),
					float(cx[3]) - float(cx[1])), "tchibum", "a"])
			if u == int(q["ativo"]) - 1:
				e["fase_k"] = "volta"
				e["t2"] = t + 1
		_:
			e["fase"] = "volta"
			var u: int = t - int(e["t2"])
			f.mostra("tch_volta", u)
			if u == 9:                                 # pousa amassando na poça: pingos de papel
				_fx(f, {"tipo": "espirra", "t": 0, "dur": 22, "p": Vector2(f.position.x, y0), "n": 10, "seed": t, "papel": true})
			if u >= int(q["volta"]) - 1:
				_fim(f)
				return
	e["intangivel"] = e["fase_k"] == "sub"

## ► Redemoinho: gira deslizando na água; 2 batidas prendem e arrastam, a 3ª lança.
static func _redemoinho(f: ArenaLutador, e: Dictionary) -> void:
	var r: Dictionary = N(f)["redemoinho"]
	var t: int = e["t"]
	var prep := int(r["prep"])
	var ativo := int(r["ativo"])
	var vel := float(r["vel"])
	var y0: float = e["y0"]
	if t < prep:
		e["fase"] = "prep"
		f.mostra("red_prep", t)
		if t == 2 and not e["ar"]:   # prancha aprovada (redemoinho_capivara.py): lâmina d'água de papel, atrás dos lutadores
			e["lam"] = _fx(f, {"tipo": "lamina", "t": 0, "dur": 100000, "x0": f.position.x - f.face * 20.0,
				"x1": f.position.x + f.face * 20.0, "y": y0, "papel": true, "atras": true})
			_fx(f, {"tipo": "espirra", "t": 0, "dur": 22, "p": Vector2(f.position.x, y0), "n": 8, "seed": t, "papel": true})
		return
	if t < prep + ativo:
		e["fase"] = "ativo"
		var u := t - prep
		if u == 0:            # o redemoinho de giz: a metade da câmera na frente dela, a de trás atrás
			e["giro"] = _fx(f, {"tipo": "giro", "t": 0, "dur": 100000, "dono": f, "papel": true, "metade": 1})
			e["giro_a"] = _fx(f, {"tipo": "giro", "t": 0, "dur": 100000, "dono": f, "papel": true, "metade": -1,
				"atras": true})
		f.position.x += f.face * vel
		if _sem_chao(f, e, vel):
			return
		if e.has("lam"):
			e["lam"]["x1"] = f.position.x + f.face * 20.0
		f.mostra("red_gira", u)                       # um desenho por tick do giro (3 voltas diferentes)
		for k in ["giro", "giro_a"]:
			e[k]["fi"] = 45.0 * (u % 8)               # a cabeça do rastro vai com a marreta (0 = na frente)
			e[k]["u"] = u
		if u % 4 == 2 and not e["ar"]:                # pingos que saem dos pés deslizando, para trás
			_fx(f, {"tipo": "espirra", "t": 0, "dur": 18, "p": Vector2(f.position.x - f.face * 14.0, y0 - 2.0), "n": 4,
				"seed": 70 + u, "frente": -int(f.face), "papel": true, "atras": true})
		var bat: Array = r["batidas"]
		if float(u) in bat or u in bat:
			var ultima: bool = u == int(bat[bat.size() - 1])
			f.esp_hbs.append([f.ret_mundo(N(f)["caixa_redemoinho"]), "redemoinho_fim" if ultima else "redemoinho", "b%d" % u])
		if f.arena_ref != null:
			for o in f.arena_ref.lutadores:
				if e["arrasta"].has(o.num) and o.preso > 0 and o.no_chao:
					o.position.x = f.position.x + f.face * float(N(f)["red_arrasta"])     # preso no redemoinho: vai junto
					o.vx = f.face * vel * 60.0
		return
	e["fase"] = "volta"
	var u := t - prep - ativo
	if u == 0 and e.has("giro"):
		e["giro"]["acaba"] = true
		e["giro_a"]["acaba"] = true
	f.position.x += f.face * vel * maxf(0.0, 1.0 - u / float(N(f)["red_freia"]))
	if _sem_chao(f, e, vel * maxf(0.0, 1.0 - u / float(N(f)["red_freia"]))):
		return
	if e.has("lam"):
		e["lam"]["x1"] = f.position.x + f.face * 20.0
	f.mostra("red_volta", u)
	if u == 0 and not e["ar"]:
		_fx(f, {"tipo": "espirra", "t": 0, "dur": 22, "p": Vector2(f.position.x + f.face * 24.0, y0), "n": 10, "seed": t,
			"frente": f.face, "papel": true})
	if u == 3:                                        # tonta de tanto girar: espiral de giz em cima da cabeça
		_fx(f, {"tipo": "tontura", "t": 0, "dur": 10, "dono": f, "papel": true})
	if u >= int(r["volta"]) - 1:
		_fim(f)

## Redemoinho no chão que passa da beirada (andaime, viga): o chão acabou, então o giro acaba e ela cai com o embalo.
## A lâmina d'água fica só até a beirada (os efeitos terminam junto).
static func _sem_chao(f: ArenaLutador, e: Dictionary, vel: float) -> bool:
	if e["ar"] or f.arena_ref == null:
		return false
	var y0: float = e["y0"]
	if f.arena_ref.mapa.tem_chao(f.position.x, y0):
		return false
	f.vx = f.face * vel * 60.0
	_fim(f, true)
	f.no_chao = false
	f.vy = 0.0
	return true

## ▲ Gêiser: o jato lança quem está do lado e leva a capivara para o alto.
static func _geiser(f: ArenaLutador, e: Dictionary) -> void:
	var g: Dictionary = N(f)["geiser"]
	var t: int = e["t"]
	var prep := int(g["prep"])
	var y0: float = e["y0"]
	var x0: float = e["x0"]
	if t < prep:
		e["fase"] = "prep"
		f.mostra("gei_prep", t)
		if t == 0 and e["ar"]:   # no ar: sem poça (não há chão embaixo); o jato sai dos pés
			e["poca"] = {}
		elif t == 0:          # prancha aprovada (geiser_capivara.py): a poça de papel que abre e ferve, atrás dela
			e["poca"] = _fx(f, {"tipo": "poca", "t": 0, "dur": 100000, "x": f.position.x, "y": y0, "cor": f.num,
				"papel": true, "atras": true})
		if t == 1:            # CRAVA a marreta na frente: pingos
			_fx(f, {"tipo": "espirra", "t": 0, "dur": 22, "p": Vector2(f.position.x + f.face * 28.0, y0 - 4.0), "n": 8,
				"seed": 21, "papel": true})
		if t == 3:            # treme, a água vai estourar
			_fx(f, {"tipo": "espirra", "t": 0, "dur": 16, "p": Vector2(f.position.x, y0 - 6.0), "n": 6, "seed": 30,
				"papel": true})
		e["poca"]["ferve"] = t >= 2
		return
	e["fase"] = "ativo"
	var u := t - prep
	var cola := int(N(f)["gei_cola"])
	if u == 0:            # XUÁ!: o jato de papel (atrás), a espuma nos pés (na frente), os riscos de subida e o balão
		e["jato"] = _fx(f, {"tipo": "jato", "t": 0, "dur": 100000, "x": x0, "y": y0, "topo": 0.0, "quebra": 0.0,
			"papel": true, "atras": true})
		e["espuma"] = _fx(f, {"tipo": "espuma", "t": 0, "dur": 100000, "p": f.position, "papel": true})
		e["riscos"] = _fx(f, {"tipo": "riscos", "t": 0, "dur": 10, "dono": f, "papel": true})
		_fx(f, {"tipo": "espirra", "t": 0, "dur": 22, "p": Vector2(x0, y0 - 4.0), "n": 12, "seed": 5, "papel": true})
		var bl: Array = N(f)["gei_balao"]
		_fx(f, {"tipo": "balao", "t": 0, "dur": 16, "p": Vector2(x0 + f.face * float(bl[0]), y0 + float(bl[1])),
			"cor": Data.COLORS[f.num % Data.COLORS.size()], "txt": "XUÁ!", "r": 28.0, "face": f.face, "quem": f.num,
			"s": int(absf(x0) * 13.0) % 997})
	if u == 4:
		e["poca"]["ferve"] = false
	var sobe := float(g["sobe"])
	var yy: float = y0 - float(g["alt"]) * (1.0 - pow(1.0 - minf(1.0, (u + 1) / sobe), 2.0))
	f.vy = (yy - f.position.y) * 60.0
	f.position.y = yy
	f.no_chao = absf(yy - y0) < 0.01
	if u <= cola:         # o jato vai junto dos pés
		e["jato"]["topo"] = yy - y0
		e["espuma"]["p"] = Vector2(f.position.x, yy)
		if u == cola:
			e["topo_cola"] = yy - y0
	else:                 # ela solta o jato: a coluna afunda e quebra em gotas por baixo
		e["jato"]["topo"] = minf(0.0, float(e["topo_cola"]) + float(N(f)["gei_afunda"]) * (u - cola))
		e["jato"]["quebra"] = minf(0.8, 0.12 * (u - cola))
		if u == cola + 1:
			e["espuma"]["acaba"] = true
			_fx(f, {"tipo": "espirra", "t": 0, "dur": 22, "p": Vector2(x0, y0 + float(e["topo_cola"])), "n": 10,
				"seed": 80, "papel": true})
	f.mostra("gei_sobe", u)
	if u < int(g["jato"]):
		var a: Array = N(f)["caixa_jato"]
		var b: Array = N(f)["caixa_jato_topo"]
		f.esp_hbs.append([Rect2(x0 + float(a[0]), y0 + float(a[1]), float(a[2]) - float(a[0]), float(a[3]) - float(a[1])), "geiser", "a"])
		f.esp_hbs.append([Rect2(x0 + float(b[0]), yy + float(b[1]), float(b[2]) - float(b[0]), y0 + float(b[3]) - yy - float(b[1])), "geiser", "a"])
	if u >= int(g["sobe"]) - 1:
		f.vy = float(N(f)["gei_sai_vy"])
		_fim(f, true)

## ★ Marretão (SUPER): a marreta incha (aguenta golpe e não para), crava e faz KABUM! na faixa toda.
## Prancha aprovada em 2026-12-17 (marretao_capivara.py): efeitos em papel e giz.
static func _marretao(f: ArenaLutador, e: Dictionary) -> void:
	var m: Dictionary = N(f)["marretao"]
	var t: int = e["t"]
	var prep := int(m["prep"])
	var ativo := int(m["ativo"])
	var y0: float = e["y0"]
	var fc := float(f.face)
	e["armadura"] = t < prep
	e["parede"] = float(N(f)["parede"]) if f.no_chao else 0.0
	if t < prep:
		e["fase"] = "prep"
		f.mostra("mar_prep", t)
		if t == 2:            # SUPER!: a área de fita de obra no chão (atrás dos bichos)
			var a := f.position.x + fc * float(N(f)["mar_zona_x0"])
			var b := f.position.x + fc * (float(N(f)["mar_zona_x0"]) + float(m["alcance"]))
			e["zx0"] = minf(a, b)
			e["zx1"] = maxf(a, b)
			e["zona"] = _fx(f, {"tipo": "zona", "t": 0, "dur": 100000, "x0": e["zx0"], "x1": e["zx1"], "y": y0, "cor": f.num,
				"face": f.face, "papel": true, "atras": true})
		if t == 13:           # NÃO PARA!: treme segurando a marreta gigante (riscos de giz em volta da cabeça dela)
			var tr: Array = N(f)["mar_tremor"]
			_fx(f, {"tipo": "tremor", "t": 0, "dur": 7, "dono": f, "off": Vector2(fc * float(tr[0]), float(tr[1])),
				"papel": true})
		return
	var cab: Array = N(f)["mar_cabeca"]
	var hx := f.position.x + fc * float(cab[0])
	if t < prep + ativo:
		e["fase"] = "ativo"
		var u := t - prep
		f.mostra("mar_ativo", u)
		var x0: float = e["zx0"]
		var x1: float = e["zx1"]
		if u == 1:            # KABUM!: racha onde a marreta crava, lascas de papel, balão
			e["zona"]["acaba"] = true
			e["racha"] = _fx(f, {"tipo": "racha", "t": 0, "dur": 100000, "x": hx, "y": y0, "face": f.face, "papel": true,
				"atras": true})
			_fx(f, {"tipo": "lascas", "t": 0, "dur": 26, "p": Vector2(hx, y0), "seed": 11, "papel": true})
			var bl: Array = N(f)["mar_balao"]
			_fx(f, {"tipo": "balao", "t": 0, "dur": 18, "p": Vector2(f.position.x + fc * float(bl[0]), y0 + float(bl[1])),
				"cor": Data.COLORS[f.num % Data.COLORS.size()], "txt": "KABUM!", "r": 34.0, "face": f.face, "quem": f.num,
				"s": 6})
			if f.arena_ref != null and f.arena_ref.has_method("tremor"):
				f.arena_ref.tremor(14)
		if u >= 1:
			var cx: Array = N(f)["caixa_marretao"]
			f.esp_hbs.append([Rect2(x0, y0 + float(cx[0]), x1 - x0, float(cx[1]) - float(cx[0])), "marretao", "a"])
		return
	e["fase"] = "volta"
	var u := t - prep - ativo
	f.mostra("mar_volta", u)
	if e.has("racha"):
		if u == 14:           # a marreta solta: a racha fica, apagando até o 30
			e["racha"]["x"] = f.position.x + fc * 66.0
		if u == 20:
			e["racha"]["acaba"] = true
	if u == 4 or u == 8:      # presa, sua
		_fx(f, {"tipo": "suor", "t": 0, "dur": 12, "dono": f, "seed": u, "papel": true})
	if u == 14:               # pof!: a marreta desincha e solta
		var pf: Array = N(f)["mar_pof"]
		_fx(f, {"tipo": "pof", "t": 0, "dur": 14, "p": Vector2(f.position.x + fc * float(pf[0]), y0 + float(pf[1])),
			"papel": true})
	if u >= int(m["volta"]) - 1:
		_fim(f)

## Acertou alguém com o kit (kit_anim.py: CenaKit.acerta, depois do acerto comum).
static func acertou(a: ArenaLutador, b: ArenaLutador, g: Dictionary) -> void:
	var e := a.esp
	e["acertou"] = true
	if e["golpe"] == "tchibum":                  # o estouro levanta quem estava em cima da poça
		b.position.y = minf(b.position.y, float(e["y0"]) + float(N(a)["tch_levanta"]))
		b.no_chao = false
	if e["golpe"] == "redemoinho" and g["nome"] == "Redemoinho":
		e["arrasta"][b.num] = true

## Barrinha de quem acertou com o kit: só o 1º acerto de cada especial enche (+10%).
static func barra_ganho(a: ArenaLutador, _g: Dictionary, _padrao: float) -> float:
	if a.esp.get("encheu", false):
		return 0.0
	a.esp["encheu"] = true
	return 0.1
