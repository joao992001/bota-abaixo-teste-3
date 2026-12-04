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
- R1. Troca rig ↔ oficial nas reservas é um corte seco: as proporções diferem (cabeça do rig 0,21 × 0,25 do oficial; o articulado é mais alto).
- R2. Escorregar na parede usa a pose de queda (sem mão/pé na parede).
- R3. Pose de pendurar/subir borda e de segurar arma de spell não existem no rig (por isso a reserva).
- R4. O custo do rig no jogo é maior que o do oficial (ver §6).
- R5. Herdados: limitações do R1 (F2.2) e da C3.1 (F1.5) continuam valendo (`rc04_f22_ataque_rapido.md`, `rc04_f15_c31.md`).

**Refinamentos (não viram fase nova):**
- piscar deixa a viseira vazia num quadro;
- a antena não "murcha" com o dano como no oficial;
- a marreta arrastada fica um pouco demais no chão depois da esquiva;
- a esquiva aérea ainda não foi ajustada olhando vídeo;
- o rastro usa a cor do jogador clareada, enquanto o oficial usa o próprio desenho.

## 5. Evidências
Ver §7 (preenchido no fechamento).

## 6. Desempenho
Ver §7.

## 7. Fechamento
(preenchido ao final da etapa)
