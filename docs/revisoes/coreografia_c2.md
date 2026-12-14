# C2 · Fichas de coreografia + animatic (2026-12-13)

Etapa C2 do `protocolo_combate.md`, a partir da bíblia (`biblia_combate.md`). **APROVADA pelo usuário em 2026-12-13.**

## O que foi entregue
| Peça | Arquivo | Como refazer |
|---|---|---|
| Números de todos os golpes (fonte única; o jogo lê daqui na C3) | `data/golpes.json` | — |
| Fichas: pose por tick, fase, hitbox, trajetória, efeitos, reação (11 golpes + Marretada errada) | `art/out/personagens/coreografia/1_sequencia.png` … `4_pesado.png` | `python3 art/src/personagens/coreografia.py` |
| Animatic: as 7 cenas, **simuladas tick a tick** com as regras (não desenhadas à mão), tempo real + câmera lenta ×¼ | `art/out/personagens/animatic_combate.mp4` (56 s) | `python3 art/src/personagens/animatic.py` |
| Prova das rotas garantidas | — | `python3 art/src/personagens/animatic.py garantias` |

Outros modos: `animatic.py log` (só o registro de cada cena) e `animatic.py trace N` (posição e estado de cada lutador por tick).

## O que a simulação mostrou (e já foi corrigido em `golpes.json`)
1. **O arremesso de hoje quase não sobe.** Com gravidade 6000, o `ky` atual dá pulinhos de poucos px.
   - Agora a força vai **no ângulo do golpe**.
   - Lançado cai com gravidade ×0,55 até o controle voltar inteiro.
   - A **boia** no topo dura cerca de 12 t (`boia_vel` 160).
2. **Rasteira → Gancho errava** por 3 px: a Rasteira jogava o alvo para longe (70°).
   - Agora: 85°, força 450 + 2/%. O alvo sobe quase reto, na frente do Gancho.
3. **Cutucão no alcance máximo → a Batida não alcançava.** O Cutucão alcança 91 px, a Batida 72, e o alvo ainda desliza.
   - Agora os golpes encadeados **dão um passo** (`avanco`): Batida 30 px, Revés 20, Emenda 28, Gancho 13, Meteoro 22.
   - **C3:** a prova estrita mostrou que de longe ainda errava a partir de 50%. Batida passou a **33 px**, e a força por % do Cutucão e da Batida caiu de 1,0 para **0,3** (`combate_c3.md`).
   - O passo **para encostado** no rival (40 px): ninguém atravessa ninguém.
   - **Piloto (2026-12-14):** 40 → **88 px** + caixa de empurrão, porque a capivara desenhada é mais larga que o corpo de teste (`piloto_animacao.md`). A prova estrita passa até 92 px.
4. **Roda → Meteoro falhava:**
   - o alvo escorregava para longe;
   - quem bateu caía mais rápido que o alvo e ficava embaixo dele.
   - Agora a Roda é 70° com força 200 + 0,5/%. Quem acerta a Roda **paira** 12 t junto com o alvo.
5. **Hitbox entre um tick e outro:** a marreta anda até 60 px num tick (Gancho). Cada tick ativo agora tem 2 caixas: o meio do caminho e o quadro.
6. **Preso desliza ~20–30 px** e para junto com o fim do preso (a bíblia pede 20–40). O recuo do choque faz o mesmo.
7. **Onda do Pilão** usa os números da onda (5%, levanta), não os do golpe direto.
8. **Leitura:**
   - quando a cor volta, o lançado **pode agir**;
   - o corpo continua rolando até ele agir ou pousar;
   - o rastro na cor do jogador aparece só enquanto voa rápido.

## Rotas garantidas: conferidas em todas as distâncias e de 0 a 150%
| Rota | 0% | 50% | 100% | 150% |
|---|---|---|---|---|
| Cutucão → Batida → Revés | 50/50 | 50/50 | 50/50 | 50/50 |
| Cutucão → Batida → Emenda | 50/50 | 50/50 | 50/50 | 50/50 |
| Rasteira → Gancho | 45/45 | 45/45 | 45/45 | 45/45 |
| Roda → Meteoro | 42/42 | 42/42 | 42/42 | 42/42 |

Cada "x/y" quer dizer: de y distâncias em que o 1º golpe acerta, em x a rota inteira entra.

- O 3º acerto seguido prende só 4 t (proteção). Por isso Revés e Emenda fecham a rota e o alvo já pode esquivar no ar.
- Depois de um lançamento (Gancho) é leitura: na cena 3 a Rosa não reage e leva Roda → Meteoro; na cena 6 ela esquiva e pune.

## Limites (honestidade)
- **Simulação simplificada:**
  - sem paredes nem plataformas (o empurrão entre corpos entrou no piloto, 2026-12-14);
  - pulo sem meia-gravidade no topo;
  - sem som.
- **Bonecos:** usam o esqueleto da capivara, com cores planas. Não é a arte final (C4).
- **O jogo ainda não mudou:** `robot.gd` continua com o sistema antigo até a C3.

## Próximo passo: C3
Implementar no jogo, em greybox no Laboratório:
- `golpes.json` e as fases;
- encadeamentos, passo e choque;
- proteções, silhueta e boia.

Os testes automáticos repetem as 4 rotas acima.
