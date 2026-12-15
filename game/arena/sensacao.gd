class_name ArenaSensacao
extends RefCounted
## Grupo "sensacao" do autoteste da arena (docs/revisoes/plano_jogabilidade.md §4 J0 e §5).
## Mede em ticks (1/60 s) o que o jogador sente, com os botões entrando pelo jogo (arena.tick), e compara com a META
## do plano. Não confere com o vídeo. Fora da meta NÃO derruba o autoteste (quem derruba é a paridade): aparece como
## "FORA" no relatório. Hoje vários ficam fora: é a linha de base para comparar depois de cada etapa J1–J9.
## Só este grupo: godot --headless --path game --fixed-fps 60 res://arena/arena.tscn -- --arena-teste --grupo=sensacao

const BICHOS := ["capivara", "tatu", "ariranha"]
const SEQ := {"capivara": ["cutucao", "batida", "reves"], "tatu": ["estocada", "tranco"], "ariranha": ["beliscao", "beliscao2", "catraca"]}
const MASHA := 4            # martelar o botão: um aperto a cada 4 ticks (o mesmo ritmo do roteiro dos vídeos)

static var linhas: Array[String] = []
static var na_meta := 0
static var com_meta := 0
static var _arena: Node
static var _todos: Array[ArenaLutador] = []
static var _x0 := 0.0

## ok: true/false (tem meta) ou null (só medida: a meta sai de uma decisão do usuário, ex. a congelada no F6).
static func mede(nome: String, valor: String, meta: String, ok) -> void:
	var tag := "MEDE"
	if ok != null:
		com_meta += 1
		if ok:
			na_meta += 1
		tag = "META" if ok else "FORA"
	linhas.append("%s  %s — %s%s" % [tag, nome, valor, "" if meta == "" else "  (meta %s)" % meta])

static func roda(arena: Node, todos: Array[ArenaLutador]) -> void:
	_arena = arena
	_todos = todos
	var atr: Array[Dictionary] = arena.mapa.atravessaveis
	var vazio: Array[Dictionary] = []
	arena.mapa.atravessaveis = vazio           # chão liso, como nas rotas
	_x0 = (arena.mapa.solidos[0] as Rect2).position.x + 500.0
	_comeco()
	_sequencias()
	_pesado_errado()
	_congelada()
	_atravessa()
	_super()
	_aperto_na_congelada()
	_aperto_na_recarga()
	_pouso()
	_roteiro_200()
	_choques()
	arena.mapa.atravessaveis = atr
	for f in todos:
		f.visible = true

# ---------------------------------------------------------------- montagem
static func _prepara(ids: Array, xs: Array) -> Array[ArenaLutador]:
	var fs: Array[ArenaLutador] = []
	for i in ids.size():
		var f := _todos[i]
		f.configura(String(ids[i]), i, _arena.ctrl)
		f.renasce(Vector2(_x0 + float(xs[i]), -2.0))
		f.face = 1 if i == 0 else -1
		f.protege = 0
		f.barra = 0.0
		f.dono = ""
		f.apertos = 0
		f.perdidos = 0
		f.perdidos_por = {}
		f.perdido_ult = ""
		f.visible = true
		fs.append(f)
	for i in range(ids.size(), _todos.size()):
		_todos[i].visible = false
		_todos[i].position = Vector2(0, 5000)
	_arena.lutadores = fs
	_espera(12)                                # assenta no chão (e o empurrão de hoje acomoda quem está colado)
	ArenaGolpes.t = 0
	ArenaGolpes.eventos = []
	return fs

static func _t(ents: Array) -> void:
	var e: Array[Dictionary] = []
	for x in ents:
		e.append(x)
	_arena.tick(e)

static func _espera(n: int) -> void:
	for i in n:
		var e: Array[Dictionary] = []
		for f in _arena.lutadores:
			e.append({})
		_arena.tick(e)

static func _contato(a: ArenaLutador, b: ArenaLutador) -> float:
	return a.largura_empurrao() + b.largura_empurrao()

