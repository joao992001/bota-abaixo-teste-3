extends RefCounted
## TATU-BOLA na arena (etapa 4): a lógica dos golpes portada linha a linha de art/src/personagens/tatu_anim.py
## (CenaTatu: resolve_tat, tenta_, comeca_tat, fim_tat, _tat, _m_bate e o kit _k_bola/_k_boliche/_k_foguete/_k_terremoto).
## Desenhos e caixas de cada tick: data/arena_teste/golpes_tatu.json (gerado do vídeo por golpes_arena.py tatu).
## Números: data/bichos/tatu.json → golpes_arena (cada golpe) e regras_golpe.esp (física do kit e dos golpes).

static func N(f: ArenaLutador) -> Dictionary:
	return f.regras["esp"]

static func linha(f: ArenaLutador, nome: String) -> Dictionary:
	return ArenaGolpes.linhas(f.bicho)["golpes"].get(nome, {})

static func trilha_fim(f: ArenaLutador, nome: String) -> int:
	return ArenaGolpes.linhas(f.bicho)["trilhas"][nome].size() - 1

static func eh_mov(f: ArenaLutador, nome: String) -> bool:
	return f.golpes.get(nome, {}).get("tipo", "") == "mov"

# ---------------------------------------------------------------- botões
static func resolve(f: ArenaLutador, botao: String, dir: String) -> String:
	if botao == "leve":
		if f.no_chao:
			if dir == "cima":
				return "fura_teto"
			if dir == "baixo":
				return "tremor"
			if f.vx * f.face > f.corrida() * float(f.c["combo"]["corrida_vel"]) and f.esp.is_empty():
				return "trombada"
			return "estocada"
		return "galochada" if dir == "baixo" else "rodada"
	return "britadeira" if f.no_chao else "bate_estaca"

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
		var nome: String = {"baixo": "bola", "cima": "foguete"}.get(dir, "boliche")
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
		comeca(f, "terremoto")
		return true
	return false

## J2: o lutador cancela um golpe próprio (pulo, esquiva ou golpe novo, se a janela deixar).
static func cancela(f: ArenaLutador) -> void:
	f.fim_esp()

static func comeca(f: ArenaLutador, nome: String) -> void:
	f.comeca_esp(nome)
	var g: Dictionary = f.golpes[nome]
	if eh_mov(f, nome):
		if g["botao"] == "pesado":
			f.cd["pesado"] = int(N(f)["recarga"]["pesado"])
		if not g.get("ar", false) and nome != "trombada" and g["botao"] == "pesado":
			f.vx = 0.0                                 # J5: o leve no chão não freia seco (o atrito do tick freia)
	if nome == "rodada":
		f.vy = minf(f.vy, 0.0) * float(N(f)["rodada_vy"])
	if nome in ["galochada", "bate_estaca"]:
		f.paira = 0

# ---------------------------------------------------------------- um tick do golpe
static func tick(f: ArenaLutador, e: Dictionary) -> void:
	var nome: String = e["golpe"]
	match nome:
		"bola":
			return _bola(f, e)
		"boliche":
			return _boliche(f, e)
		"foguete":
			return _foguete(f, e)
		"terremoto":
			return _terremoto(f, e)
		"bate_estaca":
			return _bate(f, e)
	var n := N(f)
	var g: Dictionary = f.golpes[nome]
	var t: int = e["t"]
	var lin := linha(f, nome)
	if lin.has("erro") and t == int(lin["erro"]["em"]) and not e["acertou"]:
		e["erro"] = true
		ArenaGolpes.registra("%s: errou a %s" % [f.nome_log(), g["nome"]])
	if int(e["pouso_t"]) >= 0:                  # a Galochada pousou: termina no chão
		var u: int = t - int(e["pouso_t"])
		f.mostra("galo_pouso", u)
		e["fase"] = "volta"
		if u >= trilha_fim(f, "galo_pouso"):
			f.fim_esp()
		return
	var tks: Array = lin["erro"]["ticks"] if e["erro"] else lin["ticks"]
	if t >= tks.size():
		f.fim_esp()
		return
	var tk: Dictionary = tks[t]
	e["fase"] = tk["f"]
	e["armadura"] = (g.get("armadura_prep", false) and e["fase"] == "prep") or (nome == "trombada" and e["fase"] == "ativo")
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
		elif nome == "galochada":
			if e["fase"] == "prep":
				f.vy = 0.0
				g_mult = 0.0
				f.vx = f.face * float(n["galochada_vx"])        # para no ar e se ajeita
			elif e["fase"] == "ativo" and t == prep:
				f.vy = float(n["galochada_vy"])                 # desce de galocha
				f.vx = f.face * float(n["galochada_vx"])
		elif nome == "rodada" and e["fase"] in ["prep", "ativo"]:
			g_mult = float(n["rodada_g"])
	elif nome == "trombada":
		var u := t - prep
		if e["fase"] == "prep":
			f.vx = f.face * maxf(absf(f.vx), f.corrida())
		elif e["fase"] == "ativo":
			f.vx = f.face * (float(n["trombada_v0"]) - float(n["trombada_freio"]) * u)
		else:
			f.vx -= f.vx / float(n["trombada_volta_div"])
	else:
		var dc := float(f.c["decel_ground"]) * ArenaLutador.DT
		f.vx += clampf(-f.vx, -dc, dc)
	var estava_ar := not f.no_chao
	f.fisica(g_mult)
	if estava_ar and f.no_chao:
		if nome == "galochada":
			e["pouso_t"] = t
			f.vx = 0.0
			f.mostra("galo_pouso", 0)
			return
		f.fim_esp()
		f.pouso = int(f.golpes[nome].get("trava_pouso", f.trava_pouso("golpe_ar")))   # D7
		return
	var dx := float(tk["dx"])
	if dx != 0.0:
		f.position.x += f.face * f.passo_livre(dx)
	for r in tk["hb"]:
		f.esp_hbs.append([f.ret_mundo(r), String(r[4]), String(r[5])])

