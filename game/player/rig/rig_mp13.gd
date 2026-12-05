extends Node2D
## MP13 · Marretão articulado com a arte APROVADA (pacote MP13, art/src/mp13/fonte). EXPERIMENTAL: só entra com --mp13.
## Camadas separadas (nada aqui muda física, hitbox, alcance, dano, recarga, hitstop, controller ou regra):
##   1. LEITURA  _le_estado(): copia o estado do robô (só leitura) para S; no laboratório S vem de um roteiro.
##   2. POSE     _alvo(): escolhe/mistura as poses-chave (data/rigs/marretao_mp13.json, inspiradas na MP11) pelo estado
##               e pelo relógio do MOTOR (golpes: atk_t / atk_hit; esquiva: dodge_t); ciclos de corrida pela distância.
##   3. MOLAS    _molas(): inércia do corpo e da marreta; secundário com atraso (antena, lenço, ombreiras).
##   4. JUNTAS   _resolve(): FK do tronco/cabeça; marreta RÍGIDA; mãos nas 2 pegas do cabo; IK de 2 ossos braço→mão e
##               perna→pé; peças rígidas nunca esticam (comprimentos vêm das texturas × escala).
##   5. DESENHO  _draw(): texturas MP13 derivadas (game/assets/robo/mp13), ordem perto/longe, espelho pelo lado.

const TEX_DIR := "robo/mp13/"
const ROSTOS := ["travesso", "determinado", "esforco", "panico", "exausto", "alegria"]
const LIMBS := ["braco", "antebraco", "coxa", "canela"]

var r: CharacterBody2D = null
var no_jogo := false
var D := {}
var MAN := {}
var g := 0.09
var PC := {}            # peça → {tex, xf (textura→peça, px de jogo, pivô na origem), pts{nome: Vector2}, eixo, L}
var TXC := {}           # cabeças por rosto
var S := {}             # estado lido (camada 1)
var pose := {}          # pose com molas (camada 3)
var vel_c := {}         # velocidades das molas
var J := {}             # juntas resolvidas (camada 4)
var XF := {}            # transformações finais das peças
var fx := 1.0
var t := 0.0
var rosto := "travesso"
var rosto_t := 0.0
var topo_y := -100.0
var lab := {}           # laboratório: estado forçado (sem robô) ou pose fixa
var reacao := {}        # {tipo, t, dir}
var reacoes_n := 0
var fantasmas: Array = []
var pes_mundo := [Vector2.ZERO, Vector2.ZERO]
var pes_loc := [Vector2.ZERO, Vector2.ZERO]
var passo := [{}, {}]
var fase := 0.0
var corre_k := 0.0
var ar_t := 0.0
var chao_t := 0.0
var land_t := -1.0
var land_k := 0.0
var sigma := [1.0, 1.0]
var antena := [0.0, 0.0]          # ângulo, velocidade
var lenco: Array = []             # [ângulo no mundo, velocidade] por segmento
var omb := [0.0, 0.0]
var m_lag := [0.0, 0.0]
var cab_vel_ant := Vector2.ZERO
var cab_pos_ant := Vector2.ZERO
var giro := 0.0
var ok := false
var ms_soma := 0.0
var ms_max := 0.0
var ms_n := 0
var tremor := 0
var flash := 0.0
var ult_atk := ""
var ult_combo := 0
var hit_q := -1
var hit_visto := false   # o quadro do acerto do motor já foi mostrado (pose de contato sem mola nesse quadro)
var snap := false
var alvo_dx := -1.0      # distância ao robô atingido (frente, px locais) lida no quadro do acerto; -1 = sem alvo
var vel_ant := Vector2.ZERO
var acc := Vector2.ZERO


func setup(robo: CharacterBody2D, arquivo := "marretao_mp13") -> void:
	r = robo
	D = Data.read_json("data/rigs/%s.json" % arquivo)   # lido UMA vez, ao montar (nunca no meio da partida)
	MAN = Data.read_json("assets/robo/mp13/manifesto.json")
	g = float(D["g"])
	for nome in D["pecas"]:
		if nome == "cabeca":
			for rr in ROSTOS:
				TXC[rr] = _prepara(nome, "cabeca_" + rr)
			PC[nome] = TXC["travesso"]
		else:
			PC[nome] = _prepara(nome, nome)
	for k in 5:
		lenco.append([PI * 0.92, 0.0])
	process_physics_priority = 100   # depois da física do robô, no MESMO quadro (zero atraso de controle)
	z_index = 1
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	ok = true


func _v(a) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))


func _prepara(nome: String, tex_nome: String) -> Dictionary:
	var dp: Dictionary = D["pecas"][nome]
	var mm: Dictionary = MAN[tex_nome]
	var k := float(dp["esc"]) * g
	var f := float(mm["fator"])
	var piv := _v(dp["pivo"])
	var org := _v(mm["org"])
	var pts := {}
	for kk in dp:
		if dp[kk] is Array and kk != "pivo":
			pts[kk] = (_v(dp[kk]) - piv) * k
	var out := {"tex": Data.tex(TEX_DIR + tex_nome), "xf": Transform2D(0.0, Vector2(k / f, k / f), 0.0, (org - piv) * k), "pts": pts}
	if pts.has("D"):
		out["eixo"] = (pts["D"] as Vector2).angle()
		out["L"] = (pts["D"] as Vector2).length()
	return out


func _pt(nome: String, p: String) -> Vector2:
	return PC[nome]["pts"][p]


func _mao(forma: String) -> String:
	return {"pegada": "mao_pegada", "aberta": "mao_aberta", "punho": "punho"}.get(forma, "punho")

# ───────────────────────────── 1. LEITURA ─────────────────────────────

