# Análise quadro a quadro — Stick Fight e Brawlhalla (2026-12-13)

**Pedido do usuário:** "analisa cada framezinho… a gente vai precisar criar o nosso sistema próprio baseado nisso.
Eu quero tanta fluidez no nosso jogo quanto no jogo deles." Entra na etapa C0/C1 do `protocolo_combate.md`.

**Material:** os 2 vídeos que o usuário enviou (os links do YouTube não abrem daqui).
- **Stick Fight:** gravação de tela a **60 qps reais** (1 quadro = 1 tick). Usei 27 s de jogo, 1.640 quadros.
- **Brawlhalla:** gravação de celular de uma transmissão, **~30 qps irregulares**, com o boneco em ~22 px. Usei ~63 s, 2.023 quadros.
  Os tempos têm erro de ±33 ms (±2 ticks). Pose fina não dá para ler; ritmo, efeitos, cores e trajetórias dão.

**Pranchas anotadas:**
- `analise_referencias/1_stick_fight.png`: chute tick a tick, flash de dano, fim de rodada.
- `analise_referencias/2_brawlhalla.png`: investida, rajada, golpe para cima, rastros.

São só estudo interno de ritmo e efeitos: nada de personagem, nome ou cenário entra no jogo.

## 1. Números medidos (em ticks de 60/s)

| O quê | Stick Fight | Brawlhalla | Nós hoje (`controller.json`) |
|---|---|---|---|
| Golpe leve completo | **~10 t**: prep 2 · estica 2 · **segura esticado 3** · volta 2 | rajada com 1 acerto a cada **4–6 t** | prep 3 · ativo 4 · recupera 8 = **15 t** |
| Congelada no acerto (hitstop) | **0**: o jogo nunca para | 0 quadros repetidos no jogo; se existir, ≤ 2–3 t (não mensurável a 30 qps) | leve 2 t · pesado 5 t · máx 8 t |
| Cor de quem apanha | **corpo todo vermelho ~7 t** | **silhueta amarela sólida o tempo todo preso no golpe**: 12–26 t; volta à cor ao ser lançado | clarão 0,08 s (5 t) + inclina + cara de susto (`robot_visual.gd`) |
| Faísca do impacto | chama 1–3 t + faíscas que ficam **30+ t** no ar | **estrela branca 4–6 t** | efeitos do `arena_fx` (não medidos aqui) |
| Traço do golpe (smear) | não tem (física) | **lua crescente / disco grosso**, fica **8–16 t** esmaecendo, mais que o golpe | não existe no jogo (só no estudo da capivara) |
| Arremesso | sai rápido, membros soltos (boneco de pano) | sobe rápido, **freia e "boia" no topo 8–12 t**, depois cai | arco do Amassômetro |
| Marcas de movimento | **poeira branca em cada passo e pouso** | rastro branco no dash ~20 t; "respingo" do pulo ~16 t | poeira em pouso/corrida |
| Câmera | arena fixa (os zooms do vídeo são **edição do youtuber**: o rosto aumenta junto) | anda e aproxima **sem parar**, enquadrando os 2 | arena fixa + tremor |
| Início de rodada | "3, 2, 1" com **~19 t por número** + "FIGHT" ~18 t; ≈ 1,4 s até o controle | — | (ver modo) |
| Fim de rodada | palavra cresce em **~8 t** + **câmera lenta ~0,7 s** | — | (ver modo) |

## 2. De onde vem a fluidez deles (o que dá para copiar como TÉCNICA)

1. **Nada fica parado durante uma ação.** No Stick Fight não há um único quadro repetido em ação: é física, cada tick
   é diferente. No Brawlhalla a animação é de esqueleto (peças) mostrada a 60/s. A sensação de "liso" vem de **imagem
   nova em todo tick**, e não de mais desenhos-chave.
2. **O golpe leve é curto e "segura" a pose esticada.** No chute, o membro chega esticado em 2 ticks e **fica** 3 ticks.
   É esse segurar que o olho lê como "acertou". Depois volta em 2–3 ticks.
3. **O efeito dura mais que o golpe.** A lua crescente do Brawlhalla continua 8–16 ticks depois que a arma passou.
   O jogador vê o caminho do golpe mesmo tendo durado 4 ticks.
