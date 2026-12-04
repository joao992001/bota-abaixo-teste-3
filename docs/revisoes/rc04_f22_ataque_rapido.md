# RC04 · F2.2 — Ataque rápido do Marretão: piloto do formato de ação

**Data:** 2026-12-04 · **Versão nova:** `data/rigs/marretao_rc04r1.json` (R1 = C3.1 + rápido novo; locomoção, pesado e reações iguais à C3.1).
**Fonte das poses:** `art/src/rc04/poses_rapido.py` (`--variante C --saida data/rigs/marretao_rc04r1.json`).

**O que foi executado:**
- Linux x86_64, Godot 4.7.1: editor headless para a telemetria; xvfb + opengl3 para as imagens.
- O binário Linux exportado abriu o laboratório novo.

**O que não foi executado:**
- o `.exe` do Windows;
- nenhum teste jogável manual. Por isso não há nota de responsividade percebida.

**Bateria completa no código final:** 725 ok e 1 falha. A falha é a intermitente já conhecida "cena 2: 30 renascimentos pousam no chão" (F2.0 §8), com bots sem semente. Rodando sozinha (`--so=renascer`) passou 2/2. O `--so=rig` e a regressão das 6 versões (A, C, C2, C3, C3.1, R1) passaram.

**Nada mudou** no combate, nas hitboxes, no `controller.json`, no visual oficial ou nas versões A/C/C2/C3/C3.1.

## 1. Entregas
| Entrega | Onde |
|---|---|
| Vídeo comparativo a 60 fps: OFICIAL × C3.1 (rápido anterior) × R1, escala do jogo, roteiro `f22` completo | `out/videos/rc04_f22_rapido_comparativo_60fps.mp4` |
| Vídeo só do R1 em escala real do jogo | `out/videos/rc04_f22_rapido_R1_jogo_60fps.mp4` |
| Versão lenta ¼ de diagnóstico (parado, erro, combo, rápido → anda) | `out/videos/rc04_f22_rapido_lento.mp4` |
| Erro e transições | nos três vídeos (situações 4–11) |
| Folhas por situação (3 linhas; 2× nas 6 principais) + `INDICE.md` (quadro do `try_attack` = N+2) + quadros brutos da corrida | `art/out/rc04/f22/` |
| Build controlável | `RC04-F22-Rapido-Oficial-C31-R1.bat` em `Bota-Abaixo-RC04-F22-Marretao.zip`; a tecla 7 alterna as telas |
| Critérios técnicos | `art/out/rc04/f22/criterios_rapido.csv` e §5 |

**Reproduzir:**
```
RIG04_RES=1920 anim.py rodar --a C3.1 --c R1 --roteiro f22 --layout tres --quadros
anim.py auditoria … --paineis OFICIAL:0,C3.1:640,R1:1280 --larg 640 --todos
anim.py rapido <dir>
```

## 2. Contrato do motor (código `robot.gd`/`demolicao.gd` + telemetria; preservado integralmente)
| Item | Medido |
|---|---|
| Comando | Quadro N (`atk_t` 1/60). O motor anda junto: `avanco_px_s` 170 dá ~2 px; a investida soma +220 px/s |
| Acerto lógico | **N+2** (`atk_t` = preparo 0,05). Área: do centro do corpo até 62 + 24 px à frente, na altura do corpo |
| Faixa válida | O alvo acerta com o **centro de 0 a ~110 px** à frente |
| Hitstop | 0,035 s + dano × 0,0003 → **N+3…N+5** (3 quadros); o robô e o alvo congelam juntos |
| Fim do golpe | Acerto: **N+17** (0,05 + 0,06 + 0,13 s + 3 congelados). Erro: **N+14**. Recarga de 0,06 s depois disso |
| Combo | Acertou e apertou de novo → o golpe recomeça **no próprio quadro** (até 3; janela de 0,4 s). O golpe novo começa no meio da recuperação do anterior |
| Cancelamentos | A esquiva **só depois do acerto** (`_can_dodge`). Pulo e movimento (mov_mult 0,85) são livres durante o golpe |
| Variantes | `cima`, `baixo` (no ar), `corrida` (investida: vx > 0,75 da velocidade máxima) e `frente` |
| Visual oficial | Alterna dois golpes (`rapido`/`rapido2`, de cima e de baixo) e tem poses próprias para cima, baixo e corrida |

