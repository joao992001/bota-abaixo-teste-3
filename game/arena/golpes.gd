class_name ArenaGolpes
extends RefCounted
## ARENA DE TESTE, etapa 4: os golpes. Porta das regras da simulação dos vídeos aprovados
## (art/src/personagens/animatic.py: Cena.colisoes, choque, acerta; os outros bichos estendem a mesma cena).
## Tudo é decidido com o estado do tick e aplicado junto: dois golpes no mesmo tick trocam.
## Números: data/golpes.json (arremesso, proteção, choque) · data/controller.json (arremesso: sem controle) ·
## data/bichos/<id>.json (golpes, entradas, regras) · linha do tempo: data/arena_teste/golpes_<id>.json.

static var _linhas := {}
static var registro: Array[String] = []     # eventos do combate ("t  texto"): autoteste e F1
static var t := 0                           # tick do combate (sobe no fim de resolve)
static var eventos: Array = []              # [t, "comeca", num, golpe] · [t, "acerta", num_a, num_b, nome, %]: autoteste

static func linhas(bicho: String) -> Dictionary:
	if not _linhas.has(bicho):
		var d: Dictionary = ArenaDados.ler("data/arena_teste/golpes_%s.json" % bicho)
		if absf(ritmo_de(bicho) - 1.0) > 0.001:
			d = _estica(d, ritmo_de(bicho), bicho)
		_linhas[bicho] = d
	return _linhas[bicho]

# ---- ritmo dos golpes (APROVADO 2026-12-17, opção C: golpes 2× mais longos; controller.json → ritmo_golpes): a linha
# do tempo de cada golpe esticada K vezes (1 = como desenhado na bíblia). Cada tick desenhado vira ~K ticks: o passo
# (dx, dy) é dividido, o pulinho (vy) fica só no 1º; o atordoar de quem apanha estica junto, para os combos continuarem.
# O rig mistura as poses desenhadas no meio. Por bicho (por_bicho); --ritmo=K troca todos (teste).
static var ritmo := 0.0                     # > 0: --ritmo=K vale para todos os bichos

static func ritmo_de(bicho: String, golpe := "") -> float:
	var r: Dictionary = Data.ctrl.get("ritmo_golpes", {})
	if golpe != "" and golpe in r.get("fora", {}).get(bicho, []):
		return 1.0                          # este golpe não estica (Marretada: a punição do erro fica ≤ 0,8 s)
	if ritmo > 0.0:
		return ritmo
	return float(r.get("por_bicho", {}).get(bicho, r.get("valor", 1.0)))

static func _estica(d: Dictionary, k: float, bicho := "") -> Dictionary:
	var o: Dictionary = d.duplicate(true)
	for g in o.get("golpes", {}):
		if absf(ritmo_de(bicho, g) - 1.0) < 0.001:
			continue
		var gd: Dictionary = o["golpes"][g]
		gd["ticks"] = _estica_ticks(gd["ticks"], k)
		if gd.has("erro"):
			gd["erro"]["em"] = int(round(float(gd["erro"]["em"]) * k))
			gd["erro"]["ticks"] = _estica_ticks(gd["erro"]["ticks"], k)
		if gd.has("pousa"):                 # Pilão: pousou → o 1º tick da onda (esticado junto)
			gd["pousa"] = {"ate": int(round(float(gd["pousa"]["ate"]) * k)), "vai": int(round(float(gd["pousa"]["vai"]) * k))}
	return o

static func _estica_ticks(ts: Array, k: float) -> Array:
	var out := []
	var ant := -1
	for j in int(round(ts.size() * k)):
		var i := mini(int(float(j) / k), ts.size() - 1)
		var t: Dictionary = (ts[i] as Dictionary).duplicate(true)
		for ch in ["dx", "dy"]:
			if t.has(ch):
				t[ch] = float(t[ch]) / k
		if i == ant:
			t.erase("vy")
		ant = i
		out.append(t)
	return out

