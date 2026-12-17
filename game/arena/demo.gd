class_name ArenaDemo
extends RefCounted
## Roteiro do vídeo de demonstração da arena (etapa 3): os 4 bichos correm, pulam, sobem no andaime e na viga, descem
## com ▼ e esquivam. Aqui só há botões apertados; o resto é o jogo de verdade (mesmo tick, mesma física, mesmo desenho).
## Gravar: xvfb-run -a godot --path game --resolution 1920x1080 --write-movie saida.avi --fixed-fps 60
##         res://arena/arena.tscn -- --arena-demo        (sem gravar, com posições no terminal: -- --arena-demo-log)

const DUR := 560
## Por jogador: [tick inicial, tick final, botões]. "x"/"y" valem o intervalo todo; "pulo" aperta no 1º tick e segura
## até o fim; "esquiva" aperta no 1º tick; "baixo" aperta ▼ no 1º tick.
const ROTEIRO := [
	[   # P1 capivara: nasce embaixo do andaime da esquerda
		[40, 58, {"pulo": true}], [80, 92, {"x": 1}], [92, 120, {"x": 1, "pulo": true}],
		[170, 171, {"esquiva": true, "x": 1}], [200, 214, {"x": -1}], [240, 241, {"baixo": true}],
		[300, 330, {"x": 1}], [330, 348, {"x": 1, "pulo": true}], [362, 376, {"x": 1, "pulo": true}],
		[420, 421, {"esquiva": true, "x": -1}], [470, 490, {"x": -1}]],
	[   # P2 ariranha: nasce embaixo do andaime da direita (2 pulos no ar = cambalhotas)
		[25, 45, {"x": -1}], [45, 62, {"x": -1, "pulo": true}], [72, 84, {"x": -1, "pulo": true}],
		[96, 108, {"pulo": true}], [150, 151, {"esquiva": true, "x": -1}], [190, 240, {"x": 1}],
		[240, 258, {"pulo": true}], [300, 301, {"baixo": true}], [340, 341, {"esquiva": true, "x": -1}],
		[400, 430, {"x": -1}]],
	[   # P3 tatu-bola: a esquiva dele vira bola e rola
		[50, 51, {"esquiva": true, "x": 1}], [100, 101, {"esquiva": true, "x": -1}], [140, 170, {"x": -1}],
		[170, 188, {"x": -1, "pulo": true}], [230, 250, {"x": 1}], [280, 298, {"pulo": true}],
		[310, 324, {"pulo": true}], [380, 381, {"esquiva": true, "x": 1}], [430, 450, {"x": 1}]],
	[   # P4 tamanduá: sobe no andaime da direita, passa para a viga e desce
		[30, 50, {"x": 1}], [50, 68, {"x": 1, "pulo": true}], [110, 124, {"x": -1}],
		[124, 150, {"x": -1, "pulo": true}], [200, 201, {"esquiva": true, "x": 1}], [250, 251, {"baixo": true}],
		[300, 330, {"x": -1}], [360, 361, {"esquiva": true, "x": 1}], [420, 440, {"x": 1}]],
]