A animação não tem relógio próprio:
- o preparo é indexado por `atk_t`;
- o acerto e o erro são contados a partir do quadro do `try_attack`;
- no congelamento a pose para, porque o motor parou.

## 3. Viabilidade do contato em N+2 (geometria real do rig)
- A guarda (cabo a −145°, cabeça atrás e acima do ombro) até a face no alvo em N+2 dá **3 quadros visíveis** (N, N+1, N+2) e **~130° de giro**. Não há antecipação antes do comando: o quadro N−1 é a guarda.
- O giro máximo na tela fica em **53–71°/quadro**, com borrão em N+1. Não há teleporte: a cabeça percorre um arco contínuo.
- **A face plana bate no TOPO do alvo.** Para a face (o lado da cabeça que lidera o giro) bater plana num lado, o cabo teria de estar vertical. Com o alvo de 70 px, da altura do ombro do robô, um golpe que vem de cima acerta o topo. O contato escolhido tem o cabo a −15°: a ponta perto toca primeiro e a outra fica ~4 px acima.
- **Varredura por baixo (como no oficial): inviável sem reconstruir o rig.**
  - Da guarda, seriam ~195° em 3 quadros.
  - Com as mãos na altura da cintura, a cabeça (51 px além das mãos) passaria abaixo do chão no meio do arco.
- **Faixa com contato exato (0 px)**: medida em 20, 30, 40, 50, 62, 75, 88, 100 e 108 px (centro do alvo).
  - **Exato de 40 a 108 px**, cobrindo toda a faixa útil da investida.
  - **Abaixo de ~38 px não alcança**: falta 3,5 px em 30 e 13,5 px em 20. Nesses casos, os corpos já se sobrepõem 18–28 px na física do jogo.
  - Para a face descer no topo de um alvo tão perto, as mãos teriam de ir para trás do próprio corpo. O IK então para na aproximação mais perto **sem penetrar**.
- **Alternativas para a distância colada:**
  - artísticas: golpe com o cabo, com o cotovelo, ou a cabeça descendo atrás da borda;
  - de combate, só propostas: separar os corpos no acerto, ou exigir uma distância mínima do rápido.
  - Nada disso foi aplicado.

## 4. Blocking, comparação e escolha
Gerador: `poses_rapido.py`, variantes A e C. A varredura por baixo foi descartada pela geometria (§3).

| Variante | Ideia | Leitura (quadros grandes, parado / erro / combo) |
|---|---|---|
| A · pancada curta | Só braços; o tronco quase parado; marreta horizontal no topo | Contato limpo, mas lê como **empurrão de braço**; pouco peso |
| **C · impulso corporal (escolhida)** | A bacia avança 7 px, o tronco inclina 22°, os braços terminam o golpe | A ferramenta tem peso, o golpe é curto e decidido. A silhueta não é o pesado: não sobe na vertical antes, não arqueia o corpo e não crava no chão |

`marretao_rc04r1a.json` fica como registro da alternativa A (blocking, sem refino).

**Refino 1** (uma rodada):
- **Sem recuo no preparo** (recurso novo `sem_recuo`). No combo, o 2º golpe começava a +5 da recuperação (cabo a −100°) e a chave q1 (−118°) o puxava para trás antes de bater (mini-preparo). Agora o ângulo exibido só avança.
- **Volta sem "mastro"**: o cabo passa pela vertical em 1 quadro, com as mãos baixas.
- **A volta termina no quadro em que o motor devolve o controle**: +12 → N+17 no acerto, N+14 no erro.
- **Erro com folga do chão**: as mãos sobem 6 px.