static func recarrega() -> void:
	_linhas.clear()

# ---- congelada do acerto por perfil (plano_jogabilidade J1, F6): data/controller.json → hitstop.perfis
static var perfil := ""                     # "" = o de controller.json → hitstop.perfil

static func perfis() -> Dictionary:
	return Data.ctrl.get("hitstop", {}).get("perfis", {})

static func perfil_atual() -> String:
	if perfil == "" or not perfis().has(perfil):
		perfil = String(Data.ctrl.get("hitstop", {}).get("perfil", "atual"))
	return perfil

## F6: o próximo perfil da lista (atual → média → forte → atual). Devolve o nome para o aviso na tela.
static func proximo_perfil() -> String:
	var ks: Array = perfis().keys()
	if ks.is_empty():
		return "sem perfis"
	perfil = String(ks[(ks.find(perfil_atual()) + 1) % ks.size()])
	return String(perfis()[perfil].get("nome", perfil))

## Ticks de congelada de um golpe: o "congela" do próprio golpe (perfil atual) ou a fórmula do perfil.
static func congela_de(g: Dictionary) -> int:
	var p: Dictionary = perfis().get(perfil_atual(), {})
	if p.is_empty() or p.get("do_golpe", false):
		return int(g["congela"])
	var pes: bool = g.get("botao") == "pesado"
	var base := float(p["pesado"] if pes else p["leve"])
	var ref := float(p["dano_ref_pesado"] if pes else p["dano_ref_leve"])
	return clampi(int(round(base + (float(g["dano"]) - ref) * float(p["por_dano"]))), 1, int(p["max"]))

static func registra(txt: String) -> void:
	registro.append("t%4d %s" % [t, txt])
	if OS.get_environment("LOG_GOLPES") != "":          # LOG_GOLPES=1: imprime cada linha (para afinar os roteiros das demos)
		print("G t%4d %s" % [t, txt])
	if registro.size() > 400:
		registro.pop_front()

static func gj() -> Dictionary:
	return Data.golpes

## Caixa do corpo (mundo): 48 × 72 a partir dos pés.
static func corpo(f: ArenaLutador) -> Rect2:
	return Rect2(f.position.x - 24.0, f.position.y - 72.0, 48.0, 72.0)

static func toca(a: Rect2, b: Rect2) -> bool:
	return a.position.x < b.end.x and b.position.x < a.end.x and a.position.y < b.end.y and b.position.y < a.end.y