## Demonstração dos golpes (etapa 4): -- --arena-demo=golpes. Quem entra, onde nasce e os botões.
## "leve"/"pesado"/"esquiva"/"baixo" apertam no 1º tick do intervalo; "y" (-1 cima, 1 baixo) vale o intervalo todo.
const GOLPES := {
	"dur": 600,
	"lutadores": [{"bicho": "capivara", "x": -260.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": -150.0, "face": -1, "dano": 30.0},
		{"bicho": "capivara", "x": 172.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": 288.0, "face": -1, "dano": 60.0}],
	"roteiro": [
		[   # P1: Cutucão → Batida → Revés em P2; depois Rasteira → Gancho; depois erra a Marretada
			[30, 31, {"leve": true}], [36, 37, {"leve": true}], [42, 43, {"leve": true}],
			[130, 150, {"x": 1}], [170, 171, {"leve": true, "y": 1}], [176, 177, {"leve": true, "y": -1}],
			[260, 261, {"pesado": true}]],
		[   # P2: apanha; depois pune a Marretada errada de P1 com Cutucão → Batida → Emenda
			[200, 230, {"x": -1}], [290, 291, {"leve": true}], [296, 297, {"leve": true}], [302, 303, {"pesado": true}]],
		[   # P3 × P4: choque leve × leve, depois Roda no ar, depois Pilão
			[40, 41, {"leve": true}], [150, 168, {"pulo": true}], [158, 159, {"leve": true}],
			[330, 348, {"pulo": true}], [345, 346, {"pesado": true}]],
		[	[40, 41, {"leve": true}], [420, 421, {"pesado": true}]],
	],
}

## Demonstração da animação (2026-12-16): -- --arena-demo=anim. Só a capivara, câmera perto: corre, pulo + pulo no ar,
## pousa correndo, para, 3 leves, esquiva para os dois lados, pesado no vazio, pulo + leve no ar, pousa.
const ANIM := {
	"dur": 420,
	"perto": true, "zoom_fixo": 2.6,
	"lutadores": [{"bicho": "capivara", "x": -700.0, "face": 1, "dano": 0.0}],
	"roteiro": [
		[	[20, 60, {"x": 1}], [60, 76, {"x": 1, "pulo": true}], [80, 94, {"x": 1, "pulo": true}], [94, 130, {"x": 1}],
			[175, 176, {"leve": true}], [179, 180, {"leve": true}], [183, 184, {"leve": true}],
			[220, 221, {"esquiva": true, "x": 1}], [250, 251, {"esquiva": true, "x": -1}],
			[280, 281, {"pesado": true}], [340, 352, {"pulo": true}], [356, 357, {"leve": true}]],
	],
}

## Demonstração do parado (2026-12-16, processo do movimento, ação 1): -- --arena-demo=parado. A capivara só fica parada
## (respira, passa o peso, pisca, mexe a orelha).
const PARADO := {
	"dur": 600,
	"perto": true, "zoom_fixo": 3.2,
	"lutadores": [{"bicho": "capivara", "x": 0.0, "face": 1, "dano": 0.0}],
	"roteiro": [[]],
}

## Demonstração da corrida (processo do movimento, ação 2): -- --arena-demo=corrida. Arranca, corre, solta (freia),
## arranca de novo, vira para a esquerda correndo, vira para a direita, solta e para.
const CORRIDA := {
	"dur": 480,
	"perto": true, "zoom_fixo": 2.8,
	"lutadores": [{"bicho": "capivara", "x": -800.0, "face": 1, "dano": 0.0}],
	"roteiro": [
		[	[40, 110, {"x": 1}], [170, 230, {"x": 1}], [230, 330, {"x": -1}], [330, 390, {"x": 1}]],
	],
}

## Demonstração do pulo (processo do movimento, ação 3): -- --arena-demo=pulo. Pulo alto (segura), pulo curto (toque),
## pulo alto + pulo no ar no alto, pulo correndo e pousa correndo.
const PULO := {
	"dur": 470,
	"perto": true, "zoom_fixo": 2.4,
	"lutadores": [{"bicho": "capivara", "x": -820.0, "face": 1, "dano": 0.0}],
	"roteiro": [
		[	[40, 60, {"pulo": true}], [120, 123, {"pulo": true}], [180, 200, {"pulo": true}], [201, 213, {"pulo": true}],
			[280, 410, {"x": 1}], [340, 352, {"pulo": true}]],
	],
}

## Demonstração da esquiva (processo do movimento, ação 4): -- --arena-demo=esquiva. No chão: para a frente, para trás,
## no lugar; no ar: para a frente, para cima, para baixo e para a frente, para trás; correndo e esquivando para a frente.
const ESQUIVA := {
	"dur": 620,
	"perto": true, "zoom_fixo": 2.4,
	"lutadores": [{"bicho": "capivara", "x": -150.0, "face": 1, "dano": 0.0}],
	"roteiro": [
		[	[40, 41, {"esquiva": true, "x": 1}], [100, 101, {"esquiva": true, "x": -1}], [160, 161, {"esquiva": true}],
			[220, 232, {"pulo": true}], [242, 243, {"esquiva": true, "x": 1}],
			[310, 313, {"pulo": true}], [318, 319, {"esquiva": true, "y": -1}],
			[380, 392, {"pulo": true}], [400, 401, {"esquiva": true, "x": 1, "y": 1}],
			[450, 462, {"pulo": true}], [470, 471, {"esquiva": true, "x": -1}],
			[520, 590, {"x": 1}], [548, 549, {"esquiva": true, "x": 1}]],
	],
}

## Demonstração dos 3 leves (processo do movimento, ação 5): -- --arena-demo=leves. Cutucão → Batida → Revés acertando
## o P2, depois virada e golpes no vazio (um Cutucão inteiro e os 3 seguidos), depois a Roda (leve no ar) duas vezes.
const LEVES := {
	"dur": 460,
	"perto": true, "zoom_fixo": 2.4,
	"lutadores": [{"bicho": "capivara", "x": -150.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": -40.0, "face": -1, "dano": 30.0}],
	"roteiro": [
		[	[40, 41, {"leve": true}], [46, 47, {"leve": true}], [52, 53, {"leve": true}],
			[140, 144, {"x": -1}], [160, 161, {"leve": true}],
			[210, 211, {"leve": true}], [216, 217, {"leve": true}], [222, 223, {"leve": true}],
			[300, 312, {"pulo": true}], [312, 313, {"leve": true}],
			[380, 392, {"pulo": true}], [388, 389, {"leve": true}]],
		[],
	],
}

## Demonstração do apanhar (processo do movimento, ação 6): -- --arena-demo=apanha. O P1 (a capivara que grava a folha)
## só apanha; o P2 bate: Cutucão → Batida → Revés, Rasteira, Gancho, Meteoro (do alto) e a Marretada. Ritmo 2×: os
## botões de cada golpe se afastam pelas "ancoras" (como no COMBO).
const APANHA := {
	"ancoras": [40, 150, 215, 326, 420], "dur": 540, "botoes_de": 1,
	"perto": true, "zoom_fixo": 2.0,
	"lutadores": [{"bicho": "capivara", "x": 420.0, "face": 1, "dano": 20.0},
		{"bicho": "capivara", "x": 505.0, "face": -1, "dano": 0.0}],
	"roteiro": [
		[],
		[	[40, 41, {"leve": true}], [46, 47, {"leve": true}], [52, 53, {"leve": true}],
			[110, 133, {"x": -1}], [150, 151, {"leve": true, "y": 1}],
			[215, 216, {"leve": true, "y": -1}],
			[300, 306, {"x": -1}], [300, 314, {"pulo": true}], [326, 327, {"leve": true, "y": 1}],
			[420, 421, {"pesado": true}]],
	],
}

## Demonstração da Marretada com finta (processo do movimento, ação 7): -- --arena-demo=marretada. A Marretada parada
## acerta o P2; ela vira e erra no vazio (a marreta crava e fica presa); depois duas fintas: esquiva no começo do
## preparo (agachada, desenho 4) e no alto (desenho 10). Ritmo 2× (como os leves, 2026-12-17): cada desenho dura 2 ticks.
const MARRETADA := {
	"dur": 470,
	"perto": true, "zoom_fixo": 2.2,
	"lutadores": [{"bicho": "capivara", "x": 420.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": 525.0, "face": -1, "dano": 0.0}],
	"roteiro": [
		[	[40, 41, {"pesado": true}],
			[140, 144, {"x": -1}], [170, 171, {"pesado": true}],
			[290, 291, {"pesado": true}], [299, 300, {"esquiva": true, "x": -1}],
			[380, 381, {"pesado": true}], [401, 402, {"esquiva": true, "x": -1}]],
		[],
	],
}

## Demonstração do Aríete (processo do movimento, ação 10): -- --arena-demo=ariete. Corre e aperta o leve: o Aríete
## acerta o P2 (PUF!); vira, corre e faz o Aríete no vazio (corre quicando, freia, a cabeça passa); de novo para a
## direita. Ritmo 2×: cada desenho dura 2 ticks.
const ARIETE := {
	"dur": 400,
	"perto": true, "zoom_fixo": 2.2,
	"lutadores": [{"bicho": "capivara", "x": 120.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": 470.0, "face": -1, "dano": 30.0}],
	"roteiro": [
		[	[40, 66, {"x": 1}], [66, 67, {"leve": true}],
			[150, 186, {"x": -1}], [186, 187, {"leve": true}],
			[270, 300, {"x": 1}], [300, 301, {"leve": true}]],
		[],
	],
}

## Demonstração do Gancho (processo do movimento, ação 8): -- --arena-demo=gancho. Leve ▲ no chão acerta o P2 (TOC!,
## lançado para cima); vira e faz o Gancho no vazio; depois pula e faz o Gancho no ar. Ritmo 2×.
const GANCHO := {
	"dur": 330,
	"perto": true, "zoom_fixo": 2.2,
	"lutadores": [{"bicho": "capivara", "x": 420.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": 518.0, "face": -1, "dano": 30.0}],
	"roteiro": [
		[	[40, 41, {"leve": true, "y": -1}],
			[130, 134, {"x": -1}], [150, 151, {"leve": true, "y": -1}],
			[230, 242, {"pulo": true}], [233, 234, {"leve": true, "y": -1}]],
		[],
	],
}

## Demonstração da Rasteira (processo do movimento, ação 9): -- --arena-demo=rasteira. Leve ▼ no chão acerta o P2 (ZÁS!,
## levantado); vira e faz a Rasteira no vazio; volta e faz Rasteira → Gancho (▼ leve, ▲ leve). Ritmo 2×.
const RASTEIRA := {
	"dur": 360,
	"perto": true, "zoom_fixo": 2.2,
	"lutadores": [{"bicho": "capivara", "x": 420.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": 512.0, "face": -1, "dano": 30.0}],
	"roteiro": [
		[	[40, 41, {"leve": true, "y": 1}],
			[130, 134, {"x": -1}], [150, 151, {"leve": true, "y": 1}],
			[230, 234, {"x": 1}], [250, 251, {"leve": true, "y": 1}], [261, 262, {"leve": true, "y": -1}]],
		[],
	],
}

## Demonstração do Meteoro (processo do movimento, ação 11): -- --arena-demo=meteoro. Pula por cima do P2 e faz o
## Meteoro (▼ leve no ar): BLAM!, cravado; vira e faz o Meteoro no vazio. Ritmo 2×.
const METEORO := {
	"dur": 300,
	"perto": true, "zoom_fixo": 2.0,
	"lutadores": [{"bicho": "capivara", "x": -150.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": 20.0, "face": -1, "dano": 30.0}],
	"roteiro": [
		[	[40, 46, {"pulo": true}], [40, 52, {"x": 1}], [52, 53, {"leve": true, "y": 1}],
			[150, 154, {"x": -1}], [170, 186, {"pulo": true}], [175, 176, {"leve": true, "y": 1}]],
		[],
	],
}

## Demonstração do Pilão (processo do movimento, ação 12): -- --arena-demo=pilao. Pula, para no ar em cima do P2,
## despenca e crava; depois um Pilão no vazio ao lado dele: a onda sai dos dois lados no pouso.
const PILAO := {
	"dur": 360,
	"perto": true, "zoom_fixo": 2.0,
	"lutadores": [{"bicho": "capivara", "x": -150.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": 20.0, "face": -1, "dano": 30.0}],
	"roteiro": [
		[	[40, 52, {"pulo": true}], [40, 56, {"x": 1}], [56, 57, {"pesado": true}],
			[170, 176, {"x": 1}], [196, 204, {"pulo": true}], [204, 205, {"pesado": true}]],
		[],
	],
}

## Demonstração do KIT da capivara (2026-12-17, o desenho do vídeo kit_capivara.mp4): -- --arena-demo=kit.
## ▼ Tchibum (mergulha, nada por baixo do P2, solta o botão: estoura), ► Redemoinho, ▲ Gêiser e ★ Marretão (SUPER).
const KIT := {
	"dur": 620,
	"perto": true, "zoom_fixo": 2.0,
	"lutadores": [{"bicho": "capivara", "x": -450.0, "face": 1, "dano": 0.0, "barra": 1.0},
		{"bicho": "capivara", "x": -250.0, "face": -1, "dano": 20.0}],
	"roteiro": [
		[	[40, 41, {"especial": true, "y": 1}], [41, 84, {"especial_seg": true}], [84, 85, {"especial_seg": false}],
			[150, 165, {"x": -1}], [180, 183, {"x": 1}], [200, 201, {"especial": true}],
			[270, 288, {"x": 1}], [320, 321, {"especial": true, "y": -1}],
			[440, 441, {"leve": true, "pesado": true}]],
		[],
	],
}

## Especial 1, TCHIBUM (prancha aprovada em 2026-12-17, tchibum_capivara.py): -- --arena-demo=tchibum. 1) mergulha,
## nada até debaixo do P2 e estoura; 2) vai até o P3, Cutucão que acerta e já emenda o Tchibum (a emenda aprovada:
## especial depois de um leve que acertou), quando a recarga de 240 ticks acaba.
## Redemoinho (prancha aprovada 2026-12-17, redemoinho_capivara.py): P1 gira em P2 (TUM, TUM, PLAFT!); depois anda
## até P2, um Cutucão que acerta e o Redemoinho emendado (P3 fica longe, olhando).
const REDEMOINHO := {
	"dur": 470,
	"perto": true, "zoom_fixo": 2.0,
	"lutadores": [{"bicho": "capivara", "x": -420.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": -340.0, "face": -1, "dano": 20.0},
		{"bicho": "capivara", "x": 440.0, "face": -1, "dano": 20.0}],
	"roteiro": [
		[	[40, 41, {"especial": true, "x": 1}], [200, 213, {"x": 1}],
			[300, 301, {"leve": true}], [312, 313, {"especial": true, "x": 1}]],
		[], [],
	],
}

## SUPER, MARRETÃO (prancha aprovada em 2026-12-17, marretao_capivara.py): -- --arena-demo=marretao. P1 com a barrinha
## cheia faz o Marretão; o P3 bate nela no preparo e ela NÃO PARA; o KABUM! pega o P3 e o P2 (os dois na área).
const MARRETAO := {
	"dur": 300,
	"perto": true, "zoom_fixo": 2.0,
	"lutadores": [{"bicho": "capivara", "x": -250.0, "face": 1, "dano": 0.0, "barra": 1.0},
		{"bicho": "capivara", "x": -70.0, "face": -1, "dano": 20.0},
		{"bicho": "capivara", "x": -165.0, "face": -1, "dano": 20.0}],
	"roteiro": [
		[	[40, 41, {"leve": true, "pesado": true}]],
		[],
		[	[50, 51, {"leve": true}]],
	],
}

## Especial 3, GÊISER (prancha aprovada em 2026-12-17, geiser_capivara.py): -- --arena-demo=geiser. 1) o jato acerta o
## P2 ao lado e ela cai livre; 2) anda até o P3, o jato acerta e, no alto, ela emenda o Meteoro (leve ▼).
const GEISER := {
	"dur": 470,
	"perto": true, "zoom_fixo": 2.0,
	"lutadores": [{"bicho": "capivara", "x": -250.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": -190.0, "face": -1, "dano": 20.0},
		{"bicho": "capivara", "x": 140.0, "face": -1, "dano": 20.0}],
	"roteiro": [
		[	[40, 41, {"especial": true, "y": -1}],
			[150, 186, {"x": 1}],
			[300, 301, {"especial": true, "y": -1}], [323, 324, {"leve": true, "y": 1}]],
		[], [],
	],
}

const TCHIBUM := {
	"dur": 470,
	"perto": true, "zoom_fixo": 2.0,
	"lutadores": [{"bicho": "capivara", "x": -450.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": -250.0, "face": -1, "dano": 20.0},
		{"bicho": "capivara", "x": 60.0, "face": -1, "dano": 20.0}],
	"roteiro": [
		[	[40, 41, {"especial": true, "y": 1}], [41, 78, {"especial_seg": true}], [78, 79, {"especial_seg": false}],
			[160, 188, {"x": 1}],
			[300, 301, {"leve": true}], [312, 313, {"especial": true, "y": 1}], [313, 330, {"especial_seg": true}],
			[330, 331, {"especial_seg": false}]],
		[], [],
	],
}

## Coreografia encadeada (aprovada em 2026-12-17): -- --arena-demo=combo. A capivara no meio faz 1 → P no boneco da
## esquerda, vira e faz 1 → 2 → P no da direita; depois volta e faz 1 → 2 → 3 → P no terceiro (à esquerda). Corpo
## inteiro + ritmo 2× (2026-12-17): os botões de cada combo se afastam pelas "ancoras". Só o P1 grava a folha.
const COMBO := {
	"ancoras": [40, 150, 340], "dur": 520,
	"perto": true, "zoom_fixo": 2.4,
	"lutadores": [{"bicho": "capivara", "x": -350.0, "face": -1, "dano": 0.0},
		{"bicho": "capivara", "x": -460.0, "face": 1, "dano": 0.0},
		{"bicho": "capivara", "x": -240.0, "face": -1, "dano": 0.0},
		{"bicho": "capivara", "x": -560.0, "face": 1, "dano": 0.0}],
	"roteiro": [
		[	[40, 41, {"leve": true}], [46, 47, {"pesado": true}],
			[120, 127, {"x": 1}],
			[150, 151, {"leve": true}], [156, 157, {"leve": true}], [162, 163, {"pesado": true}],
			[250, 271, {"x": -1}],
			[340, 341, {"leve": true}], [346, 347, {"leve": true}], [352, 353, {"leve": true}], [364, 365, {"pesado": true}]],
		[], [], [],
	],
}

static func entradas(t: int, cena: Dictionary = {}) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for r in (cena["roteiro"] if not cena.is_empty() else ROTEIRO):
		var e := {}
		for item in r:
			var b: Dictionary = item[2]
			var t0 := _t_ritmo(int(item[0]), b, cena, out.size())
			if t < t0 or t >= t0 + int(item[1]) - int(item[0]):
				continue
			for k in b:
				if k == "pulo":
					e["pulo"] = t == t0
					e["pulo_seg"] = true
				elif k in ["esquiva", "baixo", "leve", "pesado"]:
					if t == t0:
						e[k] = true
						if k == "baixo":
							e["y"] = 1
				else:
					e[k] = b[k]
		out.append(e)
	return out

## Ritmo dos golpes (teste): com a cena marcando "ancoras" (o tick em que cada combo começa), os botões de golpe de um
## combo se afastam K vezes da âncora, para o combo encadear igual com os golpes mais longos. Andar não muda.
static func _t_ritmo(t: int, b: Dictionary, cena: Dictionary, quem: int) -> int:
	var ls: Array = cena.get("lutadores", [])
	var k := ArenaGolpes.ritmo_de(String(ls[quem].get("bicho", "capivara")) if quem < ls.size() else "capivara")
	if absf(k - 1.0) < 0.001 or not (b.has("leve") or b.has("pesado")):
		return t
	var an := -1
	for x in cena.get("ancoras", []):
		if int(x) <= t:
			an = int(x)
	return t if an < 0 else an + int(round(float(t - an) * k))
