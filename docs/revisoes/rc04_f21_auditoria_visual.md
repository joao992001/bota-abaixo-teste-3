# RC04 · F2.1 — Auditoria visual integral do Marretão

**Data:** 2026-12-04 · **Tipo:** só diagnóstico (nenhuma animação nova ou alterada; combate, hitboxes e controller intocados).
**Executado:** Linux x86_64, Godot 4.7.1 headless (captura) e binário Linux exportado (abre o laboratório no layout novo
por 120 quadros, sem erro). **Não executado:** o `.exe` do Windows; nenhum teste jogável manual. Por isso não há notas de
responsividade.

## 1. Entregas
| # | Entrega | Onde |
|---|---|---|
| 1 | Vídeo geral 60 fps, escala do jogo 1:1, blocos A/B/C com legenda discreta (58 trechos, 48 s) | `out/videos/rc04_f21_auditoria_60fps.mp4` |
| 2 | Oficial × experimental: no mesmo vídeo, OFICIAL em cima e LAB C3.1 embaixo, com o mesmo input | idem + `art/out/rc04/f21/folhas/` (8 amostras por trecho) + `INDICE.md` |
| 3 | Build controlável | `RC04-F21-Oficial-x-C31.bat` no zip `Bota-Abaixo-RC04-F21-Marretao.zip`; a tecla 7 alterna os layouts (`ac → ac_juntas → c_jogo → oficial`) |
| 4–8 | Inventário, classificação A–E, parecer, ficha do rápido, recomendação | §2–§7 |

**Como reproduzir:**
```
RIG04_RES=1920 anim.py rodar --a C3 --c C3.1 --roteiro f21 --layout oficial --quadros
anim.py auditoria
```

**Adaptações mínimas, só no ambiente de teste:**
- novo layout `oficial` no `rig_lab.gd`:
  - o robô oficial ganha um alvo de treino próprio, e o boneco fica invisível, servindo só de corpo para o acerto;
  - o piscar de invulnerabilidade é zerado fora do atordoamento;
- novo roteiro `f21` no `driver.gd`;
- subcomando `auditoria` no `anim.py`.

A regressão A/C…C3.1 foi rodada depois das adaptações: **OK** (hashes inalterados; D3/D4/D5 sem piora).

## 2. Inventário (A = no jogo oficial · B = no laboratório · C = incompleto ou ausente)
Ação simulada não conta como animação existente: onde o LAB não tem animação própria, a ação está em C.

### Movimento
| Ação | A · Oficial (`robot_visual.gd`, procedural, igual para os 5 robôs + GAIT por robô) | B · Laboratório (rig P1.1 + C3.1) | C · Ausente ou incompleto |
|---|---|---|---|
| Guarda | balanço; marreta no ombro | pose de operário, marreta atrás em diagonal | — |
| Andar e correr | ciclo GAIT (passada 46) | ciclo do rig, tronco inclinado | — |
| Frenagem | inclinação e poeira | passada longa e assenta | — |
| Virada | espelha (passa por um quadro de costas) | espelha; cabo "de papel" no meio da virada | ferramenta sem volume na virada (LAB) |
| Salto, queda e aterrissagem | `stretch`, `land` com poeira | salto com pernas retas; aterrissagem agachada | antecipação do salto (LAB); pulo duplo não capturado |

### Combate
| Ação | A · Oficial | B · Laboratório | C · Ausente ou incompleto |
|---|---|---|---|
| Rápido | varredura baixa com anel | swing por cima, formato P2/RC03 | contato visual sincronizado (LAB, §5) |
| Pesado | levantada e golpe baixo com rastro | C3.1 (referência experimental) | — |
| Carregado | aura de brilho na carga | pose presa em N+20; acerta 3 q depois | — |
| Erro | mesma varredura do acerto | pesado crava no chão; rápido sem arco | erro rápido próprio (LAB) |
| Esquiva e cancelamento | mergulho com rastro-fantasma (`dodge`, `heavy_cancel`) | **não existe**: mistura com locomoção | **esquiva inteira (LAB)** |

### Reações
| Ação | A · Oficial | B · Laboratório | C · Ausente ou incompleto |
|---|---|---|---|
| Dano de frente e nas costas | `hurt` (encolhe, rosto de dor) | reação leve RC03; nas costas abre com uma pose quase deitada | estrela de impacto solta no ar (LAB) |
| Arremesso e recuperação | `launch`: capota no ar e levanta | inclina no ar, arrasta a marreta e a ergue na vertical | capotagem; recuperação sem "mastro" (LAB) |

### Não capturados (E)
- pulo duplo;
- golpes direcionais (cima, baixo no ar, investida);
- 3º golpe do combo;
- parede e borda;
- `denied`.