func _le_estado(dt: float) -> void:
	if not lab.get("estado", {}).is_empty():
		S = lab["estado"].duplicate()
		return
	var vis = r.vis
	S = {
		"pos": r.global_position, "vel": r.velocity, "chao": r.is_on_floor(), "facing": float(r.facing),
		"atk": String(r.atk), "atk_t": float(r.atk_t), "atk_hit": bool(r.atk_hit), "atk_landed": bool(r.atk_landed),
		"atk_dir": String(r.atk_dir), "carga": float(r.heavy_charge), "hitstop": float(r.hitstop),
		"esquiva": float(r.dodge_t), "esq_dir": r.dodge_dir if r.get("dodge_dir") != null else Vector2(r.facing, 0),
		"atordoado": float(r.stun_t), "vivo": bool(r.alive), "land_v": float(r.land_v),
		"rolando": bool(vis.tumbling), "giro": float(vis.tumble), "combo": int(r.get("combo_i")) if r.get("combo_i") != null else 0,
		"baixo": PlayerInput.held(int(r.pid), "down") if r.get("active") else false,
		"vitoria": String(vis.expression) == "vitoria" or bool(r.get("finished")),
		"perigo": String(vis.expression) == "susto",
	}

# ───────────────────────────── ciclo ─────────────────────────────

func _physics_process(dt: float) -> void:
	if not ok or dt <= 0.0:
		return
	if lab.is_empty() and (r == null or not is_instance_valid(r)):
		return
	var _pf := Perf.t0()
	var u0 := Time.get_ticks_usec()
	passo_rig(dt)
	var ms := float(Time.get_ticks_usec() - u0) / 1000.0
	ms_soma += ms
	ms_max = maxf(ms_max, ms)
	ms_n += 1
	Perf.add("rig_mp13", _pf)


## Um quadro do rig (o laboratório chama direto, quadro a quadro, sem física).
func passo_rig(dt: float) -> void:
	_le_estado(dt)
	# quadro do acerto do MOTOR: a pose de contato entra INTEIRA neste quadro (sem mola), mesmo que o congelamento
	# (hitstop) comece junto — a face da marreta toca o alvo no quadro em que o golpe acerta
	var acerto: bool = String(S.get("atk", "")) != "" and bool(S.get("atk_hit", false))
	if not acerto:
		hit_visto = false
		alvo_dx = -1.0
	elif not hit_visto and not pose.is_empty():
		hit_visto = true
		alvo_dx = _alvo_perto()
		snap = true
		fx = float(S.get("facing", 1.0)) if float(S.get("facing", 1.0)) != 0.0 else fx
		var alvo_h := _alvo(dt)
		_molas(alvo_h, dt)
		snap = false
		_resolve()
		_secundario(dt)
		_resolve_xf()
		queue_redraw()
		return
	if float(S.get("hitstop", 0.0)) > 0.0 and not pose.is_empty():   # congelamento do MOTOR: pose parada, tremor de 1 px
		tremor += 1
		queue_redraw()
		return
	tremor = 0
	t += dt
	fx = float(S.get("facing", 1.0)) if float(S.get("facing", 1.0)) != 0.0 else fx
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	acc = acc.lerp((v - vel_ant) / dt, 0.35)
	vel_ant = v
	var alvo := _alvo(dt)
	_molas(alvo, dt)
	_resolve()
	_secundario(dt)
	_resolve_xf()
	flash = maxf(flash - dt * 6.0, 0.0)
	for f_ in fantasmas:
		f_[2] = float(f_[2]) + dt
	fantasmas = fantasmas.filter(func(f_): return float(f_[2]) < 0.28)
	queue_redraw()

# ───────────────────────────── 2. POSE-ALVO ─────────────────────────────

func _pose(nome: String) -> Dictionary:
	return D["poses"][nome]


func _mix(a: Dictionary, b: Dictionary, k: float) -> Dictionary:
	k = clampf(k, 0.0, 1.0)
	var o := a.duplicate(true)
	for key in b:
		if not a.has(key):
			o[key] = b[key]
			continue
		var va = a[key]
		var vb = b[key]
		if (va is float or va is int) and (vb is float or vb is int):
			o[key] = lerpf(float(va), float(vb), k)
		elif va is Array and vb is Array and va.size() == 2 and (va[0] is float or va[0] is int) and (vb[0] is float or vb[0] is int):
			o[key] = [lerpf(float(va[0]), float(vb[0]), k), lerpf(float(va[1]), float(vb[1]), k)]
		elif va is Array and vb is Array and va.size() == 2 and va[0] is Array:
			o[key] = [[lerpf(float(va[0][0]), float(vb[0][0]), k), lerpf(float(va[0][1]), float(vb[0][1]), k)],
				[lerpf(float(va[1][0]), float(vb[1][0]), k), lerpf(float(va[1][1]), float(vb[1][1]), k)]]
		elif k >= 0.5:
			o[key] = vb
	# contato (face da marreta presa a um ponto): entra e SAI com peso, nunca de uma vez (sem salto da marreta na volta)
	var ca: Dictionary = a.get("contato", {})
	var cb: Dictionary = b.get("contato", {})
	var wa := float(a.get("contato_k", 1.0)) * (1.0 - k) if not ca.is_empty() else 0.0
	var wb := float(b.get("contato_k", 1.0)) * k if not cb.is_empty() else 0.0
	if wa > 0.0 or wb > 0.0:
		o["contato"] = ca if wa >= wb else cb
		o["contato_k"] = maxf(wa, wb) if ca.is_empty() or cb.is_empty() else clampf(wa + wb, 0.0, 1.0)
	else:
		o.erase("contato")
		o.erase("contato_k")
	return o


