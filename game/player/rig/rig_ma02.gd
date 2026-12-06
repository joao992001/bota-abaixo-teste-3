extends Node2D
## DV08 · MA02 V2.0 — Marretão articulado com a arte da direção de arte (pacote MA02, art/src/ma02/fonte). EXPERIMENTAL:
## só entra com --ma02 (ou no laboratório --ma02lab). Nada aqui muda física, hitbox, alcance, dano, recarga, hitstop,
## controle ou regra: o rig só LÊ o robô. Base técnica: rig compacto do MP13 (798fff9) + kit docs/manuais/rig.md.
##   1. LEITURA  _le_estado(): copia o estado do robô (só leitura) para S; no laboratório S vem de um roteiro.
##   2. POSE     _alvo(): poses de data/rigs/marretao_ma02.json (neutro e guarda = montagens da MA02, sem mudança;
##               as outras são intenção da BP01–BP03) misturadas pelo estado e pelo RELÓGIO DO MOTOR (atk_t/atk_hit).
##   3. MOLAS    _molas(): inércia do corpo, da marreta e das fitas (borracha).
##   4. JUNTAS   _resolve(): pelve → tronco → pescoço/lenço/cabeça (encaixes da montagem neutra); a MARRETA (rígida) vem
##               primeiro, as mãos fechadas saem das pegas (punho e ponto de pegada separados), e só então os braços;
##               braços e pernas = fitas contínuas (Bézier) ombro→punho e quadril→tornozelo.
##   5. DESENHO  _draw(): camadas da MA02 (bota de frente por cima da perna), rosto com a transformação da cabeça, fitas
##               amostradas pelo comprimento do arco, lenço em malha que deforma em volta do nó, espelho pelo lado.

const TEX_DIR := "robo/ma02/"
const NF := 12   # segmentos de cada fita
const PECA := {
	"bota_distante": ["CA01-06", "bota_longe"], "bota_proxima": ["CA01-06", "bota_perto"],
	"bota_distante_frente": ["CA01-06_frente", "bota_longe"], "bota_proxima_frente": ["CA01-06_frente", "bota_perto"],
	"pelve": ["CA01-03", "pelve"], "tronco": ["CA01-02", "tronco"], "pescoco": ["CA02-05", "pescoco"],
	"antena": ["CA02-04", "antena"], "cabeca": ["CA01-01", "cabeca"], "marreta": ["CA02-03", "marreta"],
}
const PERNA_MAX := 1.25         # LAB02.03/04 · C01: de lado a perna estica no máximo 1,25× o repouso (repouso 15 px)
const GOMOS := 3.5              # LAB02.04 · gomos visíveis por perna (a textura tem 7; antes todos os 7 em 3,8 px de largura)
const PERNA_TAN := 1.6           # LAB02.04 · perna no chão nunca passa de ~58° da vertical (|dx| ≤ 1,6·altura do quadril)
const PELVE_FOLGA := 7.5        # LAB02.04 · no chão o quadril fica pelo menos ~6 px acima do tornozelo (perna nunca deitada)
const BOTA_PONTA := 8.5         # LAB02.03 · C03: da sola (meio) até a ponta / o calcanhar da bota, para girar no apoio certo
const BOTA_CALC := 8.5
const FITA := {"perna_distante": "perna_longe", "perna_proxima": "perna_perto", "braco_distante": "braco_longe", "braco_proximo": "braco_perto"}

static var _cache := {}   # JSON do rig e manifesto lidos UMA vez por sessão (o robô renasce sem ler arquivo)

var r: CharacterBody2D = null
var no_jogo := false
var D := {}
var PC := {}            # código → {tex, xf (textura → peça, px de jogo, pivô na origem), pts{nome: Vector2}}
var TXR := {}           # rosto → textura (mesma tela da cabeça)
var TXC := {}           # código → textura na cor do jogador (variantes geradas por deriva.py)
var IDX := PackedInt32Array()
var IDX_L := PackedInt32Array()
var cor_idx := -1
var S := {}
var pose := {}
var vel_c := {}
var J := {}
var XF := {}
var RB := {}            # fitas: nome → [pontos, uvs]
var fx := 1.0
var t := 0.0
var rosto := "normal"
var rosto_t := 0.0
var topo_y := -100.0
var lab := {}           # laboratório: {"estado": {...}, "pose": nome, "cor": idx}
var reacao := {}
var reacoes_n := 0
var fantasmas: Array = []
var pes_mundo := [Vector2.ZERO, Vector2.ZERO]
var pes_loc := [Vector2.ZERO, Vector2.ZERO]
var passo := [{}, {}]
var fase := 0.0
var corre_k := 0.0
var ar_t := 0.0
var land_t := -1.0
var land_k := 0.0
var mao_k := [0.0, 0.0]          # 0 = fechada na pega · 1 = aberta/livre (troca suave)
var antena := [0.0, 0.0]         # ângulo, velocidade
var lenco := [0.0, 0.0]          # giro das pontas em volta do nó, velocidade
var m_lag := [0.0, 0.0]
var cab_vel_ant := Vector2.ZERO
var cab_pos_ant := Vector2.ZERO
var ok := false
var ms_soma := 0.0
var ms_max := 0.0
var ms_n := 0
var tremor := 0
var flash := 0.0
var hit_visto := false
var snap := false
var alvo_dx := -1.0
var vel_ant := Vector2.ZERO
var acc := Vector2.ZERO
var contato_err := -1.0          # distância face→alvo no último quadro de acerto (px de jogo; testes)
var ss := [0.0, 0.0]             # gelatina do corpo inteiro: estica (+) / achata (−), velocidade (LAB01)
var pes_dec := [Vector2.ZERO, Vector2.ZERO]   # pés no mundo no quadro em que saiu do chão (empurrão do pulo)
var flip_ant := -1.0
var rastro: Array = []
# LAB02 · coreografia dos golpes
var lab_seq_rapido: Array = []   # laboratório: variação do leve por golpe (0 = AL01, 1 = AL02, 2 = AL03); vazio = sequência do motor
var lab_pesado := ""             # laboratório: "AP01" / "AP02"; vazio = PESADO_PADRAO
const PESADO_PADRAO := "AP02"   # LAB02: escolhido (volta completa da marreta, mais rotação do corpo; mesmo ponto de carga)
var efeitos := true              # laboratório: liga/desliga os efeitos visuais do rig (avaliar só o corpo)
var var_rap := 0                 # variação do leve em curso (fixada no início do golpe)
var var_pes := "AP02"
var n_rapidos := 0
var golpe_de := {}               # pose de onde o golpe sai (continuidade: fim do golpe anterior ou cauda)
var alvo_ant := {}
var atk_ant := ""
var atk_t_ant := 0.0
var rabo_de := {}                # cauda visual depois do golpe do motor (volta à guarda sem corte)
var rabo_t := -1.0
var rabo_dur := 0.22
var choques: Array = []          # impactos fixos no mundo: [ponto (mundo), idade, força, no_chao, semente, tipo]
var linhas: Array = []           # linhas de velocidade da cabeça da marreta: [centro local, direção, idade]
var m_c_ant := Vector2.ZERO
var fx_at_ant := -1.0
var tipo_imp := ""             # LAB02.02: "alvo" (pegou alguém/o alvo), "chao" (pesado no chão), "vazio" (no ar)
var lab_alvos: Array = []        # laboratório: alvos de treino desta pista (mesmo critério de acerto do laboratório)
var rabo_espera := 0.0           # LAB02.02: a cauda SEGURA a pose final um instante (é o preparo visual do próximo leve)
var _vz := {}
var alvo_lab := false
var borda := PackedVector2Array()
var borda_c := PackedColorArray()
var borda_pes := false
var impactos_n := 0           # rastro da marretada: [face de cima, face de baixo, idade] (efeito de leitura do golpe)


func setup(robo: CharacterBody2D, arquivo := "marretao_ma02") -> void:
	r = robo
	if not _cache.has(arquivo):   # lido UMA vez por sessão (nunca a cada renascimento no meio da partida)
		_cache[arquivo] = [Data.read_json("data/rigs/%s.json" % arquivo), Data.read_json("assets/robo/ma02/manifesto.json")]
	D = _cache[arquivo][0]
	var man: Dictionary = _cache[arquivo][1]
	for cod in D["pecas"]:
		PC[cod] = _prepara(cod, man)
	for m in D["membros"].values():   # fitas dos membros: só a textura (a geometria é a da curva)
		PC[String(m["tex"])] = {"tex": Data.tex(TEX_DIR + String(m["tex"])), "xf": Transform2D.IDENTITY, "pts": {}}
	for k in D["rostos"]:
		TXR[k] = Data.tex(TEX_DIR + String(D["rostos"][k]))
	for k in NF:
		var a := 2 * k
		IDX.append_array([a, a + 1, a + 3, a, a + 3, a + 2])
	if r != null and r.get("vis") != null:
		usa_cor(int(r.vis.color_idx))
	process_physics_priority = 100   # depois da física do robô, no MESMO quadro (zero atraso de controle)
	z_index = 1
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	ok = true


## Cor do jogador: as peças listadas em cor_jogador trocam o vermelho do conceito pela cor do jogador (-1 = original).
func usa_cor(idx: int) -> void:
	cor_idx = idx
	TXC.clear()
	if idx < 0:
		return
	for cod in D.get("cor_jogador", {}).get("pecas", []):
		var tx := Data.tex(TEX_DIR + "%s_c%d" % [cod, idx % 4])
		if tx != null:
			TXC[String(cod)] = tx


func _v(a) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))


func _prepara(cod: String, man: Dictionary) -> Dictionary:
	var dp: Dictionary = D["pecas"][cod]
	var larg := float(dp["larg"])
	var alt := larg * float(dp["asp"])
	var piv := _v(dp["piv"])
	var tex := Data.tex(TEX_DIR + cod)
	var ts := _v(man[cod]["textura"])
	var pts := {}
	for k in dp["pts"]:
		pts[k] = (_v(dp["pts"][k]) - piv) * Vector2(larg, alt)
	return {"tex": tex, "xf": Transform2D(0.0, Vector2(larg / ts.x, alt / ts.y), 0.0, -piv * Vector2(larg, alt)), "pts": pts}


func _pt(cod: String, p: String) -> Vector2:
	return PC[cod]["pts"][p]

# ───────────────────────────── 1. LEITURA ─────────────────────────────