static func _livre(f: ArenaLutador) -> bool:
	return f.golpe == "" and f.esp.is_empty() and f.livre() and f.congela == 0 and f.travado == 0 and f.pouso == 0

static func _comecos(num: int) -> Array:
	var out := []
	for ev in ArenaGolpes.eventos:
		if ev[1] == "comeca" and ev[2] == num:
			out.append([int(ev[0]), String(ev[3])])
	return out

# ---------------------------------------------------------------- 1. do botão até o golpe começar / a caixa ligar
static func _comeco() -> void:
	for id in BICHOS:
		for bt in ["leve", "pesado"]:
			var f: ArenaLutador = _prepara([id], [0])[0]
			var t_com := -1
			var t_cx := -1
			for t in 60:
				_t([{bt: true}] if t == 0 else [{}])
				if t_com < 0 and (f.golpe != "" or not f.esp.is_empty()):
					t_com = t + 1
				if t_cx < 0 and (not f.caixas_mundo().is_empty() or not f.esp_hbs.is_empty()):
					t_cx = t + 1
			mede("%s %s: do botão até o golpe começar" % [id, bt], "%d t" % t_com, "≤ 1 t", t_com == 1)
			mede("%s %s: do botão até a caixa ligar" % [id, bt], "%d t" % t_cx, "", null)

# ---------------------------------------------------------------- 2. sequência de leves: acertando e no vazio
static func _sequencias() -> void:
	for id in BICHOS:
		var seq: Array = SEQ[id]
		# acertando: boneco parado colado
		var fs := _prepara([id, id], [0, 100])
		var a := fs[0]
		for t in 120:
			_t([{"leve": t % MASHA == 0}, {}])
		var com := _comecos(0)
		var nomes := []
		for c in com:
			nomes.append(c[1])
		var t_fim := -1
		var ult: String = seq[-1]
		var ini := -1
		for c in com:
			if c[1] == ult:
				ini = c[0]
				break
		if ini >= 0:
			for ev in ArenaGolpes.eventos:
				if ev[1] == "acerta" and ev[2] == 0 and int(ev[0]) >= ini:
					t_fim = int(ev[0]) + 1
					break
		var nome := " → ".join(seq)
		var ok = (t_fim > 0 and t_fim <= 36) if id == "capivara" else null
		mede("%s: %s acertando (martelando a cada %d t)" % [id, nome, MASHA],
			("fecha em %d t" % t_fim) if t_fim > 0 else "não fecha (saiu: %s)" % ", ".join(nomes.slice(0, 5)),
			"≤ 36 t" if id == "capivara" else "", ok)
		# no vazio: sem ninguém na frente
		var f: ArenaLutador = _prepara([id], [0])[0]
		for t in 60:
			_t([{"leve": t % MASHA == 0}])
		com = _comecos(0)
		nomes = []
		var t_seq := -1
		for c in com:
			nomes.append(c[1])
			if nomes.size() == seq.size() and nomes == seq:
				t_seq = c[0] + 1
		mede("%s: %d leves no vazio (martelando)" % [id, seq.size()],
			("sai a sequência, último começa em %d t" % t_seq) if t_seq > 0 else "não sai (saiu: %s)" % ", ".join(nomes.slice(0, 5)),
			"sai em ≤ 36 t", t_seq > 0 and t_seq <= 36)
		f.dano = 0.0

# ---------------------------------------------------------------- 3. pesado no vazio, até poder agir
static func _pesado_errado() -> void:
	var metas := {"capivara": 48, "tatu": 54}
	for id in BICHOS:
		var f: ArenaLutador = _prepara([id], [0])[0]
		var nome := ""
		var t_livre := -1
		for t in 240:
			_t([{"pesado": t == 0}])
			if nome == "" and (f.golpe != "" or not f.esp.is_empty()):
				nome = f.golpe if f.golpe != "" else String(f.esp["golpe"])
			if t > 0 and nome != "" and _livre(f):
				t_livre = t + 1
				break
		var m = metas.get(id)
		mede("%s: %s errado, do botão até poder agir" % [id, nome], "%d t" % t_livre, ("≤ %d t" % m) if m != null else "",
			(t_livre > 0 and t_livre <= int(m)) if m != null else null)