## Um tick de combate, depois que todos andaram (animatic.py: Cena.colisoes).
static func resolve(lutadores: Array[ArenaLutador]) -> void:
	var caixas := {}
	for f in lutadores:
		caixas[f] = f.caixas_mundo()
	var golpe_de := {}
	for f in lutadores:
		golpe_de[f] = f.golpe
	# 1) choque: as caixas de dois golpes se tocam
	var chocou := {}
	var presos := {}
	for a in lutadores:
		for b in lutadores:
			if a == b or caixas[a].is_empty() or caixas[b].is_empty() or a.ja_acertou_algum(b):
				continue
			if not a.choca or not b.choca:
				continue
			if troca(a, b):                      # D8: leve × leve não choca; cada um leva o golpe do outro (parte 2)
				continue
			var par := "%d-%d" % [mini(a.num, b.num), maxi(a.num, b.num)]
			if chocou.has(par) or not _alguma(caixas[a], caixas[b]):
				continue
			chocou[par] = true
			presos[a] = true
			presos[b] = true
			eventos.append([t, "choque", a.num, b.num])
			choque(a, b)
	# 2) caixa no corpo (cada grupo de caixas acerta cada um uma vez)
	var prot := int(round(float(Data.ctrl["esquiva"]["protecao"]) * 60.0))   # protegido nos primeiros ticks da esquiva
	var acertos := []
	for a in lutadores:
		if presos.has(a) or caixas[a].is_empty():
			continue
		for b in lutadores:
			if a == b:
				continue
			var cb := corpo(b)
			for cx in caixas[a]:
				var r: Rect2 = ate_o_corpo(a, cx[0])
				var grupo: String = cx[2]
				if a.ja_acertou(b, grupo) or not toca(r, cb):
					continue
				a.marca_alvo(b, grupo)
				if b.intangivel():                  # Tchibum: debaixo d'água o golpe passa por cima
					b.texto("não pega!", Color("#2f7a4f"))
					registra("%s passa por cima de %s (debaixo d'água)" % [a.numeros(cx[1]).get("nome", "?"), b.nome_log()])
					break
				if b.esq_t > 0 and b.esq_t > b.esq_dur - prot:
					b.texto("esquivou!", Color("#2f7a4f"))
					registra("%s esquivou de %s" % [b.nome_log(), a.numeros(cx[1]).get("nome", "?")])
					break
				var p := r.intersection(cb).get_center()
				acertos.append([a, b, a.numeros(cx[1]), p])
				break
	# 3) golpes próprios (tatu & cia, kit): cada grupo de caixas acerta cada um uma vez (tatu_anim.py: colisoes)
	for a in lutadores:
		if a.esp.is_empty() or a.esp_hbs.is_empty() or a.congela > 0:
			continue
		for b in lutadores:
			if a == b or b.intangivel():
				continue
			var cb := corpo(b)
			for cx in a.esp_hbs:
				var r: Rect2 = ate_o_corpo(a, cx[0])
				var grupo: String = cx[2]
				if not a.esp["alvos_g"].has(grupo):
					a.esp["alvos_g"][grupo] = {}
				var feitos: Dictionary = a.esp["alvos_g"][grupo]
				if feitos.has(b.num) or not toca(r, cb):
					continue
				feitos[b.num] = true
				if b.esq_t > 0 and b.esq_t > b.esq_dur - prot:
					b.texto("esquivou!", Color("#2f7a4f"))
					break
				acertos.append([a, b, a.numeros(cx[1]), r.intersection(cb).get_center()])
				break
	for ac in acertos:
		acerta(ac[0], ac[1], ac[2], ac[3], 1.0)
	t += 1

## D2: com os corpos se atravessando, o alvo pode estar entre o atacante e a caixa (o passo do golpe passou por ele).
## A caixa vale também desse trecho: vai de volta até o meio do atacante (só em x). Quem está atrás do meio não leva.
## Com os corpos se empurrando (como nos vídeos), ninguém fica nesse trecho e nada muda.
static func ate_o_corpo(a: ArenaLutador, r: Rect2) -> Rect2:
	if not bool(Data.ctrl.get("corpo", {}).get("atravessam", false)):
		return r
	var x := a.position.x
	if r.position.x > x:
		return Rect2(x, r.position.y, r.end.x - x, r.size.y)
	if r.end.x < x:
		return Rect2(r.position.x, r.position.y, x - r.position.x, r.size.y)
	return r

static func _alguma(xa: Array, xb: Array) -> bool:
	for p in xa:
		for q in xb:
			if toca(p[0], q[0]):
				return true
	return false

## D8 (2026-12-16): leve × leve = troca (golpes.json → choque.leve.troca): as caixas não chocam; quem alcança o corpo
## do outro acerta na parte 2 (os dois, se for no mesmo tick). O choque fica no pesado × pesado; pesado × leve atropela.
static func troca(a: ArenaLutador, b: ArenaLutador) -> bool:
	return bool(gj()["choque"]["leve"].get("troca", false)) and a.golpe_num().get("botao", "leve") == "leve" and \
		b.golpe_num().get("botao", "leve") == "leve"

