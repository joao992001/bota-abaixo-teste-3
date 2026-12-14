extends Node
## Combate novo (C3): resolve os golpes no FIM de cada tick, depois que todos os robôs andaram (prioridade de física
## maior que a dos robôs). Tudo é decidido com o estado do tick e aplicado junto: dois golpes no mesmo tick trocam.
## Regras = simulação provada na C2 (art/src/personagens/animatic.py, Cena.colisoes/choque/acerta) + o que o jogo já
## fazia no acerto (Amassômetro, dano na tela, som, vibração, bomba da Batata, cenário que quebra).
## Números: data/golpes.json · hitbox por tick: data/golpes_quadros.json (gerado pela coreografia).

var main: Node
var t := 0                    # ticks de combate desde o começo (registro)
var registro: Array = []      # últimos eventos ("t  texto"): testes e Laboratório
var ultimo_acerto := {}       # pid do atingido -> {"golpe", "seq", "pct", "t"} (contador de combo do Laboratório)
var acertos: Array = []       # [{t, a, b, golpe}] dos últimos acertos (testes)

func setup(m: Node) -> void:
	main = m
	process_physics_priority = 100   # depois dos robôs

func registra(txt: String) -> void:
	registro.append("t%5d %s" % [t, txt])
	if registro.size() > 200:
		registro.pop_front()

func _physics_process(_dt: float) -> void:
	if main == null or not main.combate_v2 or main.paused or main.slow_skip or main.state != main.S.RUN:
		return
	t += 1
	resolve()

## Retângulos (mundo) que a marreta de r ocupa neste tick; vazio fora do ativo ou congelado.
func caixas(r) -> Array:
	var out := []
	if r.golpe == "" or r.congela > 0 or r.gt <= 0:
		return out
	var d: Dictionary = r.g_dados()
	var cx: Array = d["caixas"]
	var i: int = r.gt - 1
	if i >= cx.size():
		return out
	var k: float = r.size_k
	for q in cx[i]:
		var x0: float = q[0] * k
		var x1: float = q[2] * k
		var a: float = r.position.x + (x0 if r.facing > 0 else -x1)
		out.append(Rect2(a, r.position.y + q[1] * k, (x1 - x0), (q[3] - q[1]) * k))
	return out

func _vivos() -> Array:
	return main.robots.filter(func(r): return r.alive and r.active and not r.finished)

func resolve() -> void:
	var rs := _vivos()
	var cx := {}
	var golpe_de := {}
	for r in rs:
		cx[r] = caixas(r)
		golpe_de[r] = r.golpe
	# 1) choque de marretas: os hitboxes ativos de dois se tocam
	var chocou := {}
	for a in rs:
		for b in rs:
			if a == b or cx[a].is_empty() or cx[b].is_empty() or b.pid in a.g_alvos:
				continue
			var par := "%d-%d" % [mini(a.pid, b.pid), maxi(a.pid, b.pid)]
			if chocou.has(par) or not _toca_alguma(cx[a], cx[b]):
				continue
			chocou[par] = true
			choque(a, b)
	var no_choque := {}
	for par in chocou:
		for p in String(par).split("-"):
			no_choque[int(p)] = true
	# 2) marreta no corpo
	var pend := []
	for a in rs:
		if no_choque.has(a.pid) or cx[a].is_empty():
			continue
		for b in rs:
			if a == b or b.pid in a.g_alvos:
				continue
			var corpo: Rect2 = b.rect()
			var hit = null
			for q in cx[a]:
				if q.intersects(corpo):
					hit = q
					break
			if hit == null:
				continue
			a.g_alvos.append(b.pid)
			if b.invuln > 0.0 or b.god:
				continue
			if b.guard_t > 0.0:   # esquiva na janela de proteção
				b._dodged()
				registra("P%d esquivou de %s" % [b.pid + 1, a.g_cfg()["nome"]])
				continue
			pend.append([a, b, _efetivo(a, golpe_de[a]), hit.intersection(corpo).get_center()])
	for ac in pend:
		acerta(ac[0], ac[1], ac[2], ac[3], 1.0)
	# 3) cenário: no fim do ativo, a área por onde a marreta passou bate em alavanca, caixote, chão (só o pesado
	#    quebra, e só se não pegou robô). O Pilão quebra o bloco onde pousa (pilao_pousou).
	for a in rs:
		if cx[a].is_empty() or a.g_struct or a.golpe == "" or a.golpe == "pilao":
			continue
		for q in cx[a]:
			a.g_area = q if not a.g_area.has_area() else a.g_area.merge(q)
		if a.gt - 1 >= a.g_ultimo_ativo():
			a.g_struct = true
			main.demo.attack_struct(a, a.g_area, a.g_cfg()["botao"] == "pesado", a.g_acertou)

