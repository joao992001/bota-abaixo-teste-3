# Processo do movimento: por que não melhorou e como vamos trabalhar

2026-12-16. **Status: PROPOSTA**, esperando o usuário. Nada no jogo mudou.

**O que o usuário disse** (depois de ver os quadros do vídeo da animação):
- "não acho que a gente teve uma grande melhora";
- "pouca movimentação, pouca fluidez";
- "os controles não estão muito bem integrados";
- "não é uma coisa orgânica como Brawlhalla ou Street Fighter";
- "antes de sair mudando tudo, a gente tem que entender qual é o processo".

**Ele tem razão.** A prancha `art/out/arena/diagnostico_movimento.png` mostra isso tick a tick, gravada hoje do jogo
com `--arena-demo=anim`.

## 1. O que a prancha mostra
1. **Corrida, desenhos do vídeo:** a parte de cima sobe e desce **inteira**, como uma peça só. Cabeça, marreta e braço
   não giram nem atrasam. Cada desenho fica 2 ticks e o corpo anda em degraus.
2. **Corrida, em partes:** mais suave, mas igual. Só as pernas giram.
3. **3 leves, desenhos do vídeo:** os desenhos são bons, mas **pulam**. A capivara agacha e levanta em 1 tick (t178 →
   t179 → t180). São poses soltas, sem um arco ligando uma à outra.
4. **3º leve, em partes:** liga suave, mas **só a marreta anda**. Pés, quadril e tronco não põem peso.
5. **Parado:** de t206 a t213 são 8 ticks idênticos (nenhum pixel muda). Nada respira nem balança.

## 2. Por que as últimas etapas não mudaram isso
- **J0–J7 mexeram em regras e tempos:** aperto guardado, cancelamentos, corpos que se atravessam, pesado mais curto.
  Isso se sente com o controle na mão, mas **não aparece num vídeo roteirizado sem os botões na tela**. E nenhuma
  dessas etapas mexeu no desenho.
- **A "animação simples" segurou cada desenho 2 ticks.** Ficou mais lenta, não mais viva.
- **O teste em partes:**
  - a pose inteira tem 16 números;
  - cabeça e tronco são uma peça só;
  - cada golpe tem **2 poses** (preparo e golpe), ligadas por uma mola;
  - vários golpes usam a mesma pose genérica do botão.
  Mola entre 2 poses é o "tween" do Flash: suave e sem vida.

## 3. A raiz está no processo (5 causas)
1. **Nunca estudamos o CORPO numa referência boa.** O estudo do Brawlhalla (`analise_referencias_combate.md`) usou um
   boneco de 22 px a 30 quadros por segundo. Deu para medir tempo e efeito; não deu para ver braço, quadril e cabeça.
   Por isso nunca tivemos um alvo para "vida".
2. **Poucas chaves e nenhuma camada.** Os bons conseguem força de dois jeitos:
   - chaves fortes, antecipação e arcos (Skullgirls);
   - poucas chaves com camadas automáticas por cima (Overgrowth).
   Nós temos poucas chaves e nenhuma camada.
3. **Desenho num lugar, regra noutro.** Os golpes foram desenhados para o vídeo (Python) e depois esticados ou
   encolhidos para caber no tempo do jogo (D6: "mesmos desenhos, menos ticks"). Em jogo de luta, o animador desenha
   **para** a contagem de quadros:
   - a antecipação é o preparo;
   - o esticado é o ativo;
   - a sobra de movimento é a volta.
4. **Ajustar demora e o julgamento é sem botões.** Mudar uma pose passa por Python → SVG → PNG → Godot. E julgamos
   movimento por vídeo roteirizado, sem ver qual botão foi apertado.
5. **O esqueleto é pobre.** Cabeça e tronco são uma peça. Não há quadril nem ombro, e orelhas e capacete estão grudados
   na cabeça.