## 3. Classificação A–E
**Legenda:** A Preservar · B Refinar · C Reconstruir · D Desenvolver · E Não avaliada. Para cada ação vale a coluna da versão que existe.

### Bloco A · Movimentação
| Ação | Oficial | LAB | Motivo |
|---|---|---|---|
| Guarda | A | B | Oficial: coeso e legível. LAB: tem mais peso, mas a cabeça da marreta disputa com a cabeça do robô a 1× |
| Passos e virada | B | B | Oficial: esconde o rosto na virada. LAB: cabo de perfil fino e vertical (q78, q96, q205), por causa do espelhamento do rig plano |
| Corrida | A | B | LAB: mais peso. Oficial: lê melhor a 1× |
| Frenagem | A | A | Assenta sem escorregar |
| Salto | A | B | LAB: sobe sem agachar antes, com pernas retas (parece levitar) |
| Queda e aterrissagem | B | A | LAB: compressão funda dá peso. Oficial: compressão pouco visível |

### Bloco B · Combate e reações
| Ação | Oficial | LAB | Motivo |
|---|---|---|---|
| Rápido (acerto) | B | **C** | LAB: dessincronia medida (§5); o VFX nasce no topo do cabo. Oficial: na amostra do acerto a marreta aparece atrás do corpo; conferir |
| Erro rápido | A | **C** | LAB: cabo vertical → horizontal → vertical, sem arco nem peso ("bandeira") |
| Pesado e carregado | B | **A** | C3.1 é a referência (não reaberta). Oficial: golpe baixo e lateral, sem leitura de "por cima" |
| Erro pesado | A | A | LAB: crava à frente com o corpo agachado |
| Esquiva (parado, para trás, cancelando o pesado) | A | **D** | Oficial: o eixo mais forte. LAB: não existe; lê como andar ou, no cancelamento, como golpe |
| Dano de frente | A | B | LAB: recua bem; a estrela fica longe do corpo |
| Dano nas costas | A | B | LAB: o 1º quadro, quase deitado, parece um estalo |
| Arremesso e recuperação | A | B | LAB: sem capotagem; termina com a marreta vertical ("mastro"), que lê como ataque |

### Bloco C · Continuidade
| Sequência | Oficial | LAB | Motivo |
|---|---|---|---|
| Guarda → corrida → frenagem; corrida → virada; corrida → salto → aterrissagem | A | B | LAB herda a virada de papel e o salto sem antecipação |
| Corrida → pesado | A | B | LAB q2240: a cabeça da marreta aparece atrás, na horizontal. Possível estalo; confirmar no vídeo |
| Corrida → rápido; rápido → anda | B | **C** | LAB: a marreta não chega ao alvo (mínimo de 45 px); o alvo reage sem toque |
| Pesado → esquiva | A | **D** | LAB: marreta vertical enquanto o corpo desliza |
| Dano → recuperação → corrida | A | B | LAB: "mastro" em q2796 antes de voltar à guarda |
| Pesado → anda para trás | E | E | Folha não revisada pelo revisor; só vista no vídeo |

**Sequências sem suporte:** nenhuma das pedidas falhou no motor. Duas ficaram sem animação própria do LAB, a esquiva e a recuperação específica do rápido; elas foram gravadas mesmo assim.

## 4. Identidade e parecer
**Leitura da direção (minha):**
- O **oficial** é um personagem coeso, mas genérico: o mesmo procedural dos 5 robôs, com o peso apoiado em efeitos (rastro, aura, capotagem), não no corpo.
- O **LAB** tem o peso que o oficial não tem no pesado, no erro pesado, nas aterrissagens e na corrida. Mas o rápido, o erro rápido, a esquiva e o fim do arremesso leem como outro personagem: leve, sem intenção, com o cabo "mastro".
- Hoje o Marretão do LAB **não** é o mesmo personagem em todas as ações.
- A dinâmica do pesado não deve ser imposta a tudo. Falta uma regra comum mais simples: a marreta sempre pesa, o cabo nunca fica vertical acima da cabeça fora do preparo do pesado, e a bacia carrega a ferramenta.

**Limite da comparação:** o LAB usa peças cinza neutras e o oficial usa a arte final. A diferença de material pesa contra o LAB na legibilidade a 1×. O LAB também é mais alto na tela (≈ 90 px com a marreta erguida, contra ≈ 70 px do oficial).

**Parecer independente (`revisor-animacao`, somente leitura; leu 27 folhas, não assistiu ao vídeo):**

| Eixo | Nota (0–4) |
|---|---|
| Intenção | 3 |
| Apoio | 3 |
| Corpo inteiro | 2 |
| Inércia | 2 |
| Contato | 1 (só o rápido; o pesado está ok) |
| Legibilidade | 2 |
| Recuperação | 3 |
| Continuidade | 2 |
| Qualidade visual | 2 |
| Responsividade | NÃO INSPECIONADO |

