# Kit da capivara — especiais + SUPER (definição, 2026-12-14)

> **2026-12-17 — a refazer:** o usuário pediu para redefinir a arte, a animação e a coreografia destes especiais como
> nos golpes normais. O plano está em `docs/PASSAGEM_CAPIVARA.md` §0.1. Os números abaixo continuam valendo até ele
> aprovar outros.

**Decidido pelo usuário (2026-12-14):**
- **Botão ESPECIAL + direção = golpes que só aquele bicho tem.**
  - Para a capivara: ▼ baixo = Tchibum, ► lado = "sai girando, deslizando na água", ▲ cima = o jato d'água.
- **O Marretão é o especial da barrinha** (o SUPER).
- **O Ofurô sai,** porque todas as direções já têm golpe.
- **A ENGENHOCA** (o item da caixa, que usava o botão de especial) é da versão anterior: **fica em espera** e decide depois.

Prancha: `art/out/personagens/kit_capivara.png` (`python3 art/src/personagens/especial.py`).
Prancha das 3 propostas de antes: `especial_capivara.png` (`... especial.py propostas`).

Números de partida, em ticks de 1/60 s. Eles vão para `data/golpes.json` só quando o combate puder mudar; até lá,
ficam no vídeo. Nada disto está no jogo.

## 1. Controles

|  | pulo | leve | pesado | esquiva | **ESPECIAL + direção** | **SUPER** (barrinha cheia) |
|---|---|---|---|---|---|---|
| controle | A | X | Y | RB | LB | X+Y |
| teclado P1 | Espaço | F | R | Shift | G | F+R |
| teclado P2 | L | K | I | O | J | K+I |

Sem direção = para a frente (regra da bíblia §1), então sai o Redemoinho.

## 2. Os golpes

| Golpe | Entrada | prep | ativo | volta | dano | arremesso | recarga | papel |
|---|---|---|---|---|---|---|---|---|
| **▼ Tchibum** | especial ▼ | 10 (pula e mergulha) | escondida enquanto segura, até 40, anda 5 px/t; estouro 4 | 20 | 8% | 85° médio-forte (para cima) | 240 (4 s) | chegar de surpresa por baixo |
| **► Redemoinho** | especial ► ou sem direção | 6 | 24, gira deslizando 10 px/t (~4 blocos); batidas no t 0, 8 e 16 | 14 (escorrega) | 2 + 2 + 4% | as 2 primeiras prendem (atordoa 10, arrasta junto); a 3ª lança 30° médio | 150 (2,5 s) | atravessar; voltar ao mapa pelo lado |
| **▲ Gêiser** | especial ▲ | 5 (poça borbulha) | jato 6 (acerta) + sobe 12 a ~18 px/t (~3,5 blocos) | cai livre; pode atacar e esquivar | 6% | 80° médio | 180 (3 s) | subir; voltar ao mapa |
| **★ Marretão** (SUPER) | leve + pesado juntos, barrinha cheia | 24 (incha; o chão mostra a área) | 4: área de 3 blocos à frente | 40 (parada) | 18% | 45° forte | gasta a barrinha toda | área, força bruta; quebra os blocos da área |

**Regras dos especiais (golpes do bicho):**
- Não usam a barrinha. Cada um tem **recarga própria** e um ícone no HUD que fica apagado enquanto recarrega.
- **Tchibum:**
  - Escondida, golpe e pisão de bicho não pegam; o cenário pega (fogo, TNT, buraco).
  - A poça não passa de parede nem sai da borda da plataforma.
  - No ar, desce de cabeça na diagonal até o chão e entra na poça.
- **Redemoinho:**
  - No ar, vai reto para o lado, sem cair durante o giro.
  - Se bater de frente com uma marreta, faz CLANG e o giro acaba (§6 da bíblia).
- **No ar, 1 especial por pulo** (Redemoinho ou Gêiser). Volta ao pousar, como a esquiva aérea.
- Valem as proteções da bíblia §5: no máximo 3 acertos garantidos, e ser lançado devolve a esquiva aérea.

**Regras do SUPER (Marretão):**
- **A barrinha enche:**
  - dando golpe: leve +10%, pesado +20%;
  - acertando especial: +10% por uso;
  - apanhando: +5%.
- Não enche com o tempo e não zera quando o bicho cai.
- Cheia, fica amarela, brilha e toca "plim". Fica embaixo da setinha P1–P4, então todo mundo vê.
- **No preparo do Marretão, levar golpe não para o golpe** (ela leva o dano). Sem isso, gastar a barrinha e perder o
  golpe seria frustrante. A saída de quem está perto é sair da área listrada.
- Por enquanto só no chão.
- A meta é 2 a 4 Marretões por luta para cada jogador; o número certo sai jogando.

## 3. Os outros bichos (só para mostrar o sistema)
Cada bicho terá 3 especiais por direção e 1 SUPER do seu jeito. Ninguém repete a "água" da capivara. Ideias de antes:
- tatu: bola que quica;
- ariranha: a família atravessa a tela;
- tamanduá: a língua puxa um rival;
- lobo-guará: salto gigante.

## 4. Animação no vídeo (2026-12-14)
Vídeo `art/out/personagens/kit_capivara.mp4`: as 4 cenas, cada uma em tempo real, depois em câmera lenta ¼ e de novo
em tempo real. Gerador `art/src/personagens/kit_anim.py`. Ele usa a mesma simulação do piloto (física, acerto,
congelada, preso/lançado) e o desenho C; os números de cima moram em `ESP`/`GOLPE` dentro dele.
- **▼ Tchibum:**
  - pula de cabeça e some na poça, ficando só a cabeça com o capacete;
  - a poça anda 5 px/t; o Cutucão da Rosa passa por cima ("não pega!");
  - solta o botão → coluna d'água, e a vítima sobe junto em cima do jato.
- **► Redemoinho:**
  - o pião vira de costas de uma vez a cada meia volta;
  - rastro creme da marreta e anéis d'água em volta;
  - lâmina d'água no chão;
  - as 2 primeiras batidas prendem e arrastam a Rosa na frente; a 3ª (PLAFT!) lança.
- **▲ Gêiser:**
  - poça borbulha, o jato acerta quem está do lado (XUÁ!) e leva a capivara para o alto;
  - lá em cima ela emenda o Meteoro.
- **★ Marretão:**
  - a marreta incha até 2,4× e a área listrada pisca no chão;
  - o Aríete da Rosa acerta no preparo ("NÃO PARA!") e ela é empurrada para fora do corpo;
  - KABUM!: chão racha, lascas e poeira; a marreta desincha devagar ("pof") e a capivara sua.
- Quem está no especial não é empurrado. O Marretão é uma parede: quem encosta é afastado.
- O estouro do Tchibum levanta a vítima 80 px, para as duas não ficarem uma em cima da outra.
- Antes × depois: não existe "antes". Os 4 golpes são novos.

## 5. Próximo passo
1. ~~O usuário julga o vídeo~~ — aprovado em 2026-12-14.
2. Fazer as fichas com os números acima.
3. Depois de aprovados no vídeo, levá-los a `golpes.json` e rodar as garantias.

## Histórico
- 2026-12-14, proposta 1: barrinha + 3 opções de especial único (A Tchibum, B Ofurô, C Marretão).
- O usuário reorganizou: as opções A e C ficam, B sai, entram o golpe de lado e o Gêiser.
- "Perfeito podemos animar": os 4 golpes animados tick a tick no vídeo (§4).
- 2026-12-14: o usuário aprovou o vídeo ("FICOU MUITO BOM"). Próximo: fichas.
