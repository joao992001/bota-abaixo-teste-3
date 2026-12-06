extends Node2D
## RC03 · P1 — RIG ARTICULADO EXPERIMENTAL (só no laboratório `--rig-lab`; NÃO substitui os robôs do jogo).
## Separação de responsabilidades (arquitetura B, aprovada):
##   FÍSICA (autoridade) = o robô (`robot.gd`), que este nó só LÊ: posição, chão, lado, plataforma. Nunca escreve nele.
##   POSE (intenção)      = canais por parte do corpo (bacia, tronco, cabeça, ferramenta), cada um com a SUA mola, guiados
##                           pelo que o corpo está fazendo (aceleração, apoio, pouso, voo). A defasagem nasce da massa de
##                           cada canal e da ação — não de um atraso fixo. Todo canal começa a reagir no MESMO quadro do comando.
##   ESQUELETO (resultado)= solucionador de 2 barras com comprimentos FIXOS, limites de junta e memória do lado do cotovelo;
##                           pernas com estados APOIO → SOLTURA → PASSO → CONTATO (e AR) e pé ANCORADO no mundo ou na
##                           plataforma em que pisou (coordenadas da plataforma).
## Peças NEUTRAS de teste (cápsulas): servem para julgar o movimento, não o acabamento.

enum {APOIO, SOLTURA, PASSO, CONTATO, AR}
const NOME_EST := ["apoio", "soltura", "passo", "contato", "ar"]
const COR_EST := [Color("#2ecc71"), Color("#f39c12"), Color("#3498db"), Color("#e84393"), Color("#bdc3c7")]
const MASK := 1 | 2

var r: CharacterBody2D
var d: Dictionary
var P: Dictionary      # d["passo"]
var C: Dictionary      # d["corpo"]
var modelo := "marretao"
var debug := true
var t := 0.0
var _ok := false
var vmax := 576.0
var root := Vector2.ZERO
var prev_root := Vector2.ZERO
var vel := Vector2.ZERO        # velocidade PRÓPRIA (já descontada a plataforma em que pisa)
var acc := Vector2.ZERO
var plat_v := Vector2.ZERO
var no_chao := true
var no_chao_ant := true
var land_vy := 0.0
var fx := 1.0                  # lado visual: mola de −1 a 1 (passar por 0 = virar de lado, como recorte de papel)
var ch := {}                   # canais: nome → [valor, velocidade]
var pernas: Array = []
var beta := 0.6                # fração de apoio do ciclo nesta velocidade
var meio := 7.0                # meia passada nesta velocidade (px): o pé pousa "meio" à frente e sai "meio" atrás
var dur := 0.2
var J := {}                    # resultado do quadro (mundo): juntas, pontas, centro de massa
# medições (metas EXPERIMENTAIS; teste passando não prova qualidade artística)
var m_seg := 0.0               # maior erro de comprimento de segmento (px), fora da virada
var m_inv := 0                 # quadros com joelho dobrado para trás
var m_cot_salto := 0.0         # maior salto do cotovelo num quadro além do que o ombro andou (px)
var m_cot_inv := 0             # quadros com cotovelo do lado errado (para a frente/cima)
var m_desl_max := 0.0          # maior deslize de pé apoiado num quadro (px, no referencial da superfície)
var m_desl_soma := 0.0
var m_desl_n := 0
var m_gap := 0.0               # maior distância entre o tornozelo pedido e o alcançado num pé apoiado (perna curta = pé solto)
var m_liber := 0               # liberações controladas (pé sem alcance e sem poder dar passo normal)
var m_passos := 0
var m_virada := 0              # quadros em virada (escorço: fora da medição de comprimento)
var ms_soma := 0.0
var ms_max := 0.0
var _ms_log := OS.get_environment("RIG_MS") != ""   # depuração: quadros do rig acima de 0,8 ms
var ms_n := 0
var _dbg := OS.get_environment("RIG_DEBUG") != ""
# ---- P1.1 (corpo articulado + ferramenta com massa) e P2 (golpes) — `refino = false` reproduz o P1 entregue (comparação)
var refino := true
var C2: Dictionary             # d["corpo2"]
var G: Dictionary              # d["golpes"]
var dbg: Node2D                # depuração num nó filho (camada de visibilidade própria: o painel LIMPO não a mostra)
var golpe := {}                # golpe em curso: {"id", "def", "t", "seg", "acertou", "segura_t", "preso"}
var segurando := false         # botão do golpe ainda apertado (segura a antecipação = carga)
var alvo: Node2D = null        # alvo de treino do laboratório (área + reação)
var hitstop := 0
var _tremor := 0.0
var _piv_ant := Vector2.ZERO
var _piv_v := Vector2.ZERO
var _piv_a := Vector2.ZERO
var _peito_ant := Vector2.ZERO
var _peito_v := Vector2.ZERO
var _peito_a := Vector2.ZERO
var _ponta_ant := Vector2.ZERO
var impactos: Array = []       # [ponto, idade]
var m_mao := 0.0               # maior distância mão ↔ pega da ferramenta (px): as duas mãos SEMPRE no cabo
var acertos: Array = []        # registro dos contatos (golpe, segmento, quadro do golpe, ponto)
var m_ponta_salto := 0.0       # maior salto da ponta da ferramenta num quadro FORA de golpe (px) — tremedeira/estalo
# RC03 · REAÇÕES (golpe recebido e arremesso) — camada sobre a locomoção, em dados (`reacoes` no JSON do robô)
var no_jogo := false           # RC05: rig numa partida real (alvo do contato = robôs/blocos do mapa; sem logs do laboratório)
var topo_y := -96.0            # RC05: topo da cabeça relativo aos pés (a etiqueta "P1" do oficial fica acima dele)
var fantasmas: Array = []      # RC05: rastro da esquiva [J, fx, alfa, idade]
var _dodge_ant := 0.0
var _tinta := Color.WHITE      # RC05: cor multiplicada em todo o desenho da pele (fantasmas)
var reacao := {}               # {"tipo","def","dir" (para onde o golpe EMPURRA: ±1),"t","fase","t_fase","pose"}
var treme := 0                 # quadros de tremor do impacto recebido (o corpo treme; a física não para)
var flash := 0.0               # clarão do impacto recebido
var _base := Transform2D()     # transformação de desenho: giro do corpo inteiro (arremesso) + tremor
var faiscas: Array = []        # [pos, vel, idade, poeira?] — faíscas da marreta raspando o chão e poeira dos pés
var reacoes_n := 0
var _ultima_pose := {}         # valores da camada de ataque no último quadro (para sair/emendar sem estalo)
var _ferr_frente := true       # a marreta de freio desce na FRENTE (quem bateu está à frente) ou atrás — fixo até ela voltar
# ---- RC04 · RELÓGIO DO MOTOR: o robô golpeia de verdade (robot.gd/demolicao.gd intocados); o rig só LÊ atk, atk_t,
# atk_hit, atk_landed, hitstop e heavy_charge. A pose do quadro do `try_attack` é a do contato; o hitstop do robô congela a
# pose; estrela e reação do alvo nascem nesse quadro. Desligado = laboratório RC03 (o rig golpeia pelo próprio relógio).
var relogio_motor := false
var _m_atk := ""
var _m_t := 0.0
var _m_hit := false
var _m_hs := 0.0
var _m_congela := false        # o robô está congelado (hitstop) neste quadro: a pose também
var _m_acerto := 0             # neste quadro o motor chamou try_attack: 1 = acertou, 2 = errou
var q_rig := 0                 # quadros vistos pelo rig (telemetria)
var tel := {}                  # telemetria do quadro (RC04): fase da trilha, face, distância ao alvo…

func setup(robo: CharacterBody2D, id: String, arquivo := "") -> void:
	r = robo
	modelo = id
	d = Data.read_json("data/rigs/%s.json" % (arquivo if arquivo != "" else id))   # lido UMA vez, ao montar (nunca no meio da partida)
	P = d["passo"]
	C = d["corpo"]
	C2 = d.get("corpo2", {}) if refino else {}
	G = d.get("golpes", {}) if refino else {}
	if dbg == null:
		dbg = Node2D.new()
		add_child(dbg)
		dbg.draw.connect(_desenha_dbg)
	vmax = float(Data.ctrl["max_run"])
	process_physics_priority = 100   # depois da física do robô, no MESMO quadro (zero atraso de controle)
	z_index = 1
	pernas.clear()
	for i in 2:
		pernas.append({"st": APOIO, "pe": Vector2.ZERO, "anc": Vector2.ZERO, "obj": null, "loc": Vector2.ZERO,
			"de": Vector2.ZERO, "para": Vector2.ZERO, "u": 0.0, "dur": 0.2, "alt": 6.0, "tm": 0.0, "t_ap": 1.0,
			"rol": 0.0, "pitch": 0.0, "ar_v": Vector2.ZERO, "rol0": 0.0, "dur_sol": 0.0})
	_ok = false

func _n(k: String) -> float:
	return float(d[k])

func _p(k: String) -> float:
	return float(P[k])

func _c(k: String) -> float:
	return float(C[k])

## Mola de 2ª ordem (frequência em Hz, amortecimento z): cada canal tem inércia própria.
func _mola(nome: String, alvo: float, freq: float, z: float, dt: float) -> float:
	var s: Array = ch.get(nome, [alvo, 0.0])
	var w := TAU * freq
	# Euler IMPLÍCITO: estável em qualquer frequência (o explícito "pulava" o alvo em 1 quadro nas molas rápidas)
	s[1] = (float(s[1]) + dt * w * w * (alvo - float(s[0]))) / (1.0 + dt * 2.0 * z * w + dt * dt * w * w)
	s[0] = float(s[0]) + dt * float(s[1])
	ch[nome] = s
	return s[0]

func _impulso(nome: String, dv: float) -> void:
	if ch.has(nome):
		ch[nome][1] += dv

func _v(a) -> Vector2:
	return Vector2(float(a[0]), float(a[1]))

## Chão embaixo de x entre y0 e y1. {} = nada (ou o ponto de partida já está dentro de um sólido: parede/degrau).
func _chao(x: float, y0: float, y1: float) -> Dictionary:
	var q := PhysicsRayQueryParameters2D.create(Vector2(x, y0), Vector2(x, y1), MASK)
	q.hit_from_inside = true
	var h := get_world_2d().direct_space_state.intersect_ray(q)
	if h.is_empty() or (h["normal"] as Vector2) == Vector2.ZERO:
		return {}
	return h

## Solucionador de 2 barras com comprimentos FIXOS: devolve [junta, ponta]. lado: para qual lado a junta dobra
## (+1/−1; frações = escorço na virada). dobra_max: limite da junta (graus) — o alvo perto demais é afastado.
static func ik2(a: Vector2, c: Vector2, l1: float, l2: float, lado: float, dobra_max := 150.0) -> Array:
	var v := c - a
	var dmin := sqrt(maxf(l1 * l1 + l2 * l2 - 2.0 * l1 * l2 * cos(deg_to_rad(180.0 - dobra_max)), 0.0))
	var dd := clampf(v.length(), maxf(absf(l1 - l2), dmin) + 0.01, l1 + l2 - 0.01)
	var dir := v.normalized() if v.length() > 0.001 else Vector2.DOWN
	var x := (l1 * l1 - l2 * l2 + dd * dd) / (2.0 * dd)
	var h := sqrt(maxf(l1 * l1 - x * x, 0.0))
	return [a + dir * x + Vector2(-dir.y, dir.x) * h * lado, a + dir * dd]

# ------------------------------------------------------------------ atualização (depois da física, no mesmo quadro)
func _physics_process(dt: float) -> void:
	if r == null or not is_instance_valid(r) or dt <= 0.0:
		return
	var _pf := Perf.t0()
	var u0 := Time.get_ticks_usec()
	_atualiza(dt)
	if not _trilha_ativa():   # RC04: FACE da ferramenta em todo quadro (fora da trilha também), e a fase some
		tel["fase"] = ""
		if J.has("ferr_fim") and J.has("ferr_dir") and d.has("ferramenta"):
			var dir_f: Vector2 = J["ferr_dir"]
			J["face"] = (J["ferr_fim"] as Vector2) + Vector2(-dir_f.y, dir_f.x) * (1.0 if fx >= 0.0 else -1.0) \
				* float(d["ferramenta"]["cabeca"][1]) * 0.5
	if d.has("pele") and J.has("cabeca"):
		topo_y = (J["cabeca"] as Vector2).y - 205.0 * float(d["pele"].get("cabeca_esc", 0.2)) - root.y
	if not fantasmas.is_empty():
		for g_ in fantasmas:
			g_[3] = float(g_[3]) + dt
		fantasmas = fantasmas.filter(func(g_): return float(g_[3]) < 0.3)
	var ms := float(Time.get_ticks_usec() - u0) / 1000.0
	ms_soma += ms
	ms_max = maxf(ms_max, ms)
	if _ms_log and ms > 0.8:
		print("RIGMS;%d;%.3f;%s;%s" % [q_rig, ms, String(golpe.get("fase", "")), modelo])
	ms_n += 1
	queue_redraw()
	Perf.add("rig_novo", _pf)

func _atualiza(dt: float) -> void:
	root = r.global_position
	q_rig += 1
	if relogio_motor:
		_motor_le()
		if _m_congela and _ok:   # hitstop do MOTOR: a pose do contato fica parada enquanto a física do robô está parada
			tel["congelado"] = true
			return
		tel["congelado"] = false
	elif hitstop > 0 and _ok and root.distance_to(prev_root) < 3.0:   # IMPACTO: a pose congela (o corpo "sente" o contato)
		hitstop -= 1
		_tremor = (1.0 if hitstop % 2 == 0 else -1.0) * 1.5
		return
	hitstop = 0
	_tremor = 0.0
	t += dt
	no_chao_ant = no_chao
	no_chao = r.is_on_floor()
	var dg: float = r.dodge_t if no_jogo or "dodge_t" in r else 0.0
	if dg > 0.0 and _dodge_ant <= 0.0 and refino and d.get("reacoes", {}).has("esquiva"):   # RC05: esquiva própria
		var dd: Vector2 = r.get("dodge_dir") if r.get("dodge_dir") != null else Vector2(r.facing, 0)
		var sd := signf(dd.x) if absf(dd.x) > 0.05 else float(r.facing)
		fantasma(0.5)   # retrato ANTES de virar: o rastro guarda a pose de onde saiu
		fx = float(r.facing)   # o motor vira o robô para a esquiva no mesmo quadro (como o oficial): sem virada lenta
		ch["fx"] = [fx, 0.0]
		ch["fx_cab"] = [fx, 0.0]
		if reagir("esquiva" if no_chao else "esquiva_ar", sd) and no_chao:
			_reacao_fase("derrapa")   # no chão: os pés deslizam com o corpo (dash rasante)
	_dodge_ant = dg
	plat_v = r.get_platform_velocity() if no_chao else Vector2.ZERO
	if not _ok or root.distance_to(prev_root) > 120.0:   # começo ou teletransporte (renascer): monta parado
		prev_root = root
		vel = Vector2.ZERO
		acc = Vector2.ZERO
		no_chao_ant = no_chao
		fx = float(r.facing)
		ch["fx"] = [fx, 0.0]
		_inicia_pes()
		_ponta_ant = Vector2.ZERO
		_ok = true
	var v_nova := (root - prev_root) / dt - plat_v
	acc = acc.lerp((v_nova - vel) / dt, 0.5)
	vel = v_nova
	prev_root = root
	if no_chao and not no_chao_ant:
		land_vy = maxf(float(r.land_v), 0.0)
	fx = clampf(_mola("fx", float(r.facing), 8.0, 0.95, dt), -1.0, 1.0)
	J["fx_cab"] = clampf(_mola("fx_cab", float(r.facing), _c2("virada_cab_f", 8.0), 0.95, dt), -1.0, 1.0)   # a cabeça vira junto (mais rápida se o dado pedir)
	var nk := clampf(absf(vel.x) / vmax, 0.0, 1.0)
	dur = lerpf(_p("dur_max"), _p("dur_min"), nk)
	beta = lerpf(_p("apoio_lento"), _p("apoio_corrida"), nk)
	meio = clampf(absf(vel.x) * dur * beta / (1.0 - beta) * 0.5, _p("limiar_parado"), _p("passada") * 0.5)
	_reacao_atualiza(dt)
	_pernas(dt, nk)
	_corpo(dt, nk)
	_mede()

func _inicia_pes() -> void:
	var w := _p("largura_parado")
	for i in 2:
		var pp: Dictionary = pernas[i]
		var x := root.x + (-w * 0.5 if i == 0 else w * 0.5) * float(r.facing)
		var hit := _chao(x, root.y - 12.0, root.y + 40.0)
		var p := Vector2(x, hit["position"].y if not hit.is_empty() else root.y)
		pp["pe"] = p
		pp["rol"] = 0.0
		pp["pitch"] = 0.0
		_ancora(pp, p, hit, APOIO)
	J.clear()

func _ancora(pp: Dictionary, p: Vector2, hit: Dictionary, st: int) -> void:
	pp["st"] = st
	pp["anc"] = p
	pp["t_ap"] = 0.0
	pp["tm"] = 0.0
	pp["obj"] = null
	pp["desl_ant"] = null
	var col = hit.get("collider") if not hit.is_empty() else null
	if col != null and is_instance_valid(col) and col is AnimatableBody2D:   # plataforma que se move: âncora NELA
		pp["obj"] = col
		pp["loc"] = (col as Node2D).to_local(p)

func _pos_ancora(pp: Dictionary) -> Vector2:
	var o = pp["obj"]
	if o != null and is_instance_valid(o):
		return (o as Node2D).to_global(pp["loc"])
	return pp["anc"]

func _apoiado(pp: Dictionary) -> bool:
	var s := int(pp["st"])
	return s == APOIO or s == SOLTURA or s == CONTATO