# ---------------------------------------------------------------- 4. congelada (hitstop) do leve e do pesado
static func _congelada() -> void:
	for id in BICHOS:
		var vals := []
		for bt in ["leve", "pesado"]:
			var fs := _prepara([id, id], [0, 100])
			var a := fs[0]
			var cg := -1
			for t in 80:
				var n0 := ArenaGolpes.eventos.size()
				_t([{bt: t == 0}, {}])
				for ev in ArenaGolpes.eventos.slice(n0):
					if ev[1] == "acerta" and ev[2] == 0 and cg < 0:
						cg = a.congela
				if cg >= 0:
					break
			vals.append(str(cg) if cg >= 0 else "não acertou")
		mede("%s: congelada leve / pesado" % id, "%s / %s t" % vals, "escolhida no F6 (J1)", null)

# ---------------------------------------------------------------- 5. andar através de um boneco parado
static func _atravessa() -> void:
	var fs := _prepara(["capivara", "capivara"], [0, 100])
	var a := fs[0]
	var b := fs[1]
	var bx0 := b.position.x
	var t_ok := -1
	for t in 240:
		_t([{"x": 1}, {}])
		if a.position.x - b.position.x >= 48.0:
			t_ok = t + 1
			break
	mede("capivara anda através de um boneco parado (colados)", ("%d t" % t_ok) if t_ok > 0 else "nunca (em 240 t)",
		"≤ 20 t", t_ok > 0 and t_ok <= 20)
	mede("capivara: quanto o boneco parado foi arrastado", "%.0f px" % (b.position.x - bx0), "0 px", absf(b.position.x - bx0) < 1.0)

# ---------------------------------------------------------------- 6. SUPER com 0, 2 e 4 t entre leve e pesado
static func _super() -> void:
	for id in BICHOS:
		var res := []
		var todos_ok := true
		for k in [0, 2, 4]:
			var f: ArenaLutador = _prepara([id], [0])[0]
			f.barra = 1.0
			for t in 40:
				var e := {}
				if t == 0:
					e["leve"] = true
				if t == k:
					e["pesado"] = true
				_t([e])
			var saiu := f.barra < 1.0
			todos_ok = todos_ok and saiu
			res.append("%d t: %s" % [k, "sai" if saiu else "não"])
		mede("%s: SUPER (leve e pesado com 0 / 2 / 4 t de diferença)" % id, " · ".join(res), "sai nos 3", todos_ok)

# ---------------------------------------------------------------- 7. aperto feito no 1º tick de uma congelada
static func _aperto_na_congelada() -> void:
	var res := []
	var todos_ok := true
	for n in [6, 9, 12]:                       # os pesados dos 3 perfis de congelada do plano (atual, média, forte)
		var f: ArenaLutador = _prepara(["capivara"], [0])[0]
		f.congela = n
		var t_com := -1
		for t in 30:
			_t([{"leve": t == 0}])
			if f.golpe != "":
				t_com = t + 1
				break
		var ok: bool = t_com == int(n) + 1
		todos_ok = todos_ok and ok
		res.append("%d t: %s" % [n, ("sai no t%d" % t_com) if t_com > 0 else "perdido"])
	mede("capivara: leve apertado no 1º tick de uma congelada de 6 / 9 / 12 t", " · ".join(res),
		"sai no 1º tick livre", todos_ok)

# ---------------------------------------------------------------- 8. aperto feito 4 t antes de a recarga acabar
static func _aperto_na_recarga() -> void:
	for id in BICHOS:
		var f: ArenaLutador = _prepara([id], [0])[0]
		if f.motor == null or id == "capivara":
			f.cd_pesado = 4
		if f.cd.has("pesado"):
			f.cd["pesado"] = 4
		var t_com := -1
		for t in 30:
			_t([{"pesado": t == 0}])
			if f.golpe != "" or not f.esp.is_empty():
				t_com = t + 1
				break
		mede("%s: pesado apertado 4 t antes de a recarga acabar" % id, ("sai no t%d" % t_com) if t_com > 0 else "perdido (\"recarregando\" gasta o aperto)",
			"sai quando a recarga acaba", t_com > 0 and t_com <= 8)