func _le_estado() -> void:
	if not lab.get("estado", {}).is_empty():
		S = lab["estado"].duplicate()
		return
	var vis = r.vis
	S = {
		"pos": r.global_position, "vel": r.velocity, "chao": r.is_on_floor(), "facing": float(r.facing),
		"atk": String(r.atk), "atk_t": float(r.atk_t), "atk_hit": bool(r.atk_hit), "atk_landed": bool(r.atk_landed),
		"atk_dir": String(r.atk_dir), "carga": float(r.heavy_charge), "hitstop": float(r.hitstop),
		"esquiva": float(r.dodge_t), "esq_dir": r.dodge_dir if r.get("dodge_dir") != null else Vector2(r.facing, 0),
		"atordoado": float(r.stun_t), "vivo": bool(r.alive), "land_v": float(r.land_v), "protecao": float(r.guard_t),
		"rolando": bool(vis.tumbling), "giro": float(vis.tumble), "combo": int(r.get("combo_i")) if r.get("combo_i") != null else 0,
		"baixo": PlayerInput.held(int(r.pid), "down") if r.get("active") else false,
		"flip": float(vis.flip_t) if vis.get("flip_t") != null else -1.0,
		"expr": String(vis.expression), "vitoria": String(vis.expression) == "vitoria" or bool(r.get("finished")),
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
	Perf.add("rig_ma02", _pf)


## Um quadro do rig (o laboratório chama direto, quadro a quadro, sem física).
func passo_rig(dt: float) -> void:
	_le_estado()
	# quadro do acerto do MOTOR: a pose de contato entra INTEIRA neste quadro (sem mola) — a face toca o alvo no quadro
	# em que o golpe acerta, mesmo que o congelamento (hitstop) comece junto
	var acerto: bool = String(S.get("atk", "")) != "" and bool(S.get("atk_hit", false))
	if not acerto:
		hit_visto = false
		alvo_dx = -1.0
	elif not hit_visto and not pose.is_empty():
		hit_visto = true
		alvo_dx = _alvo_perto()
		snap = true
		_vira()
		var alvo_h := _alvo(dt)
		_molas(alvo_h, dt)
		_resolve()
		snap = false
		_secundario(dt)
		_resolve_xf()
		_rastro(0.0)
		_impacto()
		queue_redraw()
		return
	if float(S.get("hitstop", 0.0)) > 0.0 and not pose.is_empty():   # congelamento do MOTOR: pose parada, tremor de 1 px
		tremor += 1
		queue_redraw()
		return
	tremor = 0
	t += dt
	_vira()
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	acc = acc.lerp((v - vel_ant) / dt, 0.35)
	vel_ant = v
	var alvo := _alvo(dt)
	var vy0 := float(v.y)
	var ss_alvo := float(alvo.get("ss", 0.0))
	if not bool(S.get("chao", true)) and float(S.get("flip", -1.0)) < 0.0 and String(S.get("atk", "")) == "":
		ss_alvo += clampf(absf(vy0) / 9000.0, 0.0, 0.1)
	ss[1] = _mola_impl(float(ss[0]), float(ss[1]), ss_alvo, TAU * float(D["molas"].get("ss_f", 4.6)), float(D["molas"].get("ss_z", 0.3)), dt)
	ss[0] = clampf(float(ss[0]) + float(ss[1]) * dt, -0.28, 0.3)
	_molas(alvo, dt)
	_resolve()
	_secundario(dt)
	_resolve_xf()
	_rastro(dt)
	var fl := float(S.get("flip", -1.0))
	if fl > 0.15 and fl < 0.6 and int(t * 60.0) % 4 == 0:
		fantasma(0.18)
	flash = maxf(flash - dt * 6.0, 0.0)
	for f_ in fantasmas:
		f_[3] = float(f_[3]) + dt
	fantasmas = fantasmas.filter(func(f_): return float(f_[3]) < 0.28)
	queue_redraw()


func _vira() -> void:
	var f := float(S.get("facing", 1.0))
	if f != 0.0:
		if signf(f) != fx and bool(S.get("chao", true)) and absf(float((S.get("vel", Vector2.ZERO) as Vector2).x)) > 60.0:
			ss[1] = float(ss[1]) - 2.2   # virada correndo: o corpo amassa na troca de lado
		fx = signf(f)

# ───────────────────────────── 2. POSE-ALVO ─────────────────────────────

func _pose(nome: String) -> Dictionary:
	return D["poses"][nome] if D["poses"].has(nome) else D["poses"]["guarda"]


func _mix(a: Dictionary, b: Dictionary, k: float) -> Dictionary:
	k = clampf(k, 0.0, 1.0)
	var o := a.duplicate()   # rasa: valores são SUBSTITUÍDOS, nunca alterados no lugar (as poses do JSON ficam intactas)
	for key in b:
		if key == "contato" or key == "contato_k":
			continue
		if not a.has(key):
			o[key] = b[key]
			continue
		o[key] = _mix_v(a[key], b[key], k)
	# contato (face da marreta presa a um ponto): entra e SAI com peso, nunca de uma vez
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


func _mix_v(va, vb, k: float):
	if (va is float or va is int) and (vb is float or vb is int):
		return lerpf(float(va), float(vb), k)
	if va is Array and vb is Array and va.size() == vb.size() and va.size() > 0:
		if va[0] is float or va[0] is int:
			var o := []
			for i in va.size():
				o.append(lerpf(float(va[i]), float(vb[i]), k))
			return o
		if va[0] is Array:
			var o2 := []
			for i in va.size():
				o2.append(_mix_v(va[i], vb[i], k))
			return o2
	if va is Dictionary and vb is Dictionary:
		var od: Dictionary = va.duplicate()
		for kk in vb:
			od[kk] = _mix_v(va[kk], vb[kk], k) if va.has(kk) else vb[kk]
		return od
	return vb if k >= 0.5 else va


func _ease_out(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return 1.0 - (1.0 - x) * (1.0 - x)


func _ease_in(x: float) -> float:
	x = clampf(x, 0.0, 1.0)
	return x * x


## Pose-alvo do quadro. "rigida" = sem mola no corpo (golpes: a pose É a do relógio do motor).
func _alvo(dt: float) -> Dictionary:
	if lab.has("pose"):
		var pf: Dictionary = _pose(String(lab["pose"])).duplicate()
		pf["rigida"] = true
		_pes_da_pose(pf, dt, true)
		return pf
	var chao: bool = S.get("chao", true)
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	var vx := float(v.x) * fx
	var atk := String(S.get("atk", ""))
	if chao:
		if ar_t > 0.12 or float(S.get("land_v", 0.0)) > 300.0:
			if ar_t > 0.0:
				land_t = 0.0
				land_k = clampf(maxf(float(S.get("land_v", 0.0)), absf(float(vel_ant.y))) / 1100.0, 0.35, 1.0)
				ss[1] = float(ss[1]) - 6.0 * land_k   # aterrissou: achata e volta com rebote
		ar_t = 0.0
	else:
		if ar_t == 0.0:   # saiu do chão neste quadro: pés ficam no apoio até a perna esticar (empurrão)
			pes_dec = [pes_mundo[0], pes_mundo[1]]
			if float((S.get("vel", Vector2.ZERO) as Vector2).y) < -200.0:
				ss[1] = float(ss[1]) + 3.2
		ar_t += dt
	var fl := float(S.get("flip", -1.0))
	if fl >= 0.0 and (flip_ant < 0.0 or fl < flip_ant):   # pulo duplo começou: estica forte
		ss[1] = float(ss[1]) + 4.5
	flip_ant = fl
	if land_t >= 0.0:
		land_t += dt
		if land_t > 0.22:
			land_t = -1.0
	if reacao.size() > 0:
		reacao["t"] = float(reacao["t"]) + dt
	var p: Dictionary
	var esq := float(S.get("esquiva", 0.0))
	if not bool(S.get("vivo", true)):
		p = _pose("arremesso").duplicate()
		p["rosto"] = "eliminado"
	elif bool(S.get("rolando", false)) or (reacao.get("tipo", "") == "arremesso" and float(reacao["t"]) < 0.5 and not chao):
		p = _mix(_pose("dano_pesado"), _pose("arremesso"), smoothstep(0.0, 0.14, float(reacao.get("t", 1.0))))
	elif esq > 0.0:
		var k := 1.0 - esq / float(Data.ctrl.get("esquiva", {}).get("duracao", 0.17))
		if k < 0.08 and float(ss[0]) > -0.05:
			ss[1] = float(ss[1]) - 2.5   # saída da esquiva: amassa e dispara
		var ed: Vector2 = S.get("esq_dir", Vector2(fx, 0))
		var nome := "esquiva_ar" if not chao else ("esquiva_tras" if float(ed.x) * fx < -0.1 else "esquiva")
		p = _mix(_pose(nome), _locomocao(vx, chao, dt), smoothstep(0.7, 1.0, k))
		p["rigida"] = k < 0.25
	elif atk != "":
		if atk_ant == "" or float(S.get("atk_t", 0.0)) < atk_t_ant - 0.0001:   # começou um golpe (inclusive encadeado)
			_inicio_golpe(atk)
		p = _golpe(atk)
	elif reacao.get("tipo", "") == "leve" and float(reacao["t"]) < 0.26:
		var k := float(reacao["t"]) / 0.26
		p = _mix(_pose("dano"), _pose("guarda"), smoothstep(0.35, 1.0, k))
	elif reacao.get("tipo", "") == "arremesso" and chao and float(reacao["t"]) < 0.9:
		if not reacao.has("t_chao"):
			reacao["t_chao"] = 0.0
		reacao["t_chao"] = float(reacao["t_chao"]) + dt
		var k := float(reacao["t_chao"]) / 0.45
		if absf(vx) > 120.0 or k >= 1.0:   # controle de volta: corta a recuperação (nunca atrasa o comando)
			reacao.clear()
			p = _locomocao(vx, chao, dt)
		else:
			p = _mix(_pose("levanta"), _pose("guarda"), smoothstep(0.55, 1.0, k))
	elif float(S.get("atordoado", 0.0)) > 0.0 and chao:
		p = _mix(_pose("guarda"), _pose("levanta"), 0.7)
		p["rosto"] = "susto"
	elif bool(S.get("vitoria", false)) and chao and absf(vx) < 60.0:
		p = _comemora()
	else:
		p = _locomocao(vx, chao, dt)
	if atk == "" and atk_ant != "" and not alvo_ant.is_empty():   # o golpe do motor acabou: a cauda leva a pose até a guarda
		rabo_de = alvo_ant.duplicate()
		rabo_de.erase("contato")
		rabo_t = 0.0
		rabo_dur = 0.3 if atk_ant == "pesado" or (atk_ant == "rapido" and var_rap == 2) else 0.22
		rabo_espera = 0.05 if atk_ant == "pesado" else (0.06 if var_rap == 2 else 0.13)
	if rabo_t >= 0.0:
		rabo_t += dt
		var corre := absf(vx) > 150.0
		var esp := 0.0 if corre else rabo_espera
		if atk != "" or esq > 0.0 or not reacao.is_empty() or not chao or rabo_t >= esp + rabo_dur:
			rabo_t = -1.0
		else:   # segura a pose final (assenta 15%) e só então volta à guarda
			var kr := 0.15 * smoothstep(0.0, esp, rabo_t) if rabo_t < esp else 0.15 + 0.85 * smoothstep(0.0, 1.0, (rabo_t - esp) / (rabo_dur * (0.5 if corre else 1.0)))
			p = _mix(rabo_de, p, kr)
	if land_t >= 0.0 and chao and atk == "" and esq <= 0.0:
		var kl := land_k * (1.0 - smoothstep(0.03, 0.22, land_t))
		p = _mix(p, _pose("aterrissa"), kl)
	_pes_da_pose(p, dt, false)
	atk_ant = atk
	atk_t_ant = float(S.get("atk_t", 0.0))
	alvo_ant = p
	return p


## Início de um golpe: guarda a pose de onde ele sai (continuidade) e fixa a variação da coreografia.
func _inicio_golpe(atk: String) -> void:
	golpe_de = alvo_ant.duplicate() if not alvo_ant.is_empty() else _pose("guarda").duplicate()
	golpe_de.erase("contato")
	golpe_de.erase("contato_k")
	rabo_t = -1.0
	tipo_imp = ""
	if atk == "rapido":
		var_rap = clampi(int(S.get("combo", 0)), 0, 2)
		if not lab_seq_rapido.is_empty():
			var_rap = int(lab_seq_rapido[n_rapidos % lab_seq_rapido.size()])
		n_rapidos += 1
	else:
		var_pes = lab_pesado if lab_pesado != "" else PESADO_PADRAO


func _locomocao(vx: float, chao: bool, dt: float) -> Dictionary:
	var vmax := float(Data.ctrl.get("max_run", 576.0))
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	if not chao:
		# subida → ápice (pendura) → queda; o empurrão sai do agachado com os pés ainda no apoio (ver _pes_da_pose)
		var vy := float(v.y)
		var p: Dictionary
		if vy < -150.0:
			p = _mix(_pose("sobe"), _pose("topo"), smoothstep(-650.0, -150.0, vy))
		else:
			p = _mix(_pose("topo"), _pose("cai"), smoothstep(-150.0, 500.0, vy))
		var fl := float(S.get("flip", -1.0))
		if ar_t < 0.13 and vy < -200.0 and fl < 0.0:
			p = _mix(_pose("impulso"), p, _ease_out(ar_t / 0.13))
		if fl >= 0.0:   # pulo duplo: chute curto, encolhe abraçado à marreta durante a cambalhota, abre para cair
			var kt := smoothstep(0.0, 0.22, fl) * (1.0 - smoothstep(0.62, 0.95, fl))
			p = _mix(p, _pose("pulo2"), kt)
		p["rosto"] = "susto" if vy > 1150.0 else ("esforco" if vy < -300.0 or fl >= 0.0 else "normal")
		return p
	corre_k = lerpf(corre_k, clampf((absf(vx) - 30.0) / (vmax * 0.6), 0.0, 1.0), minf(dt * 12.0, 1.0))
	var p := _mix(_pose("guarda"), _pose("corrida"), corre_k)
	var dec := -float(acc.x) * signf(float(v.x)) if absf(float(v.x)) > 60.0 else 0.0
	var kf := smoothstep(900.0, 2600.0, dec) * smoothstep(80.0, 260.0, absf(float(v.x)))
	if kf > 0.01:
		p = _mix(p, _pose("freada"), kf)
	if bool(S.get("baixo", false)) and absf(vx) < 80.0:
		p = _mix(p, _pose("agacha"), 1.0)
	# REPOUSO vivo: respiração com cada parte atrasada da anterior (bacia → tronco → cabeça → marreta → antena),
	# peso trocando de perna devagar e uma olhada de vez em quando
	var idl := 1.0 - corre_k
	var w := t * 2.4
	var olha := smoothstep(0.0, 0.25, fposmod(t, 5.3)) - smoothstep(1.1, 1.45, fposmod(t, 5.3))
	p["bacia"] = [float(p["bacia"][0]) + sin(t * 0.8) * 1.4 * idl, float(p["bacia"][1]) + sin(w) * 1.1 * idl]
	p["tronco"] = float(p.get("tronco", 0.0)) + sin(w - 0.7) * 2.2 * idl
	p["cabeca"] = float(p.get("cabeca", 0.0)) + (sin(w - 1.5) * 2.6 - olha * 9.0) * idl
	p["m_ang"] = float(p["m_ang"]) + sin(w - 1.2) * 3.5 * idl
	p["antena"] = float(p.get("antena", 0.0)) + sin(w - 2.3) * 8.0 * idl
	# CORRIDA: o tronco bombeia a cada passo, a cabeça compensa atrasada, a marreta quica depois do corpo;
	# acelerando o corpo inclina para a frente (transferência de peso)
	var ph := fase * TAU * 2.0
	p["tronco"] = float(p["tronco"]) + (sin(ph) * 3.5 + clampf(float(acc.x) * fx / 2600.0, -1.0, 1.0) * 9.0) * corre_k
	p["cabeca"] = float(p["cabeca"]) - sin(ph - 0.7) * 3.5 * corre_k
	p["m_pos"] = [float(p["m_pos"][0]), float(p["m_pos"][1]) + cos(ph - 0.9) * 2.5 * corre_k]
	p["m_ang"] = float(p["m_ang"]) + sin(ph - 1.1) * 7.0 * corre_k
	if corre_k < 0.5:
		p["rosto"] = "normal"
	return p


func _comemora() -> Dictionary:
	var p: Dictionary = _pose("comemora").duplicate()
	var k := fposmod(t * 1.6, 1.0)
	var pulo := -absf(sin(k * PI)) * 4.0
	p["bacia"] = [float(p["bacia"][0]), float(p["bacia"][1]) + pulo]
	var lv: Array = p.get("livre", [[0, 0], [10, -16]])
	p["livre"] = [lv[0], [float(lv[1][0]) + sin(t * 9.0) * 2.0, float(lv[1][1]) + cos(t * 9.0) * 1.5]]
	p["pes"] = [[-12, pulo * 0.7], [14, pulo * 0.7]]
	return p


## Golpes no RELÓGIO DO MOTOR: a pose de contato aparece no quadro em que o motor marca o impacto (atk_hit).
func _golpe(atk: String) -> Dictionary:
	var at := float(S.get("atk_t", 0.0))
	var hit: bool = S.get("atk_hit", false)
	var p := _golpe_em(atk, at, hit)
	# SOBREPOSIÇÃO (LAB01): quadril, tronco e pés chegam ~2 quadros ANTES da marreta (o corpo puxa, a ferramenta vem
	# atrás como chicote); a marreta segue o relógio exato do motor; cabeça e antena atrasam pela mola própria
	var cf: Dictionary = Data.ctrl.get("ataque_rapido" if atk == "rapido" else "ataque_pesado", {})
	var prep := float(cf.get("preparo", 0.05 if atk == "rapido" else 0.4))
	var lead := 0.034 if atk == "pesado" else 0.017
	var pb := _golpe_em(atk, at + lead, hit or at + lead >= prep)
	for k in ["bacia", "ab", "tronco", "pes", "pe_ang", "ss"]:
		if pb.has(k):
			p[k] = pb[k]
	return p


func _golpe_em(atk: String, at: float, hit: bool) -> Dictionary:
	var dirg := String(S.get("atk_dir", "frente"))
	var cf: Dictionary = Data.ctrl.get("ataque_rapido" if atk == "rapido" else "ataque_pesado", {})
	var prep := float(cf.get("preparo", 0.05 if atk == "rapido" else 0.4))
	var ativo := float(cf.get("ativo", 0.06 if atk == "rapido" else 0.07))
	var rec := float(cf.get("recupera", 0.13)) if atk == "rapido" else float(cf.get("recupera_acerto" if bool(S.get("atk_landed", false)) else "recupera_erro", 0.5))
	var p: Dictionary
	if atk == "rapido":
		if dirg == "frente":   # LAB02: três leves coreografados (trilhas de poses-chave no relógio do motor)
			var n: String = ["al1", "al2", "al3"][var_rap]
			if not hit:
				p = _trilha([[0.0, "_de"], [prep * 0.6, n + "_prep", "out"], [prep, n + "_hit", "in3"]], at)
			else:
				var ts := ativo + (0.07 if var_rap == 2 else 0.04)
				var sg := ("_v:" if tipo_imp == "vazio" else "") + n + "_seg"   # no vazio nada segura a marreta: passa do ponto
				p = _trilha([[0.0, n + "_hit"], [0.035 if tipo_imp != "vazio" else 0.0, n + "_hit", "lin"], [ts, sg, "out"], [ativo + rec, n + "_fim", "io"]], at - prep)
				p["rec"] = at - prep > ativo
			p["golpe"] = true
			return p
		var nn := "rapido_cima" if dirg == "cima" else "rapido"
		var prep_p: Dictionary = _pose(nn + "_prep") if D["poses"].has(nn + "_prep") else _pose("rapido_prep")
		var hit_p: Dictionary = _pose("rapido_baixo_hit") if dirg == "baixo" else _pose(nn + "_hit")
		if not hit:
			p = _mix(_pk("_de"), prep_p, _ease_out(at / maxf(prep * 0.66, 0.001)))
		else:
			var kr := (at - prep - ativo) / maxf(rec, 0.001)
			if dirg == "cima" or dirg == "baixo":   # golpe vertical: volta direto para a guarda
				p = _mix(hit_p, _pose("guarda"), smoothstep(0.0, 1.0, kr))
			else:
				p = _mix(hit_p, _pose("rapido_rec"), smoothstep(0.0, 0.45, kr))
				p = _mix(p, _pose("guarda"), smoothstep(0.45, 1.0, kr))
			p["rec"] = kr > 0.0
		p["golpe"] = true
		return p
	# pesado: AP01 (descendente com preparo amplo) ou AP02 (preparo circular); carga presa em 0,85·preparo
	var carga := float(S.get("carga", 0.0))
	var topo := prep * 0.85
	if not hit:
		if carga > 0.0 and at >= topo - 0.001:   # segurando: treme, arqueia e ergue mais (tensão máxima)
			var kc := clampf(carga / 0.8, 0.0, 1.0)
			p = _pose("pesado_prep").duplicate()
			p["bacia"] = [float(p["bacia"][0]) - 2.0 * kc + sin(t * 70.0) * 0.6 * kc, float(p["bacia"][1]) + 2.0 * kc]
			p["tronco"] = float(p["tronco"]) - 8.0 * kc
			p["cabeca"] = float(p["cabeca"]) + 6.0 * kc + sin(t * 55.0) * 2.0 * kc
			p["m_ang"] = float(p["m_ang"]) - 10.0 * kc
			p["ss"] = float(p.get("ss", 0.0)) + 0.05 * kc
			p["rosto"] = "esforco"
		elif var_pes == "AP02":
			p = _trilha([[0.0, "_de"], [0.07, "ap2_a", "out"], [0.16, "ap2_b", "io"], [0.25, "ap2_c", "io"], [topo, "pesado_prep", "out"],
				[prep - 0.035, "pesado_desce", "in"], [prep, "pesado_hit", "in3"]], at)
		else:
			p = _trilha([[0.0, "_de"], [0.09, "pesado_ante", "out"], [0.2, "ap1_ergue", "io"], [topo, "pesado_prep", "out"],
				[prep - 0.035, "pesado_desce", "in"], [prep, "pesado_hit", "in3"]], at)
	else:
		var hit_n := "pesado_cima_hit" if dirg == "cima" else "pesado_hit"
		var kr := (at - prep - ativo) / maxf(rec, 0.001)
		if dirg == "cima":   # pesado para cima: desce a marreta pela frente até a guarda (sem passar pelo chão)
			p = _pose(hit_n).duplicate() if kr <= 0.0 else _mix(_pose(hit_n), _pose("guarda"), smoothstep(0.0, 1.0, kr))
		else:
			var t_seg := ativo + minf(0.06, rec * 0.3)
			var sgp := "_v:pesado_seg" if tipo_imp == "vazio" else "pesado_seg"
			p = _trilha([[0.0, hit_n], [0.045, hit_n, "lin"], [t_seg, sgp, "out"], [t_seg + minf(0.08, rec * 0.2), sgp, "lin"],
				[ativo + rec * 0.6, "pesado_rec", "io"], [ativo + rec, "pesado_fim", "io"]], at - prep)
		if bool(S.get("atk_landed", false)) and kr > 0.0 and kr < 0.6:
			p["rosto"] = "vitoria"
		p["rec"] = kr > 0.0
	p["golpe"] = true
	return p


func _pk(nome: String) -> Dictionary:
	if nome == "_de":
		return golpe_de if not golpe_de.is_empty() else _pose("guarda")
	if nome.begins_with("_v:"):   # golpe no VAZIO: a continuação passa do ponto (marreta, tronco e giro) e o rosto assusta
		var k := nome.substr(3)
		if not _vz.has(k):
			var q: Dictionary = _pose(k).duplicate()
			var hn := k.replace("_seg", "_hit")
			var mh := float(_pose(hn).get("m_ang", q["m_ang"])) if D["poses"].has(hn) else float(q["m_ang"]) - 20.0
			q["m_ang"] = float(q["m_ang"]) + wrapf(float(q["m_ang"]) - mh, -180.0, 180.0) * 0.35
			q["tronco"] = float(q.get("tronco", 0.0)) + 9.0
			q["cabeca"] = float(q.get("cabeca", 0.0)) - 6.0
			q["giro"] = float(q.get("giro", 0.0)) + 4.0
			q["rosto"] = "susto"
			q.erase("contato")
			_vz[k] = q
		return _vz[k]
	return _pose(nome)


## Curvas de chegada numa pose-chave: in (acelera), in3 (explode), out (freia), io (suave), lin.
func _curva(c: String, k: float) -> float:
	match c:
		"in": return k * k
		"in3": return k * k * k
		"out": return 1.0 - (1.0 - k) * (1.0 - k)
		"lin": return k
	return smoothstep(0.0, 1.0, k)


## Trilha de poses-chave: [[tempo, pose, curva de chegada]]; a marreta segue o arco mais curto ENTRE duas chaves
## (a volta grande do AP02 é feita por chaves intermediárias).
func _trilha(ch: Array, tt: float) -> Dictionary:
	if tt <= float(ch[0][0]):
		return _pk(String(ch[0][1]))
	for i in range(1, ch.size()):
		if tt <= float(ch[i][0]) or i == ch.size() - 1:
			var t0 := float(ch[i - 1][0])
			var k := clampf((tt - t0) / maxf(float(ch[i][0]) - t0, 0.0001), 0.0, 1.0)
			k = _curva(String(ch[i][2]) if ch[i].size() > 2 else "io", k)
			var a := _pk(String(ch[i - 1][1]))
			var b := _pk(String(ch[i][1]))
			if a.has("m_ang") and b.has("m_ang"):
				var da := float(a["m_ang"])
				var db := da + wrapf(float(b["m_ang"]) - da, -180.0, 180.0)
				if db != float(b["m_ang"]):
					b = b.duplicate()
					b["m_ang"] = db
			return _mix(a, b, k)
	return _pk(String(ch[ch.size() - 1][1]))


## Pés: no chão ficam PLANTADOS no mundo e dão passos (ou seguem o ciclo da corrida, sincronizado com a velocidade);
## no ar seguem a pose. Saída em pose["pes"] (local).
## LAB02.03 · C01/C04: o alvo de cada pé no chão fica ao ALCANCE da perna a partir do quadril da pose (≤ PERNA_MAX), então o
## pé plantado dá um passo para um lugar que a perna alcança (em vez de esticar a perna até 2× ou arrastar o pé).
func _alcance_pes(p: Dictionary, alvo: Array) -> void:
	var L := float(D["membros"]["perna"]["L"]) * 0.96
	var bac := _v(p.get("bacia", [0, -24]))
	var ab := deg_to_rad(float(p.get("ab", 0.0)))
	var tq := Transform2D(ab, bac)
	var pa: Array = p.get("pe_ang", [0, 0])
	for i in 2:
		var hp: Vector2 = tq * _pt("CA01-03", "hip_near" if i == 0 else "hip_far")
		var tz: Vector2 = _tornozelo(alvo[i], deg_to_rad(float(pa[i])), float(alvo[i].y) > -1.5)[1]
		var dy := tz.y - hp.y
		var Lh := L * PERNA_MAX
		var R := minf(sqrt(maxf(Lh * Lh - dy * dy, 16.0)), maxf(PERNA_TAN * dy, 4.0))
		alvo[i] = Vector2(alvo[i].x + clampf(tz.x, hp.x - R, hp.x + R) - tz.x, alvo[i].y)


## Sola → [sola depois do giro do pé, tornozelo]. No chão a bota gira na PONTA (calcanhar sobe, +) ou no CALCANHAR.
func _tornozelo(pe: Vector2, pa: float, no_chao: bool) -> Array:
	if no_chao and absf(pa) > 0.001:
		var piv := pe + Vector2(BOTA_PONTA if pa > 0.0 else -BOTA_CALC, 0.0)
		pe = piv + (pe - piv).rotated(pa)
	return [pe, pe - _v(D["monta"]["sola"]).rotated(pa)]


## C01: comprimento máximo da perna pela direção — de lado 1,4× (nunca a perna "esparramada"), na vertical até 1,65×
## (o esticão cartunesco para cima, nos pulos e no golpe ascendente).
func _perna_max(d: Vector2) -> float:
	var c2 := d.y * d.y / maxf(d.length_squared(), 0.001)
	return float(D["membros"]["perna"]["L"]) * (PERNA_MAX + 0.2 * c2)


func _pes_da_pose(p: Dictionary, dt: float, fixo: bool) -> void:
	var base_pes: Array = p.get("pes", _pose("guarda")["pes"])
	var alvo := [_v(base_pes[0]), _v(base_pes[1])]
	var pos: Vector2 = S.get("pos", Vector2.ZERO)
	var chao: bool = S.get("chao", true)
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	if fixo or not chao or float(S.get("esquiva", 0.0)) > 0.0:
		var emp := 0.0   # empurrão: nos primeiros quadros do pulo os pés ficam onde estavam (a perna estica e só então solta)
		if not chao and not fixo and float(S.get("flip", -1.0)) < 0.0 and float(v.y) < -200.0:
			emp = 1.0 - smoothstep(0.02, 0.1, ar_t)
		for i in 2:
			pes_loc[i] = alvo[i] if fixo or not chao else (pes_loc[i] as Vector2).lerp(alvo[i], minf(dt * 30.0, 1.0))
			if emp > 0.0:
				pes_loc[i] = (pes_loc[i] as Vector2).lerp(((pes_dec[i] as Vector2) - pos) * Vector2(fx, 1.0), emp)
			pes_mundo[i] = pos + Vector2((pes_loc[i] as Vector2).x * fx, (pes_loc[i] as Vector2).y)
			passo[i] = {}
		p["pes"] = [[pes_loc[0].x, pes_loc[0].y], [pes_loc[1].x, pes_loc[1].y]]
		return
	var C: Dictionary = D["corrida"]
	var vx := absf(float(v.x))
	if corre_k > 0.25 and vx > 60.0:
		# ciclo: meia passada A e cadência crescem com a velocidade; apoio linear (pé parado no mundo), voo em arco
		var vmax := float(Data.ctrl.get("max_run", 576.0))
		var A := lerpf(6.0, float(C["meia_passada_max"]), clampf(vx / vmax, 0.0, 1.0))
		var freq := lerpf(float(C["freq_min"]), float(C["freq_max"]), clampf(vx / vmax, 0.0, 1.0))
		var duty := clampf((2.0 * A / maxf(vx, 1.0)) * freq, float(C.get("duty_min", 0.22)), float(C["duty_max"]))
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
			pes_mundo[i] = pos + Vector2((pes_loc[i] as Vector2).x * fx, (pes_loc[i] as Vector2).y)
			passo[i] = {}
		var qk := absf(sin(fase * TAU * 2.0))
		p["bacia"] = [float(p["bacia"][0]), float(p["bacia"][1]) - qk * float(C["quique"])]
		p["pe_ang"] = [-14.0 * sin(fase * TAU), -14.0 * sin(fase * TAU + PI)]
	else:
		_alcance_pes(p, alvo)
		for i in 2:
			var loc: Vector2 = ((pes_mundo[i] as Vector2) - pos) * Vector2(fx, 1.0)
			if float(alvo[i].y) < -1.5:   # LAB02.03 · C04: pé erguido DE PROPÓSITO pela coreografia (sai do chão e volta)
				passo[i] = {}
				pes_loc[i] = loc.lerp(alvo[i], minf(dt * 22.0, 1.0))
				pes_mundo[i] = pos + Vector2((pes_loc[i] as Vector2).x * fx, (pes_loc[i] as Vector2).y)
				continue
			if (passo[i] as Dictionary).is_empty() and loc.y < -0.5:   # descendo de um erguido: pousa com passo curto
				passo[i] = {"de": loc, "para": alvo[i], "u": 0.4}
			if (passo[i] as Dictionary).is_empty():
				pes_loc[i] = Vector2(loc.x, 0.0)
				var outro_no_ar: bool = not (passo[1 - i] as Dictionary).is_empty()
				if loc.distance_to(alvo[i]) > 6.0 and not outro_no_ar:
					passo[i] = {"de": loc, "para": alvo[i], "u": 0.0}
			if not (passo[i] as Dictionary).is_empty():
				var ps: Dictionary = passo[i]
				ps["para"] = alvo[i]
				ps["u"] = float(ps["u"]) + dt / 0.1
				var u := clampf(float(ps["u"]), 0.0, 1.0)
				pes_loc[i] = (ps["de"] as Vector2).lerp(ps["para"], smoothstep(0.0, 1.0, u)) + Vector2(0, -sin(u * PI) * 4.0)
				if u >= 1.0:
					passo[i] = {}
			pes_mundo[i] = pos + Vector2((pes_loc[i] as Vector2).x * fx, (pes_loc[i] as Vector2).y)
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
	var vv := _mola_impl(x, float(vel_c[k]), alvo_v, TAU * f, z, dt)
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
	var gol: bool = a.get("golpe", false)
	var fc := 60.0 if rig else (16.0 if gol else float(M["corpo_f"]))
	var zc := 1.0 if rig else (0.7 if gol else float(M["corpo_z"]))
	var fm := 60.0 if rig or (gol and not a.get("rec", false)) else (11.0 if gol else float(M["marreta_f"]))
	var zm := 1.0 if rig or (gol and not a.get("rec", false)) else (0.4 if gol else float(M["marreta_z"]))
	var b := _v(a["bacia"])
	_mola_v("bx", b.x, fc, zc, dt)
	_mola_v("by", b.y, fc, zc, dt)
	_mola_v("ab", deg_to_rad(float(a.get("ab", 0.0))), fc, zc, dt)
	_mola_v("tronco", deg_to_rad(float(a.get("tronco", 0.0))), fc, zc, dt)
	var lp := lab.has("pose")
	_mola_v("cabeca", deg_to_rad(float(a.get("cabeca", 0.0))), 60.0 if lp else float(M.get("cabeca_f", 6.0)), 1.0 if lp else float(M.get("cabeca_z", 0.42)), dt)
	var te := _v(a.get("t_extra", [0, 0]))
	_mola_v("tex", te.x, fc, 1.0, dt)
	_mola_v("tey", te.y, fc, 1.0, dt)
	var mp := _v(a["m_pos"])
	_mola_v("mx", mp.x, fm, zm, dt)
	_mola_v("my", mp.y, fm, zm, dt)
	var ma := deg_to_rad(float(a["m_ang"]))
	if pose.has("ma"):   # ângulo pelo caminho mais curto
		ma = float(pose["ma"]) + wrapf(ma - float(pose["ma"]), -PI, PI)
	_mola_v("ma", ma, fm, zm, dt)
	_mola_v("giro", deg_to_rad(float(a.get("giro", 0.0))), fc, zc, dt)
	_mola_v("ant", deg_to_rad(float(a.get("antena", 0.0))), 60.0 if lp else 5.0, 1.0 if lp else 0.35, dt)
	# fitas: a curvatura também tem mola (a borracha balança um pouco depois do corpo)
	var fb := 60.0 if rig else (20.0 if gol else float(M.get("membro_f", 7.5)))
	var zb := 1.0 if rig else (0.6 if gol else float(M.get("membro_z", 0.42)))
	var cv: Dictionary = a.get("curva", _pose("guarda")["curva"])
	for nome in cv:
		_mola_v("cb_" + nome, float(cv[nome][0]), fb, zb, dt)
		_mola_v("cs_" + nome, float(cv[nome][1]), fb, zb, dt)
	var maos: Array = a.get("maos", ["pega", "pega"])
	var lv: Array = a.get("livre", [[0, 0], [0, 0]])
	var pa: Array = a.get("pe_ang", [0, 0])
	for i in 2:
		var quer := 1.0 if String(maos[i]) != "pega" else 0.0
		mao_k[i] = quer if snap or rig and lab.has("pose") else move_toward(float(mao_k[i]), quer, dt * 8.0)
		_mola_v("lx%d" % i, float(lv[i][0]), fc, zc, dt)
		_mola_v("ly%d" % i, float(lv[i][1]), fc, zc, dt)
		_mola_v("pa%d" % i, deg_to_rad(float(pa[i])), fc, 1.0, dt)
	pose["pes"] = a["pes"]
	pose["atras"] = bool(a.get("atras", false))
	pose["contato"] = a.get("contato", {})
	pose["contato_k"] = float(a.get("contato_k", 1.0))
	pose["sem_marreta"] = bool(a.get("sem_marreta", false))
	pose["punho_livre"] = a.get("punho_livre", [])
	pose["mao_livre_ang"] = a.get("mao_livre_ang", [])
	var rr := String(a.get("rosto", "normal"))
	# rostos do visual oficial que valem por cima da pose (eventos do jogo)
	var ex := String(S.get("expr", ""))
	if ex == "eliminado" or ex == "vitoria":
		rr = ex
	elif ex == "susto" and String(S.get("atk", "")) == "":
		rr = "susto"
	elif ex == "piscar" and rr == "normal":
		rr = "piscar"
	if lab.has("rosto"):   # laboratório: rosto forçado
		rr = String(lab["rosto"])
	if rr != rosto:
		rosto_t += dt
		if rosto_t > 0.05 or rig or gol:     # rosto muda por evento, sem piscar entre dois
			rosto = rr
			rosto_t = 0.0
	else:
		rosto_t = 0.0

# ───────────────────────────── 4. JUNTAS ─────────────────────────────

func _resolve() -> void:
	var M: Dictionary = D["monta"]
	var bac := Vector2(float(pose["bx"]), float(pose["by"]))
	var ab := float(pose["ab"])
	# LAB02.03 · GIRO só do corpo de cima (pelve para cima, marreta junto): balança sobre o pé da frente (+) ou o de trás (−);
	# os pés ficam plantados (antes o corpo INTEIRO girava e o pé de apoio saía do chão)
	var gi := float(pose.get("giro", 0.0))
	if absf(gi) > 0.002:
		var pv := bac
		if bool(S.get("chao", true)):
			var p0 := _v(pose["pes"][0])
			var p1 := _v(pose["pes"][1])
			pv = Vector2(maxf(p0.x, p1.x) if gi > 0.0 else minf(p0.x, p1.x), 0.0)
		bac = pv + (bac - pv).rotated(gi)
		ab += gi
	if bool(S.get("chao", true)):   # LAB02.04 · pelve mínima (suave): as poses fundas param antes da perna ficar horizontal
		var lim := -(float(_v(M["sola"]).y) + PELVE_FOLGA)
		var ex := bac.y - (lim - 2.0)
		if ex > 0.0:
			bac.y = lim - 2.0 + 2.0 * (1.0 - exp(-ex / 2.0))
	var at := ab + float(pose["tronco"])
	var ac := at + float(pose["cabeca"])
	var tp := bac + _v(M["tronco_na_pelve"]).rotated(ab) + Vector2(float(pose["tex"]), float(pose["tey"]))
	J.clear()
	J["bacia"] = bac
	J["ab"] = ab
	J["at"] = at
	J["ac"] = ac
	J["tronco"] = tp
	var tq := Transform2D(ab, bac)
	J["quadril_perto"] = tq * _pt("CA01-03", "hip_near")
	J["quadril_longe"] = tq * _pt("CA01-03", "hip_far")
	var tt := Transform2D(at, tp)
	J["ombro_perto"] = tt * _pt("CA01-02", "shoulder_near")
	J["ombro_longe"] = tt * _pt("CA01-02", "shoulder_far")
	var pesc: Vector2 = tt * _pt("CA01-02", "neck")
	J["pescoco"] = pesc + _v(M["pescoco"]).rotated(at)
	J["lenco"] = pesc + _v(M["lenco"]).rotated(at)
	J["cabeca"] = pesc + _v(M["cabeca"]).rotated(at)
	# ── marreta PRIMEIRO (rígida): pivô relativo ao peito; as mãos saem das pegas; depois os braços
	var mb: Dictionary = D["membros"]["braco"]
	var Lb := float(mb["L"])
	var alcance := Lb * float(mb["estica"])
	var peito: Vector2 = ((J["ombro_perto"] as Vector2) + (J["ombro_longe"] as Vector2)) * 0.5
	var ma: float = float(pose["ma"]) + float(m_lag[0]) + gi
	var ref := peito + Vector2(float(pose["mx"]), float(pose["my"])).rotated(gi)
	var mang: Array = M["mao_ang"]
	var g_nome := ["grip_rear", "grip_front"]
	var gl: Vector2 = _pt("CA02-02", "grip")
	for it in 2:   # alcance: se a pega não alcança o ombro, a marreta vem até a mão (a mão nunca solta do cabo)
		for i in 2:
			if float(mao_k[i]) >= 1.0:
				continue
			var sh: Vector2 = J["ombro_perto" if i == 0 else "ombro_longe"]
			var ang := ma + deg_to_rad(float(mang[i]))
			var w: Vector2 = Transform2D(ma, ref) * _pt("CA02-03", g_nome[i]) - gl.rotated(ang)
			var dd := w.distance_to(sh)
			if dd > alcance:
				ref += (sh - w).normalized() * (dd - alcance)
	var ct: Dictionary = pose.get("contato", {})
	if not ct.is_empty() and not bool(pose.get("sem_marreta", false)):
		var fp: Vector2 = Transform2D(ma, ref) * _pt("CA02-03", String(ct["face"]))
		var al := _v(ct["alvo"])
		if alvo_dx > 0.0 and al.x > 30.0:   # golpe para a frente com robô na frente: a face vai à borda do corpo dele
			al.x = clampf(alvo_dx - 20.0, 30.0, al.x)
		ref += (al - fp) * float(pose.get("contato_k", 1.0))
		if snap:   # quadro do acerto do motor
			contato_err = (Transform2D(ma, ref) * _pt("CA02-03", String(ct["face"]))).distance_to(al)
	J["m_ref"] = ref
	J["ma"] = ma
	var xm := Transform2D(ma, ref)
	# mãos e braços
	var pl: Array = pose.get("punho_livre", [])
	var pla: Array = pose.get("mao_livre_ang", [])
	for i in 2:
		var lado := "perto" if i == 0 else "longe"
		var sh: Vector2 = J["ombro_" + lado]
		var ang := ma + deg_to_rad(float(mang[i]))
		var w_pega: Vector2 = xm * _pt("CA02-03", g_nome[i]) - gl.rotated(ang)
		var k := float(mao_k[i])
		var w_livre: Vector2
		var ang_livre: float
		if pl.size() == 2:   # montagem neutra da MA02 (mãos abertas em posição absoluta)
			w_livre = _v(pl[i])
			ang_livre = deg_to_rad(float(pla[i]))
		else:
			w_livre = sh + Vector2(float(pose["lx%d" % i]), float(pose["ly%d" % i]))
			if w_livre.distance_to(sh) < 1.0:
				w_livre = sh + Vector2(-2.0, Lb * 0.9)
			ang_livre = (w_livre - sh).angle() + (0.0 if i == 1 else 0.0)
		var w := w_pega.lerp(w_livre, smoothstep(0.0, 1.0, k))
		if w.distance_to(sh) > alcance and k > 0.0:
			w = sh + (w - sh).normalized() * alcance
		J["punho_" + lado] = w
		J["forma_" + lado] = "aberta" if k >= 0.5 else "pega"
		J["mao_ang_" + lado] = ang if k < 0.5 else lerp_angle(ang, ang_livre, smoothstep(0.0, 1.0, k))
	# pernas: pé (sola no chão) → tornozelo; perna esticada demais = o pé sobe junto (a fita nunca passa do limite)
	# LAB02.03 · C01 comprimento: no máximo 1,4× o neutro (1,75× só no empurrão do pulo, de propósito); no chão o pé
	# DESLIZA para baixo do quadril sem sair do piso (antes subia junto e a perna chegava a 2×). C03 bota: no chão gira
	# na PONTA (calcanhar sobe, +) ou no CALCANHAR (ponta sobe, −), nunca afunda no piso.
	var mp_: Dictionary = D["membros"]["perna"]
	var chao_r: bool = S.get("chao", true)
	var empurra := not chao_r and ar_t < 0.12
	for i in 2:
		var lado := "perto" if i == 0 else "longe"
		var pe := _v(pose["pes"][i])
		var pa := float(pose["pa%d" % i])
		var no_chao := chao_r and pe.y > -2.0
		var tzq := _tornozelo(pe, pa, no_chao)
		pe = tzq[0]
		var tz: Vector2 = tzq[1]
		var hp: Vector2 = J["quadril_" + lado]
		var Lp := float(mp_["L"]) * 1.6 if empurra else _perna_max(tz - hp)
		if chao_r:   # LAB02.04 · ângulo máximo: o pé fica no piso, mais para baixo do quadril (a perna nunca deita)
			var dxm := maxf(PERNA_TAN * (tz.y - hp.y), 4.0)
			if absf(tz.x - hp.x) > dxm:
				var nx2 := hp.x + signf(tz.x - hp.x) * dxm
				pe.x += nx2 - tz.x
				tz.x = nx2
		if tz.distance_to(hp) > Lp:
			var dy := tz.y - hp.y
			if no_chao and absf(dy) < Lp:
				var nx := hp.x + signf(tz.x - hp.x) * sqrt(Lp * Lp - dy * dy)
				pe.x += nx - tz.x
				tz.x = nx
			else:
				var novo := hp + (tz - hp).normalized() * Lp
				pe += novo - tz
				tz = novo
		J["tornozelo_" + lado] = tz
		J["pe_" + lado] = pe
		J["pa_" + lado] = pa


# ───────────────────────────── secundário ─────────────────────────────

func _secundario(dt: float) -> void:
	var M: Dictionary = D["molas"]
	var pos: Vector2 = S.get("pos", Vector2.ZERO)
	var cl: Vector2 = J["cabeca"]
	var cab_w := pos + Vector2(cl.x * fx, cl.y)
	var cv := (cab_w - cab_pos_ant) / dt if cab_pos_ant != Vector2.ZERO else Vector2.ZERO
	var ca := (cv - cab_vel_ant) / dt
	cab_vel_ant = cv
	cab_pos_ant = cab_w
	ca = ca.limit_length(9000.0)
	# antena: a ponta fica para trás na aceleração (espaço local: x pelo lado)
	var alvo_a := clampf(-ca.x * fx * 0.00012 + ca.y * 0.00004, -0.7, 0.7)
	antena[1] = _mola_impl(float(antena[0]), float(antena[1]), alvo_a, TAU * float(M["antena_f"]), float(M["antena_z"]), dt)
	antena[0] = clampf(float(antena[0]) + float(antena[1]) * dt, -0.9, 0.9)
	# lenço: as pontas giram em volta do nó — sobem com o vento da corrida e da queda, caem na subida; tremulam
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	var alvo_l := clampf(float(v.x) * fx / 576.0 * 0.55 + float(v.y) / 1400.0 * 0.45, -0.45, 0.85)
	alvo_l += clampf(-ca.x * fx * 0.00005, -0.25, 0.25)
	lenco[1] = _mola_impl(float(lenco[0]), float(lenco[1]), alvo_l, TAU * float(M["lenco_f"]), float(M["lenco_z"]), dt)
	lenco[0] = clampf(float(lenco[0]) + float(lenco[1]) * dt, -0.6, 1.0)
	# peso da cabeça da marreta (pêndulo curto na aceleração do corpo, só fora dos golpes)
	if String(S.get("atk", "")) == "" and not lab.has("pose"):
		var alvo_m := clampf(-float(acc.x) * fx * 0.00004, -0.12, 0.12)
		m_lag[1] = _mola_impl(float(m_lag[0]), float(m_lag[1]), alvo_m, sqrt(300.0), 0.52, dt)
		m_lag[0] = float(m_lag[0]) + float(m_lag[1]) * dt
	else:
		m_lag[0] = lerpf(float(m_lag[0]), 0.0, minf(dt * 20.0, 1.0))
		m_lag[1] = 0.0

# ───────────────────────────── transformações e fitas ─────────────────────────────

func _resolve_xf() -> void:
	XF.clear()
	RB.clear()
	var at: float = J["at"]
	var ac: float = J["ac"]
	XF["pelve"] = Transform2D(float(J["ab"]), J["bacia"])
	XF["tronco"] = Transform2D(at, J["tronco"])
	XF["pescoco"] = Transform2D(at + (ac - at) * 0.5, J["pescoco"])
	XF["lenco"] = Transform2D(at, J["lenco"])
	XF["cabeca"] = Transform2D(ac, J["cabeca"])
	XF["antena"] = Transform2D(ac + float(pose.get("ant", 0.0)) + float(antena[0]), XF["cabeca"] * _pt("CA01-01", "antenna"))
	XF["marreta"] = Transform2D(float(J["ma"]), J["m_ref"])
	var mb: Dictionary = D["membros"]["braco"]
	var mp_: Dictionary = D["membros"]["perna"]
	var lr: Array = D["monta"]["mao_larg_aberta"]
	for i in 2:
		var lado := "perto" if i == 0 else "longe"
		XF["bota_" + lado] = Transform2D(float(J["pa_" + lado]), J["tornozelo_" + lado])
		var w: Vector2 = J["punho_" + lado]
		if String(J["forma_" + lado]) == "pega":
			XF["mao_" + lado] = Transform2D(float(J["mao_ang_" + lado]), w)
		else:
			var kk := float(lr[i]) / maxf(float(lr[0]), float(lr[1]))
			XF["mao_" + lado] = Transform2D(float(J["mao_ang_" + lado]), Vector2(kk, kk), 0.0, w)
		_fita("braco_" + lado, J["ombro_" + lado], w, mb, i)
		_fita("perna_" + lado, J["quadril_" + lado], J["tornozelo_" + lado], mp_, i)
	var topo_c: Vector2 = XF["cabeca"] * Vector2(0.0, -33.0)
	var ponta: Vector2 = XF["antena"] * Vector2(5.0, -13.5)   # bolinha da antena (CA02-04)
	topo_y = minf(topo_c.y, ponta.y) - 2.0


## Fita contínua a→b: Bézier quadrática com a curvatura da pose (bow/skew relativos à corda, dobra para o lado
## preferido do membro de forma contínua); comprimida, abaula (o arco nunca encolhe abaixo de 85% do repouso).
## Amostrada em NF segmentos; a textura corre pelo comprimento do arco (v) e atravessa a largura (u).
func _fita(nome: String, a: Vector2, b: Vector2, m: Dictionary, i: int) -> void:
	var perna := nome.begins_with("perna")
	if perna:   # LAB02.04 · encaixe: o tubo entra um pouco na pelve e na boca da bota (que são desenhadas por cima)
		var ue := (b - a).normalized()
		a -= ue * 1.5
		b += ue * 2.0
	var dv := b - a
	var d := maxf(dv.length(), 0.001)
	var u := dv / d
	var n := Vector2(-u.y, u.x)
	var pref := _v(m["pref"][i]).normalized()
	var sg := clampf(n.dot(pref) * 4.0, -1.0, 1.0)
	var bow := float(pose.get("cb_" + nome, 0.3))
	var skew := float(pose.get("cs_" + nome, 0.0))
	var L0 := float(m["L"])
	var lmin := L0 * 0.85
	if perna:   # LAB02.04 · arco "( )" da referência: cada perna curva PARA FORA do corpo (trás para trás, frente para a
		# frente); comprimida, curva mais (preserva o comprimento); esticada, endireita aos poucos
		bow *= 1.0 - smoothstep(L0 * 1.05, L0 * 1.22, d)
		skew *= 1.0 - smoothstep(L0 * 1.05, L0 * 1.22, d)
	if d < lmin:
		bow = signf(bow if bow != 0.0 else 1.0) * maxf(absf(bow), 2.0 * sqrt(3.0 * d * (lmin - d) / 8.0) / d)
	bow = clampf(bow, -0.55, 0.55) if perna else clampf(bow, -0.8, 0.8)
	var c := (a + b) * 0.5 + u * clampf(skew, -0.5, 0.5) * d + n * bow * sg * d
	var P := PackedVector2Array()
	var ls := PackedFloat32Array()
	P.resize(NF + 1)
	ls.resize(NF + 1)
	P[0] = a
	ls[0] = 0.0
	for k in range(1, NF + 1):
		var tt := float(k) / NF
		P[k] = a * (1.0 - tt) * (1.0 - tt) + c * 2.0 * (1.0 - tt) * tt + b * tt * tt
		ls[k] = ls[k - 1] + P[k].distance_to(P[k - 1])
	var tot := maxf(ls[NF], 0.001)
	var hw := float(m["larg"]) * clampf(sqrt(L0 / tot), 0.8, 1.1) * 0.5
	var vk := 1.0
	if perna:   # largura quase constante (tubo, não mangueira); a de trás no desenho (distante) um pouco mais fina
		hw = float(m["larg"]) * clampf(sqrt(L0 / tot), 0.92, 1.05) * 0.5 * (0.93 if i == 1 else 1.0)
		vk = GOMOS / 7.0
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	pts.resize(2 * (NF + 1))
	uvs.resize(2 * (NF + 1))
	for k in NF + 1:
		var tt := float(k) / NF
		var tg := (c - a) * (1.0 - tt) + (b - c) * tt
		var nn := Vector2(-tg.y, tg.x).normalized() if tg.length_squared() > 1e-8 else n
		var vv := ls[k] / tot * vk
		pts[2 * k] = P[k] - nn * hw
		uvs[2 * k] = Vector2(0.0, vv)
		pts[2 * k + 1] = P[k] + nn * hw
		uvs[2 * k + 1] = Vector2(1.0, vv)
	RB[nome] = [pts, uvs]

## SMEAR / rastro da marretada (LAB02): a cabeça da marreta é AMOSTRADA ao longo da trilha do golpe entre o quadro
## anterior e o atual (o arco REAL da coreografia, não a reta entre dois quadros). A faixa do quadro atual é o "smear"
## (cor da ferramenta); as faixas mais velhas viram rastro claro e somem. Velocidade baixa (preparo) = rastro fraco.
func _rastro(dt: float) -> void:
	for e in rastro:
		e[2] = float(e[2]) + dt
	rastro = rastro.filter(func(e): return float(e[2]) < (0.18 if bool(e[4]) else 0.14))
	for e in choques:
		e[1] = float(e[1]) + dt
	choques = choques.filter(func(e): return float(e[1]) < (0.34 if float(e[2]) >= 1.0 else 0.2))
	for e in linhas:
		e[2] = float(e[2]) + dt
	linhas = linhas.filter(func(e): return float(e[2]) < 0.09)
	var atk := String(S.get("atk", ""))
	var at := float(S.get("atk_t", 0.0))
	if atk == "" or not XF.has("marreta") or bool(pose.get("sem_marreta", false)):
		fx_at_ant = -1.0
		return
	var mc: Vector2 = (XF["marreta"] as Transform2D) * _pt("CA02-03", "centro")
	var dist := mc.distance_to(m_c_ant) if fx_at_ant >= 0.0 else 0.0
	var vel := dist / maxf(dt, 1.0 / 60.0)
	var dir_m := (mc - m_c_ant).normalized() if dist > 0.5 else Vector2.RIGHT
	m_c_ant = mc
	if vel > 900.0 and dt > 0.0:   # linhas de velocidade atrás da cabeça
		linhas.append([mc, dir_m, 0.0, minf(vel / 2400.0, 1.0)])
		if linhas.size() > 6:
			linhas.pop_front()
	if fx_at_ant < 0.0 or at < fx_at_ant or dist < 3.0:
		fx_at_ant = at
		return
	var pesado := atk == "pesado"
	var hit: bool = S.get("atk_hit", false)
	var prep := float(Data.ctrl["ataque_pesado" if pesado else "ataque_rapido"]["preparo"])
	var peito: Vector2 = ((J["ombro_perto"] as Vector2) + (J["ombro_longe"] as Vector2)) * 0.5
	var p_now := _golpe_em(atk, at, hit)
	var c_pos: Vector2 = (J["m_ref"] as Vector2) - (peito + _v(p_now["m_pos"]))
	var c_ang := wrapf(float(J["ma"]) - deg_to_rad(float(p_now["m_ang"])), -PI, PI)
	var kn := clampi(int(dist / 7.0), 1, 6)
	var spd := clampf(vel / 1500.0, 0.15, 1.0)
	for i in range(1, kn + 1):
		var ts := lerpf(fx_at_ant, at, float(i) / float(kn))
		var ps := _golpe_em(atk, ts, hit and ts >= prep - 0.00001) if i < kn else p_now
		var xm := Transform2D(deg_to_rad(float(ps["m_ang"])) + c_ang, peito + _v(ps["m_pos"]) + c_pos)
		var cc: Vector2 = xm * _pt("CA02-03", "centro")
		rastro.append([xm * _pt("CA02-03", "impact_upper"), xm * _pt("CA02-03", "impact_lower"), 0.0, spd, pesado, cc])
	while rastro.size() > 30:
		rastro.pop_front()
	fx_at_ant = at


## Traço de GIZ DE CERA (LAB02.02): risco principal levemente torto (meio deslocado), 2º passe mais fino e falhado
## ao lado (a cera pula no papel) e ponta que afina — irregular mas estável (semente pela posição).
func _giz(a: Vector2, b: Vector2, c: Color, w: float) -> void:
	var d := b - a
	var L := d.length()
	if L < 0.5:
		return
	var n := d.orthogonal() / L
	var sd := floorf(a.x * 0.37) * 0.173 + floorf(a.y * 0.37) * 0.291
	var m := a.lerp(b, 0.45 + 0.1 * _hash(sd)) + n * (_hash(sd + 0.7) - 0.5) * minf(w * 1.2, L * 0.15)
	draw_polyline(PackedVector2Array([a, m, b]), c, w, true)
	var cc := Color(minf(c.r * 1.05, 1.0), minf(c.g * 1.05, 1.0), c.b, c.a * 0.5)
	var o := n * w * (0.4 + 0.35 * _hash(sd + 1.3))
	var g := 0.25 + 0.4 * _hash(sd + 2.1)
	var w2 := maxf(w * 0.42, 1.0)
	draw_line(a + o, a.lerp(b, g) + o, cc, w2, true)
	if L > 10.0:
		draw_line(a.lerp(b, g + 0.14) - o * 0.7, b - o * 0.5, cc, w2, true)


## Contorno de giz fechado: o polígono ganha um 2º passe torto (cada vértice desviado), como desenho à mão.
func _giz_contorno(pts: PackedVector2Array, c: Color, w: float, sd: float) -> void:
	var a := pts.duplicate()
	a.append(pts[0])
	draw_polyline(a, c, w, true)
	var b := PackedVector2Array()
	for i in a.size():
		var j := _hash(sd + float(i % pts.size()) * 3.1) - 0.5
		b.append(a[i] + Vector2(j, _hash(sd + float(i) * 1.7) - 0.5) * w * 1.6)
	draw_polyline(b, Color(c.r, c.g, c.b, c.a * 0.55), maxf(w * 0.5, 1.0), true)


func _hash(x: float) -> float:
	return fposmod(sin(x * 91.345) * 43758.5453, 1.0)


# ───────────────────────────── 5. DESENHO ─────────────────────────────

func _base() -> Transform2D:
	var tr := Vector2((1.0 if tremor % 2 == 0 else -1.0) if tremor > 0 else 0.0, 0.0)
	var b := Transform2D(0.0, Vector2(fx, 1.0), 0.0, tr)
	var sy := 1.0 + float(ss[0])
	if absf(sy - 1.0) > 0.002:   # gelatina com volume constante; no chão ancorada nos pés, no ar na bacia
		var sv := Vector2(1.0 / sqrt(sy), sy)
		var anc: Vector2 = Vector2.ZERO if bool(S.get("chao", true)) else J.get("bacia", Vector2(0, -30))
		b = b * Transform2D(0.0, sv, 0.0, anc - anc * sv)
	var fl := float(S.get("flip", -1.0))
	if fl >= 0.0:   # pulo duplo: cambalhota para a frente em volta do meio do corpo, rápida no começo e assentando no fim
		var c0: Vector2 = J.get("bacia", Vector2(0, -30)) + Vector2(0, -12)
		var g0 := TAU * _ease_out(smoothstep(0.1, 0.78, fl))
		b = b * Transform2D(g0, c0 - c0.rotated(g0))
	if bool(S.get("rolando", false)):   # arremesso: o corpo inteiro gira em torno da bacia (giro do visual oficial)
		var c: Vector2 = J.get("bacia", Vector2(0, -25))
		var g := float(S.get("giro", 0.0)) * fx
		b = b * Transform2D(g, c - c.rotated(g))
	return b


func _tex(cod: String) -> Texture2D:
	return TXC[cod] if TXC.has(cod) else PC[cod]["tex"]


func _peca(b: Transform2D, xf: Dictionary, cod: String, chave: String, tinta: Color, tx: Texture2D = null) -> void:
	if not xf.has(chave):
		return
	var tex := tx if tx != null else _tex(cod)
	if tex == null:
		return
	draw_set_transform_matrix(b * (xf[chave] as Transform2D) * (PC[cod]["xf"] as Transform2D))
	draw_texture(tex, Vector2.ZERO, tinta)


func _draw() -> void:
	if not ok or XF.is_empty():
		return
	if r != null and is_instance_valid(r) and (not r.alive or not r.visible):
		return
	var _pf := Perf.t0()
	for f_ in fantasmas:
		var c0: Color = f_[4]
		_desenha_corpo(f_[0], f_[1], f_[2], Color(c0.r, c0.g, c0.b, float(f_[5]) * (1.0 - float(f_[3]) / 0.28)))
	var b := _base()
	_desenha_corpo(XF, RB, b, Color(1, 1, 1).lerp(Color(1.8, 1.8, 1.7), flash))
	_desenha_efeitos(b)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	Perf.add("rig_ma02_desenho", _pf)


## Efeitos de leitura do combate que o visual oficial desenha junto com o corpo (e que somem quando o rig assume):
## rastro da marretada, brilho no fim do preparo do pesado, aura + anel da carga e o contorno da janela de proteção.
func _desenha_efeitos(b: Transform2D) -> void:
	draw_set_transform_matrix(b)
	var gd := clampf(float(S.get("protecao", 0.0)) / 0.13, 0.0, 1.0)
	if gd > 0.0:   # leitura de jogo (proteção da esquiva): fica mesmo sem efeitos
		draw_arc(Vector2(0, -44), 46.0, 0, TAU, 32, Color(1, 1, 1, 0.45 * gd), 3.0, true)
	if not efeitos:
		return
	var n := rastro.size()
	var cen := Vector2(0, -40)
	for i in range(1, n):   # SMEAR: faixa do quadro atual na cor da ferramenta; rastro velho claro
		var e0: Array = rastro[i - 1]
		var e1: Array = rastro[i]
		var pes: bool = e1[4]
		var vida := 0.18 if pes else 0.14
		var a := (1.0 - float(e1[2]) / vida) * maxf(float(e0[3]), float(e1[3]))
		if a <= 0.02:
			continue
		var novo := float(e1[2]) < 0.017
		var c: Color
		if novo:
			c = Color(0.32, 0.29, 0.38, 0.8 * a) if pes else Color(0.97, 0.94, 0.86, 0.7 * a)
		else:
			c = Color(1.0, 0.97, 0.88, (0.42 if pes else 0.3) * a)
		draw_primitive(PackedVector2Array([e0[0], e0[1], e1[1], e1[0]]), PackedColorArray([c, c, c, c]), PackedVector2Array())
		if borda.is_empty():
			borda.append(e0[0] if (e0[0] as Vector2).distance_to(cen) > (e0[1] as Vector2).distance_to(cen) else e0[1])
			borda_c.append(Color(1, 1, 1, 0.0))
		borda.append(e1[0] if (e1[0] as Vector2).distance_to(cen) > (e1[1] as Vector2).distance_to(cen) else e1[1])
		borda_c.append(Color(1, 1, 1, 0.9 * a))
		borda_pes = pes
	# borda de fora do arco em GIZ DE CERA (LAB02.02): risco fino na metade velha e cheio na nova (afina para o rabo),
	# 2º passe falhado ao lado (a cera pula no papel) — 3 chamadas de desenho para o arco inteiro
	if borda.size() >= 3:
		var w := 5.0 if borda_pes else 3.0
		var h := borda.size() / 2
		draw_polyline_colors(borda.slice(0, h + 1), borda_c.slice(0, h + 1), w * 0.45, true)
		draw_polyline_colors(borda.slice(h), borda_c.slice(h), w, true)
		var fal := PackedVector2Array()
		for i in range(1, borda.size()):
			if i % 3 == 2:
				continue
			var o := (borda[i] - borda[i - 1]).orthogonal().normalized() * w * (0.5 + 0.4 * _hash(float(i) * 1.3 + floorf(borda[i].x * 0.3)))
			fal.append(borda[i - 1] + o)
			fal.append(borda[i] + o * 0.7)
		if fal.size() >= 2:
			draw_multiline(fal, Color(1, 0.97, 0.88, 0.45 * borda_c[borda_c.size() - 1].a), maxf(w * 0.4, 1.0), true)
	borda.clear()
	borda_c.clear()
	for e in linhas:   # linhas de velocidade atrás da cabeça da marreta (pesado 3, leve 2)
		var k := 1.0 - float(e[2]) / 0.09
		var d: Vector2 = e[1]
		var nn := Vector2(-d.y, d.x)
		var q := 3 if String(S.get("atk", "")) == "pesado" else 2
		for jj in q:
			var o: Vector2 = (e[0] as Vector2) + nn * (float(jj) - float(q - 1) * 0.5) * 10.0 - d * (16.0 + 7.0 * jj)
			_giz(o, o - d * (16.0 + 26.0 * float(e[3])) * k, Color(1, 1, 1, 0.75 * k), 2.2)
	if not choques.is_empty():   # impactos fixos no mundo (fora da escala/virada do corpo)
		var pos: Vector2 = S.get("pos", Vector2.ZERO)
		draw_set_transform_matrix(Transform2D.IDENTITY)
		for e in choques:
			_desenha_choque(e, (e[0] as Vector2) - pos)
		draw_set_transform_matrix(b)
	if XF.has("marreta") and String(S.get("atk", "")) == "pesado" and not bool(S.get("atk_hit", false)):
		var hp: Dictionary = Data.ctrl["ataque_pesado"]
		var prep := float(hp["preparo"])
		var at := float(S.get("atk_t", 0.0))
		var cab: Vector2 = (XF["marreta"] as Transform2D) * _pt("CA02-03", "centro")
		var gl := clampf((at / prep - 0.5) / 0.35, 0.0, 1.0)
		var chg := clampf(float(S.get("carga", 0.0)) / float(hp.get("carga_max_s", 0.8)), 0.0, 1.0)
		if float(S.get("carga", 0.0)) > 0.0:
			gl = 1.0
			draw_circle(cab, 10.0 + 16.0 * chg, Color(1.0, 0.7, 0.25, 0.25 + 0.3 * chg))
			draw_arc(cab, 26.0, -PI / 2.0, -PI / 2.0 + TAU * chg, 24, Color(1.0, 0.85, 0.3, 0.9), 3.0, true)
		var st := Data.tex("cenario/brilho")
		if gl > 0.0 and st != null:
			draw_set_transform_matrix(b * Transform2D(t * 5.0, cab))
			var sz := 10.0 + 18.0 * gl
			draw_texture_rect(st, Rect2(-sz / 2.0, -sz / 2.0, sz, sz), false, Color(1, 1, 0.8, gl))
			draw_set_transform_matrix(b)


## Impacto (LAB02.02, por tipo): ALVO = quadro de impacto (estouro chapado com contorno de giz, preso no congelamento do
## motor) → estrela de traços e faíscas; CHÃO = estouro RASTEIRO achatado no piso → rachadura, onda, cascalho (poeira do
## jogo); VAZIO = só o sopro (arcos de ar). Leve = pequeno, branco · pesado = grande, amarelo com contorno escuro.
func _desenha_choque(e: Array, c: Vector2) -> void:
	var f := float(e[2])
	var pes := f >= 1.0
	var vida := 0.34 if pes else 0.2
	var age := float(e[1])
	var u := age / vida
	var sd := float(e[4])
	var tipo := String(e[5]) if e.size() > 5 else "alvo"
	var tinta := Color(0.17, 0.13, 0.2)
	var al := 1.0 - u
	if tipo == "vazio":   # sopro: dois arcos de ar abrindo na ponta da marreta, nada de estouro
		var rv := (10.0 + 30.0 * _ease_out(u)) * (1.4 if pes else 1.0)
		for j in 2:
			var a0 := sd + float(j) * 2.4
			draw_arc(c, rv * (1.0 - 0.3 * j), a0, a0 + 1.5, 8, Color(1, 1, 1, 0.6 * al), 2.0, true)
		return
	var gy := Vector2(c.x, 0.0)
	if tipo == "chao" or bool(e[3]):   # rachadura no piso: fica o tempo todo, desbotando
		var rx := 0.0
		for sgn in [-1.0, 1.0]:
			var pts := PackedVector2Array([gy + Vector2(0, -1)])
			rx = 0.0
			for k in 4:
				rx += 9.0 + 7.0 * _hash(sd + float(k) * 2.9 + sgn)
				pts.append(gy + Vector2(sgn * rx * minf(u * 4.0 + 0.4, 1.0), -1.0 - 3.0 * (_hash(sd + float(k) + sgn * 5.0))))
			draw_polyline(pts, Color(tinta.r, tinta.g, tinta.b, 0.7 * al), 2.5, true)
	if age < 0.05:   # quadro de impacto
		var R := 44.0 if pes else 22.0
		var nq := 12 if pes else 8
		var esc := Vector2(1.0, 1.0)
		var cc := c
		if tipo == "chao":   # rasteiro: largo e baixo, apoiado no piso
			R = 40.0
			esc = Vector2(1.5, 0.5)
			cc = gy + Vector2(0, -10)
		var pts := PackedVector2Array()
		for i in nq * 2:
			var a := TAU * float(i) / float(nq * 2) + sd
			var rr := R * ((1.0 if i % 2 == 0 else 0.42) * (0.75 + 0.5 * _hash(sd + float(i))))
			pts.append(cc + Vector2.from_angle(a) * rr * esc)
		var cor := Color(1.0, 0.85, 0.25) if pes else Color(1, 1, 1, 0.95)
		if tipo == "chao":
			cor = Color(0.95, 0.86, 0.62)
		draw_colored_polygon(pts, cor)
		_giz_contorno(pts, tinta if pes else Color(1.0, 0.82, 0.3), 3.0 if pes else 2.0, sd)
		if pes:
			var p2 := PackedVector2Array()
			for pt in pts:
				p2.append(cc + (pt - cc) * 0.5)
			draw_colored_polygon(p2, Color(1, 1, 0.95))
			for j in 3:   # hachura de cera dentro do estouro
				var hy := float(j - 1) * R * 0.22 * esc.y
				_giz(cc + Vector2(-R * 0.3, hy), cc + Vector2(R * 0.25, hy - R * 0.12 * esc.y), Color(1.0, 0.75, 0.2, 0.8), 2.0)
		return
	var rr0 := (16.0 + 46.0 * _ease_out(u * 1.5)) * (1.0 if pes else 0.5)
	if tipo == "alvo":
		for j in (10 if pes else 6):   # estrela de traços que abre
			var a := TAU * float(j) / (10.0 if pes else 6.0) + sd
			var d := Vector2.from_angle(a)
			if bool(e[3]) and d.y > 0.25:
				continue
			_giz(c + d * rr0 * 0.5, c + d * rr0 * (0.85 + 0.3 * _hash(sd + float(j))), Color(1, 0.93, 0.55, al), 4.0 if pes else 2.2)
		for j in (6 if pes else 4):   # faíscas voando
			var a := TAU * _hash(sd * 3.0 + float(j))
			var d := Vector2.from_angle(a if not bool(e[3]) else -PI * (0.1 + 0.8 * _hash(sd + float(j) * 7.0)))
			var p0 := c + d * (rr0 * 0.6 + 120.0 * age) + Vector2(0, 300.0 * age * age)
			_giz(p0, p0 + d * (10.0 if pes else 6.0) * al, Color(1.0, 0.8, 0.25, al), 2.5)
	if bool(e[3]):   # pesado no chão: onda de choque e cascalho (no CHÃO puro, maiores)
		var forte := 1.3 if tipo == "chao" else 1.0
		var wx := (24.0 + 110.0 * _ease_out(u)) * forte
		for sgn in [-1.0, 1.0]:   # duas ondas correndo pelo chão, uma para cada lado
			var pts := PackedVector2Array([gy + Vector2(sgn * wx * 0.3, -2.0), gy + Vector2(sgn * wx * 0.65, -12.0 * forte * (1.0 - u)), gy + Vector2(sgn * wx, -2.0)])
			draw_polyline(pts, Color(1, 1, 1, 0.85 * al), 3.0, true)
			draw_polyline(pts, Color(1, 1, 1, 0.35 * al), 1.5, true)
		for j in (10 if tipo == "chao" else 7):
			var a := -PI * (0.12 + 0.76 * _hash(sd + float(j) * 1.7))
			var v0 := Vector2.from_angle(a) * (170.0 + 190.0 * _hash(sd + float(j) * 2.3)) * forte
			var pc := gy + Vector2(0, -6) + v0 * age + Vector2(0, 1100.0 * age * age)
			if pc.y > 2.0:
				continue
			var sz := 3.0 + 4.0 * _hash(sd + float(j))
			var rot := age * 18.0 + float(j)
			var tri := PackedVector2Array([pc + Vector2.from_angle(rot) * sz, pc + Vector2.from_angle(rot + 2.2) * sz, pc + Vector2.from_angle(rot + 4.1) * sz * 0.8])
			draw_colored_polygon(tri, Color(0.42, 0.33, 0.27, al) if j % 2 == 0 else Color(0.55, 0.53, 0.58, al))


func _desenha_corpo(xf: Dictionary, rb: Dictionary, b: Transform2D, tinta: Color) -> void:
	var atras := bool(pose.get("atras", false))
	var sem := bool(pose.get("sem_marreta", false))
	for item in D["ordem"]:
		var it := String(item)
		if it == "braco_distante" and atras and not sem:   # marreta atrás do corpo (golpe erguido): ela e a mão de trás antes
			_peca(b, xf, "CA02-03", "marreta", tinta)
			_mao(b, xf, "longe", tinta)
		if PECA.has(it):
			if it == "marreta" and (atras or sem):
				continue
			_peca(b, xf, PECA[it][0], PECA[it][1], tinta)
		elif FITA.has(it):
			var tf := tinta * Color(0.86, 0.86, 0.9) if it == "perna_distante" else tinta   # LAB02.04: profundidade
			_desenha_fita(b, rb, FITA[it], "CA01-04_faixa" if it.begins_with("braco") else "CA01-05_faixa", tf)
		elif it == "expressao":
			_peca(b, xf, "CA01-01", "cabeca", tinta, TXR.get(rosto, TXR.get("normal")))
		elif it == "lenco":
			_desenha_lenco(b, xf, tinta)
		elif it == "mao_distante":
			if not atras or sem:
				_mao(b, xf, "longe", tinta)
		elif it == "mao_proxima":
			_mao(b, xf, "perto", tinta)


## Retrato do HUD (DV08): antena + capacete-TV + rosto da MA02 desenhados em OUTRO CanvasItem (o retrato redondo).
## b = transformação do retrato com a origem no CENTRO da cabeça. Só desenho (não lê nem muda o robô).
func desenha_cabeca(ci: CanvasItem, b: Transform2D, rosto_k: String, ant: float) -> void:
	var dp: Dictionary = D["pecas"]["CA01-01"]
	var tam := Vector2(float(dp["larg"]), float(dp["larg"]) * float(dp["asp"]))
	var xc := Transform2D(0.0, -(Vector2(0.5, 0.5) - _v(dp["piv"])) * tam)   # centro da cabeça → pivô da peça
	var xa := Transform2D(ant, xc * _pt("CA01-01", "antenna"))
	var face: Texture2D = TXR.get(rosto_k, TXR.get("normal"))
	for par in [["CA02-04", xa, _tex("CA02-04")], ["CA01-01", xc, _tex("CA01-01")], ["CA01-01", xc, face]]:
		if par[2] == null:
			continue
		ci.draw_set_transform_matrix(b * (par[1] as Transform2D) * (PC[String(par[0])]["xf"] as Transform2D))
		ci.draw_texture(par[2], Vector2.ZERO)
	ci.draw_set_transform_matrix(Transform2D.IDENTITY)


func _mao(b: Transform2D, xf: Dictionary, lado: String, tinta: Color) -> void:
	var forma := String(J.get("forma_" + lado, "pega"))
	_peca(b, xf, "CA02-02" if forma == "pega" else "CA02-01", "mao_" + lado, tinta)


func _desenha_fita(b: Transform2D, rb: Dictionary, nome: String, cod: String, tinta: Color) -> void:
	if not rb.has(nome):
		return
	var tex := _tex(cod)
	if tex == null:
		return
	var f: Array = rb[nome]
	var cores := PackedColorArray()
	cores.resize((f[0] as PackedVector2Array).size())
	cores.fill(tinta)
	draw_set_transform_matrix(b)
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), IDX, f[0], cores, f[1], PackedInt32Array(), PackedFloat32Array(), tex.get_rid())


