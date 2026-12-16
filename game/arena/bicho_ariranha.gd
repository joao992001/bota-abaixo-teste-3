extends RefCounted
## ARIRANHA na arena (etapa 4): a lógica dos golpes portada linha a linha de art/src/personagens/ariranha_anim.py
## (CenaAri: resolve_ari, tenta_, comeca_ari, fim_ari, _ari e o kit _k_berro/_k_zigue/_k_cambalhota/_k_bando).
## Desenhos e caixas de cada tick: data/arena_teste/golpes_ariranha.json (gerado do vídeo por golpes_arena.py ariranha).
## Números: data/bichos/ariranha.json → golpes_arena (cada golpe) e regras_golpe.esp (física do kit e dos golpes).

static func N(f: ArenaLutador) -> Dictionary:
	return f.regras["esp"]

static func linha(f: ArenaLutador, nome: String) -> Dictionary:
	return ArenaGolpes.linhas(f.bicho)["golpes"].get(nome, {})

static func trilha_fim(f: ArenaLutador, nome: String) -> int:
	return ArenaGolpes.linhas(f.bicho)["trilhas"][nome].size() - 1

static func eh_mov(f: ArenaLutador, nome: String) -> bool:
	return f.golpes.get(nome, {}).get("tipo", "") == "mov"

static func _fx(f: ArenaLutador, d: Dictionary) -> Dictionary:
	if f.arena_ref != null and f.arena_ref.has_method("efeito"):
		f.arena_ref.efeito(d)
	return d

# ---------------------------------------------------------------- botões
static func resolve(f: ArenaLutador, botao: String, dir: String) -> String:
	if botao == "leve":
		if f.no_chao:
			if dir == "cima":
				return "alavanca"
			if dir == "baixo":
				return "rabada"
			if f.vx * f.face > f.corrida() * float(f.c["combo"]["corrida_vel"]) and f.esp.is_empty():
				return "torpedo"
			return "beliscao"
		return "prego" if dir == "baixo" else "moinho"
	return "chave_dupla" if f.no_chao else "tesourada"

static func tenta(f: ArenaLutador, botao: String, dir: String) -> bool:
	var e := f.esp
	if f.congela > 0 or f.travado > 0 or f.preso > 0 or f.semctrl > 0 or f.pouso > 0:
		return false
	if botao in ["leve", "pesado"]:
		var nome := resolve(f, botao, dir)
		if not e.is_empty():                       # J2: a janela (regras_golpe.janelas) é do lutador
			var g: Dictionary = f.golpes.get(e["golpe"], {})
			if f.pode_cancelar(botao) and g.get("encadeia", {}).has(nome):
				nome = g["encadeia"][nome]
			elif not f.rajada(botao, nome):         # D9: leve → leve da matriz, mesmo errando
				return false
		elif not f.livre():
			return false
		if f.golpes[nome]["botao"] == "pesado" and int(f.cd["pesado"]) > 0:
			return f.recarregando()          # J3: não gasta o aperto
		comeca(f, nome)
		return true
	if botao == "especial":
		if not f.pode_agir("especial"):
			return false
		var nome: String = {"baixo": "berro", "cima": "cambalhota"}.get(dir, "zigue")
		if int(f.cd[nome]) > 0:
			return f.recarregando()          # J3: não gasta o aperto
		if not f.no_chao:
			if not f.esp_ar:
				return false
			f.esp_ar = false
		f.cd[nome] = int(N(f)["recarga"][nome])
		if f.golpe_atual() != "":           # saindo de um golpe pela janela dele
			f.cancela_golpe()
		comeca(f, nome)
		return true
	if botao == "super":
		if not f.pode_agir("super") or not f.no_chao:
			return false
		if f.barra < 1.0:
			f.texto("barra vazia", Color("#262320"))
			return true
		f.barra = 0.0
		f.texto("SUPER!", Color("#c98a00"))
		if f.golpe_atual() != "":           # saindo de um golpe pela janela dele
			f.cancela_golpe()
		comeca(f, "bando")
		return true
	return false

## J2: o lutador cancela um golpe próprio (pulo, esquiva ou golpe novo, se a janela deixar).
static func cancela(f: ArenaLutador) -> void:
	f.fim_esp()

