# RC02 · M0 — Auditoria do combate e proposta conceitual

Estado: **PROPOSTA RC02 / A VALIDAR** (nada aqui está implementado; o combate do jogo não foi alterado).
Repositório `joao992001/bota-abaixo-teste-3`, branch `claude/practical-maxwell-hldv9n`, **HEAD analisado `34ee171`** (2026-12-03).
Evidência gerada: captura de laboratório `--rc02-base=DIR` (só teste; `RC02_ATACANTE=1` troca o atacante), log por quadro
e folhas em `art/out/rc02/` (baseline). Pranchas/animatic do proposto: `art/out/rc02/m0_pilotos.png`, `m0_animatic.mp4`.

## 1. HEAD e estado real
- Sistemas de combate: `game/player/robot.gd` (939 l.), `game/modes/demolicao.gd` (`attack()` resolve o golpe),
  `game/player/robot_visual.gd` (2077 l., rig e poses), `data/controller.json` (tempos), `data/modos.json`
  (`amassometro`, `modo_mecha`), `game/modes/spells.gd` (4885 l., 29 engenhocas, 7 transformações T01–T07), `bots.gd`.
- Tarefas paralelas preservadas: **Fundação refeita (PAUSADA, conceito aprovado)**, A63 (engenhocas do Cargueiro,
  aguardando), A64 (vida das peças ×2, aguardando o usuário jogar). Nenhum arquivo delas foi tocado.
- Regra legada em conflito: `docs/manuais/personagem.md` §1 "**Regras iguais**: hitbox 48×72, tempos, alcance e dano iguais
  para todos. O visual nunca muda o jogo." — a RC02 exige estilos mecânicos diferentes → precisa ser SUBSTITUÍDA (decisão 3).

## 2. Por que o combate hoje não satisfaz (medido, 60 fps, Marretão × Guindaste, sem engenhocas/eventos)
| # | Achado | Evidência | Impacto |
|---|---|---|---|
| 1 | **Identidade só visual.** Guindaste e Marretão têm os MESMOS números (`robot.gd setup: c = Data.ctrl` para todos) | Rápido do Guindaste: acerta no quadro 5, +6%, alvo empurrado 25 px — idêntico ao do Marretão (log) | Escolher robô não muda decisão nenhuma |
| 2 | **Acerto num único quadro**, retângulo do centro do corpo até 62/70 px à frente, altura do corpo inteiro; a janela "ativo" (0,06/0,07 s) só anima | `demolicao.attack()` + `robot._attack_update` (`atk_hit` uma vez no fim do preparo) | Golpe não "varre" o arco desenhado; quem entra 1 quadro depois não leva; a lança do Guindaste parece longa mas acerta como a marreta |
| 3 | **Pesado "salta" em vez de golpear**: ~22 quadros de preparo quase parado (só treme) e a descida inteira em ~2–4 quadros | Folha `art/out/rc02/base_pesado.png` (quadros 20→25→27) + `robot_visual` (descida só nos últimos 15% do preparo) | Sensação de "slide show"/truncado; peso não aparece no corpo |
| 4 | **O 3º golpe da sequência (o que arremessa) erra** no espaçamento normal: os 2 primeiros empurram ~10 px cada e o atacante avança menos | Log `seq3`: alvo a 115 px no 3º golpe; alcance efetivo 86 px → `acertou=false` | A ação mais recompensadora do leve não funciona; o leve vira "cutucar" |
| 5 | **Leve quase sem consequência espacial**: a 60% o alvo anda ~25 px em 20 quadros (atrito do chão come o empurrão) + avanço automático de 170 px/s | Log `rapido` (x do alvo 904→928) | Não cria espaço, não ameaça borda, não gera decisão; incentiva repetir botão |
| 6 | **Pouco contrajogo**: não há choque de golpes, nem prioridade, nem defesa além da esquiva (10 q, proteção 8 q, recarga 30 q); a "armadura" do pesado carregado contra o leve é a única leitura de risco | `take_hit`, `_can_dodge` | Trocas viram "quem apertou primeiro"; esquivar é a única resposta |
| 7 | **Corpo não participa do golpe**: a pose é mão da frente + ângulo da ferramenta + inclinação + pés (deslocamento); quadril/ombro/joelho não giram nem transferem peso; pés não trocam apoio | `robot_visual._blend` (estado = hf, a, lean, bob, feet) | Robôs "de cartão" deslizando; golpes sem plantar o pé |
| 8 | **`robot.gd` concentra ~100 estados soltos**, inclusive de engenhocas (mola, capacete, poeira, âncora, gelo, tamanho, forma, jato…) | Declarações 7–100 de `robot.gd` | Qualquer mudança no combate arrisca quebrar engenhocas; difícil dar golpes por personagem |
| 9 | **Efeitos escondem o golpe**: clarão, linhas e anel cobrem a ferramenta no quadro do contato (rápido e pesado) | Folhas `base_rapido.png`, `base_pesado.png` | Leitura de "o que me acertou" fica no flash, não na ferramenta |