Os 3 defeitos mais graves para o revisor:
1. contato do rápido;
2. esquiva inexistente;
3. erro rápido e cabo "mastro".

Nas palavras do revisor: "o pesado é de um lenhador, e o rápido e o erro rápido são de um porta-bandeira". A classificação acima concorda com o revisor em tudo, exceto onde ele não abriu a folha (marcado E).

## 5. Ficha preliminar do ataque rápido (não desenvolvida)
**Intenção e função:**
- cutucão curto que segura o espaço e abre o combo de 3;
- deve ler como "a marreta saiu do ombro e voltou", nunca como um mini-pesado.

**Animação atual:**
- **Oficial:** varredura baixa com anel e volta ao ombro (~q+19).
- **LAB:** formato P2 do RC03, com relógio próprio em segundos; swing por cima com o cabo vertical.

**Contrato do motor** (`controller.json`, só leitura):
- tempos: preparo 0,05 s, ativo 0,06 s, recupera 0,13 s, recarga 0,06 s;
- alcance de 62 px; mov_mult 0,85; avanço de 170 px/s (+220 na investida);
- `try_attack` em **N+2**, hitstop em **N+3..N+5**;
- combo: janela de 0,4 s;
- direções: cima, baixo (no ar), corrida (investida, |vx| > 0,75·máx) e frente.

**Instante de contato:** N+2 (lógico).
- No LAB a cabeça da marreta está a **61 px** do alvo nesse quadro.
- O toque visual só vem em **N+10** e penetra até 9 px em N+11..16.
- Em "rápido → anda" ela nunca chega ao alvo (mínimo de 45 px).

**Cancelamentos:**
- a esquiva **não** cancela antes do acerto (`_can_dodge`), só depois dele;
- o 2º e o 3º golpe encadeiam dentro da janela do combo.

**Características desejadas:**
- a face toca o alvo em N+2 (regra de ouro);
- o VFX nasce na cabeça da marreta;
- arco curto, do ombro para frente-baixo, com 2 q de follow-through abaixo da horizontal;
- a bacia acompanha;
- volta à guarda no quadro em que o motor libera;
- silhueta distinta do pesado e da guarda a 1×;
- uma variante de erro sem "abanar".

**Recursos necessários do formato de ação (F2.0 §7):**
- `modo: "chaves"` com `relogio: "motor"`;
- trechos `preparo` (âncora N), `acerto` e `erro`;
- `eventos.contato` com IK curto e `face_no_alvo`;
- `vfx` ancorado no contato;
- `interrupcoes`: combo e esquiva após o acerto;
- variantes direcionais e de investida (ainda não previstas no §7: pendência).

**Critérios de avaliação:**
- distância face–alvo ≤ 8 px em N+2..N+5;
- nenhuma silhueta de ataque depois do contato;
- leitura a 1× ao lado do oficial;
- combo de 3 sem estalo;
- sem piorar as referências da regressão.

## 6. Pendências de infraestrutura (registradas, não investigadas)
- **Instabilidade do teste `renascer` na bateria completa** (F2.0 §8): falha esporádica, com bots sem semente; passa quando roda sozinho.
- **D3 precisa separar a aceleração do corpo da do cotovelo:** hoje mede o corpo, e o defeito visual é no cotovelo.
- **Limites da ferramenta para ações que não são o pesado:**
  - `anim.py medir` e `criterios` só conhecem o pesado;
  - o visual oficial não gera telemetria de juntas;
  - nas folhas, o recorte vertical fixo corta parte do salto (o vídeo cobre);
  - a flag `vfx` afeta os dois painéis;
  - o alvo do painel oficial é estático e não reage;
  - o rápido do LAB ainda usa o formato P2, com relógio próprio.

## 7. Recomendação
1. **Piloto do formato de ação = golpe rápido** (ficha §5), começando pelo contato em N+2 e pela variante de erro. É o defeito mais grave e o que mais quebra a identidade.
2. **Depois, a esquiva própria do LAB:** hoje é a maior lacuna. O mergulho do oficial é uma boa referência de leitura, mas não para copiar o tempo.
3. Refinos menores em lote, depois disso:
   - virada (volume da ferramenta);
   - antecipação do salto;
   - remover o "mastro" na recuperação do arremesso;
   - estrela de impacto ancorada no corpo.
4. **Preservar:** o C3.1, o erro pesado, as aterrissagens e a frenagem do LAB, e a esquiva e a capotagem do oficial como referência de leitura.

Tudo isto aguarda a avaliação da direção.
