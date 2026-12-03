---
name: direcao-animacao
description: "Direção de animação 2D do BOTA-ABAIXO: estudar referências, construir poses-chave por quadro no relógio do motor, controlar timing/spacing, peso e contato e revisar em vídeo personagens articulados antes de integrar no jogo. Usar ao analisar ou criar animações do rig (RC03/RC04), especialmente o Marretão."
---

# Direção de animação 2D — BOTA-ABAIXO

Antes de programar, leia o material de pesquisa do projeto e a **fonte visual real**. Especifique o movimento por **intenção, silhueta, contatos e tempos**; o rig é um meio de execução, não o diretor criativo.

## Regras do projeto (RC04)
- **O relógio do golpe é o do MOTOR** (`robot.gd`, só leitura): pesado acerta em **N+24** (`try_attack`), rápido em **N+2**; na carga a pose fica presa em **N+20** e a soltura acerta 3 quadros depois; o congelamento (hitstop) é o do motor. A animação nunca tem relógio próprio.
- **Pose escrita no espaço visível, quadro a quadro; IK só para contatos** (mãos nas pegas, pés no apoio, face no alvo no quadro do acerto). Fonte das poses: `art/src/rc04/poses_pesado.py` → `data/rigs/marretao_rc04.json`; réplica Python do rig: `art/src/rc04/trilha.py` (teste de igualdade réplica × motor ≤ 1 px).
- **Regra de ouro:** no quadro do acerto a FACE da ferramenta toca o alvo; a continuação vem depois.
- Registro do experimento e números medidos: `docs/revisoes/rc04_marretada.md`.

## Procedimento
1. Verifique o escopo aprovado, a branch e as tarefas reservadas do `docs/BASTAO.md`. Não modifique outros robôs; neste trabalho, **somente Marretão**.
2. Liste quais vídeos/imagens foram abertos; não afirme ter estudado mídia inacessível.
3. Estude o movimento de referência em tempo real e nos frames críticos. Para cada decisão, indique **referência e limitação** (link/tempo/atribuição).
4. Proponha blocking em 5 batidas: antecipação, carga, aceleração, contato, recuperação. Avalie a silhueta a **1x**.
5. Valide timing com o motor: tick de input, impacto lógico, animação renderizada, hitstop (`--rig04=DIR` grava quadros + `telemetria.csv`). **Nunca alterar a física para corrigir o vídeo sem aprovação separada.**
6. Compare A/B preservando câmera, escala, personagem, input, alvo e quadros (`RIG_LAYOUT=ac` limpo, `ac_juntas` depuração). Analise vídeo normal **antes** do lento.
7. Verifique membros/pegas, pé de apoio, centro de massa aproximado, arco e velocidade da **face** da marreta (`art/src/rc04/curva_face.py`), reação e transições.
8. Solicite revisão independente via `revisor-animacao` após preparar os PNGs e vídeos. Revisor não deve modificar o trabalho.
9. O usuário é o único que aprova qualidade artística e expansão. Não autorize outro personagem ou jogo principal com base em testes matemáticos.

## Fontes auxiliares
- Pesquisas/links: `references/fontes.md`
- Checklist: `references/checklist.md`
- Rubrica de 10 eixos: `references/rubrica.md`

## Não fazer
Não criar 20 animações antes de validar um pesado. Não compensar rigidez apenas com `sin()`, molas ou oscilações. Não copiar imagem de obra comercial para o jogo. Não declarar animação “profissional” sem evidência visual controlável.
