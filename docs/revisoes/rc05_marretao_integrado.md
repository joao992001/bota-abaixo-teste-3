# RC05 — Primeiro personagem completo e integrado: Marretão articulado no Derruba

**Data:** 2026-12-04 · **Estado:** EXPERIMENTAL e reversível. O jogo oficial fica intacto.
**Como ligar:** `Bota-Abaixo.exe -- --rc05` (todos os Marretões articulados) ou `-- --rc05=1` (só o jogador 1, os outros Marretões ficam oficiais, para comparar na mesma partida). Lançadores: `RC05-Marretao-Articulado.bat`, `RC05-Comparar-P1-articulado.bat`.
**Como voltar ao estável:** rodar sem a flag (`Bota-Abaixo.exe` puro). Sem `--rc05` nenhum rig é criado (teste `--so=rc05` confere).

**O que foi executado:** Linux x86_64, Godot 4.7.1 (xvfb + opengl3): partidas reais de Derruba com 4 bots gravadas quadro a quadro, laboratório com as mesmas entradas, teste automático `--so=rc05`, regressão das versões antigas e bateria completa.
**O que NÃO foi executado:** o `.exe` do Windows; nenhum teste jogável manual com controle (não há nota de responsividade sentida).

**Nada mudou** em combate, hitboxes, `controller.json`, regras do modo ou nas versões A/C/C2/C3/C3.1/R1. O rig só LÊ o robô.

## 1. O que é jogável agora (unidade de progresso)
| Funcionalidade | Situação | Fonte |
|---|---|---|
| Identidade visual (arte oficial no rig) | entregue | capacete/viseira/rosto/antena, tronco na cor do jogador, membros, luvas, botas e marreta oficiais; `pele` em `data/rigs/marretao_rc05.json` |
| Guarda, locomoção, frenagem, virada | entregue | rig RC03b/C3.1 (corrida com passada, freada com derrapagem, virada da cabeça antes do corpo) |
| Salto, queda, aterrissagem | entregue | rig (ar, pernas encolhidas, amortecimento no pouso) |
| Rápido | entregue | R1 (F2.2), relógio do motor (acerta em N+2) |
| Pesado e carregado | entregue | C3.1 (F1.5), relógio do motor (N+24; carga presa em N+20) |
| Erros de ataque | entregue | trilhas C3.1/R1 (golpe no vazio segue o mesmo caminho) |
| Reações a dano e arremesso, recuperação | entregue | camada de reação (leve / arremesso: golpe → ar → derrapa → volta), chamada pelo `hurt()` do jogo |
| Esquiva própria (1ª versão) | entregue | ver §3 |
| Contato com robôs e cenário | entregue | no jogo o alvo do contato é o robô vivo mais perto à frente ou o bloco sólido à frente (`_alvo_jogo`) |
| Câmera, efeitos, sons, regras | do jogo, sem mudança | o rig é só desenho: tudo continua vindo do jogo oficial |
| Dano visível (Amassômetro) | entregue | os 3 estágios de amassado do oficial desenhados no tronco do rig; faísca/fumaça/parafuso já são do mundo |

## 2. Reservas (solução compatível existente) — o corpo OFICIAL volta nestes casos
- armadura, mecha, forma (spells de transformação);
- arma de spell na mão (canhão de molas, rebiteira etc.);
- pendurado na borda, subindo a borda, congelado.

O rig continua calculando por trás e reaparece sem salto quando o estado acaba. A troca é instantânea e as proporções diferem; ver R1.

## 3. Esquiva própria
- Referência: a esquiva oficial (inclinação de 0,55 rad, achatamento, rastro a cada 2 quadros, anel de proteção).
- Nossa versão, na mesma legibilidade:
  - vira no mesmo quadro que o motor (o motor muda `facing` na esquiva);
  - mergulho rasante inclinado para o lado da fuga, com os pés deslizando;
  - a marreta é arrastada atrás, rente ao chão;
  - rastro do próprio corpo articulado e anel de proteção enquanto `guard_t` vale;
  - acaba quando o motor acaba a esquiva (`dodge_t`), sem relógio próprio.
- No ar há uma variante (`esquiva_ar`, giro curto), ajustada só nos dados e pouco vista em vídeo.
- Comparação: `art/out/rc05/esquiva_oficial_x_rc05.png` (linha de cima oficial, de baixo RC05; mesmas entradas).