func _quadril(i: int) -> Vector2:
	var pel: Vector2 = J.get("bacia", root + Vector2(0, -_n("bacia_h")))
	return pel + Vector2((-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx, 3.0).rotated(float(J.get("bac_rot", 0.0)))

## Alcance horizontal da perna com a bacia na altura normal (px).
func _alcance_h() -> float:
	var L := _perna_L()
	var h := _n("bacia_h") - 3.0 - _n("tornozelo_h")
	return sqrt(maxf(L * L - h * h, 0.0))

func _perna_L() -> float:
	return _n("coxa") + _n("canela")

## Tornozelo pedido por um pé (rolagem: >0 calcanhar sobe girando na PONTA; <0 ponta sobe girando no CALCANHAR).
func _tornozelo_alvo(pp: Dictionary) -> Vector2:
	var th := _n("tornozelo_h")
	var lado := 1.0 if fx >= 0.0 else -1.0
	if _apoiado(pp):
		var base := _pos_ancora(pp)
		var rol := float(pp["rol"])
		if rol >= 0.0:
			var ponta := base + Vector2(_n("pe_frente") * _lado_junta(), 0)
			return ponta + (Vector2(0, -th) - Vector2(_n("pe_frente") * _lado_junta(), 0)).rotated(rol * lado)
		var calc := base + Vector2(-_n("pe_tras") * _lado_junta(), 0)
		return calc + (Vector2(0, -th) - Vector2(-_n("pe_tras") * _lado_junta(), 0)).rotated(rol * lado)
	return (pp["pe"] as Vector2) + Vector2(0, -th)

## Lado da dobra (joelho/cotovelo): ±1 fora da virada (comprimentos exatos); durante a virada encolhe (escorço do recorte).
func _lado_junta() -> float:
	return signf(fx) * clampf(absf(fx) / 0.9, 0.0, 1.0)

func _angulo_pe(pp: Dictionary) -> float:
	var lado := 1.0 if fx >= 0.0 else -1.0
	return (float(pp["rol"]) if _apoiado(pp) else float(pp["pitch"])) * lado

# ------------------------------------------------------------------ pernas: APOIO → SOLTURA → PASSO → CONTATO (e AR)
func _pernas(dt: float, nk: float) -> void:
	if not no_chao:
		_pernas_ar(dt)
		return
	var face := 1.0 if fx >= 0.0 else -1.0
	if not no_chao_ant:   # POUSO: os dois pés tocam onde estão (projetados no chão); o peso cai na bacia
		for pp in pernas:
			var x: float = clampf(float(pp["pe"].x), root.x - _alcance_h() * 0.6, root.x + _alcance_h() * 0.6)
			var hit := _chao(x, root.y - 12.0, root.y + 30.0)
			if hit.is_empty():
				x = root.x
				hit = _chao(x, root.y - 12.0, root.y + 30.0)
			var p := Vector2(x, hit["position"].y if not hit.is_empty() else root.y)
			pp["pe"] = p
			pp["rol"] = clampf(float(pp["pitch"]), -0.35, 0.2)
			_ancora(pp, p, hit, CONTATO)
		_impulso("comp", minf(land_vy, 1500.0) * _c("compressao"))
		if refino:   # POUSO: o peito continua descendo (dobra à frente), os ombros cedem e a cabeça acena
			var lv := minf(land_vy, 1500.0)
			_impulso("peito_rel", face * lv * _c2("pouso_tronco", 0.0))
			_impulso("omb_y", lv * _c2("pouso_ombro", 0.0))
			_impulso("cabeca", face * lv * _c2("pouso_cabeca", 0.0))
	if _derrapando():   # DERRAPAGEM (arremessado, no chão, sem controle): os pés apoiados escorregam com o corpo
		for pp in pernas:
			if _apoiado(pp):
				var px_ := _pos_ancora(pp).x + vel.x * dt
				var h := _chao(px_, root.y - 12.0, root.y + 26.0)
				var pf := Vector2(px_, h["position"].y if not h.is_empty() else root.y)
				_ancora(pp, pf, h, int(pp["st"]))
				pp["pe"] = pf
				pp["rol"] = lerpf(float(pp["rol"]), 0.0, 0.3)
				if randf() < 0.35:
					faiscas.append([pf + Vector2(randf_range(-6, 6), -2), Vector2(-vel.x * randf_range(0.05, 0.2), randf_range(-40, -10)), 0.0, true])
			elif int(pp["st"]) == PASSO:
				_anda_passo(pp, dt)
		return
	var dirm := 0.0 if absf(vel.x) < 30.0 else signf(vel.x)
	var parando: bool = dirm != 0.0 and signf(acc.x) == -dirm and absf(acc.x) > 1500.0
	var w := _p("largura_parado") * (1.0 - nk)
	var ordem := _ordem_pes()   # [trás, frente] em relação ao lado do robô
	for k in 2:
		var pp: Dictionary = pernas[ordem[k]]
		pp["casa"] = root.x + (-w * 0.5 if k == 0 else w * 0.5) * face
		pp["t_ap"] = float(pp["t_ap"]) + dt
		pp["tm"] = float(pp["tm"]) + dt
		match int(pp["st"]):
			APOIO:
				pp["pe"] = _pos_ancora(pp)
				# perto do fim do apoio o calcanhar sobe (o quadril já passou do pé): prepara a saída
				var atraso := (float(pp["casa"]) - float(pp["pe"].x)) * dirm
				var alvo_rol := 0.0
				if dirm != 0.0 and not parando:
					alvo_rol = clampf((atraso - meio * 0.35) / maxf(meio * 0.8, 1.0), 0.0, 1.0) * _p("rolagem_max") * 0.6
				pp["rol"] = lerpf(float(pp["rol"]), alvo_rol, 0.4)
			SOLTURA:
				pp["pe"] = _pos_ancora(pp)
				var k_sol := clampf(float(pp["tm"]) / maxf(float(pp["dur_sol"]), 0.001), 0.0, 1.0)
				pp["rol"] = lerpf(float(pp["rol0"]), _p("rolagem_max"), k_sol)
				if k_sol >= 1.0 or _sem_alcance(pp, ordem[k], dt):   # o corpo foi embora antes: sai já
					_comeca_passo(pp)
			PASSO:
				pp["de"] = (pp["de"] as Vector2) + plat_v * dt   # o passo acontece no referencial da plataforma
				pp["para"] = (pp["para"] as Vector2) + plat_v * dt
				_anda_passo(pp, dt)
			CONTATO:   # o pé chegou: assenta (calcanhar → sola) e o peso entra
				pp["pe"] = _pos_ancora(pp)
				pp["rol"] = lerpf(float(pp["rol"]), 0.0, 0.35)
				if float(pp["tm"]) >= _p("contato_s") * (1.0 - nk * 0.5):
					pp["st"] = APOIO
					pp["tm"] = 0.0
			AR:
				pp["st"] = APOIO
	# decisão: no máximo UM pé sai por quadro; o mais "atrasado" primeiro
	var melhor := -1
	var pior := 0.0
	var liberar := false
	var L := _perna_L()
	for i in 2:
		var pp: Dictionary = pernas[i]
		var st := int(pp["st"])
		if st != APOIO and st != CONTATO:
			continue
		var fora := _sem_alcance(pp, i, dt)
		if (st == CONTATO or float(pp["t_ap"]) < 0.035) and not fora:
			continue
		if not golpe.is_empty() and not fora and dirm == 0.0:   # golpeando parado: a base fica plantada
			continue
		if _chaves_ativo() and not fora and (dirm == 0.0 or not String(golpe["fase"]) in ["preparo", "chicote"]):
			continue   # C3: os pés seguem as CHAVES (o avanço do motor depois do acerto não arrasta passos)
		var outro: Dictionary = pernas[1 - i]
		var ost := int(outro["st"])
		var u_lib := 1.0 / (2.0 * (1.0 - beta)) - 0.05
		if beta < 0.5:
			u_lib -= 0.2 * (0.5 - beta) / 0.15   # correndo: há fase de voo, o pé de trás pode sair antes
		var livre := ost == APOIO or (ost == PASSO and float(outro["u"]) >= u_lib)
		var err: float
		if dirm != 0.0 and not parando:
			err = (float(pp["casa"]) - float(pp["pe"].x)) * dirm - meio   # >0: ficou para trás além da meia passada
		else:
			err = absf(float(pp["casa"]) - float(pp["pe"].x)) - _p("limiar_parado")
		if fora and not livre:
			melhor = i
			liberar = true
			break
		var urg := err + (100.0 if fora else 0.0)
		if livre and (err > 0.0 or fora) and urg > pior:
			pior = urg
			melhor = i
	if melhor >= 0:
		var pp: Dictionary = pernas[melhor]
		if liberar:
			m_liber += 1   # liberação CONTROLADA: sai num passo curto (sem arrastar, sem esticar a perna)
			pp["rol0"] = float(pp["rol"])
			_comeca_passo(pp, 0.7)
		else:
			var sol := _p("soltura_s") * (1.0 - nk)
			pp["rol0"] = float(pp["rol"])
			if sol > 0.012:
				pp["st"] = SOLTURA
				pp["tm"] = 0.0
				pp["dur_sol"] = sol
			else:
				_comeca_passo(pp)

## O pé apoiado fica fora do alcance nos próximos 2 quadros (quadril previsto com velocidade E aceleração),
## mesmo com a bacia no mais baixo permitido?
func _sem_alcance(pp: Dictionary, i: int, dt: float) -> bool:
	var L := _perna_L()
	var tor := _tornozelo_alvo(pp)
	var avanco := (vel.x + acc.x * dt * 2.0) * dt * 2.0
	# o quadril de agora e o de depois da virada (na virada os quadris trocam de lado): vale o pior
	var hx0 := _quadril(i).x + avanco
	var hx1 := float(J.get("bacia", root).x) + (-1.0 if i == 0 else 1.0) * _n("quadril_dx") * float(r.facing) + avanco
	var y_bacia_min := root.y - _n("bacia_h") + _c("agacha_max") + 3.0
	var dy := maxf(tor.y - y_bacia_min, 0.0)
	var alc := sqrt(maxf(L * L * 0.96 - dy * dy, 0.0))
	return maxf(absf(tor.x - hx0), absf(tor.x - hx1)) > alc

func _ordem_pes() -> Array:
	var face := 1.0 if fx >= 0.0 else -1.0
	var a := (float(pernas[0]["pe"].x) - root.x) * face
	var b := (float(pernas[1]["pe"].x) - root.x) * face
	return [0, 1] if a <= b else [1, 0]

func _comeca_passo(pp: Dictionary, k_dur := 1.0) -> void:
	var tor := _tornozelo_alvo(pp)
	pp["pitch"] = float(pp["rol"])   # continua girando a partir da rolagem (sem estalo)
	pp["st"] = PASSO
	pp["obj"] = null
	pp["u"] = 0.0
	var dirm := 0.0 if absf(vel.x) < 30.0 else signf(vel.x)
	var parando: bool = dirm != 0.0 and signf(acc.x) == -dirm and absf(acc.x) > 1500.0
	var k_alt := 1.0
	if dirm == 0.0:   # ASSENTAR (parado): passinho curto, rápido e rente ao chão — nada de "pedalar" no lugar
		k_dur = minf(k_dur, 0.6)
		k_alt = 0.6
	elif parando:     # FREADA: o pé da frente planta rápido e baixo (não "chuta" para a frente no ar)
		k_dur = minf(k_dur, 0.8)
		k_alt = 0.45
	pp["dur"] = dur * k_dur
	pp["pe"] = tor + Vector2(0, _n("tornozelo_h"))
	pp["de"] = pp["pe"]
	pp["para"] = _destino(pp, float(pp["dur"]))
	pp["alt"] = lerpf(_p("altura_min"), _p("altura_max"), clampf(absf(vel.x) / vmax, 0.0, 1.0)) * k_alt + maxf(float(pp["de"].y) - float(pp["para"].y), 0.0)
	m_passos += 1
	if refino:   # IMPULSÃO: a perna de trás empurra — a bacia ganha velocidade para cima (proporcional à corrida)
		_impulso("comp", -_c2("impulso_passo") * clampf(absf(vel.x) / vmax, 0.0, 1.0))

## Destino do passo: onde o QUADRIL vai estar quando o pé tocar, mais meia passada à frente (no sentido do movimento).
## Sem chão válido (parede, degrau alto, buraco), recua para baixo do corpo.
func _destino(pp: Dictionary, resta: float) -> Vector2:
	if pp.has("para_fixo"):   # passo pedido pelo GOLPE (planta o pé da frente / recua): destino dado, só procura o chão
		var fx_: float = pp["para_fixo"]
		var h := _chao(fx_, root.y - 12.0, root.y + 26.0)
		return Vector2(fx_, h["position"].y if not h.is_empty() else root.y)
	var dirm := 0.0 if absf(vel.x) < 30.0 else signf(vel.x)
	var alvo := root.x + vel.x * resta + dirm * meio
	var parando: bool = dirm != 0.0 and signf(acc.x) == -dirm and absf(acc.x) > 1500.0
	if parando:   # frenagem: planta à frente do ponto onde o corpo vai parar
		alvo = root.x + vel.x * absf(vel.x) / (2.0 * float(Data.ctrl["decel_ground"])) + dirm * meio * 0.6
	if dirm == 0.0:
		alvo = float(pp.get("casa", root.x))
	var L := _perna_L()
	alvo = clampf(alvo, root.x + vel.x * resta - L * 0.75, root.x + vel.x * resta + L * 0.75)
	for k in 4:
		var x := lerpf(alvo, root.x + vel.x * resta, k / 3.0)
		var hit := _chao(x, root.y - 12.0, root.y + 26.0)
		if not hit.is_empty():
			return Vector2(x, hit["position"].y)
	return Vector2(root.x, root.y)

func _anda_passo(pp: Dictionary, dt: float) -> void:
	pp["u"] = float(pp["u"]) + dt / maxf(float(pp["dur"]), 0.01)
	var u := clampf(float(pp["u"]), 0.0, 1.0)
	if u < 0.65:   # o controle mudou → o destino acompanha (suave), sem estalo
		var novo := _destino(pp, float(pp["dur"]) * (1.0 - u))
		pp["para"] = (pp["para"] as Vector2).lerp(novo, 0.3)
	var de: Vector2 = pp["de"]
	var para: Vector2 = pp["para"]
	var sx := u * u * (3.0 - 2.0 * u)
	var arco := sin(PI * pow(u, 0.8))   # sobe rápido (tira o pé), desce mais devagar (procura o chão)
	pp["pe"] = Vector2(lerpf(de.x, para.x, sx), lerpf(de.y, para.y, u) - float(pp["alt"]) * arco)
	# o pé sai com a ponta para baixo (rolagem) e chega com a ponta para cima (calcanhar primeiro)
	if u < 0.5:
		pp["pitch"] = lerpf(maxf(float(pp["pitch"]), 0.0), 0.0, 0.22)
	else:
		pp["pitch"] = lerpf(float(pp["pitch"]), -0.28, 0.25)
	if u >= 1.0:
		var hit := _chao(para.x, para.y - 12.0, para.y + 20.0)
		var pf := Vector2(para.x, hit["position"].y if not hit.is_empty() else para.y)
		pp["pe"] = pf
		pp["rol"] = float(pp["pitch"])
		_ancora(pp, pf, hit, CONTATO)
		pp.erase("para_fixo")
		_impulso("comp", 0.5 + absf(vel.x) * 0.004)   # CONTATO: o peso cai na perna (compressão breve)
		if refino and ch.has("desvio"):   # a marreta "assenta" no ombro a cada passada (cabeça desce e volta)
			var nk_ := clampf(absf(vel.x) / vmax, 0.0, 1.0)
			var face_ := 1.0 if fx >= 0.0 else -1.0
			_impulso("desvio", _c2("quique_passo", 0.0) * nk_)
			_impulso("comp", _c2("contato_passo", 0.0) * nk_)                 # a bacia recebe o peso
			_impulso("peito_rel", face_ * _c2("peito_passo", 0.0) * nk_)     # o peito "cai" sobre a perna
			_impulso("omb_y", _c2("ombro_passo", 0.0) * nk_)                 # os ombros cedem com a marreta

func _pernas_ar(dt: float) -> void:
	# no ar: recolhe subindo; descendo perto do chão, estica para o pouso (procura o chão)
	var hit := _chao(root.x, root.y - 4.0, root.y + 160.0)
	var dist: float = (hit["position"].y - root.y) if not hit.is_empty() else 999.0
	var sobe := clampf(-vel.y / 900.0, 0.0, 1.0)
	var desce := clampf(vel.y / 700.0, 0.0, 1.0) * clampf(1.0 - dist / 160.0, 0.0, 1.0)
	var L := _perna_L()
	var face := 1.0 if fx >= 0.0 else -1.0
	for i in 2:
		var pp: Dictionary = pernas[i]
		if int(pp["st"]) != AR:
			if _apoiado(pp):   # saiu do chão: o pé parte de onde estava (sem salto de posição)
				pp["pe"] = _tornozelo_alvo(pp) + Vector2(0, _n("tornozelo_h"))
				pp["pitch"] = float(pp["rol"])
			pp["st"] = AR
			pp["obj"] = null
			pp["ar_v"] = Vector2.ZERO
			pp["ar_rel"] = (pp["pe"] as Vector2) - _quadril(i)
		var hip := _quadril(i)
		# pose do salto: a perna da FRENTE recolhe o joelho, a de TRÁS fica mais esticada (assimetria = leitura de salto)
		var frente := (1.0 if i == 1 else -0.6) * face
		var encolhe := lerpf(0.95, 0.58 if i == 1 else 0.8, sobe)
		if C2.has("ar_encolhe"):   # ÁPICE: os joelhos sobem (o corpo se fecha) e abrem de novo para procurar o chão
			var ae: Array = C2["ar_encolhe"]
			var apice := 1.0 - clampf(absf(vel.y) / 650.0, 0.0, 1.0)
			encolhe = minf(encolhe, lerpf(0.95, float(ae[0] if i == 1 else ae[1]), maxf(apice, sobe)))
		var alvo := Vector2(frente * lerpf(4.0, 9.0, sobe) - vel.x * 0.008, (L + _n("tornozelo_h")) * encolhe)
		alvo.y = lerpf(alvo.y, (L + _n("tornozelo_h")) * 0.97, desce)
		alvo.y += clampf(-vel.y * 0.008, 0.0, 6.0)   # na arrancada os pés "ficam" um pouco (inércia), sem esticar além do alcance
		if not reacao.is_empty() and reacao["pose"].has("pernas_x"):   # ARREMESSADO: pernas encolhem e ficam para trás
			var Rp: Dictionary = reacao["pose"]
			var wr := _reacao_peso()
			alvo.x += -float(reacao["dir"]) * float(Rp["pernas_x"]) * (1.0 if i == 1 else 0.6) * wr
			alvo.y = lerpf(alvo.y, (L + _n("tornozelo_h")) * float(Rp.get("encolhe", 0.8)) * (1.0 if i == 1 else 1.08), wr * (1.0 - desce))
		# a mola trabalha RELATIVA ao quadril: o corpo subindo/descendo rápido não arrasta os pés (antes: pernas retas
		# na subida e encolhidas na descida, por atraso da mola em coordenadas do mundo)
		var rel: Vector2 = pp.get("ar_rel", alvo)
		var vv: Vector2 = pp["ar_v"]
		var w := TAU * 6.5
		vv = (vv + dt * w * w * (alvo - rel)) / (1.0 + dt * 2.0 * 0.8 * w + dt * dt * w * w)
		rel += vv * dt
		pp["ar_rel"] = rel
		var pe: Vector2 = hip + rel
		var tor := pe + Vector2(0, -_n("tornozelo_h"))
		if tor.distance_to(hip) > L * 0.999:   # a mola nunca leva o pé além do alcance (a perna não estica)
			pe = hip + (tor - hip).normalized() * L * 0.999 + Vector2(0, _n("tornozelo_h"))
			pp["ar_rel"] = pe - hip
		pp["pe"] = pe
		pp["ar_v"] = vv
		pp["pitch"] = lerpf(float(pp["pitch"]), 0.3 * (1.0 - desce) - 0.15 * desce, 0.15)

# ------------------------------------------------------------------ corpo: bacia, tronco, cabeça, ferramenta, braços
func _corpo(dt: float, nk: float) -> void:
	if refino:
		_corpo2(dt, nk)
		return
	var face := 1.0 if fx >= 0.0 else -1.0
	# BACIA (mola): agacha correndo; impulsos no pouso e em cada contato; estica no impulso do salto
	var comp_alvo := nk * _c("agacha_corrida")
	if not no_chao:
		comp_alvo = -2.5 if vel.y < 0.0 else 0.0
	var comp := _mola("comp", comp_alvo, _c("f_bacia"), _c("z_bacia"), dt)
	# deslocamento do peso: à frente quando acelera (empurra), atrás quando freia (a perna da frente segura)
	var desl_alvo := clampf(acc.x * 0.0012 * _c("peso"), -_c("desloc_max"), _c("desloc_max"))
	var n_ap := 0
	var apoio_x := 0.0
	for pp in pernas:
		if _apoiado(pp):
			apoio_x += float(pp["pe"].x)
			n_ap += 1
	if n_ap == 1 and no_chao and nk < 0.5:   # andando: o peso passa por cima do pé que sustenta
		desl_alvo += clampf((apoio_x - root.x) * 0.25, -3.0, 3.0) * (1.0 - nk * 2.0)
	var desl := _mola("desl", desl_alvo, _c("f_bacia") * 0.8, 0.7, dt)
	var pel := root + Vector2(desl, -_n("bacia_h") + comp)
	# POSTURA: a bacia desce o necessário para as pernas apoiadas alcançarem o pé (até agacha_max); além disso o pé sai
	var L := _perna_L() * 0.985
	var baixa := false
	var y_lim := root.y - _n("bacia_h") + _c("agacha_max")
	for i in 2:
		var pp: Dictionary = pernas[i]
		if _apoiado(pp):
			var tor := _tornozelo_alvo(pp)
			var hx := pel.x + (-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx
			var dx := absf(tor.x - hx)
			var y_ok := tor.y - (sqrt(L * L - dx * dx) if dx < L else 0.0) - 3.0
			if y_ok > pel.y:
				pel.y = minf(y_ok, y_lim)
				baixa = y_ok >= y_lim - 0.5 or baixa
	# ...e se ainda faltar, o peso (bacia) vai na direção do pé que sustenta, até desloc_max: postura antes de esticar
	for i in 2:
		var pp: Dictionary = pernas[i]
		if _apoiado(pp):
			var tor := _tornozelo_alvo(pp)
			var hx := pel.x + (-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx
			var dy := tor.y - (pel.y + 3.0)
			var alc := sqrt(maxf(L * L - dy * dy, 0.0))
			var falta := absf(tor.x - hx) - alc
			if falta > 0.0:
				pel.x = clampf(pel.x + signf(tor.x - hx) * falta, root.x - _c("desloc_max") * 1.5, root.x + _c("desloc_max") * 1.5)
	J["bacia_baixa"] = baixa
	J["bacia"] = pel
	# TRONCO: aceleração e velocidade (mola mais lenta que a bacia = atraso NATURAL da massa de cima)
	var incl_alvo := signf(vel.x) * nk * _c("incl_corrida") + clampf(acc.x / 3000.0, -1.0, 1.0) * _c("incl_acel")
	if not no_chao:
		incl_alvo = signf(vel.x) * nk * _c("incl_corrida") * 0.6 + clampf(vel.y / 1100.0, -1.0, 1.0) * 5.0 * face
	var incl := deg_to_rad(_mola("tronco", incl_alvo, _c("f_tronco"), _c("z_tronco"), dt))
	# contra-rotação ombros × quadril com o passo: o ombro do lado da perna que vai, volta
	var fase := 0.0
	for i in 2:
		if int(pernas[i]["st"]) == PASSO:
			fase += (1.0 if i == 1 else -1.0) * sin(PI * clampf(float(pernas[i]["u"]), 0.0, 1.0))
	var torcao := _mola("torcao", fase * clampf(nk * 1.5, 0.0, 1.0) * 2.5, 5.5, 0.6, dt)
	var cintura := pel + Vector2(0, -6.0)
	var dir_t := Vector2(sin(incl), -cos(incl))
	var peito := cintura + dir_t * _n("tronco")
	J["cintura"] = cintura
	J["peito"] = peito
	J["incl"] = incl
	# CABEÇA: estabiliza o olhar (desfaz parte da inclinação do tronco) e chega DEPOIS dele
	var cab_alvo := -rad_to_deg(incl) * 0.6 + clampf(vel.y / 1200.0, -1.0, 1.0) * 5.0 * face
	var cab := deg_to_rad(_mola("cabeca", cab_alvo, _c("f_cabeca"), _c("z_cabeca"), dt))
	J["pescoco"] = peito + dir_t * 2.0
	J["cabeca_a"] = incl + cab
	J["cabeca"] = (J["pescoco"] as Vector2) + Vector2(0, -_n("pescoco")).rotated(incl + cab)
	# FERRAMENTA (pivô próprio, duas pegas): a inércia faz ela atrasar na arrancada e passar do ponto na parada
	var po: Dictionary = d["porte"]
	var piv_rig := _v(po["pivo"])
	var piv := cintura + Vector2((piv_rig.x + torcao * 0.5) * fx, piv_rig.y).rotated(incl * 0.7)
	var ang_alvo := float(po["ang"]) + acc.x * face * _c("inercia_ferr") * 0.06 + sin(t * 1.6) * 1.2 * (1.0 - nk)
	if not no_chao:
		ang_alvo -= clampf(vel.y / 900.0, -1.0, 1.0) * 10.0
	var fa := _mola("ferr", ang_alvo, _c("f_ferr"), _c("z_ferr"), dt)
	if no_chao and not no_chao_ant:   # QUIQUE no pouso: a ponta da ferramenta continua descendo (peso) e a mola devolve
		var cai := signf(cos(deg_to_rad(float(po["ang"]))))   # sentido do ângulo em que a ponta desce
		_impulso("ferr", cai * minf(land_vy, 1500.0) * float(C.get("quique_ferr", 0.05)))
	var a_mundo := deg_to_rad(fa) + incl * 0.7
	var dirf := Vector2(cos(a_mundo) * fx, sin(a_mundo))
	J["ferr_piv"] = piv
	J["ferr_dir"] = dirf
	var fe: Dictionary = d["ferramenta"]
	J["pega1"] = piv + dirf * float(fe["pega1"])
	J["pega2"] = piv + dirf * float(fe["pega2"])
	J["ferr_fim"] = piv + dirf * float(fe["comp"])
	# OMBROS e BRAÇOS (as duas mãos SEMPRE no cabo): memória do lado do cotovelo, com histerese
	var o_f := _v(d["ombro"])
	var o_t := _v(d["ombro_tras"])
	var ombro_f := cintura + Vector2(o_f.x * fx + torcao * 0.6 * face, o_f.y).rotated(incl)
	var ombro_t := cintura + Vector2(o_t.x * fx - torcao * 0.6 * face, o_t.y).rotated(incl)
	J["ombro_f"] = ombro_f
	J["ombro_t"] = ombro_t
	var bracos := [[ombro_t, J["pega2"]], [ombro_f, J["pega1"]]]
	for k in 2:   # cotovelo do lado ANATÔMICO (para trás/baixo), nunca troca; na virada, escorço
		var res: Array = ik2(bracos[k][0], bracos[k][1], _n("braco"), _n("antebraco"), _lado_junta(), _n("cotovelo_max"))
		var rel: Vector2 = (res[0] as Vector2) - (bracos[k][0] as Vector2)   # cotovelo em relação ao ombro
		if J.has("cot_rel%d" % k) and absf(fx) >= 0.9:
			var salto := rel.distance_to(J["cot_rel%d" % k])
			m_cot_salto = maxf(m_cot_salto, salto)
			if salto > 3.0 and _dbg:
				print("RIGDBG cotovelo %d salto %.1f fx %.2f alvo_dist %.1f st %s" % [k, salto, fx, (bracos[k][1] as Vector2).distance_to(bracos[k][0]), estados()])
		J["cot_rel%d" % k] = rel
		J["sh%d" % k] = bracos[k][0]
		J["cot%d" % k] = res[0]
		J["mao%d" % k] = res[1]
	# PERNAS: quadril → joelho (sempre para a FRENTE do robô; na virada, escorço) → tornozelo
	for i in 2:
		var pp: Dictionary = pernas[i]
		var hip := _quadril(i)
		var tor := _tornozelo_alvo(pp)
		var res := ik2(hip, tor, _n("coxa"), _n("canela"), -_lado_junta(), _n("joelho_max"))
		J["quadril%d" % i] = hip
		J["joelho%d" % i] = res[0]
		J["tornozelo%d" % i] = res[1]
		J["tor_alvo%d" % i] = tor
		# pé rígido preso ao tornozelo ALCANÇADO (se a perna não alcança, isso aparece e é medido)
		var ang := _angulo_pe(pp)
		var th := _n("tornozelo_h")
		J["ponta%d" % i] = (res[1] as Vector2) + Vector2(_n("pe_frente") * _lado_junta(), th).rotated(ang)
		J["calc%d" % i] = (res[1] as Vector2) + Vector2(-_n("pe_tras") * _lado_junta(), th).rotated(ang)
	# centro de massa aproximado (peso por parte)
	J["cm"] = pel * 0.32 + peito * 0.3 + (J["cabeca"] as Vector2) * 0.1 + (piv + dirf * float(fe["comp"]) * 0.6) * 0.12 \
		+ (J["joelho0"] as Vector2) * 0.08 + (J["joelho1"] as Vector2) * 0.08

# ------------------------------------------------------------------ P1.1: corpo articulado + ferramenta com massa
## Cadeia: BACIA (altura, peso e GIRO que acompanha a impulsão) → LOMBAR → PEITO (mais lento: a massa de cima chega
## depois e compensa o giro da bacia) → CINTURA ESCAPULAR (ombros com inércia própria) → PESCOÇO → CABEÇA (estabiliza).
## A FERRAMENTA tem massa: o ângulo é a pose de porte (ou a trajetória planejada do golpe) + um DESVIO causado pela
## aceleração real do pivô (as mãos); o centro de massa dela desloca o tronco/bacia (contrapeso). As duas mãos ficam nas
## pegas: se a pega sai do alcance dos braços, o PIVÔ vem para perto dos ombros (os braços nunca esticam além do limite).
func _c2(k: String, pad := 0.0) -> float:
	return float(C2.get(k, pad))

func _corpo2(dt: float, nk: float) -> void:
	var face := 1.0 if fx >= 0.0 else -1.0
	var A := _golpe_quadro(dt)                 # camada de ATAQUE ({} sem golpe)
	var wg: float = A.get("wg", 0.0)
	var dmax := _c("desloc_max")
	# ---- BACIA: altura (mola com impulsos de contato/impulsão), peso (deslocamento) e giro
	var comp_alvo := nk * _c("agacha_corrida")
	if not no_chao:
		comp_alvo = -2.5 if vel.y < 0.0 else 0.0
	comp_alvo = _gv(A, "agacha", comp_alvo)
	# camada de REAÇÃO (golpe recebido / arremesso): soma à pose; sinais relativos a para onde o golpe EMPURRA
	var wr := _reacao_peso()
	var Rp: Dictionary = reacao.get("pose", {})
	var rdir: float = reacao.get("dir", 0.0)
	comp_alvo += float(Rp.get("agacha", 0.0)) * wr
	var freio := 0.0   # 0..1: o corpo está freando (aceleração contra a velocidade)
	if no_chao and absf(vel.x) > 30.0 and signf(acc.x) == -signf(vel.x):
		freio = clampf(absf(acc.x) / 4800.0, 0.0, 1.0)
	comp_alvo += _c2("agacha_freio", 0.0) * freio
	var comp := _mola("comp", comp_alvo, _c("f_bacia"), _c("z_bacia"), dt)
	var desl_alvo := clampf(acc.x * 0.0012 * _c("peso"), -dmax, dmax)
	var n_ap := 0
	var apoio_x := 0.0
	for pp in pernas:
		if _apoiado(pp):
			apoio_x += float(pp["pe"].x)
			n_ap += 1
	if n_ap == 1 and no_chao and nk < 0.5:
		desl_alvo += clampf((apoio_x - root.x) * 0.25, -3.0, 3.0) * (1.0 - nk * 2.0)
	var com_d := float(J.get("com_dx", 0.0))   # contrapeso: a ferramenta foi para a frente → a bacia vai para trás
	desl_alvo -= com_d * _c2("contrapeso_bacia") * face * (1.0 - wg)
	desl_alvo = _gv(A, "bacia_x", desl_alvo, face) + rdir * float(Rp.get("bacia_x", 0.0)) * wr
	var desl := _mola("desl", desl_alvo, _c("f_bacia") * 0.8, 0.7, dt)
	var pel := root + Vector2(desl, -_n("bacia_h") + comp)
	var L := _perna_L() * 0.985
	var baixa := false
	var y_lim := root.y - _n("bacia_h") + _c("agacha_max")
	for i in 2:
		var pp: Dictionary = pernas[i]
		if _apoiado(pp):
			var tor := _tornozelo_alvo(pp)
			var hx := pel.x + (-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx
			var dx := absf(tor.x - hx)
			var y_ok := tor.y - (sqrt(L * L - dx * dx) if dx < L else 0.0) - 3.0
			if y_ok > pel.y:
				pel.y = minf(y_ok, y_lim)
				baixa = y_ok >= y_lim - 0.5 or baixa
	for i in 2:
		var pp: Dictionary = pernas[i]
		if _apoiado(pp):
			var tor := _tornozelo_alvo(pp)
			var hx := pel.x + (-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx
			var dy := tor.y - (pel.y + 3.0)
			var alc := sqrt(maxf(L * L - dy * dy, 0.0))
			var falta := absf(tor.x - hx) - alc
			if falta > 0.0:
				pel.x = clampf(pel.x + signf(tor.x - hx) * falta, root.x - dmax * 1.5, root.x + dmax * 1.5)
	J["bacia_baixa"] = baixa
	J["bacia"] = pel
	# fase do passo (perna no ar): 1 no começo do voo da perna, −1 no fim — dá o giro da bacia e a contra-rotação
	var fase_t := 0.0     # torção (ombros × quadril)
	var fase_b := 0.0     # giro da bacia
	for i in 2:
		if int(pernas[i]["st"]) == PASSO:
			var u := clampf(float(pernas[i]["u"]), 0.0, 1.0)
			fase_t += (1.0 if i == 1 else -1.0) * sin(PI * u)
			fase_b += cos(PI * u)
	var bac_alvo := face * nk * (_c2("bacia_giro_corrida") + _c2("bacia_giro_passo") * fase_b)
	bac_alvo = _gv(A, "bacia_giro", bac_alvo, face)
	var bac := deg_to_rad(_mola("bac_rot", bac_alvo, _c2("f_bacia_giro", 5.0), _c2("z_bacia_giro", 0.55), dt))
	J["bac_rot"] = bac
	# ---- TRONCO: inclinação desejada (corrida, aceleração, ar, contrapeso da ferramenta, golpe)
	var incl_alvo := signf(vel.x) * nk * _c2("incl_corrida", _c("incl_corrida")) \
		+ clampf(acc.x / 3000.0, -1.0, 1.0) * _c2("incl_acel", _c("incl_acel"))
	if not no_chao:
		incl_alvo = signf(vel.x) * nk * _c2("incl_corrida", _c("incl_corrida")) * 0.6 + clampf(vel.y / 1100.0, -1.0, 1.0) * 5.0 * face
		incl_alvo += face * _c2("ar_curva", 0.0) * (1.0 - clampf(absf(vel.y) / 650.0, 0.0, 1.0))   # fecha no ápice
	incl_alvo -= com_d * _c2("contrapeso_tronco") * face * (1.0 - wg)
	incl_alvo = _gv(A, "incl", incl_alvo, face) + rdir * float(Rp.get("incl", 0.0)) * wr
	# a LOMBAR leva metade e desfaz parte do giro da bacia; o PEITO completa (mola mais lenta = chega depois)
	var bac_g := rad_to_deg(bac)
	# INÉRCIA do peito: o quadril acelera/freia e o peito (massa de cima) continua — pancada para a frente na freada
	if no_chao and ch.has("peito_rel"):
		_impulso("peito_rel", clampf(-acc.x, -8000.0, 8000.0) * _c2("peito_inercia", 0.0) * dt)
	var lomb_alvo := incl_alvo * _c2("lombar_parte", 0.45) - bac_g * _c2("lombar_compensa", 0.6)
	lomb_alvo = _gv(A, "lombar", lomb_alvo, face)   # golpe pode dobrar/arquear a lombar por conta própria
	var lomb := _mola("lombar", lomb_alvo, _c2("f_lombar", 5.5), _c2("z_lombar", 0.6), dt)
	var lomb_w := deg_to_rad(bac_g + lomb)
	var pei_alvo := _gv(A, "peito", incl_alvo - (bac_g + lomb), face)
	var pei := _mola("peito_rel", pei_alvo, _c2("f_peito", 3.6), _c2("z_peito", 0.5), dt)
	var peito_w := lomb_w + deg_to_rad(pei)
	var cintura := pel + Vector2(0, -6.0).rotated(bac)
	var l_lomb := _c2("lombar", 6.0)
	var meio := cintura + Vector2(0, -l_lomb).rotated(lomb_w)
	var peito := meio + Vector2(0, -(_n("tronco") - l_lomb)).rotated(peito_w)
	J["cintura"] = cintura
	J["meio"] = meio
	J["peito"] = peito
	J["incl"] = peito_w
	J["lomb_a"] = lomb_w
	# aceleração do peito (para a inércia dos ombros e da cabeça)
	if _peito_ant != Vector2.ZERO:
		var v := (peito - _peito_ant) / dt
		_peito_a = _peito_a.lerp((v - _peito_v) / dt, 0.4)
		_peito_v = v
	_peito_ant = peito
	var pa := _peito_a.limit_length(6000.0)
	# ---- CINTURA ESCAPULAR: carga da ferramenta + inércia (o peito acelera, os ombros chegam depois) + golpe
	var carga := _v(C2.get("ombro_carga", [0, 1]))
	var ox_alvo := carga.x * face - pa.x * _c2("ombro_inercia")
	var oy_alvo := carga.y - pa.y * _c2("ombro_inercia")
	ox_alvo = _gv(A, "ombro_x", ox_alvo, face)
	oy_alvo = _gv(A, "ombro_y", oy_alvo) + float(Rp.get("ombro_y", 0.0)) * wr
	var ol := C2.get("ombro_lim", [5, 4, 5]) as Array
	var omb := Vector2(_mola("omb_x", clampf(ox_alvo, -float(ol[0]), float(ol[0])), _c2("f_ombro", 5.0), _c2("z_ombro", 0.45), dt),
		_mola("omb_y", clampf(oy_alvo, -float(ol[1]), float(ol[2])), _c2("f_ombro", 5.0), _c2("z_ombro", 0.45), dt))
	var tor_alvo := fase_t * clampf(nk * 1.5, 0.0, 1.0) * _c2("torcao", 2.5)
	tor_alvo = _gv(A, "giro", tor_alvo)
	var torcao := _mola("torcao", tor_alvo, _c2("f_torcao", 5.5), 0.6, dt)
	var o_f := _v(d["ombro"])
	var o_t := _v(d["ombro_tras"])
	# ombros presos ao PEITO (giram com ele); coordenadas de dados relativas à cintura, como no P1
	var ombro_f := meio + Vector2(o_f.x * fx + torcao * 0.6 * face, o_f.y + l_lomb).rotated(peito_w) + omb
	var ombro_t := meio + Vector2(o_t.x * fx - torcao * 0.6 * face, o_t.y + l_lomb).rotated(peito_w) + omb
	J["ombro_f"] = ombro_f
	J["ombro_t"] = ombro_t
	# ---- PESCOÇO e CABEÇA: estabiliza o olhar; balança um pouco depois do peito (mola de posição)
	var dir_p := Vector2(sin(peito_w), -cos(peito_w))
	var cab_alvo := -rad_to_deg(peito_w) * _c2("cab_estab", 0.6) + clampf(vel.y / 1200.0, -1.0, 1.0) * 5.0 * face
	cab_alvo = _gv(A, "cab", cab_alvo, face) + rdir * float(Rp.get("cab", 0.0)) * wr
	var cab := deg_to_rad(_mola("cabeca", cab_alvo, _c("f_cabeca"), _c("z_cabeca"), dt))
	var cab_y := _mola("cab_y", clampf(-pa.y * _c2("cabeca_inercia", 0.0004), -2.0, 2.0), 6.0, 0.4, dt)
	J["pescoco"] = peito + dir_p * 2.0
	J["cabeca_a"] = peito_w + cab
	J["cabeca"] = (J["pescoco"] as Vector2) + Vector2(0, -_n("pescoco")).rotated(peito_w + cab) + Vector2(0, cab_y)
	# ---- FERRAMENTA: pivô nas mãos (preso ao peito) + ângulo planejado + desvio pela inércia
	var po: Dictionary = d["porte"]
	var fe: Dictionary = d["ferramenta"]
	var piv_rig := _v(C2.get("pivo", po["pivo"]))   # P1.1 pode segurar a ferramenta em outro ponto (braço menos dobrado)
	var px := _gv(A, "piv_x", piv_rig.x)
	var py := _gv(A, "piv_y", piv_rig.y)
	# na RECUPERAÇÃO as travas de contato se soltam aos poucos (volta contínua para a guarda)
	var solta_trava: float = float(A["e"]) if not A.is_empty() and int(A["seg"]) == (golpe["def"]["chaves"] as Array).size() - 1 else 0.0
	if not golpe.is_empty() and golpe.has("px_contato"):   # estocada que acertou: as mãos não avançam além do contato
		px = minf(px, float(golpe["px_contato"]) + 1.5 + 60.0 * solta_trava)
	J["px_plan"] = px
	var piv := meio + Vector2((px + torcao * 0.5) * fx, py + l_lomb).rotated(peito_w)
	piv.x -= com_d * _c2("contrapeso_pivo") * face * (1.0 - wg)   # Guindaste: as mãos recuam quando a ponta pesa à frente
	var ang_base := float(po["ang"]) + rad_to_deg(peito_w) * face * _c2("segue_peito", 0.8)
	var ang := _gv(A, "ferr", ang_base)
	# CONTATO de verdade: depois de acertar, golpe leve não atravessa o alvo — a ferramenta para no ponto de contato
	# (e quica, pelo desvio); só o golpe que "atravessa" (pesado) continua, porque o alvo é arremessado
	if not golpe.is_empty() and bool(golpe["acertou"]) and golpe.has("ang_contato"):
		var ac := float(golpe["ang_contato"])
		var sg := float(golpe["sentido"])
		ang = ac + sg * minf((ang - ac) * sg, 4.0 + 360.0 * solta_trava)
	# reação: a marreta vira FREIO — a cabeça desce até o chão do lado de quem bateu (por cima: nunca pelas pernas)
	var w_chao := _mola("w_ferr_chao", wr if bool(Rp.get("ferr_chao", false)) else 0.0, 2.6, 0.75, dt)
	if w_chao > 0.001:
		var alt := clampf((root.y - 9.0 - piv.y) / float(fe["comp"]), -1.0, 1.0)
		var th := rad_to_deg(asin(alt))
		var ac_ := th if _ferr_frente else -180.0 - th   # quem bateu está à frente: cabeça na frente; atrás: atrás
		ang = lerpf(ang, ac_, clampf(w_chao, 0.0, 1.0))
	J["w_ferr_chao"] = w_chao
	J["ang_plan"] = ang
	# inércia: a aceleração do pivô gira a ferramenta em torno das mãos (α = (dir × −a) / r do centro de massa)
	var dir0 := Vector2(cos(deg_to_rad(ang)) * fx, sin(deg_to_rad(ang)))
	if _piv_ant != Vector2.ZERO:
		var v := (piv - _piv_ant) / dt
		_piv_a = _piv_a.lerp((v - _piv_v) / dt, 0.5)
		_piv_v = v
	_piv_ant = piv
	var r_com := float(fe["comp"]) * _c2("com_ferr", 0.6)
	var a_piv := _piv_a.limit_length(20000.0)
	a_piv.y = clampf(a_piv.y, -_c2("ferr_acc_v", 20000.0), _c2("ferr_acc_v", 20000.0))
	var alfa := (dir0.x * -a_piv.y - dir0.y * -a_piv.x) / maxf(r_com, 1.0)   # rad/s² no mundo
	# na VIRADA o pivô é espelhado de um lado para o outro: isso não é aceleração de verdade (não empurra a marreta)
	var kv := clampf((absf(fx) - 0.8) / 0.15, 0.0, 1.0) if bool(C2.get("ferr_ignora_virada", false)) else 1.0
	_impulso("desvio", rad_to_deg(alfa) * face * _c2("inercia_ferr", 0.05) * (1.0 - 0.7 * wg) * kv * dt)
	var dmx := lerpf(_c2("desvio_max", 20.0), float(Rp.get("desvio_max", _c2("desvio_max", 20.0))), wr)
	var desvio := clampf(_mola("desvio", 0.0, _c2("f_ferr", 3.0), _c2("z_ferr", 0.4), dt), -dmx, dmx)
	if bool(C2.get("desvio_suave", false)):   # limite SUAVE: a marreta chega ao fim do curso devagar (sem batente seco)
		desvio = dmx * tanh(float(ch["desvio"][0]) / maxf(dmx, 1.0))
	ch["desvio"][0] = desvio
	var a_rad := deg_to_rad(ang + desvio)
	var dirf := Vector2(cos(a_rad) * fx, sin(a_rad))
	# as duas mãos nas pegas: pega fora do alcance (ou perto demais) → o pivô se ajusta, nunca o braço estica
	var alc_b := (_n("braco") + _n("antebraco")) * 0.97
	var p1 := float(fe["pega1"])
	var p2 := float(fe["pega2"])
	for it in 6:   # 6 passes: no arco rápido do golpe pesado as duas pegas competem
		for k in 2:
			var sh: Vector2 = ombro_t if k == 0 else ombro_f
			var pg := piv + dirf * (p2 if k == 0 else p1)
			var dd := pg - sh
			if dd.length() > alc_b:
				piv -= dd.normalized() * (dd.length() - alc_b)
			elif dd.length() < _c2("pega_min", 6.0):   # mão colada no ombro deixa o cotovelo instável: mantém folga
				piv += dd.normalized() * (_c2("pega_min", 6.0) - dd.length())
	if _c2("ferr_puxa", 0.0) > 0.0:   # a marreta girando rápido puxa as mãos pelo cabo (braços estendem)
		piv += dirf * clampf(absf(float(ch["desvio"][1])) * _c2("ferr_puxa", 0.0), 0.0, 3.0)
	if _tremor != 0.0:
		piv += Vector2(_tremor, 0)
	J["ferr_piv"] = piv
	J["ferr_dir"] = dirf
	J["pega1"] = piv + dirf * p1
	J["pega2"] = piv + dirf * p2
	J["ferr_fim"] = piv + dirf * float(fe["comp"])
	var com := piv + dirf * r_com
	J["com_ferr"] = com
	var rest_dx := piv_rig.x + cos(deg_to_rad(float(po["ang"]))) * r_com
	J["com_dx"] = ((com.x - pel.x) * face - rest_dx) if wg < 0.999 else 0.0
	# ---- BRAÇOS (IK com memória do lado do cotovelo, como no P1)
	var bracos := [[ombro_t, J["pega2"]], [ombro_f, J["pega1"]]]
	for k in 2:
		var res: Array = ik2(bracos[k][0], bracos[k][1], _n("braco"), _n("antebraco"), _lado_junta(), _n("cotovelo_max"))
		var rel: Vector2 = (res[0] as Vector2) - (bracos[k][0] as Vector2)
		if J.has("cot_rel%d" % k) and absf(fx) >= 0.9 and golpe.is_empty() and reacao.is_empty():
			var salto := rel.distance_to(J["cot_rel%d" % k])
			m_cot_salto = maxf(m_cot_salto, salto)
			if salto > 2.5 and _dbg:
				print("RIGDBG2 cotovelo %d salto %.2f st %s vel %s acc %s desvio %.1f omb %s no_chao %s alvo_dist %.1f" % [k, salto, estados(), str(vel.round()), str(acc.round()), desvio, str(omb), str(no_chao), (bracos[k][1] as Vector2).distance_to(bracos[k][0])])
		J["cot_rel%d" % k] = rel
		J["sh%d" % k] = bracos[k][0]
		J["cot%d" % k] = res[0]
		J["mao%d" % k] = res[1]
		if absf(fx) >= 0.9:
			m_mao = maxf(m_mao, (res[1] as Vector2).distance_to(bracos[k][1]))
			if _dbg and (res[1] as Vector2).distance_to(bracos[k][1]) > 0.5:
				print("RIGDBG3 mao %d fora %.2f seg %s d_t %.1f d_f %.1f alc %.1f ang %.0f" % [k, (res[1] as Vector2).distance_to(bracos[k][1]), str(golpe.get("seg", "")) if not golpe.is_empty() else "", (J["pega2"] - ombro_t).length(), (J["pega1"] - ombro_f).length(), alc_b, rad_to_deg(a_rad)])
	# ---- PERNAS (iguais ao P1)
	for i in 2:
		var pp: Dictionary = pernas[i]
		var hip := _quadril(i)
		var tor := _tornozelo_alvo(pp)
		var res := ik2(hip, tor, _n("coxa"), _n("canela"), -_lado_junta(), _n("joelho_max"))
		J["quadril%d" % i] = hip
		J["joelho%d" % i] = res[0]
		J["tornozelo%d" % i] = res[1]
		J["tor_alvo%d" % i] = tor
		var ang_p := _angulo_pe(pp)
		var th := _n("tornozelo_h")
		J["ponta%d" % i] = (res[1] as Vector2) + Vector2(_n("pe_frente") * _lado_junta(), th).rotated(ang_p)
		J["calc%d" % i] = (res[1] as Vector2) + Vector2(-_n("pe_tras") * _lado_junta(), th).rotated(ang_p)
	J["cm"] = pel * 0.3 + peito * 0.28 + (J["cabeca"] as Vector2) * 0.1 + com * (0.12 + _c2("massa_ferr", 0.1) * 0.3) \
		+ (J["joelho0"] as Vector2) * 0.08 + (J["joelho1"] as Vector2) * 0.08
	J["cm"] = (J["cm"] as Vector2) / (0.96 + _c2("massa_ferr", 0.1) * 0.3)
	# ponta: salto por quadro fora de golpe (tremedeira/estalo de pose)
	var ponta: Vector2 = J["ferr_fim"]
	if golpe.is_empty() and reacao.is_empty() and _ponta_ant != Vector2.ZERO and absf(fx) >= 0.9:
		var sp := (ponta - _ponta_ant) - (root - prev_root)
		m_ponta_salto = maxf(m_ponta_salto, maxf(sp.length() - (vel.length() * 0.0), 0.0))
	_ponta_ant = ponta
	if w_chao > 0.6 and no_chao and absf(vel.x) > 120.0 and (J["ferr_fim"] as Vector2).y > root.y - 16.0:
		for q in 2:
			faiscas.append([(J["ferr_fim"] as Vector2) + Vector2(0, 8), Vector2(-vel.x * randf_range(0.2, 0.6), randf_range(-260, -60)), 0.0, false])
	for f in faiscas:
		f[1] = (f[1] as Vector2) + Vector2(0, 900.0 if not bool(f[3]) else -30.0) * dt
		f[0] = (f[0] as Vector2) + (f[1] as Vector2) * dt
		f[2] = float(f[2]) + dt
	faiscas = faiscas.filter(func(f): return float(f[2]) < (0.22 if not bool(f[3]) else 0.45))
	if _trilha_ativa():
		_trilha_quadro(dt)
	_golpe_acerto(A)
	for im in impactos:
		im[1] = float(im[1]) + dt
	impactos = impactos.filter(func(im): return float(im[1]) < 0.25)

# ------------------------------------------------------------------ REAÇÕES: golpe recebido e arremesso
## Golpe RECEBIDO. dirp = para onde o golpe empurra (±1, mundo); a física do robô recebe o empurrão de quem bateu (o rig
## só lê). Tranco = impulsos nas molas (o peito vai com o golpe, a cabeça fica e chicoteia, a bacia cede, a ferramenta
## segue pela inércia das mãos); pose = alvo somado às molas com envelope; fases do arremesso: ar → derrapa → volta.
func reagir(tipo: String, dirp: float, ponto := Vector2.ZERO) -> bool:
	var R: Dictionary = d.get("reacoes", {}).get(tipo, {}) if refino else {}
	if R.is_empty():
		return false
	var esq := tipo.begins_with("esquiva")   # RC05: a esquiva usa a mesma camada (pose somada + fases), sem tranco
	if bool(golpe.get("preso", false)) and alvo != null and is_instance_valid(alvo):
		alvo.solta(0.0)
	if esq:
		pass   # o golpe (se houver) sai pelo próprio caminho: o motor zera o ataque e o rig sai por mistura/trilha
	elif bool(C2.get("emenda", false)):
		_sai_golpe(0.1)   # o golpe interrompido sai por mistura (sem estalo); o tranco vem por cima
	else:
		golpe = {}
	segurando = false
	reacao = {"tipo": tipo, "def": R, "dir": dirp, "t": 0.0, "fase": "golpe", "t_fase": 0.0, "pose": R.get("pose", {})}
	_ferr_frente = -dirp == (1.0 if fx >= 0.0 else -1.0)
	treme = int(R.get("tremor", 3))
	flash = float(R.get("flash", 1.0))
	reacoes_n += 1
	for par in [["peito_rel", "tronco", 1.0], ["lombar", "lombar", 1.0], ["cabeca", "cabeca", 1.0], ["desl", "bacia", 1.0],
			["giro_corpo", "giro", 1.0], ["desvio", "ferr", 1.0]]:
		if R.has(par[1]):
			if not ch.has(par[0]):
				ch[par[0]] = [0.0, 0.0]
			ch[par[0]][1] += dirp * float(R[par[1]])
	_impulso("comp", float(R.get("agacha", 0.0)))
	if ponto != Vector2.ZERO:
		impactos.append([ponto, 0.0])
	if R.has("pe") and no_chao:   # passo de equilíbrio: o pé do lado do empurrão recua/avança para segurar o corpo
		var face := 1.0 if fx >= 0.0 else -1.0
		_pede_passo(float(R["pe"]) * rdir_rel(dirp, face), float(R.get("pe_s", 0.1)))
	return true

## +1 se o empurrão é para a frente do robô, −1 se é para trás.
func rdir_rel(dirp: float, face: float) -> float:
	return 1.0 if dirp == face else -1.0

func _derrapando() -> bool:
	return not reacao.is_empty() and String(reacao["fase"]) == "derrapa" and no_chao

## Peso da camada de reação neste quadro (0 = locomoção pura).
func _reacao_peso() -> float:
	if reacao.is_empty():
		return 0.0
	var R: Dictionary = reacao["def"]
	var tt := float(reacao["t"])
	match String(reacao["fase"]):
		"golpe":
			var dd := float(R.get("dur", 0.3))
			return smoothstep(0.0, 0.035, tt) * (1.0 - smoothstep(dd * 0.35, dd, tt))
		"volta":
			return 1.0 - smoothstep(0.0, float(R.get("volta_s", 0.35)), float(reacao["t_fase"]))
	return smoothstep(0.0, 0.05, tt)

func _reacao_fase(f: String) -> void:
	reacao["fase"] = f
	reacao["t_fase"] = 0.0
	var R: Dictionary = reacao["def"]
	if R.has(f):
		reacao["pose"] = R[f]

func _reacao_atualiza(dt: float) -> void:
	treme = maxi(treme - 1, 0)
	flash = maxf(flash - dt * 9.0, 0.0)
	var R: Dictionary = reacao.get("def", {})
	var g_ := 0.0
	if ch.has("giro_corpo"):   # giro do corpo inteiro (arremesso): mola em graus, volta ao prumo antes do pouso
		g_ = clampf(_mola("giro_corpo", 0.0, float(R.get("f_giro", 3.0)), float(R.get("z_giro", 0.6)), dt), -float(R.get("giro_max", 80.0)), float(R.get("giro_max", 80.0)))
		ch["giro_corpo"][0] = g_
	J["giro_corpo"] = deg_to_rad(g_)
	if reacao.is_empty():
		return
	reacao["t"] = float(reacao["t"]) + dt
	reacao["t_fase"] = float(reacao["t_fase"]) + dt
	var atordoado: bool = float(r.get("stun_t")) > 0.0
	if String(reacao["tipo"]).begins_with("esquiva") and String(reacao["fase"]) != "volta" and float(r.get("dodge_t")) <= 0.0 and float(reacao["t"]) > 0.02:
		_reacao_fase("volta")   # RC05: a esquiva acaba quando o MOTOR acaba a esquiva (corpo volta à locomoção)
		return
	match String(reacao["fase"]):
		"golpe":
			if R.has("ar") and not no_chao and float(reacao["t"]) > 0.02:
				_reacao_fase("ar")
			elif float(reacao["t"]) >= float(R.get("dur", 0.3)) and no_chao:
				reacao = {}
		"ar":
			if no_chao:
				_reacao_fase("derrapa")
				_impulso("comp", float(R.get("pouso_agacha", 0.0)))
				_impulso("peito_rel", float(reacao["dir"]) * float(R.get("pouso_tronco", 0.0)))   # os pés freiam, o tronco segue
		"derrapa":
			if (not atordoado and absf(vel.x) < float(R.get("derrapa_v", 120.0))) or float(reacao["t_fase"]) > 1.5 or not no_chao:
				_reacao_fase("volta")
		"volta":
			if float(reacao["t_fase"]) >= float(R.get("volta_s", 0.35)):
				reacao = {}

# ------------------------------------------------------------------ P2: GOLPES (camada de ataque sobre a locomoção)
## Golpe = chaves de pose em dados (`golpes` no JSON do robô), cada segmento com a SUA curva (lento, acelera, solta,
## mola). O 1º segmento sai da pose atual da locomoção e o último volta para ela (peso da camada sobe/desce na curva):
## sem estalo e sem atraso — a pose muda já no quadro do comando. Janela ATIVA e área na ponta da ferramenta (marreta:
## cabeça; lança: ponta/gancho), testadas no MESMO quadro em que a pose é desenhada.
func golpear(id: String) -> bool:
	if not G.has(id):
		return false
	if not reacao.is_empty() and String(reacao["fase"]) != "volta":   # atordoado: não golpeia
		return false
	if not golpe.is_empty() and float(golpe["t"]) < float(golpe["def"].get("cancela", 9.0)):
		return false
	var ini := _ultima_pose.duplicate() if not golpe.is_empty() and bool(C2.get("emenda", false)) else {}
	golpe = {"id": id, "def": G[id], "t": 0.0, "seg": -1, "acertou": false, "segura_t": 0.0, "preso": false}
	if not ini.is_empty():   # emenda: o golpe novo parte da pose em que o anterior estava (sem estalo)
		golpe["k_ini"] = ini
	return true

## RC04 · lê o golpe do MOTOR (antes de montar a pose). Golpe novo (ou encadeado) → começa a camada de ataque; golpe
## cancelado antes do impacto (esquiva, atordoado) → sai da pose atual por mistura; quadro do try_attack → acerto/erro.
func _motor_le() -> void:
	var hs := float(r.hitstop)
	_m_congela = _m_hs > 0.0 and hs < _m_hs - 0.00001   # o hitstop do robô desceu: a física dele não andou neste quadro
	_m_hs = hs
	_m_acerto = 0
	if _m_congela:
		return
	var a := String(r.atk)
	var at := float(r.atk_t)
	if a != "" and (a != _m_atk or at < _m_t - 0.00001):
		_motor_comeca(a)
	elif a == "" and _m_atk != "" and not _m_hit and not golpe.is_empty() and bool(golpe.get("motor", false)):
		if _trilha_ativa():
			_trilha_sai()
		else:
			_sai_golpe(0.12)
	if a != "" and bool(r.atk_hit) and not _m_hit:
		_m_acerto = 1 if bool(r.atk_landed) else 2
		if not golpe.is_empty():
			golpe["t_hit"] = at
			golpe["q_hit"] = q_rig
	_m_hit = a != "" and bool(r.atk_hit)
	_m_atk = a
	_m_t = at

var golpe_P_atual := {}   # F2.2: pose exibida no quadro anterior (a ação nova parte dela: combo, chegada da locomoção)
func _motor_comeca(a: String) -> void:
	golpe_P_atual = (golpe["P"] as Dictionary).duplicate() if _trilha_ativa() and golpe.has("P") and String(golpe.get("fase", "")) != "saida" else {}
	_m_hit = false
	if not G.has(a):
		return
	var ini := _ultima_pose.duplicate() if not golpe.is_empty() and bool(C2.get("emenda", false)) else {}
	var P_de = golpe.get("P") if _trilha_ativa() and golpe.has("P") else null   # C3: golpe novo sai da pose atual
	golpe = {"id": a, "def": G[a], "t": 0.0, "seg": -1, "acertou": false, "segura_t": 0.0, "preso": false, "motor": true,
		"q0": q_rig}
	if not ini.is_empty():
		golpe["k_ini"] = ini
	if String(G[a].get("modo", "")) == "acao":   # F2.2: formato de ação (caminho isolado; as versões antigas não passam aqui)
		var P_ini: Dictionary = golpe_P_atual if not golpe_P_atual.is_empty() else (_trilha_de_J() if J.has("incl") else {})
		_trilha_comeca()
		golpe["acao"] = true
		golpe["P_ini"] = P_ini
		if P_ini.has("ang"):
			golpe["ang_prev"] = float(P_ini["ang"])
		return
	if String(G[a].get("modo", "")) in ["trilha", "chaves"]:
		_trilha_comeca()
		if String(G[a].get("modo", "")) == "chaves":
			golpe["chaves"] = true
			if P_de is Dictionary:
				golpe["P_de"] = P_de
				golpe["n_de"] = 0

## RC04 · impacto confirmado pelo motor: estrela no ponto de contato, alvo congela o MESMO número de quadros que o robô.
func _motor_impacto(ponto: Vector2, nome_seg: String) -> void:
	golpe["acertou"] = true
	var g: Dictionary = golpe["def"]
	var face := 1.0 if fx >= 0.0 else -1.0
	var q := int(ceil(float(r.hitstop) * 60.0 - 0.001))
	var emp := _v(g.get("empurrao", [200, 0]))
	if alvo != null and is_instance_valid(alvo):
		alvo.atinge(Vector2(emp.x * face, emp.y), float(g.get("giro", 1.0)) * face, q)
	impactos.append([ponto, 0.0])
	acertos.append({"golpe": golpe["id"], "seg": nome_seg, "t": snappedf(float(r.atk_t), 0.001), "ponto": ponto, "congela_q": q})
	if not no_jogo:
		print("RIGHIT;%s;%s;%s;t=%.3f;motor;q=%d;congela=%d;ik=%s;alvo_dx=%.1f" % [modelo, golpe["id"], nome_seg, float(r.atk_t), q_rig, q, str(golpe.get("ik", "")), (_alvo_caixa().get_center().x - root.x) * (1.0 if fx >= 0.0 else -1.0)])

const CANAIS := ["ferr", "piv_x", "piv_y", "incl", "lombar", "peito", "giro", "bacia_x", "bacia_giro", "agacha", "ombro_x", "ombro_y", "cab"]
## Pose da camada de ataque neste quadro (valores de dado, sem o lado): base para emendar ou sair por mistura.
func _pose_golpe(A: Dictionary) -> Dictionary:
	var o := {}
	var k0: Dictionary = A["k0"]
	var k1: Dictionary = A["k1"]
	for k in CANAIS:
		if k0.has(k) or k1.has(k):
			var a := float(k0.get(k, k1.get(k)))
			var b := float(k1.get(k, k0.get(k)))
			o[k] = lerpf(a, b, float(A["e"]) if k in FERR_K else float(A["ec"]))
	return o

## Sai do golpe por MISTURA (golpe interrompido): da pose atual para a locomoção em `s` segundos.
func _sai_golpe(s := 0.12) -> void:
	if golpe.is_empty() or _ultima_pose.is_empty():
		golpe = {}
		return
	var k0 := _ultima_pose.duplicate()
	k0["t"] = 0.0
	golpe = {"id": "_saida", "def": {"chaves": [k0, {"nome": "recuperacao", "t": s, "curva": "lento"}]}, "t": 0.0001,
		"seg": -1, "acertou": false, "segura_t": 0.0, "preso": false}

func _curva(nome: String, u: float) -> float:
	match nome:
		"acelera":   # sai devagar e chega rápido (golpe)
			return pow(u, 2.2)
		"solta":     # sai rápido e assenta (continuação)
			return 1.0 - pow(1.0 - u, 2.0)
		"mola":      # passa do ponto e volta
			var c := 1.70158
			return 1.0 + (c + 1.0) * pow(u - 1.0, 3.0) + c * pow(u - 1.0, 2.0)
		"linear":
			return u
	return u * u * (3.0 - 2.0 * u)

func _golpe_quadro(dt: float) -> Dictionary:
	if golpe.is_empty() or _trilha_ativa():   # RC04: a trilha monta o corpo DEPOIS da locomoção (_trilha_quadro)
		return {}
	var g: Dictionary = golpe["def"]
	var ks: Array = g["chaves"]
	var tg := float(golpe["t"])
	var seg_hold := int(g.get("segura_chave", -1))
	if bool(golpe.get("motor", false)) and String(r.atk) == String(golpe["id"]):
		tg = float(r.atk_t)   # RC04: o tempo do golpe É o do motor (carga = atk_t preso; hitstop = atk_t parado)
	elif segurando and seg_hold >= 0 and tg >= float(ks[seg_hold]["t"]) and float(golpe["segura_t"]) < float(g.get("segura_max", 0.0)):
		golpe["segura_t"] = float(golpe["segura_t"]) + dt   # CARGA: segura no fim da antecipação
	else:
		var esc := 1.0
		if not no_chao and tg > float(g.get("cancela", 9.0)):
			esc = 2.0   # saltou na recuperação: volta à pose de voo mais rápido
		tg += dt * esc
	golpe["t"] = tg
	var t0 := 0.0
	var i := 0
	while i < ks.size() and tg > float(ks[i]["t"]):
		t0 = float(ks[i]["t"])
		i += 1
	if i >= ks.size():
		if _dbg:
			print("RIGDBG fim golpe %s t=%.3f" % [golpe["id"], tg])
		if bool(golpe.get("preso", false)) and alvo != null and is_instance_valid(alvo):
			alvo.solta(0.0)
		golpe = {}
		return {}
	var k1: Dictionary = ks[i]
	var k0: Dictionary = ks[i - 1] if i > 0 else golpe.get("k_ini", {})
	var u := clampf((tg - t0) / maxf(float(k1["t"]) - t0, 0.001), 0.0, 1.0)
	var e := _curva(String(k1.get("curva", "lento")), u)
	# o CORPO pode ter curva própria (ex.: bacia e tronco chegam antes, a ferramenta depois — quebra de juntas em sucessão)
	var ec := _curva(String(k1.get("curva_corpo", k1.get("curva", "lento"))), u)
	if i != int(golpe["seg"]):
		if i > 0 and bool(ks[i - 1].get("estrela", false)) and J.has("ferr_fim"):   # a marreta bateu no CHÃO
			impactos.append([(J["ferr_fim"] as Vector2) + Vector2(0, 6), 0.0])
		golpe["seg"] = i
		if k1.has("pe") and no_chao:
			_pede_passo(float(k1["pe"]), float(k1["t"]) - t0)
	var wg := 1.0
	if i == 0 and not golpe.has("k_ini"):
		wg = e
	elif i == ks.size() - 1:
		wg = 1.0 - e
	var at: Array = g.get("ativo", [9.0, 9.0])
	_ultima_pose = _pose_golpe({"k0": k0, "k1": k1, "e": e, "ec": ec})
	return {"k0": k0, "k1": k1, "e": e, "ec": ec, "wg": wg, "seg": i, "nome": String(k1.get("nome", "")),
		"ativo": tg >= float(at[0]) and tg <= float(at[1]), "t": tg}

## Valor de uma parte com a camada de ataque: chave sem o valor = pose da locomoção (base) daquele quadro.
const FERR_K := ["ferr", "piv_x", "piv_y"]
func _gv(A: Dictionary, k: String, base: float, mul := 1.0) -> float:
	if A.is_empty():
		return base
	var k0: Dictionary = A["k0"]
	var k1: Dictionary = A["k1"]
	var a := float(k0[k]) * mul if k0.has(k) else base
	var b := float(k1[k]) * mul if k1.has(k) else base
	return lerpf(a, b, float(A["e"]) if k in FERR_K else float(A.get("ec", A["e"])))

## O golpe planta (ou recua) o pé da FRENTE: passo com destino dado, na duração do segmento.
func _pede_passo(dx: float, dur_s: float) -> void:
	var ordem := _ordem_pes()
	var pp: Dictionary = pernas[ordem[1] if dx >= 0.0 else ordem[0]]   # à frente: pé da frente; para trás: o de trás recua
	if not _apoiado(pp):
		return
	var face := 1.0 if fx >= 0.0 else -1.0
	pp["para_fixo"] = root.x + dx * face
	pp["rol0"] = float(pp["rol"])
	_comeca_passo(pp)
	pp["dur"] = clampf(dur_s, 0.06, 0.12)   # passo de golpe: curto e rente (nada de pé pendurado no ar)
	pp["alt"] = 2.5

func _golpe_acerto(A: Dictionary) -> void:
	if relogio_motor:   # RC04: quem decide o acerto é o motor (try_attack); a estrela nasce na ponta (RC03b)
		if _m_acerto == 1 and _trilha_ativa():   # C: a estrela nasce na FACE que bateu
			_motor_impacto(J["face"], String(tel.get("fase", "")))
		elif _m_acerto == 1 and not golpe.is_empty() and not A.is_empty():
			_motor_impacto(J["ferr_fim"], String(A.get("nome", "")))
		return
	if A.is_empty() or alvo == null or not is_instance_valid(alvo):
		return
	var g: Dictionary = golpe["def"]
	var ponta: Vector2 = J["ferr_fim"]
	var face := 1.0 if fx >= 0.0 else -1.0
	if bool(A["ativo"]) and not bool(golpe["acertou"]):
		var ant: Vector2 = golpe.get("ponta_ant", ponta)
		if alvo.colide_seg(ant, ponta, float(g.get("raio", 10.0))):
			golpe["acertou"] = true
			if not bool(g.get("atravessa", false)):
				var sg := signf(float(J.get("ang_plan", 0.0)) - float(golpe.get("ang_ant", J.get("ang_plan", 0.0))))
				golpe["ang_contato"] = float(J.get("ang_plan", 0.0))
				golpe["px_contato"] = float(J.get("px_plan", 0.0))
				golpe["sentido"] = sg if sg != 0.0 else 1.0
				_impulso("desvio", -float(golpe["sentido"]) * float(g.get("rebote", 260.0)))
			hitstop = int(g.get("hitstop", 4))
			var emp := _v(g.get("empurrao", [200, 0]))
			if bool(g.get("puxa", false)):
				golpe["preso"] = true
				alvo.atinge(Vector2.ZERO, 0.0, hitstop)
			else:
				alvo.atinge(Vector2(emp.x * face, emp.y), float(g.get("giro", 1.0)) * face, hitstop)
			impactos.append([ponta, 0.0])
			acertos.append({"golpe": golpe["id"], "seg": A["nome"], "t": snappedf(float(A["t"]), 0.001), "ponto": ponta})
			print("RIGHIT;%s;%s;%s;t=%.3f" % [modelo, golpe["id"], A["nome"], float(A["t"])])
	golpe["ponta_ant"] = ponta
	golpe["ang_ant"] = float(J.get("ang_plan", 0.0))
	if bool(golpe["preso"]):
		if String(A["nome"]) == "puxa":
			alvo.puxa(ponta.x)
		elif String(A["nome"]) != "engancha":
			alvo.solta(-260.0 * face)
			golpe["preso"] = false

# ------------------------------------------------------------------ medições
func _mede() -> void:
	var virando := absf(fx) < 0.9
	if virando:
		m_virada += 1
	for i in 2:
		var hip: Vector2 = J["quadril%d" % i]
		var jo: Vector2 = J["joelho%d" % i]
		var to: Vector2 = J["tornozelo%d" % i]
		if not virando:
			m_seg = maxf(m_seg, absf(hip.distance_to(jo) - _n("coxa")))
			m_seg = maxf(m_seg, absf(jo.distance_to(to) - _n("canela")))
			var cr := (to - hip).cross(jo - hip)   # joelho do lado errado da linha quadril→tornozelo?
			if signf(cr) * signf(fx) > 0.0 and absf(cr) > 6.0:
				m_inv += 1
		var pp: Dictionary = pernas[i]
		if _apoiado(pp) and not virando and not _derrapando():
			m_gap = maxf(m_gap, (J["tor_alvo%d" % i] as Vector2).distance_to(to))
			# deslize: a ponta (rolagem ≥ 0) ou o calcanhar (< 0) apoiado não pode andar no referencial da superfície
			var ref := _pos_ancora(pp)
			var rel_p: Vector2 = (J["ponta%d" % i] as Vector2) - ref
			var rel_c: Vector2 = (J["calc%d" % i] as Vector2) - ref
			var ant = pp.get("desl_ant")
			if ant != null:   # ponto da sola (ponta/calcanhar) que está NO CHÃO nos dois quadros não pode andar
				var dsl := 0.0
				for par in [[rel_p, ant[0]], [rel_c, ant[1]]]:
					var a: Vector2 = par[0]
					var b: Vector2 = par[1]
					if absf(a.y) < 0.6 and absf(b.y) < 0.6:
						dsl = maxf(dsl, absf(a.x - b.x))
				m_desl_max = maxf(m_desl_max, dsl)
				m_desl_soma += dsl
				m_desl_n += 1
				if dsl > 0.5 and _dbg:
					print("RIGDBG deslize %.2f perna %d st %s rol %.2f fx %.3f anc %s ponta %s calc %s tor %s alvo %s" % [dsl, i, NOME_EST[int(pp["st"])], float(pp["rol"]), fx, str(ref), str(J["ponta%d" % i]), str(J["calc%d" % i]), str(to), str(J["tor_alvo%d" % i])])
			pp["desl_ant"] = [rel_p, rel_c]
			var gap := (J["tor_alvo%d" % i] as Vector2).distance_to(to)
			if gap > 1.0 and _dbg:
				print("RIGDBG folga %.2f perna %d st %s vel %.0f bacia_baixa %s" % [gap, i, NOME_EST[int(pp["st"])], vel.x, str(J.get("bacia_baixa"))])
		else:
			pp["desl_ant"] = null
	if not virando:
		for k in 2:
			var sh: Vector2 = J["ombro_t" if k == 0 else "ombro_f"]
			var crb := ((J["mao%d" % k] as Vector2) - sh).cross((J["cot%d" % k] as Vector2) - sh)
			if signf(crb) * signf(fx) < 0.0 and absf(crb) > 6.0:
				m_cot_inv += 1
			m_seg = maxf(m_seg, absf(sh.distance_to(J["cot%d" % k]) - _n("braco")))
			m_seg = maxf(m_seg, absf((J["cot%d" % k] as Vector2).distance_to(J["mao%d" % k]) - _n("antebraco")))

func relatorio() -> Dictionary:
	return {"seg_max_px": snappedf(m_seg, 0.001), "joelho_invertido_q": m_inv, "cotovelo_invertido_q": m_cot_inv, "cotovelo_salto_px": snappedf(m_cot_salto, 0.01),
		"deslize_max_px": snappedf(m_desl_max, 0.01), "deslize_medio_px": snappedf(m_desl_soma / maxf(m_desl_n, 1.0), 0.001),
		"tornozelo_gap_max_px": snappedf(m_gap, 0.01), "liberacoes": m_liber, "passos": m_passos, "virada_q": m_virada,
		"ms_medio": snappedf(ms_soma / maxf(ms_n, 1.0), 0.001), "ms_max": snappedf(ms_max, 0.001),
		"mao_pega_px": snappedf(m_mao, 0.01), "ponta_salto_px": snappedf(m_ponta_salto, 0.01), "acertos": acertos.size(), "reacoes": reacoes_n}

## Assinatura da pose em relação à raiz (para medir quando a pose começa a reagir a um comando).
func assinatura() -> PackedFloat32Array:
	var o := PackedFloat32Array()
	for k in ["bacia", "peito", "cabeca", "pega1", "ferr_fim", "joelho0", "joelho1", "tornozelo0", "tornozelo1"]:
		var p: Vector2 = (J.get(k, root) as Vector2) - root
		o.append(p.x)
		o.append(p.y)
	return o

func estados() -> String:
	return "%s/%s" % [NOME_EST[int(pernas[0]["st"])], NOME_EST[int(pernas[1]["st"])]]

# ------------------------------------------------------------------ desenho: peças NEUTRAS de teste + depuração
const C_TRAS := Color("#8d97a8")
const C_FRENTE := Color("#c9d1dc")
const C_TRONCO := Color("#d7dee7")
const C_JUNTA := Color("#3d4450")
const C_PE := Color("#66707f")

func _caps(a: Vector2, b: Vector2, w: float, c: Color) -> void:
	draw_line(a, b, c, w)
	draw_circle(a, w * 0.5, c)
	draw_circle(b, w * 0.5, c)

func _draw() -> void:
	if J.is_empty() or not J.has("ponta0") or (r != null and is_instance_valid(r) and (not r.alive or not r.visible)):
		return
	var _pf := Perf.t0()
	# coordenadas do MUNDO (as âncoras são do mundo) · giro do corpo inteiro em torno da bacia (arremesso) · tremor
	var gc: float = J.get("giro_corpo", 0.0)
	var cg: Vector2 = J["bacia"]
	var tr := Vector2((2.0 if treme % 2 == 0 else -2.0) if treme > 0 else 0.0, 0.0)
	_base = Transform2D(0.0, -global_position) * Transform2D(gc, cg - cg.rotated(gc) + tr)
	modulate = Color(1, 1, 1).lerp(Color(1.7, 1.7, 1.6), flash)
	_xf()
	if d.has("pele") and Data.robot_meta.has("membros"):   # RC05: o rig VESTIDO com a arte oficial do robô
		var b_ := _base
		_desenha_fantasmas()
		_base = b_
		_desenha_pele()
		_desenha_efeitos()
		Perf.add("rig_desenho", _pf)
		return
	var s := 1.0 if modelo == "marretao" else 0.8
	_perna(0, C_TRAS, s)
	_caps(J["ombro_t"], J["cot0"], 8.5 * s, C_TRAS)
	_caps(J["cot0"], J["mao0"], 7.5 * s, C_TRAS)
	var cin: Vector2 = J["cintura"]
	var pei: Vector2 = J["peito"]
	if refino and J.has("meio"):   # peças SEPARADAS: bacia (gira) · lombar (junta estreita) · peito (bloco que gira)
		var bac: float = J.get("bac_rot", 0.0)
		var pel: Vector2 = J["bacia"]
		var bw := _n("cintura_w") * 0.36
		_caps(pel + Vector2(-bw, 1.0).rotated(bac), pel + Vector2(bw, 1.0).rotated(bac), _n("cintura_w") * 0.55, C_TRONCO.darkened(0.2))
		var meio: Vector2 = J["meio"]
		_caps(cin, meio, _n("cintura_w") * 0.42, C_JUNTA.lightened(0.35))
		var pw := _n("peito_w")
		var lp := cin.distance_to(pei) - cin.distance_to(meio)
		_xf(meio, float(J["incl"]))
		draw_rect(Rect2(-pw * 0.42, -lp - 3.0, pw * 0.84, lp + 5.0), C_TRONCO)
		draw_rect(Rect2(-pw * 0.42, -lp - 3.0, pw * 0.84, 4.0), C_TRONCO.lightened(0.25))
		draw_rect(Rect2(-pw * 0.42 + (pw * 0.84 - 7.0 if fx >= 0.0 else 0.0), -lp + 1.0, 7.0, lp * 0.7), C_TRONCO.darkened(0.08))   # placa da frente
		_xf()
		_caps(J["ombro_t"], J["ombro_f"], 7.0, C_FRENTE.darkened(0.12))   # cintura escapular
	else:
		_caps(J["bacia"], cin, _n("cintura_w") * 0.75, C_TRONCO.darkened(0.14))
		_caps(cin, pei, _n("peito_w") * 0.8, C_TRONCO)
	var ca: float = J["cabeca_a"]
	var cs := _v(d["cabeca"])
	var cab: Vector2 = J["cabeca"]
	var fxc: float = J.get("fx_cab", fx)
	_xf(cab, ca, Vector2(maxf(absf(fxc), _c2("virada_esc_min", 0.25)), 1.0))   # cabeça "gira" no papel (caixa: não achata de todo)
	draw_rect(Rect2(-cs.x * 0.5, -cs.y, cs.x, cs.y), C_FRENTE.lightened(0.2))
	var lado := 1.0 if fxc >= 0.0 else -1.0
	draw_rect(Rect2((cs.x * 0.05 if lado > 0.0 else -cs.x * 0.5), -cs.y * 0.72, cs.x * 0.45, cs.y * 0.28), Color("#262b35"))   # viseira: para onde olha
	_xf()
	_perna(1, C_FRENTE, s)
	if _trilha_ativa() and J.has("rastro"):   # RC04: borrão da cabeça da marreta no chicote (só a cabeça)
		draw_colored_polygon(J["rastro"], Color(0.62, 0.66, 0.72, 0.3))
	_ferramenta()
	_caps(J["ombro_f"], J["cot1"], 8.5 * s, C_FRENTE)
	_caps(J["cot1"], J["mao1"], 7.5 * s, C_FRENTE)
	var cj := C_JUNTA.lightened(0.25) if refino else C_JUNTA
	for k in ["cot0", "cot1"] if refino else ["ombro_t", "cot0", "ombro_f", "cot1"]:
		draw_circle(J[k], 1.8 if refino else 2.6, cj)
	draw_circle(J["mao0"], 3.4 if refino else 4.0, C_JUNTA)
	draw_circle(J["mao1"], 3.4 if refino else 4.0, C_JUNTA)
	_desenha_efeitos()
	Perf.add("rig_desenho", _pf)

func _desenha_efeitos() -> void:
	if d.has("pele") and r != null and float(r.get("guard_t")) > 0.0:   # RC05: proteção da esquiva (anel como no oficial)
		draw_set_transform(-global_position)
		var gk := clampf(float(r.guard_t) / 0.13, 0.0, 1.0)
		draw_arc(root + Vector2(0, -46), 50.0, 0, TAU, 32, Color(1, 1, 1, 0.5 * gk), 3.0, true)
		draw_set_transform(Vector2.ZERO)
	for im in impactos:   # IMPACTO: estrela curta no ponto de contato (some em 0,25 s)
		var k_im := 1.0 - float(im[1]) / 0.25
		var c_im: Vector2 = im[0]
		var pts := PackedVector2Array()
		var r_est := float(golpe["def"].get("estrela", {}).get("raio", 26.0)) if _trilha_ativa() else 26.0
		for q in 16:
			var rr := (r_est if q % 2 == 0 else r_est * 0.35) * (0.6 + 0.4 * k_im)
			pts.append(c_im + Vector2(rr, 0).rotated(q * TAU / 16.0 + 0.2))
		draw_colored_polygon(pts, Color(1.0, 0.86, 0.3, 0.85 * k_im))
		draw_circle(c_im, 7.0 * k_im, Color(1, 1, 1, k_im))
	draw_set_transform(-global_position)
	for f in faiscas:   # faíscas (marreta raspando) e poeira (pés derrapando) — no mundo, sem o giro do corpo
		var p0: Vector2 = f[0]
		var k_f := float(f[2])
		if bool(f[3]):
			draw_circle(p0, 3.0 + k_f * 12.0, Color(0.85, 0.78, 0.66, 0.5 * (1.0 - k_f / 0.45)))
		else:
			draw_line(p0, p0 - (f[1] as Vector2) * 0.018, Color(1.0, 0.85, 0.35, 1.0 - k_f / 0.22), 2.0)
	draw_set_transform(Vector2.ZERO)
	if dbg != null:
		dbg.visible = debug
		dbg.queue_redraw()

# ------------------------------------------------------------------ RC05: PELE OFICIAL (arte do jogo no rig articulado)
## O rig vestido com as texturas oficiais do robô (assets/robo): cabeça com capacete + rosto (expressão) + antena,
## tronco (domo com a faixa zebrada), membros na cor do jogador (traço de giz como no oficial), mãos e botas oficiais e a
## ferramenta oficial (cabeça da marreta na MESMA geometria de contato do rig; o cabo estica até as pegas).
## Medidas em `pele` no JSON do robô. As texturas espelham pelo lado (fx) e "giram no papel" na virada como o oficial.
## RC05: retrato do corpo agora para o rastro (esquiva, pulo duplo) — o visual oficial chama no lugar dos fantasmas dele.
func fantasma(alfa: float) -> void:
	if J.has("ponta0"):
		fantasmas.append([J.duplicate(), fx, alfa, 0.0])
		if fantasmas.size() > 6:
			fantasmas.pop_front()

func _desenha_fantasmas() -> void:
	if fantasmas.is_empty():
		return
	var J0 := J
	var fx0 := fx
	var b0 := _base
	var cj: Color = Data.COLORS[_cor_jogador() % Data.COLORS.size()]
	_base = Transform2D(0.0, -global_position)
	for g_ in fantasmas:
		J = g_[0]
		fx = float(g_[1])
		_tinta = Color(cj.r * 1.3, cj.g * 1.3, cj.b * 1.3, float(g_[2]) * (1.0 - float(g_[3]) / 0.3))
		_desenha_pele()
	J = J0
	fx = fx0
	_base = b0
	_tinta = Color.WHITE

func _cor_jogador() -> int:
	if r != null and is_instance_valid(r) and r.get("vis") != null:
		return clampi(int(r.vis.color_idx), 0, 3)
	return 0

func _expressao() -> String:
	var e := "normal"
	if r != null and is_instance_valid(r) and r.get("vis") != null:
		e = String(r.vis.expression)
	if not reacao.is_empty():
		e = "susto"
	elif r != null and String(r.get("atk")) != "":
		e = "esforco"
	elif e == "normal" and fmod(t, 3.3) < 0.12:
		e = "piscar"
	return e

func _membro_pele(a: Vector2, b: Vector2, c: Vector2, cor: Color, w: float) -> void:
	_xf()
	draw_polyline(PackedVector2Array([a, b, c]), cor, w, true)
	draw_circle(a, w * 0.5, cor)
	draw_circle(b, w * 0.5, cor)
	draw_circle(c, w * 0.5, cor)
	draw_polyline(PackedVector2Array([a + Vector2(-0.8, 0), b + Vector2(-0.8, 0), c + Vector2(-0.8, 0)]), cor.lightened(0.18), w * 0.2, true)   # risco de giz (como o _limb oficial)

## Transformação de uma textura "de frente para a direita": centro, direção do eixo +x da textura no mundo e escala;
## espelha quando o robô olha para a esquerda (sem ficar de cabeça para baixo).
func _xf_tex(pos: Vector2, ang_mundo: float, k: float, kx := 1.0) -> void:
	var sg := 1.0 if fx >= 0.0 else -1.0
	_xf(pos, ang_mundo, Vector2(sg * k * kx, k))

func _desenha_pele() -> void:
	var pl: Dictionary = d["pele"]
	var col := _cor_jogador()
	var limb := Color(Data.robot_meta["membros"][col]) * _tinta
	var corpo := Color(Data.robot_meta["cores"][col])
	var sg := 1.0 if fx >= 0.0 else -1.0
	var wp := float(pl.get("perna_w", 7.5))
	var wb := float(pl.get("braco_w", 6.0))
	var mid_q := Data.tex("robo/mao")
	var pe_t := Data.tex("robo/pe")
	# perna e braço de TRÁS (mais escuros, atrás do corpo)
	_membro_pele(J["quadril0"], J["joelho0"], J["tornozelo0"], limb.darkened(0.18), wp)
	_pe_pele(0, pe_t, limb.darkened(0.18), pl)
	_membro_pele(J["ombro_t"], J["cot0"], J["mao0"], limb.darkened(0.18), wb)
	# bacia (gira) · lombar (junta) · tronco = domo oficial com a faixa zebrada na cintura
	var bac: float = J.get("bac_rot", 0.0)
	var pel: Vector2 = J["bacia"]
	var bw := _n("cintura_w") * 0.32
	_xf()
	_caps(pel + Vector2(-bw, 0.0).rotated(bac), pel + Vector2(bw, 0.0).rotated(bac), _n("cintura_w") * 0.5, limb)
	var cin: Vector2 = J["cintura"]
	var meio: Vector2 = J.get("meio", cin)
	_caps(cin, meio, _n("cintura_w") * 0.36, Color("#2f3442") * _tinta)
	var tor := Data.tex("robo/tronco_%s_p%d" % [modelo, col + 1])
	if tor != null:
		var kt := float(pl.get("tronco_esc", 0.4))
		_xf_tex(meio, float(J["incl"]), kt)
		draw_texture(tor, -Vector2(256.0, 400.0 - float(pl.get("tronco_desce", 8.0)) / kt), _tinta)
		var vis_ = r.get("vis") if r != null else null
		var dl: int = int(vis_.dmg_level) if vis_ != null and vis_.get("dmg_level") != null else 0
		if dl > 0:   # dano visível do jogo (Amassômetro, 3 estágios): mesma tela 512 do tronco oficial
			var dtex := Data.tex("robo/dano%d_%s" % [dl, modelo])
			if dtex != null:
				draw_texture(dtex, -Vector2(256.0, 400.0 - float(pl.get("tronco_desce", 8.0)) / kt), _tinta)
	# cabeça oficial (capacete + viseira + rosto + antena) presa no pescoço do rig
	var cab: Vector2 = J["cabeca"]
	var fxc: float = J.get("fx_cab", fx)
	var kc := float(pl.get("cabeca_esc", 0.2))
	var esq := maxf(absf(fxc), _c2("virada_esc_min", 0.5))
	var sgc := 1.0 if fxc >= 0.0 else -1.0
	var pesc := Vector2(259.4, 305.3)   # pescoço na textura 512 (modelos.json "neck" × 4)
	var hx := Transform2D(float(J["cabeca_a"]), Vector2(sgc * esq * kc, kc), 0.0, cab)
	var ct := Data.tex("robo/cabeca_%s_p%d" % [modelo, col + 1])
	var ant := Data.tex("robo/antena_" + modelo)
	if ant != null:   # antena: balança com a aceleração (mola simples no ângulo)
		var aw := clampf(-vel.x * 0.0006 - acc.x * 0.00004, -0.5, 0.5) * sgc
		var ab := Vector2(264.4, 166.0)
		draw_set_transform_matrix(_base * hx * Transform2D(aw, ab - pesc) * Transform2D(0.0, -ab))
		draw_texture(ant, Vector2.ZERO, _tinta)
	draw_set_transform_matrix(_base * hx)
	if ct != null:
		draw_texture(ct, -pesc, _tinta)
	var rt := Data.tex("robo/rosto_%s_%s" % [modelo, _expressao()])
	if rt != null:
		draw_texture(rt, -pesc, _tinta)
	# perna da FRENTE, rastro do chicote, ferramenta, braço da frente e as duas mãos (no cabo)
	_membro_pele(J["quadril1"], J["joelho1"], J["tornozelo1"], limb, wp)
	_pe_pele(1, pe_t, limb, pl)
	if _trilha_ativa() and J.has("rastro") and _tinta == Color.WHITE:
		_xf()
		draw_colored_polygon(J["rastro"], Color(1, 1, 1, 0.45))
	_ferramenta_pele(pl)
	_membro_pele(J["ombro_f"], J["cot1"], J["mao1"], limb, wb)
	if mid_q != null:
		var km := float(pl.get("mao_esc", 0.2))
		for k in ["mao0", "mao1"]:
			_xf_tex(J[k], 0.0, km)
			draw_texture(mid_q, -Vector2(32, 32), _tinta)
	_xf()

func _pe_pele(i: int, tx: Texture2D, cor: Color, pl: Dictionary) -> void:
	var ponta: Vector2 = J["ponta%d" % i]
	var calc: Vector2 = J["calc%d" % i]
	if tx == null:
		_xf()
		_caps(calc, ponta, 4.5, cor)
		return
	var sg := 1.0 if fx >= 0.0 else -1.0
	var dv := (ponta - calc) * sg
	var k := calc.distance_to(ponta) / 80.0 * float(pl.get("pe_esc", 1.15))
	_xf_tex((calc + ponta) * 0.5, dv.angle(), k)
	draw_texture(tx, -Vector2(48, 46), cor)

func _ferramenta_pele(pl: Dictionary) -> void:
	var tt := Data.tex("robo/ferramenta_" + modelo)
	if tt == null:
		_ferramenta()
		return
	var piv: Vector2 = J["ferr_piv"]
	var dirf: Vector2 = J["ferr_dir"]
	var fim: Vector2 = J["ferr_fim"]
	var a := dirf.angle() + PI * 0.5   # textura em pé (cabeça em cima) → o "para cima" dela aponta para a cabeça da marreta
	var kh := float(d["ferramenta"]["cabeca"][1]) / 94.0   # face a face da cabeça = a mesma do rig (contato preservado)
	var p0 := piv - dirf * 4.0
	var p1 := fim - dirf * (48.5 * kh - 1.0)
	var L := maxf(p0.distance_to(p1), 4.0)
	_xf_tex(p1, a, L / 158.0, kh * float(pl.get("cabo_w", 1.3)) / (L / 158.0))
	draw_texture_rect_region(tt, Rect2(-16, 0, 32, 158), Rect2(40, 104, 32, 158), _tinta)
	_xf_tex(fim, a, kh)
	draw_texture_rect_region(tt, Rect2(-47, -48.5, 94, 97), Rect2(9, 9, 94, 97), _tinta)

## Desenho no referencial do corpo (com o giro/tremor de _base): pos/ang/esc locais da peça.
func _xf(pos := Vector2.ZERO, ang := 0.0, esc := Vector2.ONE) -> void:
	draw_set_transform_matrix(_base * Transform2D(ang, esc, 0.0, pos))

func _perna(i: int, c: Color, s: float) -> void:
	var hip: Vector2 = J["quadril%d" % i]
	var jo: Vector2 = J["joelho%d" % i]
	var to: Vector2 = J["tornozelo%d" % i]
	_caps(hip, jo, 10.5 * s, c)
	_caps(jo, to, 9.0 * s, c)
	draw_circle(hip, 1.8 if refino else 2.8, C_JUNTA.lightened(0.25) if refino else C_JUNTA)
	draw_circle(jo, 1.8 if refino else 2.8, C_JUNTA.lightened(0.25) if refino else C_JUNTA)
	var ponta: Vector2 = J["ponta%d" % i]
	var calc: Vector2 = J["calc%d" % i]
	var cor_pe := C_PE if i == 0 else C_PE.lightened(0.25)
	draw_colored_polygon(PackedVector2Array([to + (calc - to) * 0.2, to + (ponta - to) * 0.45, ponta, calc]), cor_pe)
	_caps(calc, ponta, 4.5, cor_pe)
	draw_circle(to, 2.4, C_JUNTA)

func _ferramenta() -> void:
	var fe: Dictionary = d["ferramenta"]
	var piv: Vector2 = J["ferr_piv"]
	var dirf: Vector2 = J["ferr_dir"]
	var fim: Vector2 = J["ferr_fim"]
	if String(fe["tipo"]) == "marreta":
		draw_line(piv - dirf * 4.0, fim, Color("#8a5a3a"), 4.5)
		var cab := _v(fe["cabeca"])
		_xf(fim, dirf.angle(), Vector2(1.0, maxf(absf(fx), 0.3)))
		draw_rect(Rect2(-cab.x * 0.5, -cab.y * 0.5, cab.x, cab.y), Color("#9aa1ac"))
		draw_rect(Rect2(-cab.x * 0.5, -cab.y * 0.5, cab.x * 0.28, cab.y), Color("#767d89"))
		_xf()
	else:
		draw_line(piv - dirf * 4.0, fim, Color("#e0a83a"), 5.5)
		var n := 8
		var ort := dirf.orthogonal()
		for k in n:   # treliça
			var a := piv.lerp(fim, k / float(n))
			var b := piv.lerp(fim, (k + 0.5) / float(n))
			draw_line(a + ort * 2.5, b - ort * 2.5, Color("#b07a1e"), 1.4)
		var bal := sin(t * 3.0) * 2.5 - vel.x * 0.01 - acc.x * 0.0015
		var g := fim + Vector2(bal, 15)
		draw_line(fim, g, Color("#5a5f6a"), 1.5)
		draw_arc(g + Vector2(3.5, 0), 3.5, 0, PI, 8, Color("#8f96a2"), 2.2)

## Depuração: ossos, juntas, alvos do IK, âncoras (cor = estado), trajetória e destino do passo, alcance, centro de massa
## e base de apoio. Verde APOIO · laranja SOLTURA · azul PASSO · rosa CONTATO · cinza AR · roxo = âncora numa PLATAFORMA.
func _desenha_dbg() -> void:
	if J.is_empty() or not J.has("ponta0") or not debug or (r != null and is_instance_valid(r) and (not r.alive or not r.visible)):
		return
	cv = dbg
	cv.draw_set_transform_matrix(_base)
	_depuracao()
	if refino and J.has("meio"):   # coluna: bacia → lombar → peito, e a cintura escapular
		cv.draw_line(J["bacia"], J["cintura"], Color(1, 1, 1, 0.95), 1.2)
		cv.draw_line(J["cintura"], J["meio"], Color("#7fd3ff"), 1.5)
		cv.draw_line(J["meio"], J["peito"], Color("#7fd3ff"), 1.5)
		cv.draw_line(J["ombro_t"], J["ombro_f"], Color("#ffb347"), 1.5)
		for k in ["cintura", "meio", "peito"]:
			cv.draw_circle(J[k], 2.2, Color("#7fd3ff"))
		cv.draw_circle(J["com_ferr"], 3.0, Color("#ff7f50"))   # centro de massa da ferramenta
		if not golpe.is_empty():
			var g: Dictionary = golpe["def"]
			var at: Array = g.get("ativo", [9.0, 9.0])
			var ativo := float(golpe["t"]) >= float(at[0]) and float(golpe["t"]) <= float(at[1])
			cv.draw_arc(J["ferr_fim"], float(g.get("raio", 10.0)), 0, TAU, 20, Color("#ff2d2d") if ativo else Color(1, 0.3, 0.3, 0.35), 2.0 if ativo else 1.0)
	cv.draw_set_transform(Vector2.ZERO)

var cv: CanvasItem = self
func _depuracao() -> void:
	var osso := Color(1, 1, 1, 0.95)
	var L := _perna_L()
	for i in 2:
		var hip: Vector2 = J["quadril%d" % i]
		cv.draw_line(hip, J["joelho%d" % i], osso, 1.0)
		cv.draw_line(J["joelho%d" % i], J["tornozelo%d" % i], osso, 1.0)
		cv.draw_arc(hip, L, 0, TAU, 40, Color(1, 1, 1, 0.16), 1.0)   # alcance da perna
		var pp: Dictionary = pernas[i]
		var st := int(pp["st"])
		var cor: Color = COR_EST[st]
		var alvo: Vector2 = J["tor_alvo%d" % i]
		cv.draw_arc(alvo, 2.5, 0, TAU, 10, Color("#ff2d95"), 1.2)   # alvo do IK do tornozelo
		if _apoiado(pp):
			var an := _pos_ancora(pp)
			cv.draw_line(an, an + Vector2(0, 7), cor, 2.0)
			cv.draw_circle(an + Vector2(0, 7), 2.6, cor)
			if pp["obj"] != null:
				cv.draw_rect(Rect2(an + Vector2(-5, 10), Vector2(10, 2.5)), Color("#9b59b6"))
		elif st == PASSO:
			var de: Vector2 = pp["de"]
			var pa: Vector2 = pp["para"]
			var ant := de
			for k in range(1, 11):
				var u := k / 10.0
				var sx := u * u * (3.0 - 2.0 * u)
				var p := Vector2(lerpf(de.x, pa.x, sx), lerpf(de.y, pa.y, u) - float(pp["alt"]) * sin(PI * pow(u, 0.8)))
				if k % 2 == 1:
					cv.draw_line(ant, p, cor, 1.2)
				ant = p
			cv.draw_line(pa + Vector2(-3, -3), pa + Vector2(3, 3), Color("#ff2d95"), 1.5)
			cv.draw_line(pa + Vector2(-3, 3), pa + Vector2(3, -3), Color("#ff2d95"), 1.5)
		cv.draw_string(ThemeDB.fallback_font, (pp["pe"] as Vector2) + Vector2(-9, 19), NOME_EST[st].substr(0, 3).to_upper(), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, cor)
	for k in ["quadril0", "joelho0", "tornozelo0", "quadril1", "joelho1", "tornozelo1", "ombro_t", "cot0", "ombro_f", "cot1"]:
		cv.draw_circle(J[k], 1.6, Color("#ffe14d"))
	for k in 2:   # alvos do IK das mãos (pegas da ferramenta)
		var pg: Vector2 = J["pega%d" % (k + 1)]
		cv.draw_arc(pg, 3.0, 0, TAU, 10, Color("#ff2d95"), 1.2)
		cv.draw_arc(J["ombro_t" if k == 0 else "ombro_f"], _n("braco") + _n("antebraco"), 0, TAU, 32, Color(1, 1, 1, 0.08), 1.0)
	cv.draw_line(J["bacia"], J["cintura"], osso, 1.0)
	cv.draw_line(J["cintura"], J["peito"], osso, 1.0)
	cv.draw_line(J["peito"], J["cabeca"], osso, 1.0)
	# centro de massa (amarelo) com a projeção no chão, e base de apoio (faixa verde entre os pés apoiados)
	var cm: Vector2 = J["cm"]
	cv.draw_circle(cm, 3.2, Color("#f1c40f"))
	cv.draw_line(cm, Vector2(cm.x, root.y), Color(0.95, 0.77, 0.06, 0.45), 1.0)
	var xs := []
	for i in 2:
		if _apoiado(pernas[i]):
			xs.append((J["ponta%d" % i] as Vector2).x)
			xs.append((J["calc%d" % i] as Vector2).x)
	if xs.size() > 0:
		cv.draw_line(Vector2(xs.min(), root.y + 3.0), Vector2(xs.max(), root.y + 3.0), Color(0.18, 0.8, 0.44, 0.8), 2.5)
	cv.draw_line(root + Vector2(-4, 0), root + Vector2(4, 0), Color("#e74c3c"), 1.5)   # raiz da física (pés do robô)
	cv.draw_line(root + Vector2(0, -4), root + Vector2(0, 4), Color("#e74c3c"), 1.5)

# ------------------------------------------------------------------ RC04 · TRILHA (pose por quadro no espaço visível)
## Golpe "trilha": a pose de cada quadro do MOTOR é escrita no espaço que o olho vê (bacia, tronco, cabeça, ombros e a
## CABEÇA da marreta com o ângulo do cabo). A locomoção segue rodando por baixo (molas, pés) e a trilha substitui o
## corpo: entra a partir da pose viva ("guarda") e sai para ela. Braços e pernas por IK de 2 barras; o IK só fecha
## contatos: mãos nas pegas, pés no chão e a FACE da marreta no alvo (chicote e contato). Réplica Python (mesma conta):
## art/src/rc04/trilha.py · poses: art/src/rc04/poses_pesado.py → golpes.pesado do marretao_rc04.json.
var m_tr_corr := 0.0           # maior correção do pivô (pega fora do alcance) numa pose da trilha (px)
var m_tr_bacia := 0.0          # maior descida da bacia para a perna alcançar o pé (px)
var _tr_face_ant := Vector2.ZERO
var _tr_rastro: Array = []     # [cantos da cabeça no quadro anterior, cantos agora, idade] — borrão do chicote

func _trilha_ativa() -> bool:
	return not golpe.is_empty() and bool(golpe.get("trilha", false))

func _trilha_comeca() -> void:
	golpe["trilha"] = true
	golpe["fase"] = "preparo"
	golpe["ramo"] = ""
	golpe["j"] = 0
	golpe["feitos"] = {}
	golpe["ik"] = Vector2.ZERO

## Cancelado antes do impacto (esquiva, atordoado): sai da pose ATUAL para a locomoção em n quadros.
func _trilha_sai(n := 7) -> void:
	golpe["fase"] = "saida"
	golpe["j"] = 0
	golpe["n_saida"] = n
	golpe["P_saida"] = golpe.get("P", _trilha_de_J())

## Pose viva da locomoção (já montada neste quadro) no espaço da trilha.
func _trilha_de_J() -> Dictionary:
	var pe: float = float(J["incl"])
	var meio: Vector2 = J["meio"]
	return {"pel": (J["bacia"] as Vector2) - root, "bac": float(J["bac_rot"]), "lomb": float(J["lomb_a"]), "peito": pe,
		"cab": float(J["cabeca_a"]) - pe, "sf": ((J["ombro_f"] as Vector2) - meio).rotated(-pe),
		"st": ((J["ombro_t"] as Vector2) - meio).rotated(-pe), "piv": (J["ferr_piv"] as Vector2) - root,
		"ang": (J["ferr_dir"] as Vector2).angle()}

## Pose de dados (olhando para a direita) → espaço da trilha no lado atual (fx: frações na virada).
func _trilha_P(nome: String) -> Dictionary:
	var po: Dictionary = golpe["def"]["poses"][nome]
	var face := 1.0 if fx >= 0.0 else -1.0
	var b := _v(po["bacia"])
	var tr := float(po["tronco"])
	var lomb := float(po.get("lombar", (float(po.get("bgiro", 0.0)) + tr) * 0.5))
	var om := _v(po.get("ombro", [0, 0]))
	var giro := float(po.get("giro", 0.0))
	var o_f := _v(d["ombro"])
	var o_t := _v(d["ombro_tras"])
	var l_lomb := _c2("lombar", 6.0)
	var m: Array = po["marreta"]
	var a := deg_to_rad(float(m[2]))
	var ang := atan2(sin(a), cos(a) * fx)
	var fim := Vector2(float(m[0]) * fx, float(m[1]))
	return {"pel": Vector2(b.x * fx, b.y), "bac": deg_to_rad(float(po.get("bgiro", 0.0))) * face, "lomb": deg_to_rad(lomb) * face,
		"peito": deg_to_rad(tr) * face, "cab": deg_to_rad(float(po.get("cab", 0.0))) * face,
		"sf": Vector2(o_f.x * fx + (giro * 0.6 + om.x) * face, o_f.y + l_lomb + om.y),
		"st": Vector2(o_t.x * fx + (-giro * 0.6 + om.x) * face, o_t.y + l_lomb + om.y),
		"piv": fim - Vector2(cos(ang), sin(ang)) * float(d["ferramenta"]["comp"]), "ang": ang}

const TR_ANG := ["bac", "lomb", "peito", "cab", "ang"]
func _trilha_mistura(A: Dictionary, B: Dictionary, u: float) -> Dictionary:
	var o := {}
	for k in A:
		if k in TR_ANG:
			o[k] = float(A[k]) + wrapf(float(B[k]) - float(A[k]), -PI, PI) * u
		else:
			o[k] = (A[k] as Vector2).lerp(B[k], u)
	return o

func _trilha_seg(lista: Array, q: float, Pg: Dictionary) -> Dictionary:
	for i in range(1, lista.size()):
		var q0 := float(lista[i - 1][0])
		var q1 := float(lista[i][0])
		if q <= q1 or i == lista.size() - 1:
			var A := Pg if String(lista[i - 1][1]) == "guarda" else _trilha_P(String(lista[i - 1][1]))
			var B := Pg if String(lista[i][1]) == "guarda" else _trilha_P(String(lista[i][1]))
			var e := _curva(String(lista[i][2]), clampf((q - q0) / maxf(q1 - q0, 0.0001), 0.0, 1.0))
			if String(lista[i][2]) == "segura":
				e = 1.0 - pow(1.0 - clampf((q - q0) / maxf(q1 - q0, 0.0001), 0.0, 1.0), 3.0)
			elif String(lista[i][2]) == "suave":
				var u := clampf((q - q0) / maxf(q1 - q0, 0.0001), 0.0, 1.0)
				e = u * u * (3.0 - 2.0 * u)
			return _trilha_mistura(A, B, e)
	return Pg

## Caixa do alvo (mundo) para o IK de contato; vazia = sem alvo (erro, ou nada à frente).
func _alvo_caixa() -> Rect2:
	if no_jogo and alvo == null:
		return _alvo_jogo()
	if alvo == null or not is_instance_valid(alvo) or not alvo.visible:
		return Rect2()
	var b: Vector2 = alvo.base + Vector2(float(alvo.dx), 0.0)
	return Rect2(b.x - float(alvo.LARG) * 0.5, b.y - float(alvo.ALT), float(alvo.LARG), float(alvo.ALT))

## RC05 · alvo do contato numa partida: o robô mais perto à frente (corpo 48×72) ou, sem robô, o bloco do mapa à frente
## na altura do peito/cabeça. Só posição: quem decide se acertou é o motor (o rig só encosta a face no que está lá).
func _alvo_jogo() -> Rect2:
	var m = r.get("main")
	if m == null:
		return Rect2()
	var sg := 1.0 if int(r.facing) >= 0 else -1.0
	var melhor := Rect2()
	var md := INF
	for o in m.robots:
		if o == r or not is_instance_valid(o) or not bool(o.alive) or not o.visible:
			continue
		var dx: float = (o.global_position.x - root.x) * sg
		if dx < -10.0 or dx > 130.0 or absf(o.global_position.y - root.y) > 70.0:
			continue
		if dx < md:
			md = dx
			melhor = Rect2(o.global_position.x - 24.0, o.global_position.y - 72.0, 48.0, 72.0)
	if md < INF:
		return melhor
	var lv = m.get("level")
	if lv == null or not lv.has_method("is_solid"):
		return Rect2()
	var off: Vector2 = root - r.position
	for h in [44.0, 72.0]:
		for ax in [36.0, 68.0, 100.0]:
			var cell := Vector2i(int(floor((r.position.x + sg * ax) / 64.0)), int(floor((r.position.y - h) / 64.0)))
			if lv.is_solid(cell):
				return Rect2(Vector2(cell) * 64.0 + off, Vector2(64, 64))
	return Rect2()

func _dist_caixa(p: Vector2, cx: Rect2) -> float:
	var q := Vector2(clampf(p.x, cx.position.x, cx.end.x), clampf(p.y, cx.position.y, cx.end.y))
	var fora := p.distance_to(q)
	if fora > 0.0:
		return fora
	return -minf(minf(p.x - cx.position.x, cx.end.x - p.x), minf(p.y - cx.position.y, cx.end.y - p.y))

## Face da marreta (mundo) com o cabo girado d rad em torno do meio das pegas → [face, pivô relativo à raiz].
func _tr_face(P: Dictionary, d_: float, mid: Vector2) -> Array:
	var a := float(P["ang"]) + d_
	var dirf := Vector2(cos(a), sin(a))
	var piv: Vector2 = mid + (root + (P["piv"] as Vector2) - mid).rotated(d_)
	var n := Vector2(-sin(a), cos(a)) * (1.0 if fx >= 0.0 else -1.0)
	return [piv + dirf * float(d["ferramenta"]["comp"]) + n * float(d["ferramenta"]["cabeca"][1]) * 0.5, piv - root]

## IK de CONTATO: gira a marreta em torno das mãos (punho, ±max graus) até a FACE encostar na caixa do alvo (1º
## cruzamento no sentido do golpe). Se só o giro não alcança (alvo perto ou longe), o corpo ACIMA DOS PÉS recua/avança
## (desloc. em x, o menor que resolve; −recuo_max … +avanco_max px). Sem alvo → [0, 0] (a pose autoral fica como está).
## Devolve Vector2(giro rad, deslocamento px no sentido do olhar).
func _trilha_ik(P: Dictionary, cx: Rect2, ant = null) -> Vector2:
	if cx.size == Vector2.ZERO:
		return Vector2.ZERO
	var ik: Dictionary = golpe["def"].get("ik_contato", {})
	var rmax := float(ik.get("recuo_max", 30.0))
	var amax := float(ik.get("avanco_max", 16.0))
	if ant is Vector2:   # quadro seguinte: parte do deslocamento do quadro anterior (±3 px), o menor que encosta
		var s0: float = (ant as Vector2).y
		var r0 := _trilha_ik_giro(_trilha_desloca(P, s0), cx)
		if r0.y <= 0.0:
			var melhor0 := Vector2(r0.x, s0)
			for k in 3:   # tenta chegar mais perto de 0
				var s1 := s0 - signf(s0) * float(k + 1)
				if s0 == 0.0 or signf(s1) != signf(s0):
					break
				var r1 := _trilha_ik_giro(_trilha_desloca(P, s1), cx)
				if r1.y > 0.0:
					break
				melhor0 = Vector2(r1.x, s1)
			return melhor0
		for k in 3:   # afasta de 0 até 3 px
			for sg in [-1.0, 1.0]:
				var s2: float = s0 + float(k + 1) * float(sg)
				if s2 < -rmax or s2 > amax:
					continue
				var r2 := _trilha_ik_giro(_trilha_desloca(P, s2), cx)
				if r2.y <= 0.0:
					return Vector2(r2.x, s2)
	var r_ := _trilha_ik_giro(P, cx)
	if r_.y <= 0.0:
		return Vector2(r_.x, 0.0)
	var melhor := Vector2(r_.x, 0.0)
	var melhor_d := r_.y
	# grosso (4 px, alternando recuo/avanço) e refino de 1 px no último intervalo: o MENOR deslocamento que encosta
	for i in range(1, int(ceil(maxf(rmax, amax) / 4.0)) + 1):
		if _ik_orc == 0:
			return melhor   # RC05: teto do jogo
		for sg in [-1.0, 1.0]:
			var lim := rmax if sg < 0.0 else amax
			var sx: float = minf(4.0 * i, lim) * float(sg)
			if absf(sx) <= 4.0 * (i - 1):
				continue
			var rr := _trilha_ik_giro(_trilha_desloca(P, sx), cx)
			if rr.y <= 0.0:
				var res := Vector2(rr.x, sx)
				var a := 4.0 * (i - 1) * float(sg)
				var k := a + float(sg)
				while absf(k) < absf(sx):
					var rk := _trilha_ik_giro(_trilha_desloca(P, k), cx)
					if rk.y <= 0.0:
						return Vector2(rk.x, k)
					k += float(sg)
				return res
			if rr.y < melhor_d:
				melhor_d = rr.y
				melhor = Vector2(rr.x, sx)
	return melhor

## RC05 · no JOGO o alvo é um robô ou bloco qualquer (no laboratório está sempre ao alcance) e a busca de contato chegava a
## 1.799 avaliações num quadro quando não encosta (medido: picos de 60 ms por Marretão nesta máquina). No jogo: (1) alvo
## fora do alcance da marreta → sem correção; (2) teto de avaliações por busca; (3) uma busca por golpe, ponto do golpe e
## posição do alvo em relação à raiz (refaz se o alvo andar ≥ 6 px, ou ≥ 48 px quando não encostou). Fora do jogo
## (laboratório, regressão) a conta é a de sempre, quadro a quadro.
var _ik_orc := -1   # avaliações que ainda cabem nesta busca (−1 = sem teto)
const IK_ORC_JOGO := 80

func _ik_memo(tag: String, P: Dictionary, cx: Rect2, calc: Callable, encostou: Callable) -> Vector2:
	if not no_jogo or cx.size == Vector2.ZERO:
		return calc.call()
	var rel := cx.position - root
	var m: Dictionary = golpe.get("ik_memo", {})
	if m.has(tag):
		var e: Array = m[tag]
		if (e[0] as Vector2).distance_to(rel) < (6.0 if bool(e[2]) else 48.0):
			return e[1]
	var v := Vector2.ZERO
	var ok := false
	var fe: Dictionary = d["ferramenta"]
	var alcance := float(fe["comp"]) + maxf(float(fe["cabeca"][0]), float(fe["cabeca"][1])) + 40.0
	if _dist_caixa(root + (P["piv"] as Vector2), cx) <= alcance:
		_ik_orc = IK_ORC_JOGO
		v = calc.call()
		_ik_orc = -1
		ok = bool(encostou.call(v))
	m[tag] = [rel, v, ok]
	golpe["ik_memo"] = m
	return v

func _ik_gasta(n: int) -> void:
	if _ik_orc > 0:
		_ik_orc = maxi(_ik_orc - n, 0)

func _trilha_ik_j(tag: String, P: Dictionary, cx: Rect2, ant = null) -> Vector2:
	return _ik_memo(tag, P, cx, func(): return _trilha_ik(P, cx, ant),
		func(v: Vector2): return _trilha_ik_giro(_trilha_desloca(P, v.y), cx).y <= 0.0)

func _acao_ik_j(tag: String, P: Dictionary, cx: Rect2) -> Vector2:
	return _ik_memo(tag, P, cx, func(): return _acao_ik(P, cx), func(v: Vector2): return _acao_dist(P, v.x, v.y, cx).x <= 0.0)

func _trilha_desloca(P: Dictionary, sx: float) -> Dictionary:
	if sx == 0.0:
		return P
	var Q := P.duplicate()
	var v := Vector2(sx * (1.0 if fx >= 0.0 else -1.0), 0.0)
	Q["pel"] = (P["pel"] as Vector2) + v
	Q["piv"] = (P["piv"] as Vector2) + v
	return Q

## Só o giro: Vector2(giro do 1º toque, 0) ou Vector2(giro mais perto, distância restante).
func _trilha_ik_giro(P: Dictionary, cx: Rect2) -> Vector2:
	_ik_gasta(25)
	var dirf := Vector2(cos(float(P["ang"])), sin(float(P["ang"])))
	var piv: Vector2 = root + (P["piv"] as Vector2)
	var fe: Dictionary = d["ferramenta"]
	var mid := piv + dirf * (float(fe["pega1"]) + float(fe["pega2"])) * 0.5
	var s := 1.0 if fx >= 0.0 else -1.0
	var mx := deg_to_rad(float(golpe["def"].get("ik_contato", {}).get("max_graus", 30.0)))
	var lo := -mx * s
	var hi := mx * s
	var d0 := _dist_caixa(_tr_face(P, lo, mid)[0], cx)
	if d0 <= 0.0:
		return Vector2(0.0, 0.0) if _dist_caixa(_tr_face(P, 0.0, mid)[0], cx) <= 0.0 else Vector2(lo, 0.0)
	var n := 24
	var best := Vector2(0.0, INF)
	for i in range(0, n + 1):
		var dd := lerpf(lo, hi, float(i) / n)
		var v := _dist_caixa(_tr_face(P, dd, mid)[0], cx)
		if v <= 0.0:
			var a := lerpf(lo, hi, float(i - 1) / n)
			var b := dd
			for k in 24:
				var m := (a + b) * 0.5
				if _dist_caixa(_tr_face(P, m, mid)[0], cx) > 0.0:
					a = m
				else:
					b = m
			return Vector2(b, 0.0)
		if v < best.y:
			best = Vector2(dd, v)
	return best

func _trilha_gira(P: Dictionary, ik: Vector2, f := 1.0) -> Dictionary:
	if ik == Vector2.ZERO or f == 0.0:
		return P
	var Q0 := _trilha_desloca(P, ik.y * f)
	var d_ := ik.x * f
	var dirf := Vector2(cos(float(Q0["ang"])), sin(float(Q0["ang"])))
	var fe: Dictionary = d["ferramenta"]
	var mid := root + (Q0["piv"] as Vector2) + dirf * (float(fe["pega1"]) + float(fe["pega2"])) * 0.5
	var Q := Q0.duplicate()
	Q["ang"] = float(Q0["ang"]) + d_
	Q["piv"] = _tr_face(Q0, d_, mid)[1]
	return Q

func _trilha_passo(qual: String, dx: float, dur_s: float, alt := 2.5) -> void:
	var ordem := _ordem_pes()
	_passo_de(pernas[ordem[0] if qual == "t" else ordem[1]], dx, dur_s, alt)

## Passo de um pé dado (destino dx em relação à raiz, no sentido do olhar).
func _passo_de(pp: Dictionary, dx: float, dur_s: float, alt := 2.5) -> void:
	if not _apoiado(pp) or not no_chao:
		return
	var face := 1.0 if fx >= 0.0 else -1.0
	pp["para_fixo"] = root.x + dx * face
	pp["rol0"] = float(pp["rol"])
	_comeca_passo(pp)
	pp["dur"] = clampf(dur_s, 0.05, 0.2)
	pp["alt"] = alt

## Quadro da trilha (depois da locomoção montar J): fase pelo relógio do motor, pose, passos, IK de contato e montagem.
func _trilha_quadro(dt: float) -> void:
	if bool(golpe.get("chaves", false)):
		_chaves_quadro(dt)
		return
	if bool(golpe.get("acao", false)):
		_acao_quadro(dt)
		return
	var g: Dictionary = golpe["def"]
	var ac: Dictionary = r.c["ataque_pesado"]
	var Pg := _trilha_de_J()
	var fase := String(golpe["fase"])
	var no_motor: bool = String(r.atk) == String(golpe["id"])
	var qq := 0.0          # linha do tempo dos passos: preparo 0–20, chicote 21–23, contato 24, depois 24 + j
	var P := {}
	var rot := ""
	if fase in ["preparo", "chicote"] and _m_acerto != 0:
		fase = "contato"
		golpe["ramo"] = "acerto" if _m_acerto == 1 else "erro"
	elif fase == "contato":
		fase = String(golpe["ramo"])
		golpe["j"] = 0
	if fase in ["acerto", "erro"] or fase == "saida":
		golpe["j"] = int(golpe["j"]) + 1
	golpe["fase"] = fase
	var cx := _alvo_caixa()
	var fr: Array = g.get("ik_contato", {}).get("fracao", [0.0, 0.35, 0.7, 1.0])
	match fase:
		"preparo", "chicote":
			if not no_motor:
				_trilha_sai()
				_trilha_quadro_saida(Pg)
				return
			var ftg := int(floor((float(ac["preparo"]) - float(r.atk_t)) / dt + 0.000001)) + 1
			var k_tot := int(round(float(ac["preparo"]) / dt))
			var desc: Dictionary = g.get("descida", {})
			var segurando := bool(r.call("_held", "heavy")) if r.has_method("_held") else false
			if not desc.is_empty() and (golpe.has("F") or (ftg <= int(desc["quadros"]) - 1 and not segurando)):
				# C2: DESCIDA em dados — o caminho da cabeça (chaves por comprimento) é o mesmo; os quadros disponíveis até o
				# acerto (6 no toque, menos na carga/soltura tardia) decidem o espaçamento: s = (k/F)^p, acelerando até o contato
				if not golpe.has("F"):
					golpe["F"] = ftg + 1
					golpe["P_ini"] = golpe.get("P", _trilha_P(String(desc["chaves"][0][0])))
				var F := int(golpe["F"])
				var pp := 1.2 + (float(desc.get("p6", 2.5)) - 1.2) * float(F - 2) / 4.0
				var sd := pow(clampf(float(F - ftg) / float(F), 0.0, 1.0), maxf(pp, 1.0))
				fase = "chicote"
				golpe["fase"] = fase
				golpe["ik"] = _trilha_ik_j("t_chicote0", _trilha_P(String(g["contato"])), cx, golpe.get("ik") if golpe.has("ik_ok") else null)
				golpe["ik_ok"] = true
				var lim_p := float(g.get("ik_contato", {}).get("passo_se_avanco", 6.0))
				if ftg <= 3 and (golpe["ik"] as Vector2).y > lim_p and not golpe["feitos"].has("ik_passo"):
					golpe["feitos"]["ik_passo"] = true
					var pf2: Dictionary = pernas[_ordem_pes()[1]]
					var x_f2 := ((pf2["pe"] as Vector2).x - root.x) * (1.0 if fx >= 0.0 else -1.0)
					_trilha_passo("f", x_f2 + (golpe["ik"] as Vector2).y, float(ftg) * dt)
				P = _trilha_gira(_trilha_descida(desc, sd), golpe["ik"], sd)
				qq = k_tot - ftg
				rot = "descida s=%.2f q%d" % [sd, k_tot - ftg]
			elif not desc.is_empty():
				var k2 := clampf(k_tot - ftg, 0.0, float(g["preparo"][-1][0]))   # C2: segurando, o topo espera (carga)
				P = _trilha_seg(g["preparo"], k2, Pg)
				var cg2: Dictionary = g.get("carga", {})
				if float(r.heavy_charge) > 0.0 and not cg2.is_empty():
					var u2 := clampf(float(r.heavy_charge) / float(ac["carga_max_s"]), 0.0, 1.0)
					P = _trilha_mistura(P, _trilha_P(String(cg2["pose"])), 1.0 - pow(1.0 - u2, 2.0))
					var tm2 := float(cg2.get("tremor", 0.0)) * u2 * (1.0 if q_rig % 2 == 0 else -1.0)
					P["piv"] = (P["piv"] as Vector2) + Vector2(tm2, 0.0)
					P["pel"] = (P["pel"] as Vector2) + Vector2(tm2 * 0.4, 0.0)
				qq = k2
				rot = "preparo q%d%s" % [int(k2), " carga" if float(r.heavy_charge) > 0.0 else (" segura" if segurando else "")]
			elif ftg <= 3:
				fase = "chicote"
				golpe["fase"] = fase
				var nome: String = g["chicote"][3 - ftg]
				golpe["ik"] = _trilha_ik_j("t_chicote", _trilha_P(String(g["contato"])), cx, null if ftg == 3 else golpe.get("ik"))   # refeito a cada quadro (o robô anda)
				var lim_passo := float(g.get("ik_contato", {}).get("passo_se_avanco", 6.0))
				if ftg == 3 and (golpe["ik"] as Vector2).y > lim_passo and not golpe["feitos"].has("ik_passo"):
					# alvo além do alcance da pose: passo de AVANÇO do pé da frente no chicote (o pé anda, não desliza)
					golpe["feitos"]["ik_passo"] = true
					var pf: Dictionary = pernas[_ordem_pes()[1]]
					var x_f := ((pf["pe"] as Vector2).x - root.x) * (1.0 if fx >= 0.0 else -1.0)
					_trilha_passo("f", x_f + (golpe["ik"] as Vector2).y, 3.0 * dt)
				P = _trilha_gira(_trilha_P(nome), golpe["ik"], float(fr[4 - ftg]))
				qq = k_tot - ftg
				rot = "%s q%d" % [nome, k_tot - ftg]
			else:
				var k := clampf(k_tot - ftg, 0.0, float(g["preparo"][-1][0]))
				P = _trilha_seg(g["preparo"], k, Pg)
				var cg: Dictionary = g.get("carga", {})
				if float(r.heavy_charge) > 0.0 and not cg.is_empty():   # CARGA: armada → carga com a carga do motor
					var u := clampf(float(r.heavy_charge) / float(ac["carga_max_s"]), 0.0, 1.0)
					P = _trilha_mistura(P, _trilha_P(String(cg["pose"])), 1.0 - pow(1.0 - u, 2.0))
					var tm := float(cg.get("tremor", 0.0)) * u * (1.0 if q_rig % 2 == 0 else -1.0)
					P["piv"] = (P["piv"] as Vector2) + Vector2(tm, 0.0)
					P["pel"] = (P["pel"] as Vector2) + Vector2(tm * 0.4, 0.0)
				qq = k
				rot = "preparo q%d%s" % [int(k), " carga" if float(r.heavy_charge) > 0.0 else ""]
		"contato":
			if String(golpe["ramo"]) == "acerto":
				var Pc := _trilha_P(String(g["contato"]))
				golpe["ik"] = _trilha_ik_j("contato", Pc, cx, golpe.get("ik"))
				P = _trilha_gira(Pc, golpe["ik"])
			else:
				P = _trilha_P(String(g.get("contato_erro", g["contato"])))
			qq = 24.0
			rot = "contato " + String(golpe["ramo"])
		"acerto", "erro":
			var lista: Array = g[fase]
			var j := float(golpe["j"])
			if j > float(lista[-1][0]):
				golpe = {}
				return
			P = _trilha_seg(lista, j, Pg)
			if fase == "acerto" and j <= float(lista[2][0]):   # solta a correção do contato até o "assenta"
				var e := 1.0 - j / float(lista[2][0])
				P = _trilha_gira(P, golpe.get("ik", Vector2.ZERO), e * e * (3.0 - 2.0 * e))
			qq = 24.0 + j
			rot = "%s +%d" % [fase, int(j)]
		"saida":
			_trilha_quadro_saida(Pg)
			return
	var pes: Dictionary = g.get("pes", {})
	var feitos: Dictionary = golpe["feitos"]
	for lst in [pes.get("preparo", []), pes.get(String(golpe["ramo"]), []) if String(golpe["ramo"]) != "" else []]:
		for ps in lst:
			var chave := "%s%d" % [ps[0], int(ps[1])]
			if qq >= float(ps[1]) and not feitos.has(chave):
				feitos[chave] = true
				_trilha_passo(String(ps[0]), float(ps[3]), (float(ps[2]) - float(ps[1])) * dt)
	golpe["P"] = P
	tel["fase"] = rot
	_trilha_monta(P)

## C2: pose da descida no parâmetro s (0 = pose de onde a descida partiu, 1 = contato), entre as chaves dos dados.
func _trilha_descida(desc: Dictionary, sd: float) -> Dictionary:
	var ch: Array = desc["chaves"]
	var A: Dictionary = golpe["P_ini"]
	var sa := 0.0
	for i in range(1, ch.size()):
		var sb := float(ch[i][1])
		var B := _trilha_P(String(ch[i][0]))
		if sd <= sb or i == ch.size() - 1:
			return _trilha_mistura(A, B, clampf((sd - sa) / maxf(sb - sa, 0.0001), 0.0, 1.0))
		A = B
		sa = sb
	return A

func _trilha_quadro_saida(Pg: Dictionary) -> void:
	var n := int(golpe.get("n_saida", 7))
	var j := int(golpe["j"])
	if j >= n:
		golpe = {}
		return
	var e := float(j) / n
	var P := _trilha_mistura(golpe["P_saida"], Pg, e * e * (3.0 - 2.0 * e))
	tel["fase"] = "saida %d/%d" % [j, n]
	_trilha_monta(P)

# ------------------------------------------------------------------ RC04 F1.4 · C3: golpe por CHAVES (espaço P)
## Golpe "chaves" (C3 experimental): as poses vêm PRONTAS no espaço P (olhando para a direita) da réplica Python
## (art/src/rc04/f14/exporta.py → golpes.pesado de marretao_rc04c3.json); aqui só se interpola e espelha. Relógio do
## MOTOR: preparo q = 0…24 (N+q), depois q = 24 + j (j = quadros DEPOIS do congelamento). Curvas por parte (corpo,
## ferramenta, giro do cabo). Pés por chave [q, x, rol, alt, contato]. Carga: presa no q da carga, misturada com a pose de
## carga; na soltura o desvio some em 3 quadros. Avanço do motor depois do acerto: o corpo fica (alvo imóvel) e devolve
## depois. A volta CEDE quando o jogador age (o motor já devolveu o controle): o combate manda, a animação obedece.
func _chaves_ativo() -> bool:
	return _trilha_ativa() and bool(golpe.get("chaves", false)) and String(golpe.get("fase", "")) != "saida"

## P dos dados (olhando para a direita) → lado atual (fx; frações na virada como _trilha_P).
func _ch_P(src: Dictionary) -> Dictionary:
	var face := 1.0 if fx >= 0.0 else -1.0
	var a := float(src["ang"])
	var ang := atan2(sin(a), cos(a) * fx)
	var comp := float(d["ferramenta"]["comp"])
	var fim: Vector2 = _v(src["piv"]) + Vector2(cos(a), sin(a)) * comp
	fim.x *= fx
	var sf := _v(src["sf"])
	var st := _v(src["st"])
	return {"pel": Vector2(float(src["pel"][0]) * fx, float(src["pel"][1])), "bac": float(src["bac"]) * face,
		"lomb": float(src["lomb"]) * face, "peito": float(src["peito"]) * face, "cab": float(src["cab"]) * face,
		"sf": Vector2(sf.x * fx, sf.y), "st": Vector2(st.x * fx, st.y), "piv": fim - Vector2(cos(ang), sin(ang)) * comp,
		"ang": ang}

func _ch_curva(nome: String, u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	if nome.begins_with("h:"):   # Hermite: velocidade no início/fim = a/b × a média do trecho (volta sem trepidar)
		var ab := nome.substr(2).split(":")
		var a := float(ab[0])
		var b := float(ab[1])
		return (a + b - 2.0) * u * u * u + (3.0 - 2.0 * a - b) * u * u + a * u
	match nome:
		"acelera":
			return pow(u, 2.2)
		"acelera_leve":
			return pow(u, 1.35)
		"solta":
			return 1.0 - pow(1.0 - u, 2.0)
		"segura":
			return 1.0 - pow(1.0 - u, 3.0)
		"linear":
			return u
	return u * u * (3.0 - 2.0 * u)

## Pose das chaves no tempo q (mesma conta de exporta.py:aval). Chave "guarda" = pose viva da locomoção (Pg).
func _ch_aval(lista: Array, curvas: Array, q: float, Pg := {}) -> Dictionary:
	if q <= float(lista[0][0]):
		return _ch_chave(lista[0], Pg)
	for i in range(lista.size() - 1):
		var q0 := float(lista[i][0])
		var q1 := float(lista[i + 1][0])
		if q >= q0 and q <= q1 and q1 > q0:
			var u := (q - q0) / (q1 - q0)
			var A := _ch_chave(lista[i], Pg)
			var B := _ch_chave(lista[i + 1], Pg)
			var cv: Array = curvas[i]
			var P := _trilha_mistura(A, B, _ch_curva(String(cv[0]), u))
			var Pf := _trilha_mistura(A, B, _ch_curva(String(cv[1]), u))
			P["piv"] = Pf["piv"]
			P["ang"] = Pf["ang"]
			if String(cv[2]) != "":
				P["ang"] = _trilha_mistura(A, B, _ch_curva(String(cv[2]), u))["ang"]
			return P
	return _ch_chave(lista[-1], Pg)

func _ch_chave(k: Array, Pg: Dictionary) -> Dictionary:
	return Pg if String(k[1]) == "guarda" and not Pg.is_empty() else _ch_P(k[2])

## P + r × (Pc − Pk): leva o desvio de uma pose (carga) para outra e o deixa sumir.
func _ch_soma(P: Dictionary, Pc: Dictionary, Pk: Dictionary, r_: float) -> Dictionary:
	var o := {}
	for k in P:
		if k in TR_ANG:
			o[k] = float(P[k]) + wrapf(float(Pc[k]) - float(Pk[k]), -PI, PI) * r_
		else:
			o[k] = (P[k] as Vector2) + ((Pc[k] as Vector2) - (Pk[k] as Vector2)) * r_
	return o

## Quanto do avanço do motor o corpo ainda segura no quadro j do ramo (1 = todo; 0 = já devolvido).
## Alvo perto: recua sx px no sentido do olhar — uma parte o corpo inteiro (a perna da frente ainda alcança o pé) e o
## resto só a ferramenta com as mãos (os braços dobram; mais que isso o alcance mínimo do braço empurraria o cabo de volta).
func _ch_recua_ferr(P: Dictionary, sx: float) -> Dictionary:
	if sx == 0.0:
		return P
	# a partir de +7 a bacia avança (a perna da frente folga) e as mãos passam rente ao ombro: o recuo passa para o corpo
	var u := clampf((float(golpe.get("j", 0)) - 7.0) / 3.0, 0.0, 1.0)
	var parte := lerpf(float(golpe["def"].get("perto_corpo", 0.35)), 1.0, u * u * (3.0 - 2.0 * u))
	var Q := _trilha_desloca(P, sx * parte).duplicate()
	Q["piv"] = (Q["piv"] as Vector2) + Vector2(sx * (1.0 - parte) * (1.0 if fx >= 0.0 else -1.0), 0.0)
	return Q

func _ch_w(ramo: String, j: float) -> float:
	var av: Array = golpe["def"].get("avanco", {}).get(ramo, [0, 0])
	var a := float(av[0])
	var b := float(av[1])
	if b <= a:
		return 0.0
	if j <= a:
		return 1.0
	if j >= b:
		return 0.0
	var u := (j - a) / (b - a)
	return 1.0 - u * u * (3.0 - 2.0 * u)

## Pés por CHAVE [q, x, rol, alt, contato]. x muda (> 1,5 px) ou chave sem contato = PASSO: sai na chave de antes e pousa
## na de depois, no x pedido em relação à raiz (menos o avanço ainda segurado), arco = alt + "arco". Pé plantado: a rolagem
## (graus; > 0 calcanhar sobe girando na ponta, < 0 ponta sobe girando no calcanhar) segue as chaves sobre a âncora (sem
## deslizar). Sem "pes_chaves" nos dados, nada muda.
func _ch_pes(qq: float, ramo: String, L: float, dt: float) -> void:
	var pc: Dictionary = golpe["def"].get("pes_chaves", {})
	if pc.is_empty() or not no_chao:
		return
	var br: Dictionary = pc.get(ramo if ramo != "" else "acerto", {})
	var arco := float(pc.get("arco", 4.0))
	var feitos: Dictionary = golpe["feitos"]
	# pé real longe da chave (chegou correndo, virou): no 1º quadro depois do congelamento ele dá um passo curto até a
	# chave; sem isso a perna deixa de alcançar no rebote e a locomoção o "libera" num passo lento e flutuante
	if ramo != "" and qq >= 25.0:
		var face := 1.0 if fx >= 0.0 else -1.0
		for i_ in 2:
			var qual_ := "t" if i_ == 0 else "f"
			var pp_: Dictionary = pernas[i_]
			if feitos.has("acerta_" + qual_) or (not _apoiado(pp_) and qq < 32.0):
				continue   # o pé ainda no ar (passo do IK, virada): confere quando assentar
			feitos["acerta_" + qual_] = true
			var alvo_x := _ch_pe_x(br.get(qual_, []), qq + 4.0) - L * _ch_w(ramo, qq + 4.0 - 24.0)
			if _apoiado(pp_) and absf(((pp_["pe"] as Vector2).x - root.x) * face - alvo_x) > 6.0:
				_passo_de(pp_, alvo_x, 4.0 * dt, arco + 2.0)
	for qual in ["t", "f"]:
		var lst: Array = br.get(qual, [])
		# o pé de TRÁS é o do quadril de trás (pernas[0]), mesmo que a virada tenha deixado as pernas cruzadas: o preparo
		# descruza (o pé que estava na frente passa para trás) em vez de esticar a perna além do alcance
		var pp: Dictionary = pernas[0 if qual == "t" else 1]
		for i in range(lst.size() - 1):
			var k0: Array = lst[i]
			var k1: Array = lst[i + 1]
			var q0 := float(k0[0])
			var q1 := float(k1[0])
			if qq < q0 or qq > q1:
				continue
			if absf(float(k1[1]) - float(k0[1])) > 1.5 or not bool(k0[4]):
				var chave := "pe%s%d" % [qual, int(q0)]
				if qq < q1 and not feitos.has(chave):
					feitos[chave] = true
					var w1 := _ch_w(ramo, q1 - 24.0) if q1 > 24.0 and ramo != "" else 0.0
					_passo_de(pp, float(k1[1]) - L * w1, (q1 - q0) * dt, maxf(float(k0[3]), float(k1[3])) + arco)
			elif int(pp["st"]) == APOIO:
				pp["rol"] = deg_to_rad(lerpf(float(k0[2]), float(k1[2]), (qq - q0) / maxf(q1 - q0, 0.0001)))
			break

## x da chave de pé no tempo q (interpolação linear entre as chaves [q, x, rol, alt, contato]).
func _ch_pe_x(lst: Array, q: float) -> float:
	if lst.is_empty():
		return 0.0
	if q <= float(lst[0][0]):
		return float(lst[0][1])
	for i in range(lst.size() - 1):
		var q0 := float(lst[i][0])
		var q1 := float(lst[i + 1][0])
		if q <= q1:
			return lerpf(float(lst[i][1]), float(lst[i + 1][1]), (q - q0) / maxf(q1 - q0, 0.0001))
	return float(lst[-1][1])

## P (lado atual) → dados olhando para a direita (inverso de _ch_P com |fx| = 1).
func _ch_dados(P: Dictionary, frac := false) -> Dictionary:
	var face := 1.0 if fx >= 0.0 else -1.0
	# C3.1 (frac): desfaz a FRAÇÃO da virada (÷ fx, |fx| ≥ 0,25), a inversa exata de _ch_P; a C3 só espelhava (sinal) e,
	# ao ceder no meio da virada (fx 0,57), a pose de saída encolhia de novo no 1º quadro
	var k := (face * maxf(absf(fx), 0.25)) if frac else face
	var comp := float(d["ferramenta"]["comp"])
	var a := float(P["ang"])
	var fim: Vector2 = (P["piv"] as Vector2) + Vector2(cos(a), sin(a)) * comp
	fim.x /= k
	var ar := atan2(sin(a), cos(a) / k)
	var piv := fim - Vector2(cos(ar), sin(ar)) * comp
	var pel: Vector2 = P["pel"]
	var sf: Vector2 = P["sf"]
	var st: Vector2 = P["st"]
	return {"pel": [pel.x / k, pel.y], "bac": float(P["bac"]) * face, "lomb": float(P["lomb"]) * face,
		"peito": float(P["peito"]) * face, "cab": float(P["cab"]) * face, "sf": [sf.x / k, sf.y],
		"st": [st.x / k, st.y], "piv": [piv.x, piv.y], "ang": ar}

## Saída por mistura (cancelado, ou cedeu ao controle): a pose de onde sai VIRA com o corpo (se o jogador virou, a
## marreta não varre a frente pelo caminho).
func _ch_saida(Pg: Dictionary) -> void:
	var tela := bool(golpe["def"].get("saida_tela", false))
	if not golpe.has("P_saida_dados"):
		golpe["P_saida_dados"] = _ch_dados(golpe["P_saida"], tela)
	var giro_max := deg_to_rad(float(golpe["def"].get("saida_giro_max", 0.0)))
	if giro_max > 0.0:
		if tela:
			_ch_saida_tela(Pg, giro_max)
		else:
			_ch_saida_giro(Pg, giro_max)
		return
	var n := int(golpe.get("n_saida", 7))
	var j := int(golpe["j"])
	if j >= n:
		golpe = {}
		return
	var e := float(j) / n
	var A := _ch_P(golpe["P_saida_dados"])
	var es := e * e * (3.0 - 2.0 * e)
	var P := _trilha_mistura(A, Pg, es)
	# o cabo gira SEMPRE no sentido escolhido no 1º quadro: na virada o "caminho mais curto" troca de lado no meio da
	# mistura e a marreta pularia para o outro lado (atravessando o que estiver à frente)
	var da := wrapf(float(Pg["ang"]) - float(A["ang"]), -PI, PI)
	if not golpe.has("saida_sent"):
		golpe["saida_sent"] = signf(da) if da != 0.0 else 1.0
	var sg := float(golpe["saida_sent"])
	if signf(da) != sg and absf(da) > PI * 0.5:
		da += TAU * sg
	P["ang"] = float(A["ang"]) + da * es
	tel["fase"] = "saida %d/%d" % [j, n]
	golpe["P"] = P
	_trilha_monta(P)

## Saída da C3 (só com "saida_giro_max" no rig; A/C/C2 seguem a de cima). Revisor F1.4: ao ceder com virada a marreta dava
## um molinete de ~270° (sentido fixo na TELA; o espelho da virada inverte o giro). Aqui o cabo gira no espaço do ROBÔ e só
## depois é projetado no lado atual (fx), como o resto da pose; o sentido é o que NÃO passa a marreta na horizontal do
## lado do alvo (virou de costas para ele → ergue pela frente e passa por cima da cabeça; não virou → passa por trás);
## a saída dura o necessário para o cabo não passar de giro_max por quadro (pico da mistura suave = 1,5 × a média).
func _ch_saida_giro(Pg: Dictionary, giro_max: float) -> void:
	var a0 := float(golpe["P_saida_dados"]["ang"])
	var ga := float(Pg["ang"])
	if absf(fx) >= 0.25 or not golpe.has("saida_g"):   # guarda de destino no espaço do robô (desfaz o achatamento do fx)
		var fxs := (signf(fx) if fx != 0.0 else 1.0) * maxf(absf(fx), 0.25)
		golpe["saida_g"] = atan2(sin(ga), cos(ga) / fxs)
	var da := wrapf(float(golpe["saida_g"]) - a0, -PI, PI)
	if not golpe.has("saida_sent"):
		var sg0 := signf(da) if da != 0.0 else 1.0
		var cx := _alvo_caixa()
		if absf(da) > PI / 3.0 and cx.size != Vector2.ZERO:
			var ix := float(r.call("_ix")) if r.has_method("_ix") else 0.0
			var face_fim := signf(ix) if ix != 0.0 else (1.0 if fx >= 0.0 else -1.0)
			var lado_alvo := signf(cx.get_center().x - root.x)
			var a_alvo := 0.0 if lado_alvo == face_fim else PI   # horizontal do lado do alvo, no espaço do robô no fim
			var t := wrapf(a_alvo - a0, -PI, PI)
			if signf(t) != sg0:
				t += TAU * sg0
			if absf(t) < absf(da):   # o caminho curto passa pelo alvo → vai pelo outro lado
				sg0 = -sg0
		golpe["saida_sent"] = sg0
		var da0 := da if signf(da) == sg0 else da + TAU * sg0
		golpe["n_saida"] = maxi(int(golpe.get("n_saida", 7)), ceili(1.5 * absf(da0) / giro_max))
	var sg := float(golpe["saida_sent"])
	if signf(da) != sg and absf(da) > PI * 0.25:
		da += TAU * sg
	var n := int(golpe["n_saida"])
	var j := int(golpe["j"])
	if j >= n:
		golpe = {}
		return
	var e := float(j) / n
	var es := e * e * (3.0 - 2.0 * e)
	var P := _trilha_mistura(_ch_P(golpe["P_saida_dados"]), Pg, es)
	var ad := a0 + da * es
	P["ang"] = atan2(sin(ad), cos(ad) * fx)
	tel["fase"] = "saida %d/%d" % [j, n]
	golpe["P"] = P
	_trilha_monta(P)

## Saída da C3.1 (só com "saida_tela": true no rig; a C3 segue _ch_saida_giro). E04 da F1.5: o teto de 25°/q da C3 vale
## no espaço do ROBÔ, mas a virada projeta o cabo com cos·fx e, perto de fx = 0, o mesmo giro local vira 29–63°/q na
## TELA; somado à inversa errada no meio da virada (só o sinal do fx), dava o molinete (até 324° seguidos). Aqui:
##  · o corpo sai como na C3 (pose de saída desfeita com a FRAÇÃO do fx → mistura suave até a guarda viva, ≥ 9 quadros
##    com virada); o cabo gira em torno do MEIO DAS MÃOS (as mãos ficam onde o corpo as põe);
##  · 1º tempo: o cabo fica onde estava no espaço do robô e vira junto com o corpo (projetado), com teto giro_max NA TELA;
##  · 2º tempo, com a virada terminada: sobe para a guarda pelo caminho CURTO na tela, assim que esse caminho não leva a
##    cabeça mais fundo no alvo; preso por 24 quadros → o lado que menos entra. Só termina com o cabo na guarda viva.
func _ch_saida_tela(Pg: Dictionary, giro_max: float) -> void:
	var j := int(golpe["j"])
	var ga := float(Pg["ang"])
	var face := 1.0 if fx >= 0.0 else -1.0
	var cx := _alvo_caixa()
	if not golpe.has("saida_gf"):
		# parte do ângulo À VISTA no quadro anterior (no quadro do "cede" a volta já saiu projetada com o fx da virada)
		var s0 := float(golpe.get("ang_ant", golpe["P_saida"]["ang"]))
		var fxs := face * maxf(absf(fx), 0.25)
		var g_d := atan2(sin(ga), cos(ga) / fxs)   # guarda no espaço do robô
		var ix := float(r.call("_ix")) if r.has_method("_ix") else 0.0
		var face_fim := signf(ix) if ix != 0.0 else face
		golpe["saida_gf"] = atan2(sin(g_d), cos(g_d) * face_fim)   # guarda na tela, já do lado final
		golpe["saida_face"] = face_fim
		golpe["saida_s"] = s0
		golpe["n_saida"] = maxi(int(golpe.get("n_saida", 7)), 9 if absf(fx - face_fim) > 0.05 else 0)
	var gf := float(golpe["saida_gf"])
	var s_ant := float(golpe["saida_s"])
	var sn := s_ant
	if not golpe.has("saida_j0"):
		# 1º tempo: o cabo fica onde estava NO ESPAÇO DO ROBÔ (vira junto com o corpo: as mãos espelham para o outro lado e
		# a cabeça acompanha), projetado com o fx e com teto giro_max na tela
		var a_loc := float(golpe["P_saida_dados"]["ang"])
		sn = s_ant + clampf(wrapf(atan2(sin(a_loc), cos(a_loc) * fx) - s_ant, -PI, PI), -giro_max, giro_max)
		# 2º tempo, com a virada terminada: sobe para a guarda pelo caminho CURTO na tela, assim que ele não leva a cabeça
		# para dentro do alvo (afastando-se dele); preso demais → o lado que menos entra
		var virou := absf(fx) >= 0.9 and (fx > 0.0) == (float(golpe["saida_face"]) > 0.0)
		if virou or j >= 24:
			var da := wrapf(gf - sn, -PI, PI)
			var h_c := 0 if (cx.size == Vector2.ZERO or absf(da) <= deg_to_rad(20.0)) else _ch_saida_toca(sn, da, Pg, cx)
			if h_c > 0 and j >= 24:
				var da_l := da - TAU * signf(da)
				if _ch_saida_toca(sn, da_l, Pg, cx) < h_c:
					da = da_l
				h_c = 0
			if h_c == 0:
				golpe["saida_j0"] = j
				golpe["saida_s0"] = sn
				golpe["saida_da"] = da
				golpe["saida_n"] = maxi(ceili(1.5 * absf(da) / giro_max), maxi(int(golpe["n_saida"]) - j, 4))
				tel["saida_espera"] = j
	var fim_cabo := false
	if golpe.has("saida_j0") and j > int(golpe["saida_j0"]):
		var nc := int(golpe["saida_n"])
		var ec := minf(float(j - int(golpe["saida_j0"])) / nc, 1.0)
		var esc := ec * ec * (3.0 - 2.0 * ec)
		var resto := wrapf(ga - gf, -PI, PI)   # a guarda viva ainda virando (fx) entra como resto
		var s := float(golpe["saida_s0"]) + (float(golpe["saida_da"]) + resto) * esc
		sn = s_ant + clampf(s - s_ant, -giro_max, giro_max)
		fim_cabo = ec >= 1.0 and absf(wrapf(ga - sn, -PI, PI)) < 0.01
	var n := int(golpe["n_saida"])
	if (j >= n and fim_cabo) or j > 70:
		golpe = {}
		return
	golpe["saida_s"] = sn
	var e := minf(float(j) / n, 1.0)
	var es := e * e * (3.0 - 2.0 * e)
	var P := _trilha_mistura(_ch_P(golpe["P_saida_dados"]), Pg, es)
	P = _ch_cabo_nas_maos(P, sn)
	tel["fase"] = "saida %d/%d" % [j, n] if golpe.has("saida_j0") else "saida %d/%d arrasta" % [j, n]
	golpe["P"] = P
	_trilha_monta(P)

## O cabo no ângulo a (tela) girando em torno do MEIO DAS MÃOS da pose P (as mãos ficam onde o corpo as pôs; girar em
## torno do pivô da pose projetada jogava a cabeça até 60 px para a frente na virada).
func _ch_cabo_nas_maos(P: Dictionary, a: float) -> Dictionary:
	var Q := P.duplicate()
	Q["piv"] = _ch_maos(P) - Vector2(cos(a), sin(a)) * _ch_pm()
	Q["ang"] = a
	return Q

func _ch_pm() -> float:
	var fe: Dictionary = d["ferramenta"]
	return (float(fe["pega1"]) + float(fe["pega2"])) * 0.5

func _ch_maos(P: Dictionary) -> Vector2:
	var am := float(P["ang"])
	return (P["piv"] as Vector2) + Vector2(cos(am), sin(am)) * _ch_pm()

## Quantos pontos do caminho do cabo (de s0, girando da, passos ≤ 8°, mãos indo da pose de saída à guarda) levam a
## cabeça da marreta mais fundo no alvo do que ela começou.
func _ch_saida_toca(s0: float, da: float, Pg: Dictionary, cx: Rect2) -> int:
	var fe: Dictionary = d["ferramenta"]
	var m := maxf(float(fe["cabeca"][0]), float(fe["cabeca"][1])) * 0.6
	var k := maxi(2, ceili(absf(da) / deg_to_rad(8.0)))
	var p0: Vector2 = _ch_maos(golpe["P_saida"])
	var p1: Vector2 = _ch_maos(Pg)
	var r_cab := float(fe["comp"]) - _ch_pm()
	var n := 0
	var d0 := INF   # conta só onde a cabeça vai MAIS FUNDO do que começou (se já está no alvo, sair dele não conta)
	for i in range(0, k):
		var u := float(i) / k
		var a := s0 + da * u
		var cab := root + p0.lerp(p1, u) + Vector2(cos(a), sin(a)) * r_cab
		var dd := _dist_caixa(cab, cx)
		if i == 0:
			d0 = dd
		elif dd < m and dd < d0 - 1.0:
			n += 1
	return n

func _chaves_quadro(dt: float) -> void:
	var g: Dictionary = golpe["def"]
	var ac: Dictionary = r.c["ataque_pesado"]
	var Pg := _trilha_de_J()
	var fase := String(golpe["fase"])
	var no_motor: bool = String(r.atk) == String(golpe["id"])
	var face := 1.0 if fx >= 0.0 else -1.0
	if fase in ["preparo", "chicote"] and _m_acerto != 0:
		fase = "contato"
		golpe["ramo"] = "acerto" if _m_acerto == 1 else "erro"
	elif fase == "contato":
		fase = String(golpe["ramo"])
		golpe["j"] = 0
	if fase in ["acerto", "erro", "saida"]:
		golpe["j"] = int(golpe["j"]) + 1
	golpe["fase"] = fase
	var cx := _alvo_caixa()
	var fr: Array = g.get("ik_contato", {}).get("fracao", [0.0, 0.35, 0.7, 1.0])
	var P := {}
	var qq := 0.0
	var rot := ""
	var L := 0.0
	match fase:
		"preparo", "chicote":
			if not no_motor:
				_trilha_sai()
				_ch_saida(Pg)
				return
			var ftg := int(floor((float(ac["preparo"]) - float(r.atk_t)) / dt + 0.000001)) + 1
			var k_tot := int(round(float(ac["preparo"]) / dt))
			qq = clampf(float(k_tot - ftg), 0.0, float(k_tot))
			golpe["x_ref"] = root.x
			P = _ch_aval(g["preparo"], g["curvas_preparo"], qq, Pg)
			var cg: Dictionary = g.get("carga", {})
			var cq := float(cg.get("q", 20))
			if float(r.heavy_charge) > 0.0 and not cg.is_empty() and qq <= cq:   # CARGA: segura e afunda com a carga do motor
				var u := clampf(float(r.heavy_charge) / float(ac["carga_max_s"]), 0.0, 1.0)
				P = _trilha_mistura(P, _ch_P(cg["P"]), 1.0 - pow(1.0 - u, 2.0))
				var tm := float(cg.get("tremor", 0.0)) * u * (1.0 if q_rig % 2 == 0 else -1.0)
				P["piv"] = (P["piv"] as Vector2) + Vector2(tm, 0.0)
				P["pel"] = (P["pel"] as Vector2) + Vector2(tm * 0.4, 0.0)
				golpe["P_carga"] = P
			elif golpe.has("P_carga") and qq > cq:   # soltou: o desvio da carga some em poucos quadros (sem estalo)
				var res: Array = cg.get("residuo", [0.6, 0.3, 0.1])
				var i_ := int(qq - cq) - 1
				if i_ >= 0 and i_ < res.size():
					P = _ch_soma(P, golpe["P_carga"], _ch_aval(g["preparo"], g["curvas_preparo"], cq, Pg), float(res[i_]))
			if ftg <= 3:   # chicote N+21…N+23: a face vai sendo levada ao alvo (IK só para o contato)
				fase = "chicote"
				golpe["fase"] = fase
				golpe["ik"] = _trilha_ik_j("c_chicote", _ch_aval(g["preparo"], g["curvas_preparo"], float(k_tot)), cx, null if ftg == 3 else golpe.get("ik"))
				var lim_passo := float(g.get("ik_contato", {}).get("passo_se_avanco", 6.0))
				if ftg == 3 and (golpe["ik"] as Vector2).y > lim_passo and not golpe["feitos"].has("ik_passo"):
					golpe["feitos"]["ik_passo"] = true
					var x_f := ((pernas[1]["pe"] as Vector2).x - root.x) * face
					_passo_de(pernas[1], x_f + (golpe["ik"] as Vector2).y, 3.0 * dt)
				P = _trilha_gira(P, golpe["ik"], float(fr[clampi(4 - ftg, 0, 3)]))
			if golpe.has("P_de"):   # golpe emendado: sai da pose em que o anterior estava
				golpe["n_de"] = int(golpe["n_de"]) + 1
				var e := clampf(float(golpe["n_de"]) / 4.0, 0.0, 1.0)
				P = _trilha_mistura(golpe["P_de"], P, e * e * (3.0 - 2.0 * e))
				if e >= 1.0:
					golpe.erase("P_de")
			rot = "%s q%d%s" % [fase, int(qq), " carga" if float(r.heavy_charge) > 0.0 else ""]
		"contato":
			var ramo := String(golpe["ramo"])
			L = (root.x - float(golpe.get("x_ref", root.x))) * face
			var Pc := _trilha_desloca(_ch_aval(g[ramo], g["curvas_" + ramo], 0.0, Pg), -L * _ch_w(ramo, 0.0))
			if ramo == "acerto":
				golpe["ik"] = _trilha_ik_j("contato", Pc, cx, golpe.get("ik"))
				P = _trilha_gira(Pc, golpe["ik"])
				# alvo real MAIS PERTO que o de projeto (alvo perto, chegou correndo): a volta foi desenhada para a borda do
				# projeto; as mãos trazem a marreta para perto do corpo a diferença (sem isso ela cai DENTRO de um alvo imóvel;
				# recuar o corpo todo esticaria a perna da frente e a bacia afundaria)
				golpe["perto"] = 0.0
				if cx.size != Vector2.ZERO and g.has("alvo_borda"):
					var x0 := float(golpe.get("x_ref", root.x))
					var borda := (cx.position.x - x0) if face > 0.0 else (x0 - cx.end.x)
					golpe["perto"] = minf(0.0, borda - float(g["alvo_borda"]))
					if float(golpe["perto"]) < 0.0:   # folga: braços e bacia não seguem o recuo ao pixel
						golpe["perto"] = float(golpe["perto"]) - float(g.get("perto_folga", 3.0))
			else:
				P = Pc
			qq = 24.0
			rot = "contato " + ramo
		"acerto", "erro":
			var lista: Array = g[fase]
			var j := float(golpe["j"])
			if j > float(lista[-1][0]):
				golpe = {}
				return
			L = (root.x - float(golpe.get("x_ref", root.x))) * face
			P = _trilha_desloca(_ch_aval(lista, g["curvas_" + fase], j, Pg), -L * _ch_w(fase, j))
			var ns := float(g.get("ik_solta", 3))
			var perto := float(golpe.get("perto", 0.0)) * _ch_w(fase, j) if fase == "acerto" else 0.0
			if fase == "acerto" and j < ns and golpe.has("ik"):   # solta a correção do contato (e passa para o recuo do alvo perto)
				var e := 1.0 - j / ns
				var es := e * e * (3.0 - 2.0 * e)
				P = _trilha_gira(_ch_recua_ferr(P, perto * (1.0 - es)), golpe["ik"], es)
			elif perto != 0.0:
				P = _ch_recua_ferr(P, perto)
			qq = 24.0 + j
			rot = "%s +%d" % [fase, int(j)]
			# o MOTOR manda: andou (com o controle), pulou ou esquivou → a volta cede numa mistura curta
			var ix := float(r.call("_ix")) if r.has_method("_ix") else 0.0
			if not no_chao or float(r.dodge_t) > 0.0 or (ix != 0.0 and absf(vel.x) > 30.0 and signf(vel.x) == signf(ix)):
				if golpe.has("P"):
					golpe["ang_ant"] = float(golpe["P"]["ang"])   # o que estava à vista (C3.1: saída na tela parte daqui)
				golpe["P"] = P
				_trilha_sai(int(g.get("saida_controle", 5)))
				_ch_saida(Pg)
				tel["fase"] = "cede ao controle +%d" % int(j)
				return
		"saida":
			_ch_saida(Pg)
			return
	_ch_pes(qq, String(golpe.get("ramo", "")), L, dt)
	golpe["P"] = P
	tel["fase"] = rot
	tel["avanco"] = L
	tel["perto"] = float(golpe.get("perto", 0.0))
	_trilha_monta(P)

# ------------------------------------------------------------------ F2.2 · FORMATO DE AÇÃO (piloto: golpe rápido)
## Ação em dados (rc04_f20_infraestrutura.md §7): trechos ancorados no MOTOR (preparo: quadros desde o comando N, pelo
## atk_t; acerto/erro: quadros desde o quadro do try_attack, sem contar o congelamento), chaves [q, nome, pose|null] com
## curvas por componente [corpo, pivô, ângulo], pose "inicio" = a que estava na tela no comando (locomoção ou golpe
## anterior: emenda sem estalo), "guarda" = locomoção viva. Contato opcional (IK curto: face no alvo no quadro do acerto,
## entrando aos poucos nos quadros antes). O executor só LÊ o motor: dano, som, VFX e congelamento vêm de lá.
func _acao_chave(k: Array, Pg: Dictionary) -> Dictionary:
	match String(k[1]):
		"guarda":
			return Pg
		"inicio":
			return golpe["P_ini"] if not (golpe["P_ini"] as Dictionary).is_empty() else Pg
	return _ch_P(k[2])

func _acao_aval(tr: Dictionary, q: float, Pg: Dictionary) -> Dictionary:
	var lista: Array = tr["chaves"]
	var curvas: Array = tr.get("curvas", [])
	if q <= float(lista[0][0]):
		return _acao_chave(lista[0], Pg)
	for i in range(lista.size() - 1):
		var q0 := float(lista[i][0])
		var q1 := float(lista[i + 1][0])
		if q <= q1 and q1 > q0:
			var u := (q - q0) / (q1 - q0)
			var A := _acao_chave(lista[i], Pg)
			var B := _acao_chave(lista[i + 1], Pg)
			var cv: Array = curvas[i] if i < curvas.size() else ["suave", "suave", ""]
			var P := _trilha_mistura(A, B, _ch_curva(String(cv[0]), u))
			var Pf := _trilha_mistura(A, B, _ch_curva(String(cv[1]), u))
			P["piv"] = Pf["piv"]
			P["ang"] = Pf["ang"]
			if cv.size() > 2 and String(cv[2]) != "":
				P["ang"] = _trilha_mistura(A, B, _ch_curva(String(cv[2]), u))["ang"]
			return P
	return _acao_chave(lista[-1], Pg)

## Pontos da cabeça da marreta (mundo) com o cabo girado d_ em torno das mãos e o corpo deslocado sx: [lado da FACE
## (5 pontos, o que bate), lado de trás (5)]. Mesma geometria da medição (driver._rig04_pen).
func _acao_cabeca(P: Dictionary, d_: float, sx: float) -> Array:
	var Q := _trilha_desloca(P, sx)
	var fe: Dictionary = d["ferramenta"]
	var a := float(Q["ang"]) + d_
	var dirf := Vector2(cos(a), sin(a))
	var a0 := float(Q["ang"])
	var mid := root + (Q["piv"] as Vector2) + Vector2(cos(a0), sin(a0)) * _ch_pm()
	var piv: Vector2 = _acao_alcance(Q, mid + (root + (Q["piv"] as Vector2) - mid).rotated(d_), dirf)
	var fim := piv + dirf * float(fe["comp"])
	var n := Vector2(-sin(a), cos(a)) * (1.0 if fx >= 0.0 else -1.0)
	var cab: Array = fe["cabeca"]
	var face := []
	var tras := []
	for i in 5:
		var o := dirf * float(cab[0]) * (i / 4.0 - 0.5)
		face.append(fim + o + n * float(cab[1]) * 0.5)
		tras.append(fim + o - n * float(cab[1]) * 0.5)
	return [face, tras]

## A mesma correção de alcance dos braços que a montagem faz (_trilha_monta): o IK prevê o que vai aparecer na tela.
func _acao_alcance(P: Dictionary, piv: Vector2, dirf: Vector2) -> Vector2:
	var pel: Vector2 = root + (P["pel"] as Vector2)
	var bac := float(P["bac"])
	var L := _perna_L() - 0.02
	for i in 2:
		if _apoiado(pernas[i]):
			var tor := _tornozelo_alvo(pernas[i])
			var hip := pel + Vector2((-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx, 3.0).rotated(bac)
			var dx := absf(tor.x - hip.x)
			if dx < L:
				var y_ok := tor.y - sqrt(L * L - dx * dx) - (hip.y - pel.y)
				if y_ok > pel.y:
					pel.y = y_ok
	var meio := pel + Vector2(0, -6.0).rotated(bac) + Vector2(0, -_c2("lombar", 6.0)).rotated(float(P["lomb"]))
	var pe := float(P["peito"])
	var om := [meio + (P["st"] as Vector2).rotated(pe), meio + (P["sf"] as Vector2).rotated(pe)]
	var fe: Dictionary = d["ferramenta"]
	var alc := (_n("braco") + _n("antebraco")) * 0.97
	var pmin := _c2("pega_min", 6.0)
	for it in 6:
		for k in 2:
			var dd: Vector2 = piv + dirf * float(fe["pega2"] if k == 0 else fe["pega1"]) - (om[k] as Vector2)
			if dd.length() > alc:
				piv -= dd.normalized() * (dd.length() - alc)
			elif dd.length() < pmin:
				piv += dd.normalized() * (pmin - dd.length())
	return piv

func _acao_dist(P: Dictionary, d_: float, sx: float, cx: Rect2) -> Vector2:
	_ik_gasta(1)
	var pts := _acao_cabeca(P, d_, sx)
	var df := INF
	var dt_ := INF
	for p_ in pts[0]:
		df = minf(df, _dist_caixa(p_, cx))
	for p_ in pts[1]:
		dt_ = minf(dt_, _dist_caixa(p_, cx))
	return Vector2(df, dt_)   # x = face (≤ 0 encostou), y = lado de trás (< 0 entrou por trás: inválido)

## IK de contato da AÇÃO: gira o cabo em torno das mãos (±max_graus, no sentido do golpe) até o 1º ponto da FACE encostar
## no alvo sem nenhum ponto da cabeça já dentro; se o giro não basta, desloca o corpo acima dos pés (o menor |sx|,
## −recuo_max…+avanco_max, passos de 1 px). Sem solução: a aproximação mais perto SEM penetrar. → Vector2(giro, sx).
func _acao_ik(P: Dictionary, cx: Rect2) -> Vector2:
	if cx.size == Vector2.ZERO:
		return Vector2.ZERO
	var ik: Dictionary = golpe["def"].get("ik_contato", {})
	var mx := deg_to_rad(float(ik.get("max_graus", 30.0)))
	var rmax := int(ik.get("recuo_max", 14))
	var amax := int(ik.get("avanco_max", 14))
	var sg := 1.0 if fx >= 0.0 else -1.0   # sentido do golpe na tela (a cabeça desce pela frente)
	var melhor := Vector2.ZERO
	var melhor_d := INF
	var ordem := [0]
	for k in range(1, maxi(rmax, amax) + 1):
		if k <= amax:
			ordem.append(k)
		if k <= rmax:
			ordem.append(-k)
	var atras_max := deg_to_rad(float(ik.get("atras_max_graus", 75.0)))
	for passe in 2:   # 1º: giro de ±max_graus; 2º (pose já dentro do alvo, ex.: no meio da virada): começa mais para trás
		for sxi in ordem:
			if _ik_orc == 0:
				return melhor   # RC05: teto do jogo
			var sx := float(sxi)
			var lo := -mx * sg
			var d_lo := _acao_dist(P, lo, sx, cx)
			if passe == 1:
				while (d_lo.x <= 0.0 or d_lo.y <= 0.0) and absf(lo) < atras_max:
					lo -= deg_to_rad(5.0) * sg
					d_lo = _acao_dist(P, lo, sx, cx)
			if d_lo.x <= 0.0 or d_lo.y <= 0.0:
				continue   # já dentro no começo do giro: este deslocamento não serve (precisa recuar)
			var n := 30
			var ant := lo
			for i in range(1, n + 1):
				if _ik_orc == 0:
					return melhor   # RC05: teto do jogo
				var dd := lerpf(lo, mx * sg, float(i) / n)
				var v := _acao_dist(P, dd, sx, cx)
				if v.x <= 0.0 or v.y <= 0.0:
					var a := ant
					var b := dd
					for it in 20:
						var m := (a + b) * 0.5
						var vm := _acao_dist(P, m, sx, cx)
						if vm.x > 0.0 and vm.y > 0.0:
							a = m
						else:
							b = m
					if _acao_dist(P, b, sx, cx).y < -0.5:
						break   # quem bateu foi o lado de trás: não vale
					return Vector2(b, sx)
				if v.x < melhor_d:
					melhor_d = v.x
					melhor = Vector2(dd, sx)
				ant = dd
	return melhor

func _acao_quadro(dt: float) -> void:
	var g: Dictionary = golpe["def"]
	var tr: Dictionary = g["trechos"]
	var Pg := _trilha_de_J()
	var fase := String(golpe["fase"])
	var no_motor: bool = String(r.atk) == String(golpe["id"])
	var ct: Dictionary = g.get("eventos", {}).get("contato", {})
	var cx := _alvo_caixa() if not ct.is_empty() else Rect2()
	if fase in ["preparo", "chicote"] and _m_acerto != 0:
		golpe["ramo"] = "acerto" if _m_acerto == 1 else "erro"
		fase = "contato"
		golpe["j"] = 0
	elif fase == "contato" or fase in ["acerto", "erro"]:
		fase = String(golpe["ramo"])
		golpe["j"] = int(golpe["j"]) + 1
	elif fase == "saida":
		golpe["j"] = int(golpe["j"]) + 1
	golpe["fase"] = fase
	var P := {}
	var rot := ""
	var qc := float(tr["preparo"]["chaves"][-1][0])   # quadro do contato no trecho de preparo (N+2 → 3 no rápido)
	match fase:
		"preparo", "chicote":
			if not no_motor:   # o motor cancelou antes do acerto (atordoado): sai da pose atual
				_trilha_sai(int(g.get("saida_controle", 5)))
				_ch_saida(Pg)
				return
			var q := clampf(round(float(r.atk_t) / dt), 0.0, qc)
			P = _acao_aval(tr["preparo"], q, Pg)
			if cx.size != Vector2.ZERO:   # contato: o IK resolve na pose do contato e entra em frações nos quadros antes
				golpe["ik"] = _acao_ik_j("a_preparo", _acao_aval(tr["preparo"], qc, Pg), cx)
				var fr: Array = ct.get("fracao", [0.0, 0.34, 0.67, 1.0])
				P = _trilha_gira(P, golpe["ik"], float(fr[clampi(int(q), 0, fr.size() - 1)]))
			# sem recuo: a cabeça da marreta nunca volta para trás no preparo (combo a partir da recuperação, chegada da
			# locomoção com a marreta já à frente): se a pose de dados ficaria atrás da exibida, segura o ângulo exibido
			if bool(tr["preparo"].get("sem_recuo", false)) and golpe.has("ang_prev"):
				var sg := 1.0 if fx >= 0.0 else -1.0
				var da := wrapf(float(P["ang"]) - float(golpe["ang_prev"]), -PI, PI) * sg
				if da < 0.0:
					P = _ch_cabo_nas_maos(P, float(golpe["ang_prev"]))
			golpe["ang_prev"] = float(P["ang"])
			if q >= float(g.get("borrao_q", 2)):
				golpe["fase"] = "chicote"   # borrão da cabeça nos quadros rápidos
			rot = "preparo q%d" % int(q)
		"contato":
			var ramo := String(golpe["ramo"])
			P = _acao_aval(tr[ramo], 0.0, Pg)
			if ramo == "acerto" and cx.size != Vector2.ZERO:
				golpe["ik"] = _acao_ik_j("a_contato", P, cx)
				P = _trilha_gira(P, golpe["ik"])
				tel["ik"] = golpe["ik"]
			rot = "contato " + ramo
		"acerto", "erro":
			var j := float(golpe["j"])
			var lista: Array = tr[fase]["chaves"]
			if j > float(lista[-1][0]):
				golpe = {}
				return
			P = _acao_aval(tr[fase], j, Pg)
			var ns := float(ct.get("solta_q", 3))
			if fase == "acerto" and j < ns and golpe.has("ik"):   # solta a correção do contato
				var e := 1.0 - j / ns
				P = _trilha_gira(P, golpe["ik"], e * e * (3.0 - 2.0 * e))
			rot = "%s +%d" % [fase, int(j)]
			# o MOTOR manda: andou, pulou ou esquivou → a recuperação cede numa mistura curta
			var ix := float(r.call("_ix")) if r.has_method("_ix") else 0.0
			var cede_q := float(g.get("interrupcoes", {}).get("cede_depois_q", 1))
			if j >= cede_q and (not no_chao or float(r.dodge_t) > 0.0 or (ix != 0.0 and absf(vel.x) > 30.0 and signf(vel.x) == signf(ix))):
				if golpe.has("P"):
					golpe["ang_ant"] = float(golpe["P"]["ang"])
				golpe["P"] = P
				_trilha_sai(int(g.get("saida_controle", 5)))
				_ch_saida(Pg)
				tel["fase"] = "cede ao controle +%d" % int(j)
				return
		"saida":
			_ch_saida(Pg)
			return
	golpe["P"] = P
	tel["fase"] = rot
	tel["avanco"] = 0.0
	tel["perto"] = 0.0
	_trilha_monta(P)

## P (relativo à raiz) → juntas. MESMA conta de trilha.py:monta (o teste de igualdade compara as duas).
func _trilha_monta(P: Dictionary) -> void:
	var l_lomb := _c2("lombar", 6.0)
	var pel: Vector2 = root + (P["pel"] as Vector2)
	var bac := float(P["bac"])
	var lado := _lado_junta()
	# a perna apoiada tem de alcançar o pé: a bacia só DESCE (nunca estica a perna além do comprimento)
	var L := _perna_L() - 0.02
	var y0 := pel.y
	for i in 2:
		if _apoiado(pernas[i]):
			var tor := _tornozelo_alvo(pernas[i])
			var hip := pel + Vector2((-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx, 3.0).rotated(bac)
			var dx := absf(tor.x - hip.x)
			if dx < L:
				var y_ok := tor.y - sqrt(L * L - dx * dx) - (hip.y - pel.y)
				if y_ok > pel.y:
					pel.y = y_ok
	m_tr_bacia = maxf(m_tr_bacia, pel.y - y0)
	var cintura := pel + Vector2(0, -6.0).rotated(bac)
	var lomb := float(P["lomb"])
	var pe := float(P["peito"])
	var meio := cintura + Vector2(0, -l_lomb).rotated(lomb)
	var peito := meio + Vector2(0, -(_n("tronco") - l_lomb)).rotated(pe)
	var ombro_f := meio + (P["sf"] as Vector2).rotated(pe)
	var ombro_t := meio + (P["st"] as Vector2).rotated(pe)
	var dir_p := Vector2(sin(pe), -cos(pe))
	J["bacia"] = pel
	J["bac_rot"] = bac
	J["cintura"] = cintura
	J["meio"] = meio
	J["peito"] = peito
	J["incl"] = pe
	J["lomb_a"] = lomb
	J["ombro_f"] = ombro_f
	J["ombro_t"] = ombro_t
	J["pescoco"] = peito + dir_p * 2.0
	J["cabeca_a"] = pe + float(P["cab"])
	J["cabeca"] = (J["pescoco"] as Vector2) + Vector2(0, -_n("pescoco")).rotated(pe + float(P["cab"]))
	var fe: Dictionary = d["ferramenta"]
	var ang := float(P["ang"])
	var dirf := Vector2(cos(ang), sin(ang))
	var piv: Vector2 = root + (P["piv"] as Vector2)
	var piv0 := piv
	var alc := (_n("braco") + _n("antebraco")) * 0.97
	var pmin := _c2("pega_min", 6.0)
	for it in 6:
		for k in 2:
			var sh: Vector2 = ombro_t if k == 0 else ombro_f
			var dd := piv + dirf * float(fe["pega2"] if k == 0 else fe["pega1"]) - sh
			if dd.length() > alc:
				piv -= dd.normalized() * (dd.length() - alc)
			elif dd.length() < pmin:
				piv += dd.normalized() * (pmin - dd.length())
	m_tr_corr = maxf(m_tr_corr, piv.distance_to(piv0))
	J["ferr_piv"] = piv
	J["ferr_dir"] = dirf
	J["pega1"] = piv + dirf * float(fe["pega1"])
	J["pega2"] = piv + dirf * float(fe["pega2"])
	J["ferr_fim"] = piv + dirf * float(fe["comp"])
	var nrm := Vector2(-sin(ang), cos(ang)) * (1.0 if fx >= 0.0 else -1.0)
	J["face"] = (J["ferr_fim"] as Vector2) + nrm * float(fe["cabeca"][1]) * 0.5
	J["ang_plan"] = rad_to_deg(ang)
	var bracos := [[ombro_t, J["pega2"]], [ombro_f, J["pega1"]]]
	for k in 2:
		var res: Array = ik2(bracos[k][0], bracos[k][1], _n("braco"), _n("antebraco"), lado, _n("cotovelo_max"))
		J["sh%d" % k] = bracos[k][0]
		J["cot%d" % k] = res[0]
		J["mao%d" % k] = res[1]
		J["cot_rel%d" % k] = (res[0] as Vector2) - (bracos[k][0] as Vector2)
		m_mao = maxf(m_mao, (res[1] as Vector2).distance_to(bracos[k][1]))
	for i in 2:
		var pp: Dictionary = pernas[i]
		var hip := pel + Vector2((-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx, 3.0).rotated(bac)
		var tor := _tornozelo_alvo(pp)
		var res := ik2(hip, tor, _n("coxa"), _n("canela"), -lado, _n("joelho_max"))
		J["quadril%d" % i] = hip
		J["joelho%d" % i] = res[0]
		J["tornozelo%d" % i] = res[1]
		J["tor_alvo%d" % i] = tor
		var ang_p := _angulo_pe(pp)
		var th := _n("tornozelo_h")
		J["ponta%d" % i] = (res[1] as Vector2) + Vector2(_n("pe_frente") * lado, th).rotated(ang_p)
		J["calc%d" % i] = (res[1] as Vector2) + Vector2(-_n("pe_tras") * lado, th).rotated(ang_p)
	var com := piv + dirf * float(fe["comp"]) * _c2("com_ferr", 0.6)
	J["com_ferr"] = com
	J["cm"] = (pel * 0.3 + peito * 0.28 + (J["cabeca"] as Vector2) * 0.1 + com * (0.12 + _c2("massa_ferr", 0.1) * 0.3) \
		+ (J["joelho0"] as Vector2) * 0.08 + (J["joelho1"] as Vector2) * 0.08) / (0.96 + _c2("massa_ferr", 0.1) * 0.3)
	# borrão do chicote (só a cabeça da marreta, nos quadros rápidos antes do contato)
	var cab := _v(fe["cabeca"])
	var cantos := PackedVector2Array()
	for sx in [-0.5, 0.5]:
		for sy in [-0.5, 0.5]:
			cantos.append((J["ferr_fim"] as Vector2) + dirf * cab.x * sx + dirf.orthogonal() * cab.y * sy)
	# só nos quadros do chicote e no do erro (o do acerto fica nítido: o congelamento mostra a imagem limpa + a estrela);
	# a cauda afina: os cantos do quadro anterior encolhem para o centro da cabeça de então
	var fase_r := String(golpe.get("fase", ""))
	var com_rastro := fase_r == "chicote" or (fase_r == "contato" and String(golpe.get("ramo", "")) == "erro")   # o erro não congela
	if com_rastro and _tr_rastro.size() > 0 and _tr_rastro[0] is PackedVector2Array:
		var ant := PackedVector2Array(_tr_rastro[0])
		var c0 := (ant[0] + ant[1] + ant[2] + ant[3]) * 0.25
		if golpe.get("def", {}).has("descida") and c0.distance_to((cantos[0] + cantos[1] + cantos[2] + cantos[3]) * 0.25) < 15.0:
			com_rastro = false   # C2: borrão só nos quadros rápidos da descida
	if com_rastro and _tr_rastro.size() > 0 and _tr_rastro[0] is PackedVector2Array:
		var ant := PackedVector2Array(_tr_rastro[0])
		var c0 := (ant[0] + ant[1] + ant[2] + ant[3]) * 0.25
		var pts := PackedVector2Array()
		for v in ant:
			pts.append(c0 + (v - c0) * 0.35)
		pts.append_array(cantos)
		J["rastro"] = Geometry2D.convex_hull(pts)
	else:
		J.erase("rastro")
	_tr_rastro = [cantos]
	tel["P"] = P