**Erro:** a cabeça segue o embalo para baixo, bate no chão à frente, volta por baixo e por trás e sobe ao ombro. Não reergue pela frente.

## 5. Critérios técnicos (R1, `anim.py rapido`, telemetria do motor)
| Situação | Acerto | Face no acerto | Hitstop (3 q) | Recuperação (mín.) | Giro máx. | Fim motor / anim. | Cede |
|---|---|---|---|---|---|---|---|
| 1 parado | N+2 | 0,00 px | 0,00 | +12,4 | 57°/q | N+17 / N+18 | — |
| 2 perto (36 px) | N+2 | 0,00 | 0,00 | +7,4 | 67° | N+17 / N+18 | — |
| 3 longe (100 px) | N+2 | 0,00 | 0,00 | +17,9 | 58° | N+17 / N+18 | — |
| D20 / D30 | N+2 | **+13,5 / +3,5** (não alcança, §3) | idem | +21,8 / +11,8 | 68° | N+17 / N+18 | — |
| D40 … D108 (7 distâncias) | N+2 | 0,00 em todas | 0,00 | +2,7 … +18,9 | 57–67° | N+17 / N+18 | — |
| 4 erro | N+2 (erro) | — | sem congelamento | — | 58° | N+14 / N+15 | — |
| 5 andando | N+2 | 0,00 | 0,00 | +9,9 | 58° | N+17 / N+18 | — |
| 6 corrida (investida) | N+2 | 0,00 | 0,00 | +14,7 | 71° | N+17 / N+18 | — |
| 7 virada | N+2 | 0,00 | 0,00 | +10,2 | 53° | N+17 / N+18 | — |
| 8 rápido → anda | N+2 | 0,00 | 0,00 | +12,4 | 57° | N+17 / N+20 | N+8 |
| 9 combo 3× | N+2 (×3) | 0,00 (×3) | 0,00 | +3,8 … +12,4 | 47–57° | N+11, N+11, N+17 | — |
| 10 rápido → esquiva | N+2 | 0,00 | 0,00 | +12,4 | 57° | N+8 (esquiva) / N+20 | N+8 |
| 11 rápido → pulo | N+2 | 0,00 | 0,00 | +12,4 | 57° | N+17 / N+14 | N+9 |

- "fim anim." é o quadro em que a pose chega à guarda (ou em que a saída para a locomoção termina). Na guarda, o quadro +1 é só assentamento.
- Em "cede", o movimento, a esquiva ou o pulo tomam a pose a partir do quadro indicado. A saída de 9–11 quadros ("arrasta") é a da C3.1, reutilizada.
- Penetração da cabeça: nenhuma, em nenhum quadro do acerto, do congelamento ou da recuperação.
- `corpo_pen` < 0 só em perto, D20, D30, andando e corrida (corpo no alvo pela física do motor).
- Regressão (`anim.py regressao`): as 5 versões preservadas estão idênticas. Foi criado o caso novo `C31xR1` (roteiro `f22`, 1226 quadros); as referências antigas não mudaram.

**Leitura da tabela:**
- **face_contato** = menor distância dos 10 pontos da cabeça ao alvo no quadro do acerto (0 = encostou; negativo = entrou).
- **centro_face** = centro do lado da face. Ele fica 2–8 px fora porque a face está inclinada e a ponta perto toca primeiro.
- **congel** = penetração durante o hitstop: é a mesma pose do acerto.
- **recup_pen_min** > 0: a cabeça não entra no alvo na recuperação.
- **corpo_pen** negativo só nos casos colados, andando e na investida. Ali o motor leva o corpo para dentro do alvo (física, não animação).
- As mãos ficam nas pegas: o teste `--so=rig` passa.