# ---------------------------------------------------------------- 9. trava no pouso de um pulo comum
static func _pouso() -> void:
	for id in BICHOS:
		var f: ArenaLutador = _prepara([id], [0])[0]
		var trava := 0
		var subiu := false
		for t in 120:
			_t([{"pulo": t == 0, "pulo_seg": t < 6}])
			if not f.no_chao:
				subiu = true
			if subiu and f.no_chao:
				trava = maxi(trava, f.pouso)
				if f.pouso == 0:
					break
		mede("%s: trava ao pousar de um pulo comum" % id, "%d t" % trava, "0–1 t", trava <= 1)

# ---------------------------------------------------------------- 10. 200 apertos de roteiro: quantos se perdem
static func _roteiro_200() -> void:
	for id in BICHOS:
		var fs := _prepara([id, id], [0, 220])
		var a := fs[0]
		var b := fs[1]
		var rnd := RandomNumberGenerator.new()
		rnd.seed = 2026
		var prox := 0
		var feitos := 0
		var seg := 0
		var t := 0
		while (feitos < 200 or t < prox + 30) and t < 20000:
			var e := {}
			var dx := b.position.x - a.position.x
			e["x"] = 0 if absf(dx) < 110.0 else (1 if dx > 0 else -1)
			if feitos < 200 and t == prox:
				var r := rnd.randi_range(0, 99)
				var dir: int = [0, 0, -1, 1][rnd.randi_range(0, 3)]
				if r < 45:
					e["leve"] = true
					e["y"] = dir
				elif r < 60:
					e["pesado"] = true
				elif r < 75:
					e["pulo"] = true
					seg = 8
				elif r < 85:
					e["esquiva"] = true
				else:
					e["especial"] = true
					e["y"] = dir
				feitos += 1
				prox = t + rnd.randi_range(4, 14)
			if seg > 0:
				e["pulo_seg"] = true
				seg -= 1
			_t([e, {}])
			t += 1
		var por: Array[String] = []
		for k in ["ocupado", "recarga", "regra", "gasto sem ação"]:
			por.append("%s %d" % [k, int(a.perdidos_por.get(k, 0))])
		mede("%s: apertos perdidos em 200 apertos de roteiro (contra boneco parado)" % id,
			"%d de %d (por quê: %s)" % [a.perdidos, a.apertos, " · ".join(por)], "0", a.perdidos == 0)

# ---------------------------------------------------------------- 11. choques por minuto (boneco "luta" × boneco "luta")
static func _choques() -> void:
	for id in BICHOS:
		var fs := _prepara([id, id], [0, 260])
		for f in fs:
			f.dono = "teste"                   # o boneco "luta" procura quem tem dono
		var ll := 0
		var todos_c := 0
		var acertos := 0
		for t in 3600:
			ArenaGolpes.registro.clear()
			var e: Array[Dictionary] = []
			for f in fs:
				e.append(ArenaBoneco.entrada(_arena, f, "luta"))
			var n0 := ArenaGolpes.eventos.size()
			_arena.tick(e)
			for ev in ArenaGolpes.eventos.slice(n0):
				if ev[1] == "acerta":
					acertos += 1
			for l in ArenaGolpes.registro:
				if l.contains("CHOQUE") or l.contains("choque "):
					todos_c += 1
				if l.contains("CHOQUE leve×leve"):
					ll += 1
		for f in fs:
			f.dono = ""
		mede("%s: choques leve × leve em 1 minuto (boneco luta × boneco luta)" % id, "%d (todos os choques: %d; acertos: %d)" % [ll, todos_c, acertos],
			"≤ 1", ll <= 1)