Hipótese (não medida ainda com pessoas): a diversão hoje depende de engenhocas/mecha/cenário porque a luta pura tem
poucas decisões (achados 1, 4, 5, 6).

## 3. O que aproveitar
- **Controlador de movimento** (`robot.gd`): corrida, pulo sustentado, coyote/buffer, parede, borda, pulo duplo, esquiva no
  chão e no ar — responde em **1 quadro** (entrada no q2 → ação no q3). Manter, extrair do resto.
- **Amassômetro + empurrão crescente** (`modos.json amassometro`): bom núcleo de risco (quanto mais amassado, mais longe voa).
- **Hitstop, vibração, som só no acerto, carga do pesado com tremor/aura, crítico na ponta, ▲/▼ direcionais** (A47): manter
  como ferramentas, recalibrando o tempo.
- **Rig cut-out com molas** (cabeça/antena com atraso, `GAIT` por robô, poses das animações aprovadas A48): base da
  articulação nova — acrescentar cadeia quadril→tronco→ombro→cotovelo e pé plantado (como o IK já usado nos mechas, A34).
- **Mechas T01–T07** (arte, montagem, IK das pernas, estilos `MECHA_ESTILO`, golpes leve/pesado/especial): reaproveitar como
  mecha PESSOAL (seção 6). **Engenhocas**: dados e comportamentos intactos; muda só o papel.

## 4. Como será o novo combate (proposta)
**Núcleo comum (mesmos botões):** mover · pular · esquivar · LEVE · PESADO (segurar = carregar) · direção (▲ ▼ ◄►) ·
ITEM (engenhoca). Nada de combo automático; cada ação com papel próprio:
| Ação | Papel (decisão) | Risco / contrajogo |
|---|---|---|
| Leve | **cutucar e criar espaço**: empurrão curto real (sem auto-avanço), interrompe preparo de pesado | pouco dano; quem esquiva pune |
| Pesado | **ameaçar área / punir erro**: arco com janela ativa de vários quadros que varre o espaço desenhado | preparo legível; errar deixa aberto |
| Pesado carregado | **controlar o tempo** (finta: soltar cedo, cancelar com esquiva) | armadura só contra leve; esquiva/afastar vence |
| ▲ / ▼ | anti-aéreo / cravar do ar | direção errada = vazio |
| Esquiva | **ler e escapar**; em arremesso, recuperação (tech) com timing | recarga; esquiva no ar 1×/salto |
| (testar) Agarrar/arremessar | motivo para **arremessar o rival** (contexto: pesado colado? decisão 5) | lento, perde para leve |
**Física de impacto:** (1) contato = hitstop curto + o alvo *dobra* na direção do golpe; (2) voo = velocidade inicial clara,
gira se forte, **quica/racha em parede** (já existe dano estrutural A62), pequena influência de direção; (3) recuperação =
retorno rápido ao controle (stun curto), "tech" com esquiva no momento do choque. Golpe no robô e dano na estrutura com
coeficientes separados por golpe.
**Identidade = dados por personagem** (alcance, arco, quadros, empurrão, cancelamentos, coeficiente de estrutura) sobre o
mesmo controlador; colisão do corpo igual (48×72) para não quebrar mapas/mechas.

## 5. Demonstração visual proposta (pilotos) — ver `art/out/rc02/m0_pilotos.png` e `m0_animatic.mp4`
- **MARRETÃO — amplitude e peso.** "Controla o espaço com arcos largos e arremessa." Risco: abre a guarda ao errar.
  Pesado = **arco por cima** (varre de trás-alto a frente-baixo, pega quem pula em cima); leve = **empurrão com o cabo**
  (afasta, prepara o arco). Forte: borda, antiaéreo, punir aproximação previsível. Fraco: contra quem cutuca de longe e espera o erro.