## Lenço: malha 6×4 sobre a textura inteira; cada vértice ATRÁS do nó gira em volta dele com peso crescente até a
## ponta (a parte do pescoço e o nó ficam presos). Tremula um pouco com a velocidade.
func _desenha_lenco(b: Transform2D, xf: Dictionary, tinta: Color) -> void:
	if not xf.has("lenco"):
		return
	var cod := "CA02-06"
	var tex := _tex(cod)
	if tex == null:
		return
	var pc: Dictionary = PC[cod]
	var xt: Transform2D = pc["xf"]
	var no_: Vector2 = pc["pts"]["knot"]
	var ts := tex.get_size()
	var borda := (xt * Vector2.ZERO).x
	var vao := maxf(no_.x - borda, 0.001)
	var v: Vector2 = S.get("vel", Vector2.ZERO)
	var flut := 0.05 + 0.1 * clampf(v.length() / 576.0, 0.0, 1.0)
	var cols := 6
	var linhas := 4
	var pts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var xl: Transform2D = xf["lenco"]
	for j in linhas + 1:
		for i in cols + 1:
			var uv := Vector2(float(i) / cols, float(j) / linhas)
			var q: Vector2 = xt * (uv * ts)
			var w := pow(clampf((no_.x - q.x) / vao, 0.0, 1.0), 1.3)
			var ang := (float(lenco[0]) + sin(t * 8.0 + w * 3.0 + q.y * 0.15) * flut) * w
			pts.append(xl * (no_ + (q - no_).rotated(ang)))
			uvs.append(uv)
	if IDX_L.is_empty():
		for j in linhas:
			for i in cols:
				var a := j * (cols + 1) + i
				IDX_L.append_array([a, a + 1, a + cols + 2, a, a + cols + 2, a + cols + 1])
	var cores := PackedColorArray()
	cores.resize(pts.size())
	cores.fill(tinta)
	draw_set_transform_matrix(b)
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), IDX_L, pts, cores, uvs, PackedInt32Array(), PackedFloat32Array(), tex.get_rid())