**C3.1, para comparar** (o rápido anterior, formato P2 com relógio próprio): no acerto lógico em N+2 a cabeça estava a **61 px** do alvo. O toque visual só vinha em N+10, entrando até 9 px (medido na F2.1).

## 6. Formato de ação — avaliação da metodologia
**Reaproveitado do executor (sem mudança):**
- `_ch_P` (chave → pose), `_ch_curva` e `_trilha_mistura` (curvas por componente);
- `_trilha_gira` e `_trilha_monta` (montagem com pés e mãos nas pegas);
- `_trilha_sai` e `_ch_saida` (saída para a locomoção);
- `_ch_cabo_nas_maos`;
- leitura do motor (`_motor_le`, `_m_acerto`), congelamento no hitstop e estrela na face.

Nada de dano, som ou efeito foi duplicado: o executor só **lê** `atk`, `atk_t` e o `try_attack`.

**Recursos novos indispensáveis** (caminho isolado `modo: "acao"`; as outras versões não passam por ele):
1. **Trechos com âncora no motor:**
   - o preparo é indexado por `atk_t`;
   - o acerto e o erro são contados a partir do `try_attack`;
   - o ramo é escolhido pelo resultado do motor.
2. **Chave `inicio`:** a pose da tela no comando. Sem ela, o combo e a investida davam salto no 1º quadro.
3. **`sem_recuo`:** o ângulo exibido no preparo só avança. Corrige o mini-preparo no combo.
4. **IK de contato pela face inteira** (`_acao_ik`):
   - varre os 5 pontos da face e rejeita o toque pelo lado de trás;
   - 2º passe para poses que já começam dentro do alvo (virada);
   - desloca o corpo até ±14 px acima dos pés.
5. **`_acao_alcance`:** o IK prevê a correção de alcance dos braços que a montagem aplica depois. Sem isso sobravam ~1,6 px.

**Limitações do formato encontradas:**
- O gerador (`poses_rapido.py`) precisa espelhar a correção de alcance do rig (`alcanca`). Há duas cópias da mesma regra (Python e GDScript).
- Ainda não há variantes direcionais nem alternância no combo: o formato aceita, mas não foram construídas.
- A saída para esquiva e pulo herda o "arrasta" genérico de 9–11 quadros.
- A estrela do laboratório soma-se à do jogo: duas estrelas no acerto.

**Rodadas:**
- 1 de refino aceita: sem recuo, volta sem "mastro", fim no quadro do motor, erro com folga do chão.
- 1 experimento rejeitado com medição (§7).

**Ferramentas da F2.0 que ajudaram:**
- `anim.py rodar` (captura igual para as 3 versões);
- `anim.py regressao` (garantiu as 5 versões a cada mudança, inclusive no layout novo);
- `anim.py rapido` (subcomando novo, tabela de critérios por situação em segundos);
- `auditoria` (folhas e vídeos; ganhou `--paineis`, `--recorte`, `--lento`, `--todos`);
- lançadores e zip.

**O que melhorar no processo:**
- As folhas têm 8 colunas: amostram a cada 5–9 quadros e escondem N+1 e o meio do erro. O revisor leu errado a corrida por isso (§7).
- Para o próximo golpe: folha só de N−1…N+8, quadro a quadro, além da folha geral.
- Medir também o cabo e a posição da cabeça em relação às bordas do alvo, não só a distância da face.

## 7. Parecer independente
Feito por `revisor-animacao`, somente leitura, só com as folhas (ele não assiste vídeo). Veredito dele: **"insuficiente para julgar sem os vídeos"**.
Notas provisórias (0–4):

| Eixo | Nota |
|---|---|
| Intenção | 3 |
| Apoio | 2 |
| Corpo inteiro | 2 |
| Contato | 2 |
| Legibilidade | 3 |
| Recuperação | 2 |
| Continuidade | 1 |
| Qualidade visual contra a C3.1 | 3 |

Inércia e responsividade não foram inspecionadas.

**Conferido por mim contra a telemetria e os quadros brutos:**