**Prova de dentro de casa:** os robôs antigos (`game/player/robot_visual.gd`) faziam o certo:
- animação por código reagindo a eventos: pouso, pulo duplo, golpe, golpe negado, apanhar, ser lançado;
- virada com pivô;
- antena com mola.

Por isso o usuário achou que eles tinham "menos quadros, mas mais assertivos".

## 4. Como os bons fazem (fontes no fim)
- **Skullgirls** (Mariel Cartwright, GDC 2014, "Fluid and Powerful Animation within Frame Restrictions"):
  - chaves fortes, antecipação, tempo e borrão de movimento (*smear*), com poucos quadros;
  - a contagem de quadros obedece ao jogo.
- **Overgrowth** (David Rosen, GDC 2014, "An Indie Approach to Procedural Animation"): poucas chaves mais técnicas
  automáticas simples dão animação fluida e que responde ao jogador.
- **Jonathan Cooper** (*Game Anim*):
  - motor sem cancelamento obriga o animador a encurtar a ação e perder a antecipação;
  - transição longa esconde a antecipação.
- **God of War:** cancelamento parcial (em janelas) e completo; aperto guardado contra aperto na hora.
- **Brawlhalla:** personagens vetoriais em peças a 60 por segundo (motor Adobe AIR). Não achei o processo interno
  publicado.

## 5. O processo novo: o "ciclo do movimento" (para cada ação)
**0. O caminho é o personagem em PARTES no jogo.** Os quadros do vídeo deixam de ser o desenho do jogo.
- Só com peças o corpo responde ao botão na hora, passa de uma ação para outra sem pulo e tem atraso por membro.
- Desenhar 60 quadros por segundo à mão exige um animador, e IA de imagem está fora.
- O estilo não muda: as peças são recortadas do desenho aprovado.

1. **Referência do corpo.** Com clipes que o usuário manda (§9), fazemos uma folha de estudo de cada ação:
   - chaves e quantos ticks cada uma dura;
   - o que mexe primeiro;
   - o arco da cabeça, da mão e da ponta da ferramenta.
   É só estudo: nada é copiado.
2. **Esqueleto mais rico.** Quadril, tronco, pescoço/cabeça, 2 orelhas, capacete, braço (ombro, cotovelo, mão),
   perna (quadril, joelho, pé) e marreta. As peças novas são recortadas do desenho aprovado
   (`capivara_partes.py`).
3. **Chaves feitas PARA o tempo do golpe.**
   - 4–8 chaves por ação, cada uma presa a uma fase (preparo, ativo, segura, volta), com curva própria.
   - Cada parte chega com atraso de 1–3 ticks: quadril → tronco → braço → marreta.
   - **O usuário aprova as chaves numa prancha**, porque imagem parada é onde ele já avalia bem.
4. **Camadas automáticas, iguais para todos os bichos** (como nos robôs):
   - respiração e piscada;
   - balanço da corrida: tronco sobe 2× por ciclo, cabeça atrasa, braço livre em contra-fase;
   - orelhas, capacete e marreta com mola;
   - inclinação pela velocidade;
   - amasso no pulo e no pouso;
   - pivô na virada;
   - tranco ao apanhar.
   Elas reagem a eventos do jogo (pulo, pouso, golpe, acerto), não só à pose.
5. **Conferência automática em ~1 minuto, gerada pelo jogo:**
   - folha de ticks;
   - traço do arco da cabeça, da mão e da ponta da marreta;
   - medidor de "quantas partes mexem por tick".
   Os critérios do §6 têm que passar.
6. **Entrega:**
   - vídeo lado a lado com a referência, na mesma escala e velocidade, **com os botões aparecendo na tela**;
   - o executável para jogar.

## 6. Critérios de "vivo" (medidos pela conferência do passo 5)
- **Nenhuma parte parada demais:** fora da "segura" de um golpe, nenhuma parte fica parada mais de 4 ticks. Parado
  respira (2–4 px), pisca e mexe a orelha.