# ───────────────────────────── ganchos do visual oficial ─────────────────────────────

## Dano do motor (robot_visual.hurt): "leve" ou "arremesso"; dir = lado de onde veio o golpe.
func reagir(tipo: String, dirp: float, _ponto := Vector2.ZERO) -> bool:
	reacao = {"tipo": tipo, "t": 0.0, "dir": dirp}
	reacoes_n += 1
	flash = 1.0
	# o golpe SACODE o corpo: amassa na hora e volta com rebote; antena e lenço chicoteiam sem controle
	var forte := tipo != "leve"
	ss[0] = -0.16 if forte else -0.08
	ss[1] = 2.5 if forte else 1.5
	antena[1] = float(antena[1]) + (14.0 if forte else 8.0) * (1.0 if dirp * fx >= 0.0 else -1.0)
	lenco[1] = float(lenco[1]) + (9.0 if forte else 5.0)
	rosto = "susto"
	return true


## Quadro do acerto: o corpo achata NA HORA (aparece durante o congelamento) e o impacto fica marcado no mundo.
## LAB02.02 · três leituras do acerto, no MESMO quadro em que o motor marca o impacto (face no ponto de contato):
## ALVO (pegou robô/peça ou o alvo de treino): achata, quadro de impacto, estrela, faíscas, tremor forte;
## CHÃO (pesado sem alvo): achata mais, estouro rasteiro, rachadura, onda, cascalho e poeira; VAZIO (nada): não achata,
## sem estouro nem tremor — só o sopro do ar e o corpo passando do ponto.
func _impacto() -> void:
	var pesado := String(S.get("atk", "")) == "pesado"
	ss[1] = 0.0
	linhas.clear()
	if not XF.has("marreta") or pose.get("contato", {}).is_empty():
		ss[0] = -0.13 if pesado else -0.05
		return
	var fl: Vector2 = (XF["marreta"] as Transform2D) * _pt("CA02-03", String(pose["contato"]["face"]))
	var pos: Vector2 = S.get("pos", Vector2.ZERO)
	var pw := pos + Vector2(fl.x * fx, fl.y)
	var chao := pesado and fl.y > -14.0 and bool(S.get("chao", true))
	tipo_imp = "alvo" if (bool(S.get("atk_landed", false)) or alvo_lab) else ("chao" if chao else "vazio")
	match tipo_imp:
		"alvo": ss[0] = -0.13 if pesado else -0.06
		"chao": ss[0] = -0.17
		_: ss[0] = 0.05 if pesado else 0.03
	if tipo_imp != "vazio":
		impactos_n += 1
	choques.append([pw, 0.0, 1.0 if pesado else 0.5, chao, _hash(float(choques.size()) * 1.37 + t) * TAU, tipo_imp])
	if efeitos and chao and r != null and is_instance_valid(r) and r.get("main") != null:
		r.main.dust(Vector2(pw.x, pos.y), 1.0 if tipo_imp == "chao" else 0.6)


