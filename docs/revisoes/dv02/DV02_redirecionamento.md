# DV02 — Redirecionamento artístico e encerramento dos experimentos anteriores (2026-12-05)

Pedido da direção do projeto (texto do usuário, resumido sem perder nada que vire regra) e o que foi feito.

## 1. Decisão
- A direção artística dos personagens usada até agora foi **descontinuada**: não atingiu a qualidade visual, a
  expressividade e a personalidade pretendidas. Não continuar refinando aquele modelo.
- **Desconsiderar o Marretão MP13** (pacote MP13, bibliotecas MP11 e MP12). Exclusão autorizada do que for exclusivo dele
  (sprites, montagens, esqueletos específicos, animações, cenas de demonstração, scripts descartáveis, derivados,
  ferramentas exclusivas, temporários) — depois de conferir dependências com o estável. Preservar o histórico do GitHub,
  o estável, o combate e tudo que é compartilhado.

## 2. O que se preserva (técnica)
Animação esquelética, hierarquia, pivôs e articulações, IK, empunhadura, sincronia animação × combate, responsividade,
transições, secundário, ferramentas de teste e captura, regressões. **Não começamos tecnicamente do zero; abandonamos a
aparência e a linguagem corporal.** → `docs/manuais/rig.md`.

## 3. Nova direção (resumo; regra prática no topo de `docs/estilo_visual.md`)
- Referência de PRINCÍPIOS: **Ultimate Chicken Horse** — simplicidade gráfica, expressividade corporal, humor físico,
  silhuetas reconhecíveis, movimento cartunesco, legibilidade no multiplayer, elasticidade dos membros, personalidade ao
  se mover. **Não copiar** personagens, arte, animações, nomes ou logotipos.
- Universo: **pequenos robôs operários** briguentos, desajeitados, engraçados, improvisados e absurdamente determinados a
  destruir coisas — não máquinas de combate sofisticadas.
- Personagem: cabeça grande, corpo compacto, membros flexíveis, botas exageradas, ferramenta desproporcional, expressões
  simples, contornos orgânicos, cores chapadas, poucos detalhes mecânicos, silhueta forte, identidade original. Humor no
  design e no movimento.
- Animação: corridas exageradas, freadas desajeitadas, saltos expressivos, compressão e extensão, braços e pernas
  elásticos, perda momentânea de equilíbrio, reações engraçadas a impactos, antecipações, recuperações naturais,
  secundário dos acessórios, rosto dinâmico, **leveza do robô × peso exagerado da ferramenta**. A física visual ajuda a
  diversão sem tirar precisão do controle nem profundidade do combate.
- Objetivo: "pequenos robôs idiotas brigando, destruindo cenários e provocando situações absurdas e divertidas".
  Simplicidade visual para ter MAIS qualidade de animação, não menos qualidade artística.

## 4. Nova metodologia (obrigatória para personagem)
1. Conceito visual simples → 2. montagem articulável mínima → 3. demonstração curta de movimento → 4. avaliar em escala
real de jogo → 5. validar personalidade e movimento → 6. só então ampliar a biblioteca de animações.
Resultados visuais concretos e experimentos jogáveis; sem ciclos de refinamentos isolados, relatórios excessivos nem
otimização prematura. **Nada de personagem definitivo agora:** a direção de arte manda o conceito simplificado do
Marretão; até lá, não produzir visual novo de personagem.

## 5. Execução (2026-12-05)
- **Dependências conferidas:** o gancho `vis.rig_ext` (RC05), a arena `levels/rig_lab.lvl` e o `alvo_treino.gd` (RC03)
  são anteriores e compartilhados — ficaram. Nada do estável dependia do MP13.
- **Removido** (último estado completo no commit `798fff9`; recuperar com `git show 798fff9:<caminho>`):
  `art/src/mp13/` (pacote MP11/MP12 + `calibra.py`, `deriva.py`, `prancha_derivados.py`), `art/out/mp13/`,
  `game/assets/robo/mp13/`, `game/player/rig/rig_mp13.gd`, `data/rigs/marretao_mp13.json`, `game/tests/mp13_lab.gd`,
  `out/videos/mp13_*.mp4`, flag `--mp13`/`--mp13lab`, teste `--so=mp13`, lançadores `MP13-*.bat`, pacote
  `Bota-Abaixo-MP13-Marretao.zip` (fora do git).
- **Convertido em ferramenta geral:** a captura `mp13_cap.gd` → `game/tests/cap_ab.gd` (`--capab=DIR --capab-rig=rc05`),
  A/B estável × experimental com os mesmos comandos e prova de física idêntica.
- **Mantido como histórico** (não apagado): registro `docs/revisoes/mp13_marretao_articulado.md`, linha de desempenho
  em `docs/manuais/desempenho.md` §5, linhas RC03–RC05 e DV01 (código, rigs, pranchas, vídeos — não estavam na lista de
  exclusão; a DV01 fica encerrada, sem continuação).
- **Testes (Linux, xvfb):** `--so=rc05` OK; captura `--capab --capab-rig=rc05` com 1139 quadros e física idêntica (0
  diferenças); `tools/anim.py regressao` OK; bateria completa 657 ok / 0 falhas até o limite de 50 min, e o resto por
  `--so=` com 2 falhas que **já existiam antes da limpeza**: (1) `renascer` cena 2 perde 1 vida em 2 de 30 quando roda depois
  de fachada/moderada/limpa/mecanismos — sozinho passa, e a versão `798fff9` falha igual, nos mesmos pontos; (2) custo do
  rig RC05 0,273 ms contra o limite de 0,25 (variação desta máquina, já registrada no registro da RC05).
- Documentação: `docs/estilo_visual.md` (topo), `docs/manuais/personagem.md`, `docs/manuais/rig.md`, `docs/decisoes.md`,
  skills de personagem/estilo/animação e o agente artista-personagens apontam para cá; BASTAO e ESTADO atualizados.