4. **Quem apanha muda de cor inteiro.** No Stick Fight é vermelho por ~7 t. No Brawlhalla é amarelo sólido enquanto
   estiver preso no combo. Isso é **caos legível** em 1 olhada: você sabe quem está apanhando e até quando.
5. **Pouca ou nenhuma congelada.** Nenhum dos dois para o jogo no acerto. O peso vem da cor, da estrela, do empurrão
   imediato e do tremor, sem freezes.
6. **Combo = acertos rápidos que seguram o alvo, e o último lança.** No Brawlhalla, a rajada acerta a cada 4–6 t e o
   alvo é empurrado devagar; só o golpe final lança.
7. **O arremesso "boia" no topo.** O alvo sobe rápido, freia e fica 8–12 t quase parado antes de cair. É a janela para
   o atacante perseguir: de onde nasce a troca no ar.
8. **Todo começo de movimento deixa marca.** Poeira em cada passo e pouso, rastro no dash, respingo no pulo.
   Faz parecer rápido mesmo com o boneco pequeno.
9. **Movimento secundário.** No Stick Fight, braços e cabeça atrasam e balançam sozinhos (inércia), e o braço da frente
   vai para trás no chute (contrapeso). Isso dá vida sem desenhar nada a mais.
10. **Ritmo de rodada enxuto.** Contagem rápida (~0,3 s por número) e um fim de rodada com palavra que cresce e
   câmera lenta. Celebra sem parar o jogo muito tempo.

## 3. O que isso muda no NOSSO sistema (proposta para a bíblia C1)

- **Animação dos golpes a 60/s, gerada por interpolação.** A capivara é um boneco de curvas paramétrico, então podemos
  coreografar 4–6 poses-chave por golpe e gerar **um desenho por tick** interpolando com curva de aceleração. Isso
  resolve "aumentar os quadros" sem desenhar à mão cada quadro. Locomoção pode ficar em 30/s.
- **Leve com cerca de 10–12 t:**
  - prep 2–3
  - ativo 2–3
  - **segura 3**: a pose esticada fica parada só na posição da ferramenta, mas orelha, braço livre e corpo continuam se mexendo
  - volta 3
- **Encadear a partir do "segura".** O próximo golpe do combo pode começar já na fase de segurar. Hoje a janela de
  combo é 24 t e cada golpe tem 15 t: fica lento perto da rajada de 4–6 t deles.
- **Silhueta de dano:** quem apanha vira silhueta **creme/branca (papel)** enquanto estiver atordoado, e volta à cor ao
  ser lançado. Cor única para os 4 jogadores, legível sobre qualquer fundo.
- **Traço do golpe = forma grossa da trajetória da marreta**, em papel e giz: crescente, disco, faixa. Fica 8–12 t
  esmaecendo, com borda na cor do jogador.
- **Congelada baixa:** leve 0–2 t e pesado 4–6 t, porque o "pá" do pesado merece. O peso vem de cor + estrela + tremor + empurrão.
- **Arremesso com "boia" no topo** (8–12 t) para permitir perseguição no ar.
- **Marcas de movimento:**
  - poeira de passo (a cada 2 passos)
  - rastro na esquiva/dash
  - respingo de giz no pulo e no pouso
- **Movimento secundário** em orelhas, ferramenta e braço livre, com atraso de 1–3 t (o `anima.py` já faz 1 tick).
- **Câmera fixa** (arena 30×16 e 4 jogadores na mesma tela), só com tremor. Não copiamos o zoom do Brawlhalla.

**Sobre as decisões pendentes (§9 do protocolo):** o que vimos no Brawlhalla é exatamente a matriz de direções.
Exemplos: golpe para cima que lança, investida, rajada, corte no chão. Isso **reforça a opção B**. O Stick Fight mostra
que, mesmo com poucos golpes, a graça vem da reação física do alvo, o que reforça a **silhueta de dano + arremesso com boia**.

## 4. Limites honestos
- O Brawlhalla está a ~30 qps, pequeno e recomprimido. Não dá para contar o preparo exato de cada golpe nem ver se há
  congelada de 1–2 ticks. Os números de efeito, cor e trajetória são confiáveis (±2 t).
- O Stick Fight é física pura (boneco de pano). Copiamos o **ritmo e os efeitos**, não o método: perderíamos o desenho
  e o controle fino.
- Os zooms e o rosto no vídeo do Stick Fight são da edição do canal, não do jogo.