func _toca_alguma(xa: Array, xb: Array) -> bool:
	for p in xa:
		for q in xb:
			if p.intersects(q):
				return true
	return false

## O Pilão depois do pouso acerta com os números da ONDA (dano menor, levanta).
func _efetivo(a, nome: String) -> Dictionary:
	var g: Dictionary = Data.golpes["golpes"][nome]
	if nome == "pilao" and a.gt - 1 >= int(g["prep"]) + int(Data.quadros["pilao_queda"]):
		var o: Dictionary = g["onda"]
		var e := g.duplicate()
		e["nome"] = "Pilão (onda)"
		for k in ["dano", "angulo", "forca", "forca_por", "reacao"]:
			e[k] = o[k]
		e["atordoa"] = null
		e["congela"] = 3
		return e
	return g

func choque(a, b) -> void:
	var pa: String = a.g_cfg()["botao"]
	var pb: String = b.g_cfg()["botao"]
	var meio := Vector2((a.position.x + b.position.x) / 2.0, minf(a.position.y, b.position.y) - 40.0)
	var cc: Dictionary = Data.golpes["choque"]
	if pa != pb:   # pesado × leve: o pesado atropela (metade do dano e do arremesso)
		var forte = a if pa == "pesado" else b
		var fraco = b if pa == "pesado" else a
		forte.g_alvos.append(fraco.pid)
		registra("choque %s×%s: P%d atropela" % [pa, pb, forte.pid + 1])
		acerta(forte, fraco, forte.g_cfg(), meio, float(cc["misto"]["mult"]))
		forte.congela = maxi(forte.congela, int(cc["misto"]["congela"]))
		return
	var k: Dictionary = cc["leve" if pa == "leve" else "pesado"]
	for r in [a, b]:
		r.congela = int(k["congela"])
		r.golpe = ""
		r.gt = 0
		r.g_buf = {}
		r.travado = int(k["travado"])
		r.own_vx = -r.facing * float(k["recuo"])
		r.stun_t = maxf(r.stun_t, r.travado / 60.0)
		if k.get("paga_recarga", false):
			r.heavy_cd = float(Data.golpes["golpes"]["marretada"]["recarga"]) / 60.0
		PlayerInput.vibrate(r.pid, 0.5, 0.2, 0.1)
	main.spark(meio, 14 if pa == "leve" else 24)
	main.float_text(meio + Vector2(0, -60), "CLANG!", Color("#b3261e"))
	main.shake(4.0 if pa == "leve" else 10.0)
	Audio.play("ba_marreta_pesada" if pa == "pesado" else "ba_marreta_rapida", 1.25)
	registra("CHOQUE %s×%s entre P%d e P%d" % [pa, pb, a.pid + 1, b.pid + 1])