| Item do revisor | Situação |
|---|---|
| **1. Corrida dessincronizada (GRAVE)** | **Não procede.** O contato aparece em q809 = N+2 nos quadros brutos (`art/out/rc04/f22/corrida_q807_q824_quadros_brutos.png`). Na folha, o robô fica na borda direita de cada coluna e foi lido na coluna seguinte. A diferença INDICE × CSV é de convenção: o INDICE mostra o quadro do `try_attack` (N+2), o CSV mostra N |
| **2. Esquiva apagada (GRAVE)** | **Procede.** A esquiva cede em N+8, mas a pose segue a "saída arrasta" herdada da C3.1: a marreta sobe à guarda enquanto o corpo desliza, sem silhueta de esquiva. É a mesma da C3.1; a esquiva própria é a próxima fase (fora do escopo) |
| **3. Contato colado lê como "passou por cima" (GRAVE)** | **Procede em 20–40 px.** A face encosta, mas a cabeça fica sobre a metade de trás do topo do alvo e o cabo deita sobre ele. **Experimento (refino 2):** exigir que o centro da cabeça não passe da borda de trás. Resultado: o contato exato some em perto (36 px, falta 20,6), D40 (14,2), D30 (27,7) e **na investida (11,0)**. A regra do cabo, sozinha, não mudava nada. Trocar contato exato na investida por leitura melhor no colado não compensa, então **o experimento foi revertido**. Caminhos de arte: um golpe próprio para distância curta (cabo mais vertical, mãos atrás) ou uma pancada com o cabo. Caminhos de combate (só propostas): afastar os corpos no acerto ou distância mínima do rápido |
| 4. "Mastro" por vários quadros (médio) | **Não procede como mastro.** A vertical (−90°) é cruzada em +4/+5. O que o revisor viu de N+8 a N+11 é a **guarda da C3.1** (−141° a −145°, cabo para trás e para cima) |
| 5. A volta lê como rearme (médio) | **Procede em parte.** A guarda da C3.1 já é a pose armada. Mudar exige mexer na guarda: fora do escopo |
| 6. Guarda parada antes do fim (médio) | **Procede em parte.** A guarda chega em ~+8 (N+13) e assenta até N+17: 4 quadros quase iguais com o controle ainda no motor. Ajuste de arte possível: chegar mais tarde |
| 7. O erro lê como molinete (médio) | **Procede como risco de leitura.** São ~300° em ~9 quadros, sem poeira no chão. Fica para a direção decidir: volta pela frente (reerguer) × volta por trás (atual) |
| 8. O impulso corporal some andando e na virada (médio) | **Procede.** A inclinação da locomoção se soma à pose |
| 9. Combo de três golpes iguais (médio) | **Procede.** A alternância é o próximo passo proposto |
| 10–15 (leves) | Rebote bom (12); mãos nas pegas sem falha visível, e o `--so=rig` passa (15); distinção clara do OFICIAL e da C3.1 (14) |

## 8. Limitações e próximos passos
**Limitações do protótipo R1:**
- Contato colado (< ~40 px): exato só de 40 a 108 px. De perto, a face encosta no topo mas a leitura é "passou por cima" (§3, §7).
- A esquiva e o pulo depois do golpe usam a saída genérica da C3.1. A esquiva sai sem silhueta própria.
- O combo repete o mesmo golpe 3×. Ainda não há variantes cima, baixo nem investida própria.
- O erro gira ~300°; a leitura de peso precisa ser confirmada em vídeo pela direção.
- O impulso corporal some andando e na virada.
- Nenhum teste jogável manual; o `.exe` não foi executado.

**Sequência proposta (uma de cada vez, com aprovação):**
1. Rápido de investida (corrida) e golpe curto para distância colada.
2. Alternância no combo (2º golpe diferente).
3. Variantes cima e baixo.
4. Esquiva própria (resolve a saída "arrasta").
5. Só depois disso, avaliar a guarda e a volta.
