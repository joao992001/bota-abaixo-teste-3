# C3 · Combate novo no jogo, em greybox, no Laboratório (2026-12-14)

Etapa C3 do `protocolo_combate.md`, a partir da C2 aprovada (`coreografia_c2.md`). **Proposta: você joga e calibramos.**

## Como jogar
Menu ▸ **LABORATÓRIO**. Ele já abre com o combate novo. O **START** abre o painel:

| Linha do painel | O que faz |
|---|---|
| COMBATE | novo ↔ antigo (comparar) |
| HITBOX | corpo em azul, marreta em vermelho, barra da fase sobre a cabeça |
| REVER ÚLTIMOS 4 s | ◄ ► anda um tick · segurar corre · PULAR sai |
| CÂMERA LENTA ½ / ¼ | pula ticks inteiros, então cada tick continua igual ao jogo |
| MEDIDORES (ou VOLTAR) | frame data do último golpe (prep · ativo · segura · volta, acertou ou não) |
| BONECO FAZ | parado, anda, pula, golpe rápido, marretada, esquiva |

**Os golpes:**
- **No chão:**
  - GOLPE → Cutucão;
  - GOLPE de novo, se acertou → Batida, e depois Revés;
  - PESADA depois da Batida → Emenda;
  - ▼ + GOLPE → Rasteira; ▲ + GOLPE → Gancho;
  - GOLPE correndo → Ariete;
  - PESADA → Marretada; ESQUIVA no preparo dela → Finta.
- **No ar:** GOLPE → Roda; ▼ + GOLPE → Meteoro; PESADA → Pilão.

O contador **COMBO n · +X%** aparece sobre a luta.

## O que foi feito
| Peça | Arquivo |
|---|---|
| Regras por tick: fases, encadear, passo, choque, proteções, boia, quique, Pilão e onda | `player/robot.gd` (estado `golpe`/`gt`) + `modes/combate.gd` (resolve os acertos no fim do tick) |
| Poses e hitboxes por tick, exportadas da coreografia da C2 | `data/golpes_quadros.json` ← `python3 art/src/personagens/coreografia.py dados` |
| Boneco greybox (o mesmo do animatic), com rastro e silhueta de dano | `player/boneco.gd` |
| Laboratório: hitbox, rever, câmera lenta, combo, frame data | `ui/laboratorio.gd` |
| Marreta no cenário, a mesma do golpe antigo | `demolicao.gd` → `attack_struct` |
| Bots encadeiam quando o golpe acerta | `modes/bots.gd` |
| Vídeo | `art/out/personagens/combate_c3.mp4` ← `godot --path game -- --c3=DIR` + ffmpeg |

**As rotas garantidas foram testadas no motor do jogo.** De 20 a 134 px, a cada 6 px:

| Rota | 0% | 50% | 100% | 150% |
|---|---|---|---|---|
| Cutucão → Batida → Revés | 17/17 | 17/17 | 17/17 | 17/17 |
| Cutucão → Batida → Emenda | 17/17 | 17/17 | 17/17 | 17/17 |
| Rasteira → Gancho | 15/15 | 15/15 | 15/15 | 15/15 |
| Roda → Meteoro | 14/14 | 14/14 | 14/14 | 14/14 |

Os testes também conferem:
- o 3º acerto prende só 4 t e devolve a esquiva aérea;
- choque leve × leve trava os dois no mesmo tick, sem dano;
- a Marretada errada fica 64 t presa, sem esquiva.

A bateria completa passou: 444 verificações, 0 falhas.

## O que a verificação pegou (e já foi corrigido)
1. **A prova da C2 contava errado.**
   - Ela contava acertos soltos em 90 t. Uma rota que voltava ao Cutucão parecia completa.
   - A prova agora é estrita: os N primeiros golpes têm que ser os N primeiros acertos, em ordem.
   - Assim apareceu a falha: Cutucão de longe → Batida errava a partir de 50%.
   - **Número corrigido:** a força por % do Cutucão e da Batida caiu de 1,0 para 0,3, e o passo da Batida subiu de 30 para 33 px.
   - A simulação e o jogo fecham as 4 rotas de novo.
2. **Botão apertado durante a congelada se perdia.** O jogador apertava na hora certa e nada saía.
   - Agora todo botão vale 8 ticks e entra no primeiro tick possível. Vale para golpe, esquiva e pulo.
3. **A Marretada no vazio decidia o cenário no 1º tick ativo.**
   - Agora o cenário é decidido no fim do ativo, sobre toda a área que a marreta varreu.
4. **O REVER mostrava a tela de PAUSA por cima do replay.** O vídeo pegou. Corrigido em `ui/menus.gd`, e o REVER ganhou teste.
5. **Testes que dependiam da ordem.**
   - Rota aérea: um andaime do Canteiro ficava 8 px abaixo dos pés. A rota foi para um trecho de céu livre.
   - Bots: o teste agora usa o próprio sorteio.

## Limites (honestidade)
- **O combate novo só existe no Laboratório.** As partidas normais seguem com o golpe antigo até você aprovar.
- **Greybox:**
  - o boneco é o do animatic; a capivara desenhada é a C4;
  - spells que mudam o visual do robô não aparecem no boneco;
  - não há som novo; os golpes usam os sons de hoje.
- **Não joguei com controle de verdade.** Os testes apertam botões virtuais no tick exato. A sensação nas mãos depende de você.
- **Ficou de fora de propósito:**
  - o atraso de pouso (`pouso`) da simulação, para não pesar o controle;
  - a recarga do pesado conta do fim do golpe, como hoje.
- **Bots:** apertam de novo quando acertam, mas não escolhem rota.

## Próximo passo
Você joga no Laboratório e diz o que está lento, rápido, longe ou estranho. Eu mudo os números em `golpes.json`, a prova roda de novo e você joga outra vez. Com a sensação aprovada → **C4** (a capivara desenhada, 1 desenho por tick).