# ---- Bate-estaca: para no ar, despenca de britadeira para baixo, a onda no pouso
static func _bate(f: ArenaLutador, e: Dictionary) -> void:
	var n := N(f)
	var g: Dictionary = f.golpes["bate_estaca"]
	var t: int = e["t"]
	var prep := int(g["prep"])
	if int(e["pouso_t"]) < 0:
		if t < prep:
			e["fase"] = "prep"
			f.mostra("bate_prep", t)
			f.vy = 0.0
			f.vx *= float(n["bate_freio_prep"])
			return
		e["fase"] = "ativo"
		f.vy = float(n["queda_vel"])
		f.vx = 0.0
		f.fisica(0.0, float(n["queda_vel"]))
		f.mostra("bate_prep", prep)
		if not f.no_chao:
			for r in n["caixa_bate"]:
				f.esp_hbs.append([f.ret_mundo(r), "bate_estaca", "cai"])
			return
		e["pouso_t"] = t
		e["erro"] = not e["acertou"]
		if e["erro"]:
			ArenaGolpes.registra("%s: errou o Bate-estaca" % f.nome_log())
		if f.arena_ref != null and f.arena_ref.has_method("fx_onda"):
			f.arena_ref.fx_onda(f)
	var u: int = t - int(e["pouso_t"])
	var tr := "bate_pouso_erro" if e["erro"] else "bate_pouso"
	e["fase"] = "volta"
	f.mostra(tr, u)
	if u < 3:                                    # a onda: 1 bloco para cada lado, quem já levou a queda não leva
		f.esp_hbs.append([f.ret_mundo(n["onda_bate"]), "bate_onda", "onda"])
		_onda_sem_cai(e)
	if u >= trilha_fim(f, tr):
		f.fim_esp()

static func _onda_sem_cai(e: Dictionary) -> void:
	if not e["alvos_g"].has("onda"):
		e["alvos_g"]["onda"] = {}
	e["alvos_g"]["onda"].merge(e["alvos_g"].get("cai", {}), true)

# ---------------------------------------------------------------- o kit
static func _bola(f: ArenaLutador, e: Dictionary) -> void:
	var n := N(f)
	var g: Dictionary = f.golpes["bola"]
	var t: int = e["t"]
	var prep: int = 4 if e["no_ar"] else int(g["prep"])
	e["armadura"] = false
	if int(e["pouso_t"]) < 0:
		if t < prep:
			e["fase"] = "prep"
			if t == 0:
				f.vy = 0.0 if e["no_ar"] else float(n["bola_pulo"])      # pula curto e enrola
			f.mostra("bola_prep%d" % prep, t)
			f.fisica(0.0 if e["no_ar"] else 1.0)
			if f.no_chao:
				f.position.y -= 1.0
				f.no_chao = false
			return
		e["fase"] = "ativo"
		f.vy = float(n["queda_vel"])
		f.vx = 0.0
		f.fisica(0.0, float(n["queda_vel"]))
		f.mostra_bola(-60.0 + (t - prep) * 22.0)
		if not f.no_chao:
			f.esp_hbs.append([f.ret_mundo(n["caixa_bola"]), "bola", "cai"])
			return
		e["pouso_t"] = t
		if f.arena_ref != null and f.arena_ref.has_method("fx_onda"):
			f.arena_ref.fx_onda(f)
	var u: int = t - int(e["pouso_t"])
	e["fase"] = "volta"
	if u < 3:
		f.esp_hbs.append([f.ret_mundo(n["onda_bola"]), "bola_onda", "onda"])
		_onda_sem_cai(e)
	if u < 5:
		f.mostra_bola(-60.0 + (t - prep) * 22.0, 1.1 - 0.02 * u, 0.86 + 0.03 * u)
	else:
		f.mostra("desenrola", u - 5)
	if u >= 5 + trilha_fim(f, "desenrola"):
		f.fim_esp()