## Rastro (esquiva): cópia da pose atual na cor do jogador, some em 0,28 s.
func fantasma(alfa: float) -> void:
	if XF.is_empty() or String(S.get("atk", "")) != "":
		return   # golpes: o rig tem arco, linhas e impacto próprios (cópias do corpo só borravam a pose)
	var cj := Color(0.6, 0.8, 1.0)
	if r != null and is_instance_valid(r) and r.get("vis") != null:
		cj = Data.COLORS[clampi(int(r.vis.color_idx), 0, 3) % Data.COLORS.size()]
	fantasmas.append([XF.duplicate(), RB.duplicate(), _base(), 0.0, cj, alfa * 0.7])
	if fantasmas.size() > 4:
		fantasmas.pop_front()


## Robô mais perto À FRENTE, na faixa de altura do golpe (só leitura das posições; chamado só no quadro do acerto).
func _alvo_perto() -> float:
	if r == null or not is_instance_valid(r) or r.get("main") == null or r.main.get("robots") == null:
		return float(lab.get("alvo_dx", -1.0))
	var melhor := -1.0
	for o in r.main.robots:
		if o == r or not is_instance_valid(o) or not bool(o.alive):
			continue
		var dx: float = (o.position.x - r.position.x) * fx
		if dx <= 0.0 or dx > 110.0 or absf(o.position.y - r.position.y) > 60.0:
			continue
		if melhor < 0.0 or dx < melhor:
			melhor = dx
	alvo_lab = false
	for a in lab_alvos:   # laboratório: o alvo de treino conta como alvo com o MESMO critério do laboratório (borda dele)
		if not is_instance_valid(a):
			continue
		var ax := float(a.base.x) + float(a.dx)
		if absf(ax - (r.position.x + fx * 50.0)) < 75.0 and absf(float(a.base.y) - r.position.y) < 60.0:
			var de := (ax - r.position.x) * fx - 13.0 + 20.0
			if de > 0.0 and (melhor < 0.0 or de < melhor):
				melhor = de
				alvo_lab = true
	return melhor