- **Arcos:** a cabeça, a mão e a ponta da marreta desenham **curvas**. Nada de reta dura nem zigue-zague.
- **Atraso:** as partes chegam à pose em ticks diferentes.
- **Peso:** o quadril desce e sobe. No golpe, o pé da frente avança ou o quadril gira.
- **Corrida:**
  - o tronco sobe e desce 2× por ciclo;
  - o braço livre vai em contra-fase;
  - a marreta balança com atraso;
  - a cabeça atrasa 1–2 ticks.
- **Controle:** o tick seguinte ao botão já mostra a pose mudando. Cancelar troca de pose na hora, sem esperar.
- **Lado a lado com a referência:** o usuário aprova.

## 7. Uma fatia só: a capivara, nesta ordem
1. parado;
2. corrida (começa, corre, freia, vira);
3. pulo, pulo duplo, queda e pouso;
4. esquiva;
5. 3 leves (Cutucão → Batida → Revés), no chão e no ar;
6. apanhar e voar;
7. Marretada, com finta.

**As 7 ficaram prontas em 2026-12-17** (todas aprovadas em vídeo; ver `docs/decisoes.md`).

Cada ação é 1 entrega: prancha de chaves → "sim" → jogo → vídeo lado a lado. **Até essas 7 ficarem boas, nada de
outro bicho, de tamanduá ou de golpe novo.** Depois, o esqueleto e as camadas servem para todos: cada bicho novo só
precisa das peças e das chaves dele.

## 8. O que paramos de fazer
- julgar movimento por vídeo sem os botões na tela;
- mexer em regra esperando que o desenho melhore;
- usar pose genérica do botão no lugar da pose do golpe;
- esticar ou encolher desenho quando o tempo muda;
- passar para outro bicho antes de a capivara ficar boa.

## 9. O que precisa do usuário
1. **Um "sim" ao caminho:** personagem em partes + este ciclo.
2. **3 a 6 clipes curtos de referência**, a 60 quadros por segundo, com o personagem grande na tela (modo treino com
   zoom, por exemplo). Ações:
   - corrida, freada e virada;
   - pulo duplo;
   - esquiva;
   - 3 golpes leves seguidos;
   - golpe pesado;
   - apanhar.
   Do Brawlhalla, do SF6 ou de outro que ele goste. A rede daqui não baixa vídeos, por isso precisam vir dele. Sem
   clipes, dá para começar com os princípios das fontes, mas o alvo fica menos preciso.

## Fontes
- Mariel Cartwright, GDC 2014:
  - [GDC Vault](https://gdcvault.com/play/1020575/Animation-Bootcamp-Fluid-and-Powerful)
  - [resumo na Siliconera](https://www.siliconera.com/fluid-powerful-animations-skullgirls-achieved/)
  - [blog da Skullgirls: "On Animation in Skullgirls"](https://skullgirls.com/?p=231)
- David Rosen, GDC 2014: [GDC Vault](https://gdcvault.com/play/1020049/Animation-Bootcamp-An-Indie-Approach) ·
  [Game Developer](https://gamedeveloper.com/design/video-an-indie-approach-to-procedural-animation)
- Jonathan Cooper, os 12 princípios em jogos (trecho de *Game Anim*):
  [Game Developer](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games)
- Cancelamentos no God of War:
  [Game Developer, "Combat Canceled"](https://www.gamedeveloper.com/game-platforms/combat-canceled-i-god-of-war-i-action-game-design)
- Transição longa esconde a antecipação:
  [Game Developer, "Growing game animation: transitions & player input"](https://gamedeveloper.com/art/opinion-growing-game-animation---transitions-player-input)
- Brawlhalla (motor Adobe AIR): [Wikipedia](https://en.wikipedia.org/wiki/Brawlhalla)
- Nosso estudo antigo: `docs/revisoes/analise_referencias_combate.md`
- Nossos robôs antigos: `game/player/robot_visual.gd`
