# Especial da capivara — PROPOSTA (2026-12-14)

Pedido do usuário: cada bicho tem uma **barrinha que enche durante a luta**; cheia, solta um golpe que **só aquele bicho
tem**. Ele é usado várias vezes por luta, como o Super do Brawl Stars. Cada bicho tem um tipo diferente de interação.

Prancha: `art/out/personagens/especial_capivara.png` (gerador `art/src/personagens/especial.py`, design C).
É só proposta: nada vai para o jogo nem para `data/golpes.json` antes da escolha. Os números abaixo são de partida.

## 1. A barrinha (igual para todos os bichos)
- **Como enche:** dando golpe (leve +10%, pesado +20%) e um pouco apanhando (+5%). Assim quem está perdendo também
  chega lá. Não enche sozinha com o tempo.
- **Meta:** 2 a 4 especiais por luta para cada jogador. O número exato sai jogando, no Laboratório.
- **Cheia:** fica amarela, brilha e toca um "plim". Fica embaixo da setinha P1–P4, então todo mundo vê quem tem
  especial pronto (caos legível).
- **Botão:** leve + pesado juntos (X+Y no controle, F+R no teclado). Não precisa de botão novo e não mexe na
  ENGENHOCA, que continua no botão de especial.
  - Alternativa: um botão novo no ombro (RB). Ponto contra: o teclado dividido fica com uma tecla a mais.
- **Quando zera:** não zera quando o bicho cai; usar o especial esvazia tudo.
- **Nome que o jogador vê:** a decidir. "Especial" já é o nome do botão da engenhoca; sugestão: SUPER.

## 2. Três opções para a capivara (escolher 1)

| | Tipo | O que faz | Como escapar |
|---|---|---|---|
| **A · TCHIBUM!** (mergulho) — **recomendo** | surpresa / chegar perto | Pula de cabeça numa poça que aparece no chão e nada escondida até 40 t. Fica de fora só olho, orelha e capacete, como capivara de verdade. Nenhum golpe pega nesse tempo. Ao soltar o botão, estoura para cima com a marreta e joga quem está em cima para o alto. No ar, mergulha na diagonal até o chão. | A poça tem a cor do jogador: é só pular fora. Depois do estouro, 20 t parada. Perigo do cenário pega. |
| **B · OFURÔ** (calmaria) | defesa / contra-ataque | Senta numa tina de água quente, com laranjinha na cabeça, e fica parada até 50 t. Quem bater na tina quica longe (BOING!) e fica preso. Enquanto isso, desamassa −8%. | Não bater: esperar. A tina não protege de cenário nem de engenhoca. |
| **C · MARRETÃO** (marreta gigante) | área / força bruta | A cabeça da marreta incha 2,4× por 24 t, e o chão mostra com listras onde vai cair. Uma pancada enorme na frente: lança longe e quebra blocos. | Sair da área listrada. Quem errar fica 40 t parada, e quem desviou pune. |

**Por que a A:**
- Dá à capivara o que ela não tem: chegar de surpresa. Hoje ela é pesada e de perto.
- É o jeito do bicho: a capivara nada com só os olhos e o nariz de fora.
- O contrajogo é visível.
- Não repete nenhum golpe que já existe.

**Por que não as outras:**
- B tem muito a cara da capivara, mas contra-ataque com 4 jogadores vira "todo mundo ignora a capivara por 1 s".
- C parece "um golpe maior", e o Terremoto (fase 2 da bíblia) já ocupa a área no chão.

## 3. Cada bicho, um tipo diferente (só ideias, para mostrar o sistema)
- tatu (britadeira): vira bola e quica pelo mapa;
- ariranha (chave): chama a família, e 2 ariranhas pequenas atravessam a tela;
- tamanduá (pá): a língua puxa um rival para perto (agarrão);
- lobo-guará (picareta): salto gigante e cai cravando.

Se a capivara ficar com o mergulho, nenhum outro bicho mergulha. Cada um se decide quando chegar a vez dele.

## 4. Depois da escolha (plano, sem começar)
1. Pôr o especial escolhido no animatic com tempos por tick, em `golpes.json`, quando o combate puder mudar.
2. Fazer um vídeo antes × depois numa cena do piloto.
3. Rodar as garantias de combo.
4. Só então levar para o jogo, junto com a fatia vertical (E2), com a OK do usuário.