## a acerta b com o golpe g (mult = choque misto).
func acerta(a, b, g: Dictionary, ponto: Vector2, mult: float) -> void:
	var ar: Dictionary = Data.golpes["arremesso"]
	var pr: Dictionary = Data.golpes["protecao"]
	a.g_acertou = true
	if g.get("paira", null) != null and not a.is_on_floor():
		a.paira = int(g["paira"])   # acertar a Roda segura você no ar junto com o alvo
		a.velocity.y = minf(a.velocity.y, 0.0)
	var st := int(g["congela"])
	a.congela = maxi(a.congela, st)
	b.congela = maxi(b.congela, st)
	var sem_ctrl: bool = b.preso > 0 or b.semctrl > 0 or b.lancado
	b.seq = b.seq + 1 if sem_ctrl else 1
	var combo_pct: float = float(ultimo_acerto.get(b.pid, {}).get("combo_pct", 0.0)) if sem_ctrl else 0.0
	if b.golpe in ["marretada", "emenda"] and b.gt <= int(b.g_cfg()["prep"]):
		b._cancel_heavy()
		main.float_text(b.position + Vector2(0, -140), "INTERROMPIDO!", Color("#f2c84b"))
		registra("P%d: %s INTERROMPIDO" % [b.pid + 1, b.g_cfg()["nome"]])
	b.golpe = ""
	b.gt = 0
	b.g_buf = {}
	b.dodge_t = 0.0
	b.hanging = false
	b.var_jump = 0.0
	# Amassômetro e força (no ângulo do golpe)
	var dano := float(g["dano"]) * mult
	b.dmg += dano
	var v := minf(float(g["forca"]) + b.dmg * float(g["forca_por"]), float(ar["forca_max"])) * mult
	v *= b.spell_push * a.spell_hit
	if b.frozen_t > 0.0 and main.demo.spells != null:
		v *= float(main.demo.cfg["spells"]["A03"]["quebra_mult"])
		main.demo.spells.shatter(b)
	if main.demo.rule() == "fuga":
		v *= 0.65   # na Fuga o empurrão atrapalha, mas não decide sozinho
	var ang := deg_to_rad(float(g["angulo"]))
	b.own_vx = a.facing * v * cos(ang)
	b.velocity.y = -v * sin(ang)
	var prot: bool = b.seq >= int(pr["garantidos_max"])
	b.preso = 0
	b.semctrl = 0
	var atordoa = g.get("atordoa", null)
	if atordoa != null:
		b.preso = int(pr["preso_depois"]) if prot else int(atordoa)
	else:
		var ac: Dictionary = b.c["arremesso"]
		var sc := minf(float(ac["sem_controle_base"]) + b.dmg * float(ac["sem_controle_por"]), float(ac["sem_controle_max"]))
		b.semctrl = int(pr["preso_depois"]) if prot else roundi(sc * 60.0)
		b.lancado = true
		b.recover_len = float(ac["retorno_s"])
		b.recover_t = b.recover_len
		b.air_dodge = 1          # ser lançado devolve a esquiva aérea
		b.quica = g["reacao"] == "cravado"
	if prot:
		b.air_dodge = 1
	if atordoa != null and b.is_on_floor() and g["reacao"] == "encolhe":
		b.velocity.y = 0.0       # encolhe no chão: desliza, não sai do chão
	b.facing = -a.facing
	b.stun_t = maxf(b.stun_t, float(maxi(b.preso, b.semctrl)) / 60.0)
	# o que o jogo já fazia no acerto
	b.last_hit = 0.0
	b.last_cause = String(g["nome"]).to_lower()
	b.last_attacker = a.pid
	var pesado: bool = g["botao"] == "pesado"
	main.float_text(b.position + Vector2(a.facing * 46, -100), "+%d%%" % roundi(dano), main.dmg_color(b.dmg))
	b.vis.hurt(clampf(v / 1400.0, 0.25, 1.0), a.facing)
	PlayerInput.vibrate(b.pid, 0.35 + b.dmg / 300.0, 0.15 + b.dmg / 250.0, 0.12 + minf(b.dmg, 150.0) / 1000.0)
	PlayerInput.vibrate(a.pid, 0.45 if pesado else 0.25, 0.0, 0.08 if pesado else 0.05)
	main.demo.pass_bomb(a.pid, b.pid)
	Audio.play("ba_impacto_pesado" if pesado else "ba_impacto_rapido")
	main.spark(ponto, 9 if pesado else 4)
	main.shake(7.0 if pesado else 2.5)
	main.impact_fx(ponto + Vector2(-a.facing * 10, 0), a.facing, 1.0 if pesado else 0.3)
	ultimo_acerto[b.pid] = {"golpe": g["nome"], "seq": b.seq, "pct": b.dmg, "t": t, "por": a.pid, "combo_pct": combo_pct + dano}
	acertos.append({"t": t, "a": a.pid, "b": b.pid, "golpe": g["nome"], "seq": b.seq, "preso": b.preso, "semctrl": b.semctrl,
		"esq_ar": b.air_dodge})
	if acertos.size() > 64:
		acertos.pop_front()
	registra("P%d acerta %s em P%d (%d%%, seq %d%s; %s)" % [a.pid + 1, g["nome"], b.pid + 1, roundi(b.dmg), b.seq,
		", proteção" if prot else "", ("preso %d t" % b.preso) if b.preso > 0 else ("sem controle %d t" % b.semctrl)])

## O Pilão pousou: quebra o bloco onde caiu (as caixas da onda resolvem os robôs em volta).
func pilao_pousou(r) -> void:
	registra("P%d: Pilão pousou (onda)" % [r.pid + 1])
	var under := Rect2(r.position.x - 20.0, r.position.y - 8.0, 40.0, 24.0)
	main.demo.attack_struct(r, under, true, false, true)