func _ease_out(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return 1.0 - (1.0 - x) * (1.0 - x)


func _ease_in(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x


## Pose-alvo do quadro. "rigida" = sem mola no corpo (golpes: a pose É a do relógio do motor).
func _alvo(dt: float) -> Dictionary:
	if lab.has("pose"):
		var pf: Dictionary = _pose(String(lab["pose"])).duplicate(true)
		pf["rigida"] = true
		_pes_da_pose(pf, dt, true)
		return pf
	var chao: bool = S.get("chao", true)
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	var vx := float(v.x) * fx          # velocidade para a frente (local)
	var atk := String(S.get("atk", ""))
	if chao:
		chao_t += dt
		if ar_t > 0.12 or float(S.get("land_v", 0.0)) > 300.0:
			if ar_t > 0.0:
				land_t = 0.0
				land_k = clampf(maxf(float(S.get("land_v", 0.0)), absf(float(vel_ant.y))) / 1100.0, 0.35, 1.0)
		ar_t = 0.0
	else:
		ar_t += dt
		chao_t = 0.0
	if land_t >= 0.0:
		land_t += dt
		if land_t > 0.22:
			land_t = -1.0
	# reações do motor (dano/arremesso) e esquiva têm prioridade
	if reacao.size() > 0:
		reacao["t"] = float(reacao["t"]) + dt
	var p: Dictionary
	var esq := float(S.get("esquiva", 0.0))
	if not bool(S.get("vivo", true)):
		p = _pose("cai")
	elif bool(S.get("rolando", false)) or (reacao.get("tipo", "") == "arremesso" and float(reacao["t"]) < 0.5 and not chao):
		p = _pose("arremesso")
		rosto = "panico"
	elif esq > 0.0:
		var k := 1.0 - esq / 0.17
		p = _mix(_pose("esquiva"), _pose("corrida"), smoothstep(0.75, 1.0, k))
		p["rigida"] = k < 0.2
	elif atk != "":
		p = _golpe(atk, dt)
	elif reacao.get("tipo", "") == "leve" and float(reacao["t"]) < 0.26:
		var k := float(reacao["t"]) / 0.26
		p = _mix(_pose("dano"), _pose("guarda"), smoothstep(0.35, 1.0, k))
	elif reacao.get("tipo", "") == "arremesso" and chao and float(reacao["t"]) < 0.9:
		var k := clampf(float(reacao.get("t_chao", reacao["t"])), 0.0, 1.0)
		if not reacao.has("t_chao"):
			reacao["t_chao"] = 0.0
		reacao["t_chao"] = float(reacao["t_chao"]) + dt
		k = float(reacao["t_chao"]) / 0.45
		if absf(vx) > 120.0 or k >= 1.0:   # controle de volta: corta a recuperação (nunca atrasa o comando)
			reacao.clear()
			p = _locomocao(vx, chao, dt)
		else:
			p = _mix(_pose("levanta"), _pose("guarda"), smoothstep(0.55, 1.0, k))
	elif bool(S.get("vitoria", false)) and chao and absf(vx) < 60.0:
		p = _comemora()
	else:
		p = _locomocao(vx, chao, dt)
	if land_t >= 0.0 and chao and atk == "" and esq <= 0.0:
		var kl := land_k * (1.0 - smoothstep(0.03, 0.22, land_t))
		p = _mix(p, _pose("aterrissa"), kl)
	_pes_da_pose(p, dt, false)
	return p


func _locomocao(vx: float, chao: bool, dt: float) -> Dictionary:
	var vmax := float(Data.ctrl.get("max_run", 576.0)) if Data.ctrl != null else 576.0
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	if not chao:
		var ks := smoothstep(-500.0, 300.0, float(v.y))
		var p := _mix(_pose("sobe"), _pose("cai"), ks)
		if ar_t < 0.08 and float(v.y) < -200.0:      # impulso: pernas esticam no primeiro instante do pulo
			p = _mix(_pose("corrida"), p, ar_t / 0.08)
		p["rosto"] = "panico" if float(v.y) > 1150.0 else ("determinado" if float(v.y) < 0.0 else "travesso")
		return p
	corre_k = lerpf(corre_k, clampf((absf(vx) - 30.0) / (vmax * 0.6), 0.0, 1.0), minf(dt * 12.0, 1.0))
	var p := _mix(_pose("guarda"), _pose("corrida"), corre_k)
	# freada: desaceleração forte contra o movimento
	var dec := -float(acc.x) * signf(float(v.x)) if absf(float(v.x)) > 60.0 else 0.0
	var kf := smoothstep(900.0, 2600.0, dec) * smoothstep(80.0, 260.0, absf(float(v.x)))
	if kf > 0.01:
		p = _mix(p, _pose("freada"), kf)
	if bool(S.get("baixo", false)) and absf(vx) < 80.0:
		p = _mix(p, _pose("agacha"), 1.0)
	# respiração / balanço da guarda (pequeno; não substitui pose)
	var resp := sin(t * 3.2) * (1.0 - corre_k)
	p["bacia"] = [float(p["bacia"][0]), float(p["bacia"][1]) + resp * 0.7]
	p["m_ang"] = float(p["m_ang"]) + resp * 1.5
	if bool(S.get("perigo", false)) and corre_k < 0.3:
		p["rosto"] = "panico"
	return p


func _comemora() -> Dictionary:
	var p: Dictionary = _pose("comemora").duplicate(true)
	var k := fposmod(t * 1.6, 1.0)
	var pulo := -absf(sin(k * PI)) * 5.0
	p["bacia"] = [float(p["bacia"][0]), float(p["bacia"][1]) + pulo]
	p["livre"] = [[0, 0], [10.0, -30.0 + sin(t * 9.0) * 3.0]]
	p["pes"] = [[-14, pulo * 0.7], [14, pulo * 0.7]]
	return p


## Golpes no RELÓGIO DO MOTOR: a pose de contato aparece no quadro em que o motor marca o impacto (atk_hit).
func _golpe(atk: String, dt: float) -> Dictionary:
	var at := float(S.get("atk_t", 0.0))
	var hit: bool = S.get("atk_hit", false)
	var dirg := String(S.get("atk_dir", "frente"))
	var cf: Dictionary = Data.ctrl.get("ataque_rapido" if atk == "rapido" else "ataque_pesado", {})
	var prep := float(cf.get("preparo", 0.05 if atk == "rapido" else 0.4))
	var ativo := float(cf.get("ativo", 0.06 if atk == "rapido" else 0.07))
	var rec := float(cf.get("recupera", 0.13)) if atk == "rapido" else float(cf.get("recupera_acerto" if bool(S.get("atk_landed", false)) else "recupera_erro", 0.5))
	var p: Dictionary
	if atk == "rapido":
		var n := "rapido"
		if dirg == "cima":
			n = "rapido_cima"
		elif dirg == "frente":
			n = ["rapido", "rapido2", "rapido3"][clampi(int(S.get("combo", 0)), 0, 2)]
		var prep_p: Dictionary = _pose(n + "_prep") if D["poses"].has(n + "_prep") else _pose("rapido_prep")
		var hit_p: Dictionary = _pose("rapido_baixo_hit") if dirg == "baixo" else _pose(n + "_hit")
		if not hit:
			p = _mix(_pose("guarda"), prep_p, _ease_out(at / maxf(prep * 0.66, 0.001)))
		else:
			var kr := (at - prep - ativo) / maxf(rec, 0.001)
			p = _mix(hit_p, _pose("guarda"), smoothstep(0.0, 1.0, kr))
			if kr <= 0.0:
				rosto = "determinado"
		p["rigida"] = true
		return p
	# pesado: antecipação → ergue atrás (carga presa em 0,85·preparo) → desce nos últimos quadros → impacto → recuperação
	var carga := float(S.get("carga", 0.0))
	var topo := prep * 0.85
	if not hit:
		if at < prep * 0.22:
			p = _mix(_pose("guarda"), _pose("pesado_ante"), _ease_out(at / (prep * 0.22)))
		elif at < topo:
			p = _mix(_pose("pesado_ante"), _pose("pesado_prep"), smoothstep(0.0, 1.0, (at - prep * 0.22) / (topo - prep * 0.22)))
		else:
			p = _mix(_pose("pesado_prep"), _pose("pesado_desce"), _ease_in((at - topo) / maxf(prep - topo, 0.001)))
		if carga > 0.0 and at >= topo - 0.001:   # segurando: treme e ergue mais um pouco
			var kc := clampf(carga / 0.8, 0.0, 1.0)
			p = _pose("pesado_prep").duplicate(true)
			p["bacia"] = [float(p["bacia"][0]) + sin(t * 70.0) * 0.6 * kc, float(p["bacia"][1]) + 1.5 * kc]
			p["m_ang"] = float(p["m_ang"]) - 8.0 * kc
			p["rosto"] = "esforco"
	else:
		var kh := (at - prep) / maxf(ativo, 0.001)
		var hit_n := "pesado_cima_hit" if dirg == "cima" else "pesado_hit"
		if kh <= 1.0:
			p = _pose(hit_n).duplicate(true)
		else:
			var kr := (at - prep - ativo) / maxf(rec, 0.001)
			p = _mix(_pose(hit_n), _pose("pesado_rec"), smoothstep(0.0, 0.35, kr))
			p = _mix(p, _pose("guarda"), smoothstep(0.5, 1.0, kr))
			if bool(S.get("atk_landed", false)) and kr < 0.6:
				p["rosto"] = "alegria"
	p["rigida"] = true
	return p


## Pés: no chão ficam PLANTADOS no mundo e dão passos (ou seguem o ciclo da corrida, sincronizado com a velocidade);
## no ar seguem a pose. Saída em pose["pes"] (local).
func _pes_da_pose(p: Dictionary, dt: float, fixo: bool) -> void:
	var base_pes: Array = p.get("pes", _pose("guarda")["pes"])
	var alvo := [_v(base_pes[0]), _v(base_pes[1])]
	var pos: Vector2 = S.get("pos", Vector2.ZERO)
	var chao: bool = S.get("chao", true)
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	if fixo or not chao or float(S.get("esquiva", 0.0)) > 0.0 or String(S.get("atk", "")) == "pesado" and bool(S.get("atk_hit", false)):
		for i in 2:
			pes_loc[i] = alvo[i] if fixo or not chao else pes_loc[i].lerp(alvo[i], minf(dt * 30.0, 1.0))
			pes_mundo[i] = pos + Vector2(pes_loc[i].x * fx, pes_loc[i].y)
			passo[i] = {}
		p["pes"] = [[pes_loc[0].x, pes_loc[0].y], [pes_loc[1].x, pes_loc[1].y]]
		return
	var C: Dictionary = D["corrida"]
	var vx := absf(float(v.x))
	if corre_k > 0.25 and vx > 60.0:
		# ciclo: meia passada A cresce com a velocidade; frequência idem; apoio linear (pé parado no mundo), voo em arco
		var A := lerpf(6.0, float(C["meia_passada_max"]), clampf(vx / 576.0, 0.0, 1.0))
		var freq := lerpf(float(C["freq_min"]), float(C["freq_max"]), clampf(vx / 576.0, 0.0, 1.0))
		var duty := clampf((2.0 * A / maxf(vx, 1.0)) * freq, 0.22, float(C["duty_max"]))
		fase = fposmod(fase + dt * freq, 1.0)
		var meio: float = (float(alvo[0].x) + float(alvo[1].x)) * 0.5
		for i in 2:
			var s := fposmod(fase + 0.5 * i, 1.0)
			var x: float
			var y := 0.0
			if s < duty:
				x = A - 2.0 * A * (s / duty)
			else:
				var u := (s - duty) / (1.0 - duty)
				x = -A + 2.0 * A * smoothstep(0.0, 1.0, u)
				y = -sin(u * PI) * float(C["erguer"]) * clampf(vx / 300.0, 0.4, 1.0)
			var off := -3.0 if i == 0 else 3.0
			pes_loc[i] = Vector2(meio + off + x, y)
			pes_mundo[i] = pos + Vector2(pes_loc[i].x * fx, pes_loc[i].y)
			passo[i] = {}
		var qk := absf(sin(fase * TAU * 2.0))
		p["bacia"] = [float(p["bacia"][0]), float(p["bacia"][1]) - qk * float(C["quique"])]
		p["pe_ang"] = [-12.0 * sin(fase * TAU), -12.0 * sin(fase * TAU + PI)]
	else:
		for i in 2:
			var loc: Vector2 = (pes_mundo[i] - pos) * Vector2(fx, 1.0)
			if passo[i].is_empty():
				pes_loc[i] = Vector2(loc.x, 0.0)
				var outro_no_ar: bool = not passo[1 - i].is_empty()
				if loc.distance_to(alvo[i]) > 7.0 and not outro_no_ar:
					passo[i] = {"de": loc, "para": alvo[i], "u": 0.0}
			if not passo[i].is_empty():
				var ps: Dictionary = passo[i]
				ps["para"] = alvo[i]
				ps["u"] = float(ps["u"]) + dt / 0.11
				var u := clampf(float(ps["u"]), 0.0, 1.0)
				pes_loc[i] = (ps["de"] as Vector2).lerp(ps["para"], smoothstep(0.0, 1.0, u)) + Vector2(0, -sin(u * PI) * 5.0)
				if u >= 1.0:
					passo[i] = {}
			pes_mundo[i] = pos + Vector2(pes_loc[i].x * fx, pes_loc[i].y)
	p["pes"] = [[pes_loc[0].x, pes_loc[0].y], [pes_loc[1].x, pes_loc[1].y]]

# ───────────────────────────── 3. MOLAS ─────────────────────────────

func _mola_v(k: String, alvo_v: float, f: float, z: float, dt: float) -> float:
	if not pose.has(k):
		pose[k] = alvo_v
		vel_c[k] = 0.0
	if snap:
		pose[k] = alvo_v
		vel_c[k] = 0.0
		return alvo_v
	var x := float(pose[k])
	var vv := float(vel_c[k])
	vv = _mola_impl(x, vv, alvo_v, TAU * f, z, dt)
	x += vv * dt
	pose[k] = x
	vel_c[k] = vv
	return x


## Mola amortecida integrada de forma IMPLÍCITA (estável com qualquer passo): devolve a velocidade nova.
func _mola_impl(x: float, v: float, alvo_v: float, w: float, z: float, dt: float) -> float:
	return (v + w * w * dt * (alvo_v - x)) / (1.0 + 2.0 * z * w * dt + w * w * dt * dt)


func _molas(a: Dictionary, dt: float) -> void:
	var M: Dictionary = D["molas"]
	var rig: bool = a.get("rigida", false)
	var fc := 60.0 if rig else float(M["corpo_f"])
	var zc := 1.0 if rig else float(M["corpo_z"])
	var fm := 60.0 if rig else float(M["marreta_f"])
	var zm := 1.0 if rig else float(M["marreta_z"])
	var b := _v(a["bacia"])
	_mola_v("bx", b.x, fc, zc, dt)
	_mola_v("by", b.y, fc, zc, dt)
	_mola_v("ab", deg_to_rad(float(a.get("ab", 0.0))), fc, zc, dt)
	_mola_v("tronco", deg_to_rad(float(a.get("tronco", 0.0))), fc, zc, dt)
	_mola_v("cabeca", deg_to_rad(float(a.get("cabeca", 0.0))), fc * 0.8, zc * 0.8, dt)
	var mp := _v(a["m_pos"])
	_mola_v("mx", mp.x, fm, zm, dt)
	_mola_v("my", mp.y, fm, zm, dt)
	var ma := deg_to_rad(float(a["m_ang"]))
	if pose.has("ma"):   # ângulo pelo caminho mais curto
		ma = float(pose["ma"]) + wrapf(ma - float(pose["ma"]), -PI, PI)
	_mola_v("ma", ma, fm, zm, dt)
	_mola_v("mt", float(a.get("m_t", 0.17)), fc, 1.0, dt)
	var pg: Array = a.get("pega", [0.17, 0.6])
	for i in 2:
		pose["pega%d" % i] = float(pg[i])
		var lv: Array = a.get("livre", [[0, 0], [0, 0]])
		_mola_v("lx%d" % i, float(lv[i][0]), fc, zc, dt)
		_mola_v("ly%d" % i, float(lv[i][1]), fc, zc, dt)
		var pa: Array = a.get("pe_ang", [0, 0])
		_mola_v("pa%d" % i, deg_to_rad(float(pa[i])), fc, 1.0, dt)
	pose["pes"] = a["pes"]
	pose["mao"] = a.get("mao", ["pegada", "pegada"])
	pose["atras"] = bool(a.get("atras", false))
	pose["contato"] = a.get("contato", {})
	pose["contato_k"] = float(a.get("contato_k", 1.0))
	var rr := String(a.get("rosto", "travesso"))
	if rr != rosto:
		rosto_t += dt
		if rosto_t > 0.05 or rig:     # rosto muda por evento, sem piscar entre dois
			rosto = rr
			rosto_t = 0.0
	else:
		rosto_t = 0.0

# ───────────────────────────── 4. JUNTAS ─────────────────────────────

func _ik(a: Vector2, c: Vector2, l1: float, l2: float, pref: Vector2) -> Array:
	var dv := c - a
	var d := dv.length()
	var alcanca := true
	if d > l1 + l2 - 0.01:
		alcanca = false
		d = l1 + l2 - 0.01
	d = maxf(d, absf(l1 - l2) + 0.01)
	var cos_a := clampf((l1 * l1 + d * d - l2 * l2) / (2.0 * l1 * d), -1.0, 1.0)
	var ang := acos(cos_a)
	var dir := dv.normalized() if dv.length() > 0.001 else Vector2.DOWN
	var e1 := a + dir.rotated(ang) * l1
	var e2 := a + dir.rotated(-ang) * l1
	var e := e1 if e1.dot(pref) >= e2.dot(pref) else e2
	var fim := a + dir * d if not alcanca else c
	return [e, fim, alcanca]


func _resolve() -> void:
	var bac := Vector2(float(pose["bx"]), float(pose["by"]))
	var ab := float(pose["ab"])
	var at := ab + float(pose["tronco"])
	J.clear()
	J["bacia"] = bac
	J["ab"] = ab
	J["at"] = at
	var tq := Transform2D(ab, bac)
	J["quadril_perto"] = tq * _pt("quadril", "coxa_perto")
	J["quadril_longe"] = tq * _pt("quadril", "coxa_longe")
	var tt := Transform2D(at, bac)
	J["pescoco"] = tt * _pt("tronco", "pescoco")
	J["ombro_perto"] = tt * _pt("tronco", "ombro_perto")
	J["ombro_longe"] = tt * _pt("tronco", "ombro_longe")
	J["ac"] = at + float(pose["cabeca"])
	# marreta rígida: ponto de referência no cabo (fração mt) relativo ao peito; ângulo absoluto
	var peito: Vector2 = (J["ombro_perto"] + J["ombro_longe"]) * 0.5
	var ma: float = float(pose["ma"]) + float(m_lag[0])
	var u := Vector2.from_angle(ma)
	var lh: float = (_pt("marreta", "cabo_fim") as Vector2).length()
	var ref := peito + Vector2(float(pose["mx"]), float(pose["my"]))
	var cabo0 := ref - u * float(pose["mt"]) * lh
	# alcance: se uma pega não alcança o ombro, a marreta vem até a mão (nunca a mão solta do cabo)
	var lb: float = PC["braco"]["L"]
	var la: float = PC["antebraco"]["L"]
	for it in 2:
		for i in 2:
			var tp := float(pose["pega%d" % i])
			if tp < 0.0:
				continue
			var gp := cabo0 + u * tp * lh
			var w := _punho_da_pega(i, gp, ma, J["ombro_perto" if i == 0 else "ombro_longe"])
			var sh: Vector2 = J["ombro_perto" if i == 0 else "ombro_longe"]
			var dd := w.distance_to(sh)
			var mx := (lb + la) * 0.985
			if dd > mx:
				cabo0 += (sh - w).normalized() * (dd - mx)
	# contato: a FACE da marreta no alvo (quadro do impacto); a pose foi escrita para as mãos alcançarem as pegas
	var ct: Dictionary = pose.get("contato", {})
	if not ct.is_empty():
		var fp: Vector2 = Transform2D(ma, cabo0) * _pt("marreta", String(ct["face"]))
		var al := _v(ct["alvo"])
		if alvo_dx > 0.0 and al.x > 40.0:   # golpe para a frente com robô na frente: a face vai ao corpo dele
			al.x = clampf(alvo_dx + 4.0, 40.0, al.x)
		cabo0 += (al - fp) * float(pose.get("contato_k", 1.0))
	J["cabo0"] = cabo0
	J["ma"] = ma
	J["u"] = u
	J["lh"] = lh
	# braços
	for i in 2:
		var lado := "perto" if i == 0 else "longe"
		var sh: Vector2 = J["ombro_" + lado]
		var tp := float(pose["pega%d" % i])
		var w: Vector2
		var forma := "pegada"
		if tp >= 0.0:
			var gp := cabo0 + u * tp * lh
			w = _punho_da_pega(i, gp, ma, sh)
			J["pega_" + lado] = gp
		else:
			w = sh + Vector2(float(pose["lx%d" % i]), float(pose["ly%d" % i])) + Vector2(0, (lb + la) * 0.55)
			forma = String(pose["mao"][i]) if String(pose["mao"][i]) != "pegada" else "punho"
		var pref := (Vector2(-1.0, 0.45) if i == 0 else Vector2(-0.3, 1.0)) if tp >= 0.0 else Vector2(-1.0, 0.4)
		var res := _ik(sh, w, lb, la, pref)
		J["cotovelo_" + lado] = res[0]
		J["punho_" + lado] = res[1]
		J["forma_" + lado] = forma
	# pernas
	var lc: float = PC["coxa"]["L"]
	var ln: float = PC["canela"]["L"]
	var tb := _pt("bota", "tornozelo")
	for i in 2:
		var lado := "perto" if i == 0 else "longe"
		var pe := _v(pose["pes"][i])
		var pa := float(pose["pa%d" % i])
		var tornozelo := Transform2D(pa, pe) * tb
		var hp: Vector2 = J["quadril_" + lado]
		var res := _ik(hp, tornozelo, lc, ln, Vector2(1.0, 0.15))
		if not res[2]:   # perna toda esticada: o pé sobe junto (nunca estica a peça)
			pe += (res[1] as Vector2) - tornozelo
			tornozelo = res[1]
		J["joelho_" + lado] = res[0]
		J["tornozelo_" + lado] = tornozelo
		J["pe_" + lado] = pe
		J["pa_" + lado] = pa


func _punho_da_pega(i: int, gp: Vector2, ma: float, sh: Vector2) -> Vector2:
	var pw: Vector2 = _pt("mao_pegada", "punho")
	var wa := gp + pw.rotated(ma + PI * 0.5)
	var wb := gp + pw.rotated(ma - PI * 0.5)
	var da := wa.distance_to(sh)
	var db := wb.distance_to(sh)
	var s := float(sigma[i])
	if s > 0.0 and db < da - 2.5:
		s = -1.0
	elif s < 0.0 and da < db - 2.5:
		s = 1.0
	sigma[i] = s
	return wa if s > 0.0 else wb

# ───────────────────────────── secundário ─────────────────────────────

func _secundario(dt: float) -> void:
	var M: Dictionary = D["molas"]
	var pos: Vector2 = S.get("pos", Vector2.ZERO)
	var ac: float = J["ac"]
	var cab_w := pos + Vector2((J["pescoco"] as Vector2).x * fx, (J["pescoco"] as Vector2).y)
	var cv := (cab_w - cab_pos_ant) / dt if cab_pos_ant != Vector2.ZERO else Vector2.ZERO
	var ca := (cv - cab_vel_ant) / dt
	cab_vel_ant = cv
	cab_pos_ant = cab_w
	ca = ca.limit_length(9000.0)
	# antena: a lâmpada fica para trás na aceleração (no espaço local: x pelo lado)
	var alvo_a := clampf(-ca.x * fx * 0.00012 + ca.y * 0.00004, -0.7, 0.7)
	antena[1] = _mola_impl(float(antena[0]), float(antena[1]), alvo_a, TAU * float(M["antena_f"]), float(M["antena_z"]), dt)
	antena[0] = clampf(float(antena[0]) + float(antena[1]) * dt, -0.9, 0.9)
	# lenço: segmentos com ângulo no MUNDO (o lenço vira com atraso quando o robô vira) — alvo = contra a velocidade + gravidade
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	# parado o lenço continua "no vento" do personagem (para trás e um pouco para cima, como na MP11-01)
	var vento := Vector2(-fx * 260.0, -70.0) - v * 0.9 + Vector2(0, 60.0)
	var ang_alvo := vento.angle()
	var wl := TAU * float(M["lenco_f"])
	for k in lenco.size():
		var seg: Array = lenco[k]
		var alvo_s: float = ang_alvo if k == 0 else float(lenco[k - 1][0])
		var lag := wrapf(alvo_s - float(seg[0]), -PI, PI)
		var flutua := sin(t * 7.0 + k * 0.9) * 0.10 * (1.0 + clampf(v.length() / 500.0, 0.0, 1.0))
		seg[1] = _mola_impl(0.0, float(seg[1]), lag + flutua, wl, float(M["lenco_z"]), dt)
		seg[0] = float(seg[0]) + float(seg[1]) * dt
	# ombreiras: um pouco de atraso do braço
	for i in 2:
		omb[i] = lerpf(float(omb[i]), 0.0, minf(dt * 10.0, 1.0))
	# peso da cabeça da marreta (pêndulo curto na aceleração do corpo, só fora dos golpes)
	if String(S.get("atk", "")) == "":
		var alvo_m := clampf(-float(acc.x) * fx * 0.00004, -0.12, 0.12)
		m_lag[1] = _mola_impl(float(m_lag[0]), float(m_lag[1]), alvo_m, sqrt(300.0), 0.52, dt)
		m_lag[0] = float(m_lag[0]) + float(m_lag[1]) * dt
	else:
		m_lag[0] = lerpf(float(m_lag[0]), 0.0, minf(dt * 20.0, 1.0))
		m_lag[1] = 0.0

# ───────────────────────────── transformações das peças ─────────────────────────────

func _membro(nome: String, a: Vector2, b: Vector2) -> Transform2D:
	return Transform2D((b - a).angle() - float(PC[nome]["eixo"]), a)


func _resolve_xf() -> void:
	XF.clear()
	var at: float = J["at"]
	var ac: float = J["ac"]
	XF["quadril"] = Transform2D(float(J["ab"]), J["bacia"])
	XF["tronco"] = Transform2D(at, J["bacia"])
	XF["cabeca"] = Transform2D(ac, J["pescoco"])
	XF["antena"] = Transform2D(ac + float(antena[0]) + deg_to_rad(float(D["pecas"]["antena"].get("giro", 0.0))), XF["cabeca"] * _pt("cabeca", "antena"))
	XF["lenco_base"] = Transform2D(at, J["pescoco"])
	XF["ombreira_am"] = Transform2D(at + float(omb[0]), J["ombro_perto"])
	XF["ombreira_vm"] = Transform2D(at + float(omb[1]), J["ombro_longe"])
	XF["marreta"] = Transform2D(float(J["ma"]), J["cabo0"])
	for lado in ["perto", "longe"]:
		XF["braco_" + lado] = _membro("braco", J["ombro_" + lado], J["cotovelo_" + lado])
		XF["antebraco_" + lado] = _membro("antebraco", J["cotovelo_" + lado], J["punho_" + lado])
		XF["coxa_" + lado] = _membro("coxa", J["quadril_" + lado], J["joelho_" + lado])
		XF["canela_" + lado] = _membro("canela", J["joelho_" + lado], J["tornozelo_" + lado])
		XF["bota_" + lado] = Transform2D(float(J["pa_" + lado]), J["pe_" + lado])
		var i := 0 if lado == "perto" else 1
		if String(J["forma_" + lado]) == "pegada":
			var ma: float = J["ma"]
			XF["mao_" + lado] = Transform2D(ma + PI * 0.5 * float(sigma[i]), J["pega_" + lado])
		else:
			var dir := ((J["punho_" + lado] as Vector2) - (J["cotovelo_" + lado] as Vector2)).angle()
			var f := _mao(String(J["forma_" + lado]))
			XF["mao_" + lado] = Transform2D(dir - (_pt(f, "dedos") as Vector2).angle(), J["punho_" + lado])
	topo_y = minf((XF["cabeca"] * _pt("cabeca", "topo")).y, (XF["cabeca"] * Vector2.ZERO).y - 30.0)

# ───────────────────────────── 5. DESENHO ─────────────────────────────

func _base() -> Transform2D:
	var tr := Vector2((1.0 if tremor % 2 == 0 else -1.0) if tremor > 0 else 0.0, 0.0)
	var b := Transform2D(0.0, Vector2(fx, 1.0), 0.0, tr)
	if bool(S.get("rolando", false)):   # arremesso: o corpo inteiro gira em torno da bacia (giro do motor/visual oficial)
		var c: Vector2 = J.get("bacia", Vector2(0, -35))
		b = b * Transform2D(float(S.get("giro", 0.0)) * fx, c - c.rotated(float(S.get("giro", 0.0)) * fx))
	return b


func _peca_draw(b: Transform2D, nome: String, chave: String, cor := Color.WHITE) -> void:
	if not XF.has(chave):
		return
	var pc: Dictionary = PC[nome]
	if nome == "cabeca":
		pc = TXC.get(rosto, TXC["travesso"])
	if pc["tex"] == null:
		return
	draw_set_transform_matrix(b * XF[chave] * (pc["xf"] as Transform2D))
	draw_texture(pc["tex"], Vector2.ZERO, cor)


func _draw() -> void:
	if not ok or XF.is_empty():
		return
	if r != null and is_instance_valid(r) and (not r.alive or not r.visible):
		return
	var _pf := Perf.t0()
	for f_ in fantasmas:
		_desenha_corpo(f_[0], f_[1], Color(f_[3].r, f_[3].g, f_[3].b, float(f_[4]) * (1.0 - float(f_[2]) / 0.28)))
	_desenha_corpo(XF, _base(), Color(1, 1, 1).lerp(Color(1.8, 1.8, 1.7), flash))
	draw_set_transform_matrix(Transform2D.IDENTITY)
	Perf.add("rig_mp13_desenho", _pf)


func _desenha_corpo(xf: Dictionary, b: Transform2D, tinta: Color) -> void:
	var xf0 := XF
	XF = xf
	var esc := float(D.get("longe_escuro", 0.88))
	var longe := Color(esc, esc, esc * 1.02) * tinta
	longe.a = tinta.a
	for item in D["ordem"]:
		var it := String(item)
		match it:
			"MARRETA_ATRAS":
				if bool(pose.get("atras", false)):
					_peca_draw(b, "marreta", "marreta", tinta)
			"MARRETA":
				if not bool(pose.get("atras", false)):
					_peca_draw(b, "marreta", "marreta", tinta)
			"MAO_LONGE_LIVRE":
				if String(J.get("forma_longe", "pegada")) != "pegada":
					_peca_draw(b, _mao(String(J["forma_longe"])), "mao_longe", longe)
			"MAO_LONGE_PEGA":
				if String(J.get("forma_longe", "pegada")) == "pegada":
					_peca_draw(b, "mao_pegada", "mao_longe", tinta)
			"mao_perto":
				_peca_draw(b, _mao(String(J.get("forma_perto", "pegada"))), "mao_perto", tinta)
			"lenco_ext":
				_desenha_lenco(b, tinta)
			_:
				var nome := it
				var cor := tinta
				if it.ends_with("_longe"):
					nome = it.trim_suffix("_longe")
					cor = longe
				elif it.ends_with("_perto"):
					nome = it.trim_suffix("_perto")
				_peca_draw(b, nome, it, cor)
	XF = xf0


## Extensão do lenço: a textura inteira é mapeada numa tira que dobra ao longo dos segmentos (furo e pontas intactos).
func _desenha_lenco(b: Transform2D, tinta: Color) -> void:
	if not XF.has("lenco_base"):
		return
	var pc: Dictionary = PC["lenco_ext"]
	var tex: Texture2D = pc["tex"]
	if tex == null:
		return
	var raiz: Vector2 = (XF["lenco_base"] as Transform2D) * _pt("lenco_base", "cauda")
	var ponta: Vector2 = _pt("lenco_ext", "ponta")    # relativa à raiz (pivô), na peça sem giro
	var L := ponta.length()
	var a0 := ponta.angle()
	var n := lenco.size()
	# pontos ao longo da espinha, no espaço local do rig (os ângulos do mundo voltam para o lado do robô)
	var esp: Array = [raiz]
	var p := raiz
	for k in n:
		var aw := float(lenco[k][0])
		var al := aw if fx > 0.0 else PI - aw
		p += Vector2.from_angle(al) * (L / n)
		esp.append(p)
	# cada ponto da textura: (t ao longo do eixo raiz→ponta, desvio perpendicular) → espinha dobrada
	var xf_t: Transform2D = pc["xf"]
	var ts := tex.get_size()
	var cols := n
	var linhas := 3
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for j in linhas + 1:
		for i in cols + 1:
			var uv := Vector2(float(i) / cols, float(j) / linhas)
			var q: Vector2 = xf_t * (uv * ts)       # ponto na peça (px de jogo, raiz na origem, sem giro)
			var ql := q.rotated(-a0)                 # eixo da peça → x
			var s := clampf(ql.x / L, 0.0, 1.0)
			var kf := s * n
			var k0 := clampi(int(kf), 0, n - 1)
			var e0: Vector2 = esp[k0]
			var e1: Vector2 = esp[k0 + 1]
			var base_p := e0.lerp(e1, kf - k0)
			var dir := (e1 - e0).normalized()
			var nrm := Vector2(-dir.y, dir.x) * (1.0 if fx > 0.0 else -1.0)
			var extra := (ql.x - L) * dir if ql.x > L else (ql.x * dir if ql.x < 0.0 else Vector2.ZERO)
			pts.append(base_p + nrm * ql.y + extra)
			uvs.append(uv)
	var idx := PackedInt32Array()
	for j in linhas:
		for i in cols:
			var a := j * (cols + 1) + i
			idx.append_array([a, a + 1, a + cols + 2, a, a + cols + 2, a + cols + 1])
	var cores := PackedColorArray()
	cores.resize(pts.size())
	cores.fill(tinta)
	draw_set_transform_matrix(b)
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, pts, cores, uvs, PackedInt32Array(), PackedFloat32Array(), tex.get_rid())


# ───────────────────────────── ganchos do visual oficial ─────────────────────────────

## Dano do motor (robot_visual.hurt): "leve" ou "arremesso"; dir = lado de onde veio o golpe.
func reagir(tipo: String, dirp: float, _ponto := Vector2.ZERO) -> bool:
	reacao = {"tipo": tipo, "t": 0.0, "dir": dirp}
	reacoes_n += 1
	flash = 1.0
	rosto = "panico"
	return true


## Rastro (esquiva): cópia da pose atual na cor do jogador, some em 0,28 s.
func fantasma(alfa: float) -> void:
	if XF.is_empty():
		return
	var cj: Color = Color(0.6, 0.8, 1.0)
	if r != null and is_instance_valid(r) and r.get("vis") != null:
		cj = Data.COLORS[clampi(int(r.vis.color_idx), 0, 3) % Data.COLORS.size()]
	fantasmas.append([XF.duplicate(), _base(), 0.0, cj, alfa * 0.7])
	if fantasmas.size() > 5:
		fantasmas.pop_front()


## Robô mais perto À FRENTE, na faixa de altura do golpe (só leitura das posições; chamado só no quadro do acerto).
func _alvo_perto() -> float:
	if r == null or not is_instance_valid(r) or r.get("main") == null or r.main.get("robots") == null:
		return -1.0
	var melhor := -1.0
	for o in r.main.robots:
		if o == r or not is_instance_valid(o) or not bool(o.alive):
			continue
		var dx: float = (o.position.x - r.position.x) * fx
		if dx <= 0.0 or dx > 110.0 or absf(o.position.y - r.position.y) > 60.0:
			continue
		if melhor < 0.0 or dx < melhor:
			melhor = dx
	return melhor


## Centro da cabeça da marreta em coordenadas do ROBÔ (pés na origem; x já espelhado pelo lado) — para os testes
## conferirem o contato com a área de acerto do motor.
func marreta_no_robo() -> Vector2:
	if not J.has("cabo0"):
		return Vector2.ZERO
	var c: Vector2 = Transform2D(float(J["ma"]), J["cabo0"]) * _pt("marreta", "centro_cabeca")
	return Vector2(c.x * fx, c.y)


func relatorio() -> Dictionary:
	return {"ms_medio": ms_soma / maxf(float(ms_n), 1.0), "ms_max": ms_max, "quadros": ms_n}