## Choque (animatic.py): leve × pesado → o pesado atropela pela metade; iguais → os dois travam e recuam.
static func choque(a: ArenaLutador, b: ArenaLutador) -> void:
	var pa: String = a.golpe_num().get("botao", "leve")
	var pb: String = b.golpe_num().get("botao", "leve")
	var meio := Vector2((a.position.x + b.position.x) / 2.0, minf(a.position.y, b.position.y) - 40.0)
	var cc: Dictionary = gj()["choque"]
	if pa != pb:
		var forte := a if pa == "pesado" else b
		var fraco := b if pa == "pesado" else a
		forte.marca_alvo(fraco, "a")
		registra("choque %s×%s: %s atropela" % [pa, pb, forte.nome_log()])
		acerta(forte, fraco, forte.golpe_num(), meio, float(cc["misto"]["mult"]))
		return
	var k: Dictionary = cc["leve" if pa == "leve" else "pesado"]
	for f in [a, b]:
		f.congela = int(k["congela"])
		f.para_golpe()
		f.estado = "travado"
		f.travado = int(k["travado"])
		f.vx = -f.face * float(k["recuo"])
		if k.get("paga_recarga", false):
			f.cd_pesado = f.recarga_pesado()
	a.fx_choque(meio, pa == "pesado")
	registra("CHOQUE %s×%s entre %s e %s" % [pa, pb, a.nome_log(), b.nome_log()])

## a acerta b com o golpe g (animatic.py: Cena.acerta). mult = choque misto.
const ESPECIAIS_RIVAIS := ["Tchibum", "Redemoinho", "Redemoinho!", "Gêiser", "Marretão"]

static func acerta(a: ArenaLutador, b: ArenaLutador, g: Dictionary, ponto: Vector2, mult: float) -> void:
	var leve: bool = g["botao"] == "leve" and not g["nome"] in ESPECIAIS_RIVAIS
	var be: Dictionary = b.regras.get("esp", {})
	if not b.esp.is_empty() and b.esp.get("armadura", false) and (leve or be.get("armadura_tudo", false)):
		# ARMADURA (tatu: só o leve; o Bando da ariranha: tudo): leva o dano e não para nem é empurrado
		var dn := float(g["dano"]) * mult
		b.dano += dn
		a.acertou = true
		a.congela = maxi(a.congela, congela_de(g))
		b.congela = maxi(b.congela, 2)
		a.fx_acerto(b, ponto, g, dn, false)
		b.texto(String(be.get("armadura_texto", "ARMADURA!")), Color("#c98a00"))
		registra("%s acerta %s em %s (%d%%) — armadura: não para" % [a.nome_log(), g["nome"], b.nome_log(), int(round(b.dano))])
		eventos.append([t, "acerta", a.num, b.num, String(g["nome"]), snappedf(b.dano, 0.01)])
		a.barra = minf(1.0, a.barra + (0.2 if g["botao"] == "pesado" else 0.1))
		b.barra = minf(1.0, b.barra + float(be.get("armadura_barra_alvo", 0.05)))
		return
	if not b.esp.is_empty():
		b.texto("INTERROMPIDO!", Color("#c98a00"))
		registra("%s: golpe INTERROMPIDO" % b.nome_log())
		b.fim_esp()
	var face_a := a.face
	var cong_a := a.congela
	if g.get("dois_lados", false) and b.position.x != a.position.x:     # pega dos dois lados: lança para longe
		a.face = 1 if b.position.x > a.position.x else -1
	_acerta_comum(a, b, g, ponto, mult)
	a.face = face_a
	var familia: bool = g.get("familia", false)
	if familia:
		a.congela = cong_a                      # quem bate é a família (O Bando): ela não congela
	if not a.esp.is_empty() and a.motor != null:
		a.motor.acertou(a, b, g)
	var ganho := 0.2 if g.get("botao") == "pesado" else 0.1
	if not a.esp.is_empty() and a.motor != null:
		ganho = a.motor.barra_ganho(a, g, ganho)
	elif familia:
		ganho = 0.0
	a.barra = minf(1.0, a.barra + ganho)
	b.barra = minf(1.0, b.barra + 0.05)

