---
name: direcao-animacao
description: "Direção de animação 2D do BOTA-ABAIXO: estudar referências, construir poses-chave por quadro no relógio do motor, controlar timing/spacing, peso e contato e revisar em vídeo personagens articulados antes de integrar no jogo. Usar ao analisar ou criar animações do rig (RC03/RC04), especialmente o Marretão."
---

# Direção de animação 2D — BOTA-ABAIXO

> **DV02 (2026-12-05):** a linguagem corporal das linhas RC03–RC05/MP13 foi descartada; a técnica abaixo (relógio do
> motor, contato, IK, captura, regressão) fica — resumo em `docs/manuais/rig.md`. Movimento novo: cartunesco e vivo
> (squash & stretch, membros elásticos, perda de equilíbrio, reações engraçadas; robô leve × ferramenta pesada), na
> metodologia DV02: montagem mínima → demo curta → escala real → validar → só então ampliar.


Antes de programar, leia o material de pesquisa do projeto e a **fonte visual real**. Especifique o movimento por **intenção, silhueta, contatos e tempos**; o rig é um meio de execução, não o diretor criativo.

## 1. Princípios gerais (valem para qualquer robô e ação)
- **O motor manda no tempo** (`robot.gd`, só leitura): o contato da animação é o quadro lógico do acerto; hitstop, cancelamento e devolução do controle vêm do motor. A animação nunca tem relógio próprio e cede no quadro em que o motor libera.
- **Pose por quadro no espaço visível; IK só para contato** (mãos nas pegas, pés no apoio, face no alvo no acerto).
- **Regra de ouro:** no quadro do acerto a FACE da ferramenta toca o alvo; a continuação vem depois.
- **Depois do contato, nenhuma silhueta parecida com a de ataque** (caos legível: os outros leem como 2º golpe).
- **Giros e velocidades medidos NA TELA** (a virada espelha o rig); objeto pesado não para nem inverte num quadro sem colisão que explique.
- **Problema de posição se resolve com posição, não com curva de tempo.**
- **Números são filtros; a imagem decide.** Avalie a 1× com efeitos antes do lento (o lento é diagnóstico).

## 2. Do Marretão (contexto, não regra para os outros robôs)
Pesado acerta em **N+24** (carga: presa em N+20, acerta 3 quadros depois da soltura); rápido em **N+2**. Cabo de 51 px, duas pegas, golpe por cima (impacto I01, preparo P04), volta POR BAIXO, rebote 15/13/12°/q, IK de contato ≤ 30° com soltura em 3 quadros, saída na tela a 25°/q. Fontes: `art/src/rc04/poses_pesado.py` → `data/rigs/marretao_rc04*.json`.

## 3. Experimental (hipóteses, não use como regra)
Saída em dois tempos (`saida_tela`: resolve o molinete mas gera D2/D5/D9); rebote espalhado como receita de peso; busca local com cortes fixos; recuperação contra alvo imóvel × alvo que reage. Detalhes: `docs/revisoes/rc04_f2_retrospectiva.md` §2.

## 4. Ferramentas (F2.0) — `tools/anim.py`, a Godot headless é a fonte de verdade
- `regressao` (~31 s) antes e depois de mexer em qualquer coisa do rig/animação: integridade das versões A, C, C2, C3, C3.1 + telemetria-ouro + invariantes (A) / tolerâncias (B) / defeitos conhecidos "não piorar" (C) / diferença (D). Ela também roda dentro de `--autotest`. **Versão nova = arquivo novo** em `data/rigs/` + caso novo em `tests/anim_ref/rc04.json`; nunca edite uma versão congelada. Atualizar referência só com `--atualizar` depois de mudança aprovada, com o motivo no registro.
- `rodar` (telemetria ~11 s; `--quadros --so "<situações>"` = captura curta para o blocking; captura completa só para a candidata), `medir`, `comparar`, `folhas`, `videos` (`--lento`, `--jogo`), `revisao` (pacote do revisor), `auditoria` (vídeo e folhas OFICIAL × LAB por trecho, roteiro `f21`, `RIG_LAYOUT=oficial`), `lancadores` + `ZIP=` no `tools/exportar.sh`, `binario` (binário Linux × editor; o `.exe` NÃO é executado aqui: diga isso).
- A réplica Python (`art/src/rc04/trilha.py`) e os scripts da F1 estão **congelados**: não use para decidir; só para reproduzir estudos antigos.
- Formato de ação (preliminar, MET03): `docs/revisoes/rc04_f20_infraestrutura.md` §7. Pendências: `docs/pendencias_animacao.md`.
- **Formato de ação implementado (F2.2, piloto = golpe rápido):** `modo: "acao"` no `rig_novo.gd` (`_acao_quadro`, `_acao_ik` pela face inteira, `_acao_alcance`, chave `inicio`, `sem_recuo`); poses geradas por `art/src/rc04/poses_rapido.py` (o gerador espelha a correção de alcance do rig). Critérios por situação: `anim.py rapido DIR [--csv]`. Três telas: `--layout tres` + `auditoria --paineis OFICIAL:0,C3.1:640,R1:1280 --larg 640 --todos` (`--recorte`, `--lento`). Registro: `docs/revisoes/rc04_f22_ataque_rapido.md`.

## Procedimento
1. Verifique o escopo aprovado, a branch e as tarefas reservadas do `docs/BASTAO.md`. Não modifique outros robôs sem aprovação; hoje **somente Marretão**.
2. Liste quais vídeos/imagens foram abertos; não afirme ter estudado mídia inacessível.
3. Estude o movimento de referência em tempo real e nos quadros críticos. Para cada decisão, indique **referência e limitação**.
4. Blocking nas batidas que a ação pede (o pesado usou 5: antecipação, carga, aceleração, contato, recuperação; uma ação curta pode ter menos). Silhueta a **1×**, com captura curta.
5. `anim.py regressao` + `medir/comparar` no relógio do motor: tick do comando, impacto lógico, hitstop, devolução do controle, interrupções. **Nunca alterar a física para corrigir o vídeo sem aprovação separada.**
6. A × B na mesma rodada, mesma câmera/escala/input/alvo (`RIG_LAYOUT=ac` limpo, `ac_juntas` depuração). Vídeo normal **antes** do lento.
7. Verifique pegas, pé de apoio, centro de massa, arco e velocidade da **face**, reação e transições, olhando os quadros ampliados (não só números).
8. `anim.py revisao` → `revisor-animacao` (rubrica 0–4; o que o material não mostra fica NÃO INSPECIONADO). O revisor não modifica nada.
9. O usuário é o único que aprova qualidade artística e expansão. Não autorize outro personagem com base em testes matemáticos.

## Fontes auxiliares
- Pesquisas/links: `references/fontes.md` · Checklist: `references/checklist.md` · Rubrica de 10 eixos: `references/rubrica.md`

## Não fazer
Não criar 20 animações antes de validar um pesado. Não compensar rigidez só com `sin()`, molas ou oscilações. Não copiar imagem de obra comercial. Não declarar animação "profissional" sem evidência visual controlável. Não transformar defeito conhecido em padrão (os limites da classe C são "não piorar", não meta). Não escrever ferramenta antes de o problema aparecer duas vezes.