## Ponto da marreta em coordenadas do ROBÔ (pés na origem; x já espelhado pelo lado) — para os testes conferirem o
## contato com a área de acerto do motor. ponto: centro | frente | impact_lower | impact_upper
func marreta_no_robo(ponto := "centro") -> Vector2:
	if not J.has("m_ref"):
		return Vector2.ZERO
	var c: Vector2 = Transform2D(float(J["ma"]), J["m_ref"]) * _pt("CA02-03", ponto)
	return Vector2(c.x * fx, c.y)


## Distância (px de jogo) entre o ponto de pegada de cada mão fechada e a pega do cabo — tem de ser ~0 (mão não desliza).
func deslize_maos() -> float:
	if not J.has("m_ref"):
		return 0.0
	var e := 0.0
	var xm := Transform2D(float(J["ma"]), J["m_ref"])
	for i in 2:
		var lado := "perto" if i == 0 else "longe"
		if String(J["forma_" + lado]) != "pega":
			continue
		var g: Vector2 = (XF["mao_" + lado] as Transform2D) * _pt("CA02-02", "grip")
		e = maxf(e, g.distance_to(xm * _pt("CA02-03", ["grip_rear", "grip_front"][i])))
	return e


func relatorio() -> Dictionary:
	return {"ms_medio": ms_soma / maxf(float(ms_n), 1.0), "ms_max": ms_max, "quadros": ms_n, "reacoes": reacoes_n}
