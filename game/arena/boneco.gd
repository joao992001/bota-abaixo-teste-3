class_name ArenaBoneco
extends RefCounted
## BONECO DE TREINO (etapa 5): o que faz cada bicho sem jogador na arena (F3 troca o jeito).
##   parado  · fica parado (saco de pancada)
##   anda    · anda de um lado para o outro
##   pula    · pula a cada segundo (treinar anti-aéreo e golpes no ar)
##   bate    · leve a cada 0,75 s e um pesado de vez em quando (treinar esquiva, choque, armadura)
##   esquiva · esquiva para trás quando você chega perto (treinar perseguição)
##   luta    · vai atrás do jogador mais perto e mistura tudo (leve, pesado, pulo, esquiva, especial)
## Os números de ritmo moram em data/arena_teste/mapa.json → "boneco" (com estes valores de reserva).

const PADRAO := {"anda_ticks": 90, "pula_cada": 60, "bate_cada": 45, "pesado_cada": 4, "perto": 150.0, "luta_perto": 120.0, "luta_pensa_cada": 24, "luta_chances": {"leve": 30, "pesado": 12, "especial": 6, "esquiva": 10}}

static func _n(arena: Node, k: String) -> float:
	return float(arena.mapa.dados.get("boneco", {}).get(k, PADRAO[k])) if "dados" in arena.mapa else float(PADRAO[k])

static func _d(arena: Node, k: String) -> Dictionary:
	return arena.mapa.dados.get("boneco", {}).get(k, PADRAO[k]) if "dados" in arena.mapa else PADRAO[k]

static func _alvo(arena: Node, f: ArenaLutador) -> ArenaLutador:
	var melhor: ArenaLutador = null
	var todos: bool = ArenaDados.exe().get("bonecos_lutam_entre_si", false)   # executável: bonecos brigam entre si também
	for o in arena.lutadores:
		if o == f or (o.dono == "" and not todos):
			continue
		if melhor == null or _dist(o, f, todos) < _dist(melhor, f, todos):
			melhor = o
	return melhor

## Distância até o alvo; no executável, quem está em outro andar conta mais longe (senão ficam travados embaixo do andaime).
static func _dist(o: ArenaLutador, f: ArenaLutador, todos: bool) -> float:
	return absf(o.position.x - f.position.x) + (3.0 * absf(o.position.y - f.position.y) if todos else 0.0)

static func entrada(arena: Node, f: ArenaLutador, modo: String) -> Dictionary:
	var t := f.tick
	match modo:
		"anda":
			var n := int(_n(arena, "anda_ticks"))
			return {"x": 1 if (t / n) % 2 == 0 else -1}
		"pula":
			var n := int(_n(arena, "pula_cada"))
			return {"pulo": t % n == 0, "pulo_seg": t % n < 10}
		"bate":
			var n := int(_n(arena, "bate_cada"))
			var k := t / n
			if t % n != 0:
				return {}
			return {"pesado": true} if k % int(_n(arena, "pesado_cada")) == 0 else {"leve": true}
		"esquiva":
			var a := _alvo(arena, f)
			if a != null and absf(a.position.x - f.position.x) < _n(arena, "perto") and f.esq_cd == 0 and t % 4 == 0:
				var lado := 1 if f.position.x > a.position.x else -1
				return {"esquiva": true, "x": lado}
			return {}
		"luta":
			var a := _alvo(arena, f)
			if a == null:
				return {}
			var dx := a.position.x - f.position.x
			var e := {"x": 0 if absf(dx) < _n(arena, "luta_perto") * 0.6 else (1 if dx > 0 else -1)}
			if f.face * dx < 0.0 and absf(dx) > 30.0:
				e["x"] = 1 if dx > 0 else -1               # vira para o jogador
			var r := (t * 7919 + f.num * 104729) % 97    # sorteio que se repete (sem aleatório de verdade)
			# pensa só de tempos em tempos (luta_pensa_cada ticks), como gente: antes decidia a cada tick e batia sem parar
			var pensa := int(_n(arena, "luta_pensa_cada"))
			var hora := (t + f.num * 7) % pensa == 0
			var ch: Dictionary = _d(arena, "luta_chances")
			if hora and absf(dx) < _n(arena, "luta_perto") and absf(a.position.y - f.position.y) < 80.0:
				var p := r * 100 / 97
				var l := int(ch.get("leve", 30)); var pe := l + int(ch.get("pesado", 12))
				var es := pe + int(ch.get("especial", 6)); var eq := es + int(ch.get("esquiva", 10))
				if p < l:
					e["leve"] = true
				elif p < pe:
					e["pesado"] = true
				elif p < es:
					e["especial"] = true
					e["y"] = [1, 0, -1][r % 3]
				elif p < eq:
					e["esquiva"] = true
					e["x"] = -e["x"] if e["x"] != 0 else (-1 if dx > 0 else 1)
			if hora and a.position.y < f.position.y - 120.0 and r < 40:
				e["pulo"] = true
				e["pulo_seg"] = true
			return e
	return {}
