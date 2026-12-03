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
var ms_n := 0
var _dbg := OS.get_environment("RIG_DEBUG") != ""

func setup(robo: CharacterBody2D, id: String) -> void:
	r = robo
	modelo = id
	d = Data.read_json("data/rigs/%s.json" % id)   # lido UMA vez, ao montar (nunca no meio da partida)
	P = d["passo"]
	C = d["corpo"]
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
	var ms := float(Time.get_ticks_usec() - u0) / 1000.0
	ms_soma += ms
	ms_max = maxf(ms_max, ms)
	ms_n += 1
	queue_redraw()
	Perf.add("rig_novo", _pf)

func _atualiza(dt: float) -> void:
	t += dt
	root = r.global_position
	no_chao_ant = no_chao
	no_chao = r.is_on_floor()
	plat_v = r.get_platform_velocity() if no_chao else Vector2.ZERO
	if not _ok or root.distance_to(prev_root) > 120.0:   # começo ou teletransporte (renascer): monta parado
		prev_root = root
		vel = Vector2.ZERO
		acc = Vector2.ZERO
		no_chao_ant = no_chao
		fx = float(r.facing)
		ch["fx"] = [fx, 0.0]
		_inicia_pes()
		_ok = true
	var v_nova := (root - prev_root) / dt - plat_v
	acc = acc.lerp((v_nova - vel) / dt, 0.5)
	vel = v_nova
	prev_root = root
	if no_chao and not no_chao_ant:
		land_vy = maxf(float(r.land_v), 0.0)
	fx = clampf(_mola("fx", float(r.facing), 8.0, 0.95, dt), -1.0, 1.0)
	var nk := clampf(absf(vel.x) / vmax, 0.0, 1.0)
	dur = lerpf(_p("dur_max"), _p("dur_min"), nk)
	beta = lerpf(_p("apoio_lento"), _p("apoio_corrida"), nk)
	meio = clampf(absf(vel.x) * dur * beta / (1.0 - beta) * 0.5, _p("limiar_parado"), _p("passada") * 0.5)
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
	return pel + Vector2((-1.0 if i == 0 else 1.0) * _n("quadril_dx") * fx, 3.0)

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

## Destino do passo: onde o QUADRIL vai estar quando o pé tocar, mais meia passada à frente (no sentido do movimento).
## Sem chão válido (parede, degrau alto, buraco), recua para baixo do corpo.
func _destino(pp: Dictionary, resta: float) -> Vector2:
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
		_impulso("comp", 0.5 + absf(vel.x) * 0.004)   # CONTATO: o peso cai na perna (compressão breve)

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
		var alvo := Vector2(frente * lerpf(4.0, 9.0, sobe) - vel.x * 0.008, (L + _n("tornozelo_h")) * encolhe)
		alvo.y = lerpf(alvo.y, (L + _n("tornozelo_h")) * 0.97, desce)
		alvo.y += clampf(-vel.y * 0.008, 0.0, 6.0)   # na arrancada os pés "ficam" um pouco (inércia), sem esticar além do alcance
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
		if _apoiado(pp) and not virando:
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
		"ms_medio": snappedf(ms_soma / maxf(ms_n, 1.0), 0.001), "ms_max": snappedf(ms_max, 0.001)}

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
	draw_set_transform(-global_position)   # coordenadas do MUNDO (as âncoras são do mundo)
	var s := 1.0 if modelo == "marretao" else 0.8
	_perna(0, C_TRAS, s)
	_caps(J["ombro_t"], J["cot0"], 8.5 * s, C_TRAS)
	_caps(J["cot0"], J["mao0"], 7.5 * s, C_TRAS)
	var cin: Vector2 = J["cintura"]
	var pei: Vector2 = J["peito"]
	_caps(J["bacia"], cin, _n("cintura_w") * 0.75, C_TRONCO.darkened(0.14))
	_caps(cin, pei, _n("peito_w") * 0.8, C_TRONCO)
	var ca: float = J["cabeca_a"]
	var cs := _v(d["cabeca"])
	var cab: Vector2 = J["cabeca"]
	draw_set_transform(cab - global_position, ca, Vector2(maxf(absf(fx), 0.25), 1.0))   # cabeça "gira" no papel
	draw_rect(Rect2(-cs.x * 0.5, -cs.y, cs.x, cs.y), C_FRENTE.lightened(0.2))
	var lado := 1.0 if fx >= 0.0 else -1.0
	draw_rect(Rect2((cs.x * 0.05 if lado > 0.0 else -cs.x * 0.5), -cs.y * 0.72, cs.x * 0.45, cs.y * 0.28), Color("#262b35"))   # viseira: para onde olha
	draw_set_transform(-global_position)
	_perna(1, C_FRENTE, s)
	_ferramenta()
	_caps(J["ombro_f"], J["cot1"], 8.5 * s, C_FRENTE)
	_caps(J["cot1"], J["mao1"], 7.5 * s, C_FRENTE)
	for k in ["ombro_t", "cot0", "ombro_f", "cot1"]:
		draw_circle(J[k], 2.6, C_JUNTA)
	draw_circle(J["mao0"], 4.0, C_JUNTA)
	draw_circle(J["mao1"], 4.0, C_JUNTA)
	if debug:
		_depuracao()
	draw_set_transform(Vector2.ZERO)
	Perf.add("rig_novo", _pf)

