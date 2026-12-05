# RC03 · Marretão — diagnóstico e plano de direção de animação (2026-12-03)

Avaliação do usuário sobre `rc03_marretao_2x2`: evolução técnica (pernas, apoios, golpes) reconhecida, **visual não
aprovado** — corpo superior rígido, peso pouco transferido, marreta sem massa, golpes pouco expressivos, transições
artificiais. Referência de princípio enviada: sequência clássica da marretada (abaixa → ergue com o corpo → arco acima da
cabeça → o corpo desce primeiro e a cabeça da marreta vem atrasada → impacto com o corpo dobrado; "1A NOT LIKE THIS" = só
os braços).

Prancha: `art/out/rc03/diagnostico_marretao.png` (quadros do vídeo avaliado, tela grande limpa).

## Diagnóstico (o que se vê)
1. **Tronco em bloco** — bacia, lombar e peito recebem UMA inclinação dividida em proporção fixa; sem arco/dobra, sem
   contra-rotação visível; cabeça sempre nivelada.
2. **Peso** — a freada não joga o peso à frente nem assenta com sobra; no ar o corpo fica ereto e as pernas retas do
   começo ao fim; o pouso é bom mas curto.
3. **Marreta sem massa** — colada no ombro na corrida (não quica com o passo), quase parada na freada, "hélice" horizontal
   na decolagem; mãos e cotovelos quase não mudam de lugar.
4. **Golpe rápido = só braço** — roda vertical na altura do ombro; bacia, pés e tronco parados; contato no canto do alvo.
5. **Golpe pesado** — carga sem arco nas costas e sem braços acima da cabeça; contato no alto do arco com o corpo ereto; a
   dobra forte aparece DEPOIS do contato; recuperação com tudo voltando junto.
6. **Transições** — virada = cartão achatado (corpo inteiro numa mola só); virada + golpe se somam sem ordem; o embalo da
   corrida some quando o golpe começa; golpe cancelado volta à guarda num quadro.

## Plano por canal (mesmo esqueleto; tudo em `data/rigs/marretao.json`)
| Canal | Ajuste | Por quê |
|---|---|---|
| Bacia | inclinação PRÓPRIA (`bacia_incl`), oposta ao peito; quique maior no contato/impulsão | arco (carga) e dobra (impacto) só existem se a bacia vai para o lado oposto do peito |
| Lombar | mais longa e visível; alvo próprio por chave; comprime no contato | a curva da coluna precisa aparecer entre bacia e peito |
| Peito | alvo próprio por chave; mola mais solta (sobra e assentamento) | o peito chega depois e passa um pouco: peso |
| Cintura escapular | limite ±5 → ±9 px; desce com a carga (pouso/freada); torção ×2 na corrida | ombros participando, contra-rotação legível |
| Cabeça | estabiliza menos (acompanha 40%); mira o alvo na carga; aceno no impacto | cabeça "viva", leitura de intenção |
| Mãos/braços | pivô deriva para onde a marreta puxa; chaves com mãos acima da cabeça (pesado) e estendidas à frente (contato) | cotovelos abrem/fecham: braços com trabalho |
| Marreta | quique a cada passo; inércia maior e mola mais lenta; limite menor na decolagem | massa visível sem virar hélice |
| Pernas | no ar encolhe no ápice e estica antes do pouso; passo de apoio com peso nos golpes | salto com arco; golpe apoiado |
| Virada | em camadas: cabeça → bacia → peito → marreta por cima (atrasada) | sobreposição em vez de cartão |
| Golpe rápido | giro do quadril para trás → passo curto → bacia gira primeiro → tronco entra → varredura na altura do peito → quique | corpo inteiro, contato no centro do alvo |
| Golpe pesado | mergulho → ARCO (mãos acima da cabeça, costas arqueadas, peso atrás) → corpo desce com a cabeça da marreta atrasada → contato com tronco dobrado e joelhos fundos → bacia sobe, tronco, braços, marreta por último | princípio da referência (antecipação, arrasto, impacto, recuperação em sucessão) |
| Transições | golpe cancelado sai por mistura (~0,1 s); embalo da corrida vira inclinação e passo de apoio do golpe | sem estalo, continuidade |

Ordem: coluna e cabeça → peso (freada, salto, pouso) → marreta e braços → virada → golpe rápido → golpe pesado →
transições → vídeos. Cada passo conferido em quadros do painel limpo antes do seguinte.

## Comparação
Mesmo roteiro de comandos (`RIG_ROTEIRO`). A versão avaliada fica guardada (`data/rigs/marretao_rc03a.json`; recursos novos
desligados quando a chave não existe) e roda lado a lado com a nova: vídeo **ANTERIOR × NOVO** (limpo, grande) e 2×2
(anterior limpo · novo limpo · novo com juntas · atual do jogo), normal e ¼.

Fora do escopo: reconstruir o rig, outros robôs, combate do jogo.

## Resultado (RC03b, 2026-12-03 — aguarda avaliação visual do usuário)
Plano aprovado com 8 diretrizes (articulação ≠ oscilação; tronco de verdade; braços+marreta em conjunto; virada sem
atraso fixo; pesado = referência; preservar; validação ANTERIOR × NOVO; só Marretão). Tudo em `data/rigs/marretao.json`.
- **Coluna/cabeça/peso:** peito com inércia própria (`peito_inercia`), lombar por chave, compensação bacia × peito, freada
  agacha e joga o peito à frente (`agacha_freio`), passo com impacto no peito/ombros/marreta (`*_passo`), pouso com
  tronco/ombro/cabeça (`pouso_*`), no ar encolhe no ápice (`ar_encolhe`, `ar_curva`).
- **Marreta e braços:** quica no passo, limite suave do desvio (`desvio_suave`), pegas nunca coladas no ombro
  (`pega_min`), alcance resolvido em 6 passes (mãos sempre nas pegas).
- **Virada:** cabeça e escala com mola própria (`virada_cab_f`, `virada_esc_min`); a virada não empurra a marreta
  (`ferr_ignora_virada`); o golpe sai no mesmo quadro.
- **Pesado:** mergulho → ARCO (costas arqueadas, mãos no alto, passo à frente) → o corpo desce primeiro com `curva_corpo`
  solta enquanto a marreta acelera atrasada → contato com tronco dobrado e joelhos fundos → cabeça da marreta no chão
  (estrela) → assenta → recupera em sucessão.
- **Rápido:** carga do quadril e marreta em pé → passo curto, quadril, lombar e peito entram → contato em 7 quadros.
- **Laboratório:** o alvo de treino flutuava 56 px (desenho e colisão) — corrigido; distâncias do roteiro reajustadas
  (o mesmo roteiro roda nas duas versões).
Vídeos: `out/videos/rc03b_marretao_{lado,2x2}{,_lento}.mp4` (lado = limpo grande; 2×2 = limpo + juntas).