static func comeca(f: ArenaLutador, nome: String) -> void:
	f.comeca_esp(nome, {"x0": f.position.x, "y0": f.position.y, "zag": false, "corre": [], "faixa": {}})
	var g: Dictionary = f.golpes[nome]
	if eh_mov(f, nome):
		if g["botao"] == "pesado":
			f.cd["pesado"] = int(N(f)["recarga"]["pesado"])
		if not g.get("ar", false) and nome != "torpedo" and g["botao"] == "pesado":
			f.vx = 0.0                                 # J5: o leve no chão não freia seco (o atrito do tick freia)
	if nome == "moinho":
		f.vy = minf(f.vy, 0.0) * float(N(f)["moinho_vy"])     # troca no ar: segura a subida
	if nome == "prego":
		f.paira = 0                                            # o Prego mergulha: acaba a pairada do Moinho

# ---------------------------------------------------------------- um tick do golpe
static func tick(f: ArenaLutador, e: Dictionary) -> void:
	var nome: String = e["golpe"]
	match nome:
		"berro":
			return _berro(f, e)
		"zigue":
			return _zigue(f, e)
		"cambalhota":
			return _cambalhota(f, e)
		"bando":
			return _bando(f, e)
	var n := N(f)
	var g: Dictionary = f.golpes[nome]
	var t: int = e["t"]
	var lin := linha(f, nome)
	if lin.has("erro") and t == int(lin["erro"]["em"]) and not e["acertou"]:
		e["erro"] = true
		ArenaGolpes.registra("%s: errou a %s" % [f.nome_log(), g["nome"]])
	if int(e["pouso_t"]) >= 0:                  # o Prego pousou: termina no chão
		var u: int = t - int(e["pouso_t"])
		f.mostra("prego_pouso", u)
		e["fase"] = "volta"
		if u >= trilha_fim(f, "prego_pouso"):
			f.fim_esp()
		return
	var tks: Array = lin["erro"]["ticks"] if e["erro"] else lin["ticks"]
	if t >= tks.size():
		f.fim_esp()
		return
	var tk: Dictionary = tks[t]
	e["fase"] = tk["f"]
	f._gq = tk["q"]
	f._bola = {}
	# física do golpe
	var g_mult := 1.0
	var prep := int(g["prep"])
	if g.get("ar", false):
		if f.paira > 0:
			f.paira -= 1
			g_mult = 0.0
			f.vy = minf(f.vy, 0.0) * float(n["paira_freio"])
		elif nome == "tesourada" and e["fase"] == "prep":       # freia no ar antes de fechar a tesoura
			f.vy *= float(n["freia_vy"])
			f.vx *= float(n["freia_vx"])
			g_mult = 0.0
		elif nome == "prego":
			if e["fase"] == "prep":
				f.vy = 0.0
				g_mult = 0.0
				f.vx = f.face * float(n["prego_vx"])            # para no ar e já vai para a frente
			elif e["fase"] == "ativo" and t == prep:
				f.vy = float(n["prego_vy"])                     # mergulha na diagonal
				f.vx = f.face * float(n["prego_vx"])
		elif nome == "moinho" and e["fase"] in ["prep", "ativo"]:
			g_mult = float(n["moinho_g"])
	elif nome == "torpedo":
		var u := t - prep
		if e["fase"] == "prep":
			f.vx = f.face * maxf(absf(f.vx), float(n["torpedo_v_prep"]))
		elif e["fase"] == "ativo":
			f.vx = f.face * (float(n["torpedo_v0"]) - float(n["torpedo_freio"]) * u)
		else:
			f.vx -= f.vx / float(n["torpedo_volta_div"])
	else:
		var dc := float(f.c["decel_ground"]) * ArenaLutador.DT
		f.vx += clampf(-f.vx, -dc, dc)
	var estava_ar := not f.no_chao
	f.fisica(g_mult)
	if estava_ar and f.no_chao:
		if nome == "prego":
			e["pouso_t"] = t
			f.vx = 0.0
			f.mostra("prego_pouso", 0)
			return
		f.fim_esp()
		f.pouso = int(f.golpes[nome].get("trava_pouso", f.trava_pouso("golpe_ar")))   # D7
		return
	var dx := float(tk["dx"])
	if dx != 0.0:
		f.position.x += f.face * f.passo_livre(dx)
	for r in tk["hb"]:
		f.esp_hbs.append([f.ret_mundo(r), String(r[4]), String(r[5])])