## Como quem apanha reage no desenho (ação 6, aprovada em 2026-12-17; só o desenho): preso pelos pés (ângulo alto) =
## "rasteira" (perde o pé), preso = "leve"; lançado para baixo = "amassa" (e quica); lançado = "voa".
static func tipo_apanha(g: Dictionary) -> String:
	var ang := float(g["angulo"])
	if g.get("atordoa") != null:
		return "rasteira" if ang >= 60.0 else "leve"
	return "amassa" if ang < -30.0 else "voa"

static func _acerta_comum(a: ArenaLutador, b: ArenaLutador, g: Dictionary, ponto: Vector2, mult: float) -> void:
	var arr: Dictionary = gj()["arremesso"]
	var pr: Dictionary = gj()["protecao"]
	var ca: Dictionary = Data.ctrl["arremesso"]
	a.acertou = true
	if g.get("paira") != null and not a.no_chao:
		a.paira = int(g["paira"])               # acertar a Roda segura você no ar junto com o alvo
		a.vy = minf(a.vy, 0.0)
	var st := congela_de(g)
	a.congela = maxi(a.congela, st)
	b.congela = maxi(b.congela, st)
	var sem_ctrl := b.preso > 0 or b.semctrl > 0 or b.estado in ["lancado", "preso"]
	b.seq = b.seq + 1 if sem_ctrl else 1
	if b.golpe != "" and b.golpe_num().get("botao") == "pesado" and \
			b.gt <= int(round(float(b.golpe_num().get("prep", 0)) * (ritmo_de(b.bicho, b.golpe) if b.esp.is_empty() else 1.0))):
		b.texto("INTERROMPIDO!", Color("#c98a00"))
		registra("%s: %s INTERROMPIDO" % [b.nome_log(), b.golpe_num().get("nome", "")])
	b.para_golpe()
	b.esq_t = 0
	var dano := float(g["dano"]) * mult
	b.dano += dano
	var v := minf((float(g["forca"]) + b.dano * float(g["forca_por"])) * b.voa_mult(), float(arr["forca_max"])) * mult
	var ang := deg_to_rad(float(g["angulo"]))
	b.vx = a.face * v * cos(ang)
	b.vy = -v * sin(ang)
	var prot := b.seq >= int(pr["garantidos_max"])
	b.preso = 0
	b.semctrl = 0
	var atordoa = g.get("atordoa")
	if atordoa != null:
		b.preso = int(pr["preso_depois"]) if prot else int(round(float(atordoa) * (ritmo_de(a.bicho, a.golpe) if a.esp.is_empty() else 1.0)))
		b.estado = "preso"
	else:
		var sc := minf(float(ca["sem_controle_base"]) + b.dano * float(ca["sem_controle_por"]), float(ca["sem_controle_max"]))
		b.semctrl = int(pr["preso_depois"]) if prot else int(round(sc * 60.0))
		b.estado = "lancado"
		b.lancado = true
		b.rec_t = 30
		b.esq_ar = true                         # ser lançado devolve a esquiva aérea
		b.quica = g["reacao"] == "cravado"
	if prot:
		b.esq_ar = true
	if atordoa != null and b.no_chao and g["reacao"] == "encolhe":
		b.vy = 0.0                              # encolhe no chão: desliza, não sai do chão
	elif b.vy < 0.0 and b.no_chao:
		b.position.y -= 0.5
		b.no_chao = false
	b.face = -a.face
	b.hit_t = b.tick
	b.apanha = tipo_apanha(g)
	b.anima_agora()
	var pesado: bool = g.get("botao") == "pesado"
	a.fx_acerto(b, ponto, g, dano, pesado)
	registra("%s acerta %s em %s (%d%%, seq %d%s; %s)" % [a.nome_log(), g["nome"], b.nome_log(), int(round(b.dano)), b.seq,
		", proteção" if prot else "", ("preso %d t" % b.preso) if b.preso > 0 else ("sem controle %d t" % b.semctrl)])
	eventos.append([t, "acerta", a.num, b.num, String(g["nome"]), snappedf(b.dano, 0.01)])