## 4. Problemas, por classe
**Bloqueadores (resolvidos):**
- B1. No jogo não havia alvo para o contato da marreta → alvo = robô/bloco à frente.
- B2. O corpo oficial era desenhado embaixo do rig → o visual oficial cede o corpo (mantém etiqueta, efeitos e sons).
- B3. A etiqueta P1 cobria a antena → o topo do articulado vem do rig.
- B4. Na esquiva o rig virava devagar (fugia de costas) → vira no quadro do motor.
- B5. Estados sem pose no rig (pendurado, spells de forma/arma) → reserva no oficial (§2).

**Relevantes (abertos):**
- R1. Proporção: o articulado é mais alto e esguio que o oficial (pernas e braços longos do rig RC03b; cabeça 0,21 × 0,25 do oficial). Ele se lê como Marretão, mas é menos compacto e "brinquedo". Por isso a troca rig ↔ oficial nas reservas é um corte seco visível. Prancha: `art/out/rc05/comparacao_oficial_x_rc05.png`.
- R2. Escorregar na parede usa a pose de queda (sem mão/pé na parede).
- R3. Pose de pendurar/subir borda e de segurar arma de spell não existem no rig (por isso a reserva).
- R4. O custo do rig no jogo é maior que o do oficial (ver §6).
- R5. Herdados: limitações do R1 (F2.2) e da C3.1 (F1.5) continuam valendo (`rc04_f22_ataque_rapido.md`, `rc04_f15_c31.md`).
- R6. Arremesso menos legível de longe: o oficial dá cambalhota no ar; o articulado inclina para trás e derrapa.
- R7. O contato da marreta no jogo mira o robô mais perto à frente ou o bloco à frente, não necessariamente quem o motor acertou. Com teto de busca no jogo (§6), às vezes a face fica perto do alvo sem encostar.

**Refinamentos (não viram fase nova):**
- piscar deixa a viseira vazia num quadro;
- a antena não "murcha" com o dano como no oficial;
- a marreta arrastada fica um pouco demais no chão depois da esquiva;
- a esquiva aérea ainda não foi ajustada olhando vídeo;
- o rastro usa a cor do jogador clareada, enquanto o oficial usa o próprio desenho.

## 5. Evidências
| Entrega | Onde |
|---|---|
| 1. Marretão caracterizado | `data/rigs/marretao_rc05.json` (fonte `art/src/rc05/monta_rc05.py`: cópia da R1 + `pele` + esquiva), desenho em `game/player/rig/rig_novo.gd` (`_desenha_pele`) |
| 2. Biblioteca de movimentos | §1. Tudo roda pelo relógio do motor, e o rig só lê o robô |
| 3. Integração experimental | `--rc05[=N]` (`game/main.gd` `_rc05_anexa`), visual oficial cede o corpo (`robot_visual.gd`: `rig_ext`, `rig_cede`) |
| 4. Build controlável | `Bota-Abaixo-RC05-Marretao.zip` (em `out/build/windows/`, fora do git): `RC05-Marretao-Articulado.bat` (`--rc05`), `RC05-Comparar-P1-articulado.bat` (`--rc05=1`). O teste `--so=rc05` passou também no binário Linux exportado |
| 5. Vídeo de gameplay real | `out/videos/rc05_marretao_gameplay_derruba.mp4` (85 s, com som): Canteiro 45 s + Cargueiro 40 s, 4 bots, câmera seguindo o P1 (articulado); P2 é um Marretão oficial na mesma partida. Bots quase não esquivam: no 2º trecho o roteiro de captura pede ao bot do P1 uma esquiva a cada 3 s (`--video-esquiva=3`, só no vídeo) |
| 6. Comparação com o oficial | `out/videos/rc05_comparacao_oficial_x_articulado_60fps.mp4` (69 s, 60 fps: roteiros F2.1 completo + F2.2, mesmas entradas, escala 2×), `art/out/rc05/comparacao_oficial_x_rc05.png` (12 momentos), `art/out/rc05/esquiva_oficial_x_rc05.png` |
| 7. Registro | este arquivo |
| 8. Testes | `--so=rc05` (8 verificações, também na bateria) + regressão das versões antigas (§7) |

No vídeo 1 (Canteiro) o P1 fez 12 rápidos, 7 pesados, 1 esquiva e levou 6 sequências de dano. No vídeo 2 (Cargueiro) foram 13 rápidos, 4 pesados, 5 esquivas no chão e 1 no ar, além de 4 sequências de dano. Fonte: `eventos_p1.csv` da captura.
A reserva do visual oficial aparece na captura de teste (rebiteira na mão). Ela não aparece nos dois trechos do vídeo final.