# ---------------------------------------------------------------- o kit
## ▼ Berro: a onda empurra quem está perto, dos dois lados; no ar, a onda segura a queda.
static func _berro(f: ArenaLutador, e: Dictionary) -> void:
	var g: Dictionary = f.golpes["berro"]
	var t: int = e["t"]
	var prep := int(g["prep"])
	var ativo := int(g["ativo"])
	if t >= prep + ativo + int(g["volta"]):
		f.fim_esp()
		return
	e["fase"] = "prep" if t < prep else ("ativo" if t < prep + ativo else "volta")
	f.mostra("berro", t)
	if not f.no_chao and t < prep + ativo:
		f.vy = 0.0
	else:
		f.fisica()
	if e["fase"] == "ativo":
		for r in N(f)["caixa_berro"]:
			f.esp_hbs.append([f.ret_mundo(r), "berro", "a"])
		if t == prep:
			_fx(f, {"tipo": "berro", "p": f.position + Vector2(f.face * 14.0, -66.0), "t": 0, "dur": 16, "face": f.face, "lado": false})

## ► Zigue-zague: atravessa, derrapa e vira, volta; a ida prende, a volta lança. No ar vai e volta reto.
static func _zigue(f: ArenaLutador, e: Dictionary) -> void:
	var n := N(f)
	var t: int = e["t"]
	var ida0 := int(f.golpes["zigue"]["prep"])
	var vira0 := ida0 + int(f.golpes["zigue"]["ativo"])
	var volta0 := vira0 + int(n["zig_vira_t"])
	var fim0 := volta0 + int(f.golpes["zague"]["ativo"])
	var fim := fim0 + int(f.golpes["zague"]["volta"])
	e["atravessa"] = ida0 <= t and t < fim0
	if t >= fim:
		f.fim_esp()
		return
	var vel := float(n["zig_vel"])
	if t < ida0:
		e["fase"] = "prep"
		f.mostra("zig_prep", t)
	elif t < vira0:
		e["fase"] = "ativo"
		f.position.x += f.face * vel
		f.mostra("zig_dash", 0)
		f.esp_hbs.append([f.ret_mundo(n["caixa_zigue"]), "zigue", "ida"])
	elif t < volta0:
		e["fase"] = "ativo"
		if t == vira0:
			f.face = -f.face                      # derrapa e vira
		f.mostra("zig_vira", 0)
	elif t < fim0:
		e["fase"] = "ativo"
		f.position.x += f.face * vel
		f.mostra("zig_dash_zag" if e["zag"] else "zig_dash", 0)
		f.esp_hbs.append([f.ret_mundo(n["caixa_zigue"]), "zague", "volta"])
	else:
		e["fase"] = "volta"
		f.mostra("zig_fim", t - fim0)
	if not f.no_chao:
		f.vy = 0.0

## ▲ Cambalhota dupla: 2 cambalhotas sobem ~3 blocos; a 1ª prende e leva junto, a 2ª lança.
static func _cambalhota(f: ArenaLutador, e: Dictionary) -> void:
	var n := N(f)
	var t: int = e["t"]
	var prep := int(f.golpes["cambalhota"]["prep"])
	if t < prep:
		e["fase"] = "prep"
		f.mostra("camb_prep", t)
		return
	var u := t - prep
	var giro := int(n["camb_giro"])
	e["fase"] = "ativo"
	if u == 0:
		e["y0"] = f.position.y
	var yy: float = float(e["y0"]) - float(n["camb_alt"]) * (1.0 - pow(1.0 - minf(1.0, (u + 1) / (2.0 * giro)), 2.0))
	f.vy = (yy - f.position.y) * 60.0
	f.position.y = yy
	f.no_chao = absf(yy - float(e["y0"])) < 0.01
	f.vx = f.face * float(n["camb_vx"])
	f.position.x += f.vx * ArenaLutador.DT
	f.mostra("camb_giro", u % giro)
	var volta := u / giro
	if f.arena_ref != null:                    # a 1ª cambalhota prende e leva junto para cima
		for o in f.arena_ref.lutadores:
			var ar = e["arrasta"].get(o.num)
			if ar != null and volta == 0 and o.preso > 0:
				o.position = Vector2(f.position.x + f.face * float(ar[0]), minf(0.0, f.position.y + float(ar[1])))
				o.vy = f.vy
				o.no_chao = o.position.y >= -0.01
	f.esp_hbs.append([f.ret_mundo(n["caixa_camb"]), "cambalhota" if volta == 0 else "cambalhota2", str(volta)])
	if u >= 2 * giro - 1:
		f.vy = float(n["camb_sai_vy"])
		f.fim_esp()

