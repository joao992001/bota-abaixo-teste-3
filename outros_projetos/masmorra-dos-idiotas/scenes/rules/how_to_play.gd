## Como jogar (resumo das regras oficiais + o que ainda é hipótese).
extends Control

const Style := preload("res://ui/style.gd")

const TEXT := """[font_size=30][color=#f0d27a]Objetivo[/color][/font_size]
Terminar as [b]4 rodadas[/b] com a maior pontuação líquida: soma dos Tesouros − Dívidas. Os valores dos Tesouros são secretos; a quantidade de cartas é pública. Ninguém é eliminado.

[font_size=30][color=#f0d27a]Uma aventura[/color][/font_size]
Cada jogador é aventureiro uma vez por rodada.
1. [b]Missão[/b]: revelada com os atributos aceitos, o ganho, a perda e a Dívida.
2. [b]Declaração[/b]: o aventureiro escolhe UM dos atributos aceitos.
3. [b]Comprometimento[/b]: coloca uma carta virada para baixo. [color=#f0a080]Pode mentir![/color]
4. [b]Truque antecipado[/b] (opcional): um Truque virado para baixo.
5. [b]Destino[/b]: entre os adversários, sorteiam-se 1 Sabotador, 1 Contestador e Reservas.
6. [b]Intervenções[/b]: o Sabotador pode jogar uma Complicação (aberta); o Contestador pode contestar apostando um Tesouro. Quem recusa passa a chance ao próximo Reserva.
7. [b]Truque tardio[/b] (se não usou antes): um Truque aberto.
8. [b]Resolução[/b]: TRUQUE, depois COMPLICAÇÃO, depois CONTESTAÇÃO.

[font_size=30][color=#f0d27a]Contestação[/color][/font_size]
• Sem Contestação: sucesso, e a carta continua oculta (blefe aceito!).
• Contestação e a carta comprova o atributo: sucesso; o Contestador perde a aposta.
• Contestação e é blefe: fracasso; o Contestador recupera a aposta e ganha +1 Tesouro.
Truques e Complicações nunca comprovam atributos.

[font_size=30][color=#f0d27a]Sucesso e fracasso[/color][/font_size]
Sucesso: compre os Tesouros da Missão (podem ser reduzidos a zero). Fracasso: perca os Tesouros indicados; sem Tesouros, receba a Dívida da Missão. Ao fim da aventura todos repõem a mão até 5 cartas.

[font_size=30][color=#f0d27a]Atributos[/color][/font_size]
Arma, Defesa, Força, Agilidade, Magia, Ferramenta, Intimidação, Coragem. Cada Recurso tem exatamente um; Recursos do mesmo atributo são equivalentes.

[font_size=30][color=#c46a1e]Hipóteses em teste (configuráveis)[/color][/font_size]
• Recurso contestado é descartado (qualquer resultado).
• Com Tesouros insuficientes, perde só os que tem.
• O dono escolhe os Tesouros que perde.
• Tesouros devolvidos são reembaralhados.
• Cada Reserva assume no máximo um papel por aventura.
• O Destino é sorteado após o comprometimento.
• Fiscalização Surpresa (C12) vê a carta na Resolução: só influencia decisões futuras.
• Desempate: pontuação, depois quantidade de Tesouros, depois vitória compartilhada.
"""


func setup(_p: Dictionary) -> void:
	var v := Style.vbox(10)
	v.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(v)
	var top := Style.hbox()
	top.add_child(Style.button("‹ Voltar", func(): App.goto("menu"), 24, 64))
	var t := Style.title("Como jogar", 36)
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(t)
	v.add_child(top)
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.size_flags_vertical = Control.SIZE_EXPAND_FILL
	rt.text = TEXT
	v.add_child(rt)