static func _boliche(f: ArenaLutador, e: Dictionary) -> void:
	var n := N(f)
	var g: Dictionary = f.golpes["boliche"]
	var t: int = e["t"]
	var rola0 := int(g["prep"])
	var fim0 := rola0 + int(g["ativo"])
	e["atravessa"] = rola0 <= t and t < fim0
	e["armadura"] = rola0 <= t and t < fim0
	if t >= fim0 + trilha_fim(f, "desenrola"):
		f.fim_esp()
		return
	if t < rola0:
		e["fase"] = "prep"
		f.mostra("boliche_prep", t)
	elif t < fim0:
		e["fase"] = "ativo"
		var u := t - rola0
		f.position.x += f.face * float(n["boliche_vel"])
		f.mostra_bola(40.0 + u * 38.0)
		f.esp_hbs.append([f.ret_mundo(n["caixa_boliche"]), "boliche", "rola"])
	else:
		e["fase"] = "volta"
		f.mostra("desenrola", t - fim0)
	f.fisica(1.0 if not f.no_chao else 0.0)

static func _foguete(f: ArenaLutador, e: Dictionary) -> void:
	var n := N(f)
	var g: Dictionary = f.golpes["foguete"]
	var t: int = e["t"]
	if t < int(g["prep"]):
		e["fase"] = "prep"
		f.mostra("fog_prep", t)
		e["y0"] = f.position.y
		return
	var u := t - int(g["prep"])
	e["fase"] = "ativo"
	var cada := int(n["fog_quique_ticks"])
	var q := u / cada
	var v := u % cada
	var alt: Array = n["fog_alt"]
	if q >= alt.size() - 1:
		f.vy = float(n["fog_sai_vy"])
		f.fim_esp()
		f.esp_ar = false
		return
	var a := float(alt[q])
	var b := float(alt[q + 1])
	var k := 1.0 - pow(1.0 - v / float(cada - 1), 2.0)      # cada quique: sobe rápido e freia
	var yy: float = float(e["y0"]) + a + (b - a) * k
	f.vy = (yy - f.position.y) * 60.0
	f.position.y = yy
	f.no_chao = absf(yy - float(e["y0"])) < 0.01
	f.vx = f.face * float(n["fog_vx"])
	f.position.x += f.vx * ArenaLutador.DT
	f.mostra("fog_quique", v)
	if f.arena_ref != null:                    # os 2 primeiros prendem e levam junto para cima
		for o in f.arena_ref.lutadores:
			var ar = e["arrasta"].get(o.num)
			if ar != null and q < 2 and o.preso > 0:
				o.position = Vector2(f.position.x + f.face * float(ar[0]), minf(0.0, f.position.y + float(ar[1])))
				o.vy = f.vy
				o.no_chao = o.position.y >= -0.01
	if v < 4:
		var gk := "foguete3" if q == 2 else "foguete"
		f.esp_hbs.append([f.ret_mundo(n["caixa_foguete"]), gk, "q%d" % q])

static func _terremoto(f: ArenaLutador, e: Dictionary) -> void:
	var n := N(f)
	var g: Dictionary = f.golpes["terremoto"]
	var t: int = e["t"]
	var prep := int(g["prep"])
	var ativo := int(g["ativo"])
	e["armadura"] = t < prep
	if t >= prep + ativo + int(g["volta"]):
		f.fim_esp()
		return
	if t < prep:
		e["fase"] = "prep"
		f.mostra("ter_prep", t)
		return
	var u := t - prep
	if u < ativo:
		e["fase"] = "ativo"
		var cada := int(n["onda_cada"])
		var i := u / cada
		var v := u % cada
		f.mostra("ter_bate", v)
		if v == 0 and i < 3 and f.arena_ref != null and f.arena_ref.has_method("fx_onda"):
			f.arena_ref.fx_onda(f)
		if v < 2 and i < 3:
			var gk := "terremoto3" if i == 2 else "terremoto"
			var lg := float(n["terremoto_largura"])
			f.esp_hbs.append([Rect2(f.position.x - lg, f.position.y - 14.0, 2.0 * lg, 16.0), gk, "o%d" % i])
			var gr := "o%d" % i
			if not e["alvos_g"].has(gr):
				e["alvos_g"][gr] = {}
			e["alvos_g"][gr][f.num] = true
	else:
		e["fase"] = "volta"
		f.mostra("ter_fim", u - ativo)

## Acertou alguém com um golpe próprio (tatu_anim.py: CenaTatu.acerta, depois do acerto comum).
static func acertou(a: ArenaLutador, b: ArenaLutador, g: Dictionary) -> void:
	a.esp["acertou"] = true
	if a.esp["golpe"] == "foguete" and g["nome"] == "Britadeira-foguete":
		a.esp["arrasta"][b.num] = [maxf(60.0, (b.position.x - a.position.x) * a.face), -8.0]
	if a.esp["golpe"] in ["terremoto", "bola", "bate_estaca"]:
		a.congela = mini(a.congela, 3)

## Barrinha de quem acertou com um golpe próprio (o vídeo: +20% pesado, +10% leve)
static func barra_ganho(_a: ArenaLutador, _g: Dictionary, padrao: float) -> float:
	return padrao