## ★ O Bando (SUPER): a família atravessa a faixa correndo (2 filhotes e a mãe); no preparo ela aguenta e não para.
static func _bando(f: ArenaLutador, e: Dictionary) -> void:
	var n := N(f)
	var g: Dictionary = f.golpes["bando"]
	var t: int = e["t"]
	var prep := int(g["prep"])
	var ativo := int(g["ativo"])
	var corre: Array = e["corre"]
	e["armadura"] = t < prep
	var viva := false
	for c in corre:
		viva = viva or c["viva"]
	if t >= prep + ativo + int(g["volta"]) and not viva:
		f.fim_esp()
		return
	if t == 2:
		e["faixa"] = _fx(f, {"tipo": "faixa", "t": 0, "dur": 100000, "y": float(e["y0"]),
			"x0": float(e["x0"]) + f.face * float(n["bando_faixa_x0"]), "x1": float(e["x0"]) + f.face * float(n["bando_faixa"]), "face": f.face})
	if t < prep:
		e["fase"] = "prep"
		f.mostra("bando_prep", t)
		if t == 4 or t == 12:
			_fx(f, {"tipo": "berro", "p": f.position + Vector2(f.face * 14.0, -66.0), "t": 0, "dur": 16, "face": f.face, "lado": true})
	elif t < prep + ativo:
		e["fase"] = "ativo"
		f.mostra("bando_torce", t - prep)
	else:
		e["fase"] = "volta"
		f.mostra("bando_fim", t - prep - ativo)
		var fx: Dictionary = e["faixa"]
		if not fx.is_empty() and not fx.has("acaba"):
			fx["acaba"] = true
	var u := t - prep
	var lista: Array = n["bando"]
	if u >= 0 and u % int(n["bando_cada"]) == 0 and corre.size() < lista.size():
		var x0 := f.position.x - f.face * float(n["bando_sai"])
		corre.append({"t0": t, "x0": x0, "x": x0, "face": f.face, "k": float(lista[corre.size()][0]),
			"g": String(lista[corre.size()][1]), "i": corre.size(), "viva": true, "fim": -1})
	var cx: Array = n["caixa_familia"]
	for c in corre:
		if not c["viva"]:
			continue
		c["x"] = float(c["x0"]) + int(c["face"]) * float(n["bando_vel"]) * (t - int(c["t0"]))
		var lado: float = (float(c["x"]) - float(e["x0"])) * int(c["face"])
		if lado > float(n["bando_faixa"]) + float(n["bando_passa"]):
			c["viva"] = false
			c["fim"] = t
			continue
		if lado > float(n["bando_lado"]):
			var k: float = c["k"]
			var x: float = c["x"]
			var y0: float = e["y0"]
			f.esp_hbs.append([Rect2(x + float(cx[0]) * k, y0 + float(cx[1]) * k, (float(cx[2]) - float(cx[0])) * k,
				float(cx[3]) - float(cx[1]) * k), String(c["g"]), "r%d" % int(c["i"])])

## Acertou alguém com um golpe próprio (ariranha_anim.py: CenaAri.acerta, depois do acerto comum).
static func acertou(a: ArenaLutador, b: ArenaLutador, g: Dictionary) -> void:
	a.esp["acertou"] = true
	if g["nome"] == "Zague":
		a.esp["zag"] = true
	if a.esp["golpe"] == "cambalhota" and g["botao"] == "leve":
		var ar: Array = N(a)["camb_arrasta"]
		a.esp["arrasta"][b.num] = [maxf(float(ar[0]), (b.position.x - a.position.x) * a.face), float(ar[1])]

## Barrinha de quem acertou com um golpe próprio (o vídeo: +20% pesado, +10% leve; a família do Bando não enche)
static func barra_ganho(_a: ArenaLutador, g: Dictionary, padrao: float) -> float:
	return 0.0 if g.get("familia", false) else padrao