func _perna(i: int, c: Color, s: float) -> void:
	var hip: Vector2 = J["quadril%d" % i]
	var jo: Vector2 = J["joelho%d" % i]
	var to: Vector2 = J["tornozelo%d" % i]
	_caps(hip, jo, 10.5 * s, c)
	_caps(jo, to, 9.0 * s, c)
	draw_circle(hip, 2.8, C_JUNTA)
	draw_circle(jo, 2.8, C_JUNTA)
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
		draw_set_transform(fim - global_position, dirf.angle(), Vector2(1.0, maxf(absf(fx), 0.3)))
		draw_rect(Rect2(-cab.x * 0.5, -cab.y * 0.5, cab.x, cab.y), Color("#9aa1ac"))
		draw_rect(Rect2(-cab.x * 0.5, -cab.y * 0.5, cab.x * 0.28, cab.y), Color("#767d89"))
		draw_set_transform(-global_position)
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
func _depuracao() -> void:
	var osso := Color(1, 1, 1, 0.95)
	var L := _perna_L()
	for i in 2:
		var hip: Vector2 = J["quadril%d" % i]
		draw_line(hip, J["joelho%d" % i], osso, 1.0)
		draw_line(J["joelho%d" % i], J["tornozelo%d" % i], osso, 1.0)
		draw_arc(hip, L, 0, TAU, 40, Color(1, 1, 1, 0.16), 1.0)   # alcance da perna
		var pp: Dictionary = pernas[i]
		var st := int(pp["st"])
		var cor: Color = COR_EST[st]
		var alvo: Vector2 = J["tor_alvo%d" % i]
		draw_arc(alvo, 2.5, 0, TAU, 10, Color("#ff2d95"), 1.2)   # alvo do IK do tornozelo
		if _apoiado(pp):
			var an := _pos_ancora(pp)
			draw_line(an, an + Vector2(0, 7), cor, 2.0)
			draw_circle(an + Vector2(0, 7), 2.6, cor)
			if pp["obj"] != null:
				draw_rect(Rect2(an + Vector2(-5, 10), Vector2(10, 2.5)), Color("#9b59b6"))
		elif st == PASSO:
			var de: Vector2 = pp["de"]
			var pa: Vector2 = pp["para"]
			var ant := de
			for k in range(1, 11):
				var u := k / 10.0
				var sx := u * u * (3.0 - 2.0 * u)
				var p := Vector2(lerpf(de.x, pa.x, sx), lerpf(de.y, pa.y, u) - float(pp["alt"]) * sin(PI * pow(u, 0.8)))
				if k % 2 == 1:
					draw_line(ant, p, cor, 1.2)
				ant = p
			draw_line(pa + Vector2(-3, -3), pa + Vector2(3, 3), Color("#ff2d95"), 1.5)
			draw_line(pa + Vector2(-3, 3), pa + Vector2(3, -3), Color("#ff2d95"), 1.5)
		draw_string(ThemeDB.fallback_font, (pp["pe"] as Vector2) + Vector2(-9, 19), NOME_EST[st].substr(0, 3).to_upper(), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, cor)
	for k in ["quadril0", "joelho0", "tornozelo0", "quadril1", "joelho1", "tornozelo1", "ombro_t", "cot0", "ombro_f", "cot1"]:
		draw_circle(J[k], 1.6, Color("#ffe14d"))
	for k in 2:   # alvos do IK das mãos (pegas da ferramenta)
		var pg: Vector2 = J["pega%d" % (k + 1)]
		draw_arc(pg, 3.0, 0, TAU, 10, Color("#ff2d95"), 1.2)
		draw_arc(J["ombro_t" if k == 0 else "ombro_f"], _n("braco") + _n("antebraco"), 0, TAU, 32, Color(1, 1, 1, 0.08), 1.0)
	draw_line(J["bacia"], J["cintura"], osso, 1.0)
	draw_line(J["cintura"], J["peito"], osso, 1.0)
	draw_line(J["peito"], J["cabeca"], osso, 1.0)
	# centro de massa (amarelo) com a projeção no chão, e base de apoio (faixa verde entre os pés apoiados)
	var cm: Vector2 = J["cm"]
	draw_circle(cm, 3.2, Color("#f1c40f"))
	draw_line(cm, Vector2(cm.x, root.y), Color(0.95, 0.77, 0.06, 0.45), 1.0)
	var xs := []
	for i in 2:
		if _apoiado(pernas[i]):
			xs.append((J["ponta%d" % i] as Vector2).x)
			xs.append((J["calc%d" % i] as Vector2).x)
	if xs.size() > 0:
		draw_line(Vector2(xs.min(), root.y + 3.0), Vector2(xs.max(), root.y + 3.0), Color(0.18, 0.8, 0.44, 0.8), 2.5)
	draw_line(root + Vector2(-4, 0), root + Vector2(4, 0), Color("#e74c3c"), 1.5)   # raiz da física (pés do robô)
	draw_line(root + Vector2(0, -4), root + Vector2(0, 4), Color("#e74c3c"), 1.5)