- **GUINDASTE — alcance e precisão.** "Ganha na distância certa e puxa o rival para o erro." Risco: perto demais fica fraco.
  Leve = **estocada longa** (área fina na ponta, *ponto doce* na ponta); pesado = **gancho**: lança, engancha e **puxa** o
  rival para perto/para fora da plataforma. Forte: interceptar salto, negar aproximação, tirar da borda. Fraco: briga colada, virar de costas.
- Cada ataque piloto no formato pedido: pose inicial → preparo → contato (área ativa por quadro) → reação do alvo →
  continuação → recuperação, com quadros e direção do arremesso anotados na prancha.

## 6. Mecha e engenhocas
- **Três fontes separadas:** golpes pessoais (sempre) · engenhoca coletada (caixa) · **mecha pessoal** (energia de combate).
- **Mecha pessoal (recomendado):** cada robô tem 1 mecha do acervo (proposta: Marretão → **T03 Bola**, peso/atropelo;
  Guindaste → **T02 Empilhadeira**, agarra e arremessa). As formas T01–T07 **saem das caixas** quando viram pessoais
  (evita a mesma transformação como bônus aleatório e especial). Energia por **golpe confirmado** (dar > receber, receber
  conta pouco; quebrar estrutura não conta), teto por vida, ganho menor para quem lidera em vidas (antibola-de-neve);
  duração curta, pode ser derrubado/arremessado. Indicador **no retrato** (sem barra nova no centro). Números e comando: M4.
- **Engenhocas:** congelar o catálogo; matriz preliminar — Manter: A01–A08, C01–C05, E02 · Refinar: D01–D06 (defesas
  colidem com esquiva/armadura) · Reclassificar: T01–T07 (mechas pessoais) · Suspender: nenhuma sem aprovação.

## 7. Viabilidade (modular, reversível)
- **Arquitetura A (recomendada) — refatoração gradual com golpes em dados:** extrair de `robot.gd` uma *máquina de estados
  de ação* (idle/run/air/wall/attack_startup/attack_active/attack_recovery/dodge/hit_reaction/knockback/mecha/KO/transição)
  e um *resolvedor de acertos* com janela ativa por quadro e área ligada à ferramenta; golpes por personagem num JSON
  (`data/golpes.json`, com padrão = valores de hoje); o visual lê o mesmo dado (quadros-chave por batida). Interruptor
  **baseline × RC02** só no laboratório. Risco: médio, por etapas.
- **Arquitetura B — controlador de luta novo em paralelo** (componente "Lutador" substitui o combate do `robot.gd`): mais
  limpo, mas duplica estado com engenhocas/mechas e arrisca regressões grandes. Não recomendada agora.
- Regressões previsíveis: engenhocas que mexem no robô (âncora, mola, capacete, gelo, minirrobô), bots (`bots.gd` escolhe
  golpes), destruição por luta (A62/A64), testes `luta`, `combate`, `bots`, `robos`, `desempenho`.
- Teste pequeno executável (M2): `--rc02-base` vira bateria de **situações repetíveis** (rápido, pesado, carregado,
  aproximação, borda, salto, os dois atacando juntos, erro e punição) nos dois modos, com overlay de área ativa e log por
  quadro; vídeo normal e ¼ de velocidade.

## 8. Pontos para aprovação (bloqueiam o M2)
1. **Arquitetura:** A (gradual, golpes em dados, laboratório com interruptor) — recomendada — ou B.
2. **Pilotos:** Marretão × Guindaste (amplitude × alcance) — recomendado — ou Marretão × Brita (amplitude × pressão curta).
3. **Regra "valores iguais" do `personagem.md`:** substituir por "colisão do corpo igual; golpes, alcances e tempos próprios".
4. **Sequência de 3 do leve:** A) sai (leve vira cutucada que cria espaço) — recomendada; B) fica, consertando o alcance.
5. **Agarrar/arremessar** como hipótese do piloto: A) testar só no Guindaste (gancho que puxa) — recomendada; B) ação comum a todos; C) não agora.
(Mecha pessoal — fórmula, comando, mapeamento — fica para o M4, com proposta própria.)
