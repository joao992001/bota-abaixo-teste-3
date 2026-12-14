class_name ArenaImpacto
extends RefCounted
## Os canais do acerto na ARENA DE TESTE (docs/revisoes/plano_jogabilidade.md J1): som, vibração, tremor de tela e
## coice da câmera. Só somam: nada aqui muda a simulação (posições, %, ticks). Números em data/controller.json →
## impacto (sons = ids do pack aprovado, Audio.APROVADO). Tudo anda por tick (a câmera lenta F2 deixa mais lento).
## Quem apanha treme e o clarão ficam no desenho do lutador (lutador.gd: _anima); o rastro em efeitos.gd.

var cont := {"som": 0, "vibra": 0, "tremor": 0, "coice": 0}     # quantas vezes cada canal disparou (autoteste)
var tremor := 0.0           # px de tela, decai a cada tick
var coice := Vector2.ZERO   # px de tela, some em coice_ticks
var _coice_t := 0
var _coice_v := Vector2.ZERO
var _tick := 0
var tremor_ligado := true   # OPÇÕES › tremor da tela (user://opcoes.cfg, o mesmo do jogo)

func _init() -> void:
	var cf := ConfigFile.new()
	if cf.load("user://opcoes.cfg") == OK:
		tremor_ligado = bool(cf.get_value("opcoes", "tremor", true))

static func n() -> Dictionary:
	return Data.ctrl.get("impacto", {})

## Toca o som do evento (id em impacto.sons; vazio = mudo) no tom do jogador.
func som(evento: String, num := 0) -> void:
	var id := String(n().get("sons", {}).get(evento, ""))
	if id == "":
		return
	var tons: Array = n().get("tom_jogador", [1.0])
	cont["som"] += 1
	Audio.play(id, float(tons[num % tons.size()]))

## Vibra o controle de quem está no lutador (só controle de verdade; respeita OPÇÕES › vibração).
func vibra(f: ArenaLutador, tipo: String) -> void:
	var v: Array = n().get("vibra", {}).get(tipo, [])
	if v.size() < 3:
		return
	cont["vibra"] += 1
	if PlayerInput.vibration and f.dono.begins_with("joy"):
		Input.start_joy_vibration(int(f.dono.substr(3)), clampf(float(v[0]), 0.0, 1.0), clampf(float(v[1]), 0.0, 1.0), float(v[2]))

## Um acerto: som (leve/pesado), vibração dos dois, tremor pelo dano; o pesado ainda dá o coice na direção do golpe.
func acerto(a: ArenaLutador, b: ArenaLutador, dano: float, pesado: bool) -> void:
	som("acerto_pesado" if pesado else "acerto_leve", a.num)
	vibra(a, "pesado" if pesado else "bate")
	vibra(b, "pesado" if pesado else "apanha")
	var t := minf(dano * float(n().get("tremor_por_dano", 0.5)), float(n().get("tremor_max", 9.0)))
	if pesado:
		t = maxf(t, float(n().get("tremor_pesado_min", 5.0)))
		_coice_v = Vector2(float(a.face), 0.0) * float(n().get("coice_px", 6.0))
		_coice_t = int(n().get("coice_ticks", 9))
		cont["coice"] += 1
	if t > 0.0:
		tremor = maxf(tremor, t)
		cont["tremor"] += 1

## Choque de marretas: o "clang" (leve ou pesado) e o tremor do pesado × pesado (bíblia §6: "tela treme").
func choque(pesado: bool) -> void:
	som("choque_pesado" if pesado else "choque_leve")
	if pesado:
		tremor = maxf(tremor, float(n().get("tremor_pesado_min", 5.0)))
		cont["tremor"] += 1

## Um tick: o tremor decai e o coice volta ao centro.
func passo() -> void:
	_tick += 1
	tremor = move_toward(tremor, 0.0, float(n().get("tremor_decai_px", 0.7)))
	if _coice_t > 0:
		_coice_t -= 1
		var tot := maxf(1.0, float(n().get("coice_ticks", 9)))
		coice = _coice_v * (float(_coice_t) / tot)
	else:
		coice = Vector2.ZERO

## Deslocamento da câmera em px de tela (seno, como o jogo antigo: ruído a cada quadro parecia travamento).
func deslocamento() -> Vector2:
	if not tremor_ligado:
		return Vector2.ZERO
	return Vector2(sin(_tick * 1.7), cos(_tick * 1.43)) * tremor + coice