**Reproduzir:**
```
godot --path game -- --rc05                       # jogar (todos os Marretões articulados)
godot --path game -- --autotest --so=rc05         # teste
godot --path game --fixed-fps 60 -- --video=DIR --modelos=0,0,1,2 --rc05=1 --arena=canteiro_obras --dur=45 --video-res=1920 --video-segue=2.4 [--video-esquiva=3]
python3 tools/mixar_video.py DIR saida.mp4
RIG04_RES=1920 RIG_ZOOM=2.0 python3 tools/anim.py rodar --a C3.1 --c RC05 --roteiro f21 --layout oficial --quadros --vfx --saida DIR
```

## 6. Desempenho (`--perf-derruba`, Canteiro, 4 bots, pior caso, 4 Marretões; xvfb + GL por software)
Esta máquina roda o jogo inteiro bem acima do orçamento: a CPU do jogo oficial dá 28,9 ms por quadro desenhado, para um orçamento de 8 ms. Por isso só vale a comparação relativa.
Também a ~10 quadros/s há ~6 tiques de física por quadro desenhado.

| medida (ms por quadro desenhado) | 4 Marretões oficiais | 4 articulados, 1ª medida | 4 articulados, depois da correção |
|---|---|---|---|
| CPU do jogo, média | 28,9 | 47,2 | 38,6 |
| CPU do jogo, p99 | 56,5 | 182,7 | 68,6 |
| rig, lógica (média / p99 / máx) | — | 20,9 / 145 / 210 | 7,1 / 16,5 / 21,8 |
| rig, desenho (média) | (dentro de draw_robos ≈ 4) | — | 4,7 |

- Bloqueador achado e resolvido: a busca de contato da marreta foi feita para o alvo do laboratório, que está sempre ao alcance. No jogo, com alvo fora do alcance, ela varria até 1.799 poses num quadro (picos de 60–73 ms por Marretão). Agora, só no jogo:
  - alvo fora do alcance da marreta → sem correção;
  - teto de 80 avaliações;
  - uma busca por golpe e posição do alvo.
  Pico por rig e tique: ≤ 6 ms nesta máquina.
- Custo por tique, por Marretão articulado: ~0,3–0,4 ms nesta máquina (`--so=rc05`: 0,34–0,39 ms). O visual oficial fica em ~0,03 ms. O desenho custa quase o mesmo do oficial.
- O teste `--so=rig` tem um limite de 0,25 ms. Ele deu 0,26–0,29 ms nesta máquina hoje, mas a versão anterior à RC05 (4a02887) também deu 0,269 ms na mesma máquina e hora. Isso é variação da máquina, não regressão. Nada foi relaxado.
- Pendente: medir num PC de jogo de verdade (Windows, GPU) com 4 Marretões articulados.

## 7. Fechamento
**Testes (Linux, xvfb + opengl3, 2026-12-04):**
- Bateria completa: **734 verificações ok, 0 falhas** (`RESULTADO: OK`, 61 grupos). Os únicos `ERROR` no log são esperados ou antigos:
  - JSON quebrado de propósito no teste do perfil;
  - "Invalid polygon data" (9×), que vem de `spells.gd`, não do rig;
  - avisos de saída da Godot.
- `--so=rc05`: 8/8 no editor e no binário Linux exportado. Custo de 0,35 ms por quadro na bateria.
- Regressão das versões antigas: AxC, C2xC3, C3xC31 e C31xR1 têm telemetria **idêntica** à referência (sha conferido).
- `--so=rig`: a física com o rig é idêntica à atual (0,0000 px). O custo deu 0,238 ms (limite 0,25) na bateria; ver §6 sobre a variação desta máquina.

**O que dá para fazer agora:** jogar o Derruba com o Marretão articulado (`--rc05`) ou comparar P1 articulado × P2 oficial na mesma partida (`--rc05=1`). Isso cobre correr, frear, virar, pular, cair, pousar, o rápido, o pesado, o carregado, a esquiva própria, levar dano, ser arremessado e se recuperar. Nos estados sem pose, o corpo oficial assume (§2).

**O que falta:**
- R1 a R7 (§4). O mais visível é a proporção mais alta e esguia que a do oficial (R1). Ela também torna seco o corte para o corpo oficial nas reservas.
- Medir num PC de jogo e rodar o `.exe` no Windows.
- Uma partida jogada à mão com controle. Nada disso foi feito aqui.

**Decisão do usuário:** se o articulado segue para virar o Marretão oficial, e qual pendência vem primeiro. A recomendação é a R1 (proporção), porque melhora a leitura e as reservas ao mesmo tempo.
