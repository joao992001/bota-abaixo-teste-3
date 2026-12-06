# DV01 — Direção visual do Marretão (proposta; nada integrado)

> **⏸ SUSPENSA em 2026-12-04 pelo usuário: proposta NÃO aprovada artisticamente.** A direção de arte do projeto assume a
> concepção visual dos personagens; nenhuma nova versão visual deve ser produzida até chegar o material aprovado, que
> será implementado tecnicamente na Godot. Este registro, o código e as saídas ficam preservados como histórico.
> Os vídeos e pranchas commitados foram gerados antes da regra `no_piso` (ainda mostram a marreta de B encostando
> abaixo do piso em alguns quadros); não foram regerados por causa da suspensão.

Pedido: dossiê `docs/revisoes/dv01/dossie/` ("um robô divertido, lutando e articulado"). A direção não aprovou o design
nem o movimento da RC05; a RC05 fica só como base técnica. **Nada foi integrado ao jogo**: motor, hitbox, regras,
controller e as versões A/C/C2/C3/C3.1/R1/RC05 estão intocados. Tudo é estudo em `art/src/dv01/` → `art/out/dv01/`.

## 1. Entregas

| Arquivo (`art/out/dv01/`) | O que mostra |
|---|---|
| `conceito_A.png`, `conceito_B.png`, `conceito_C.png` | guarda colorida 5×, corrida/golpe/reação 3,2×, silhuetas, as 4 poses a 1× no quadro real do Canteiro ao lado dos robôs oficiais |
| `comparativo_atual_x_propostas.png` | oficial × RC05 × A × B × C, guarda, sem efeitos, mesma cor P1, 3× e 1× na arena real |
| `demo_A.mp4`, `demo_B.mp4` | 5 s a 60 q/s: guarda → corrida → freada → rápido → pesado → esquiva → dano/arremesso → recupera → vira. Em cima 3× sem/com efeitos; embaixo 1× real sem/com efeitos |
| `demo_A_golpes_lento.mp4`, `demo_B_golpes_lento.mp4` | os dois golpes a ¼ de velocidade (15 q/s) |
| `demo_A_quadros.png`, `demo_B_quadros.png` | 9 quadros-chave com efeitos |
| `prova_rig_A.png` | peças explodidas com pivôs, esqueleto, ordem de desenho, juntas dobrando, mapa para o rig real |

Fontes: `art/src/dv01/dv01.py` (boneco de recorte + 3 conceitos), `pranchas.py`, `demo.py`, `prova_rig.py`.
Regerar: `python3 art/src/dv01/pranchas.py && python3 art/src/dv01/prova_rig.py && python3 art/src/dv01/demo.py A B`
(~5 min por vídeo em 4 processos; `demo.py --folhas A B` refaz só as folhas de quadros).

## 2. As três direções

- **A · Operário de brinquedo** — cabeção de tela (2 olhos grandes de luz, 8 expressões), capacete de obra com
  giroflex, tronco de feijão com cinto zebrado, manoplas creme, botas com sola laranja, marreta desproporcional.
  Personalidade: confiante, "deixa comigo". Altura na guarda 84 px.
- **B · Sucata carismática** — lata no pescoço sanfona com UMA lente grande (a íris âmbar é a expressão) e um olhinho,
  balde amassado de capacete, caldeira remendada com manômetro e chaminé, braço de pistão com garra × braço fino,
  pés diferentes, marreta de bloco de ferro num cano. Personalidade: improvisado e teimoso. Altura 96 px.
- **C · Atleta mecânico** — peito em V com faixa, ombreira numerada, capacete com viseira, joelheiras e luvas,
  base larga de lutador. Personalidade: competidor sério. Altura 85 px, a mais larga (85 px).

Leitura a 1× (comparativo, olhando a tela inteira): A — rosto de tela e capacete aparecem mesmo pequenos e a marreta
fica fora do rosto; B — balde e lente leem, remendo/rebites/manômetro somem; C — V do peito, viseira e botas leem, o
rosto vira uma faixa de luz. Oficial: compacto, olhos grandes, tronco pequeno e coberto pela marreta. RC05: alta e
fina, cabeça pequena.

## 3. Demo (A e B) — como foi feita e o que se aprendeu

Boneco de recorte em Python (mesma hierarquia do `rig_novo.gd`), **relógio do motor** (`controller.json` e
`robot.gd`, só leitura): rápido acerta em N+2 e congela até N+5; pesado prende a carga em N+20, acerta em N+24, congela
0,085 s; esquiva 0,17 s a 1080 px/s, vira no 1º quadro; corrida até 576 px/s. Poses escritas no espaço visível;
IK só para mãos no cabo e pés no chão. No quadro do acerto a face da marreta encosta no alvo (o alvo foi posto onde a
face do pesado chega; o rápido dá um passo de até 14 px para encostar no mesmo alvo).

Articulação, pivôs e sobreposição (ver `prova_rig_A.png`): cada peça é desenhada uma vez com o pivô na origem e só
gira/move (o giz não "ferve"); tampas de junta no joelho e no cotovelo cobrem a emenda de 10° a 150°; ordem de
desenho: braço/mão de trás → perna de trás → (marreta, se a pose pede atrás) → bacia → tronco → perna da frente →
cabeça → marreta → braço da frente → mão da frente; membros de trás 28% mais escuros.

Problemas achados nos quadros e o que foi feito:
- **A, cabeça grande × braço curto**: qualquer mão acima do ombro cobre o rosto. A marretada por cima foi trocada por
  carga de marreta de obra (mãos no quadril de trás, cabeça da marreta alta atrás) com arco por cima e mãos passando
  na cintura; o rosto só é cruzado em 1–2 quadros de movimento (N+21/22) e na volta ao ombro (N+45).
- **A, pêndulo por baixo** (testado e descartado): com cabo 44 e mãos na altura do quadril a cabeça da marreta
  atravessa o chão na carga.
- **B, por cima**: as mãos subiam pela frente da lente; agora sobem por trás da cabeça (lente livre na carga), cruzam
  só no quadro N+22.
- **Marreta no chão** (B na guarda, na corrida e ao passar a marreta por baixo do corpo; A ao respirar depois do
  pesado): regra única `no_piso` em `dv01.py` — a mão da frente sobe o que faltar e a marreta inteira sobe junto
  (sem girar, sem estalo). Conferido em todos os quadros: nenhum passa 0,3 px do piso. Efeito colateral visto: em B,
  nos quadros N+1/N+2 do pesado, a garra sobe até a lente (2 quadros de transição).

## 4. Rubrica 0–4 (só o que foi visto; fluidez não pontuada — não houve teste no jogo)

| Eixo | A | B | C | Evidência e observação |
|---|---|---|---|---|
| Carisma | 3 | 3 | 2 | `conceito_*` guarda 5× e `demo_*_quadros`: A muda de cara a cada batida (ataque, esforço, susto, alívio) e lê a 1×; B tem a ideia mais própria (lente-íris, balde, pés diferentes) mas a íris some a 1×; C vira faixa de luz (visor). |
| Silhueta | 3 | 2 | 3 | linha de silhuetas dos `conceito_*`: A = aba do capacete + caixa + marreta, inconfundível; B lê pelo balde, mas é alto (96 px) e ruidoso; C = V do peito e base larga. Corrida de A e guarda ficam parecidas em silhueta (perna curta). |
| Coerência mecânica | 3 | 3 | 3 | `prova_rig_A.png`: cápsulas com tampa de junta e pivôs coerentes; B é o mais "mecânico" (pistão, engrenagem, mola); em A o pescoço fica escondido sob a cabeça. |
| Atuação | 2 | 2 | 1* | `demo_A/B.mp4`: o rosto faz o grosso da atuação; corpo ainda duro (tronco curto de A curva pouco); B atua mais com o pescoço e a garra. *C só em poses estáticas (sem demo); o visor limita. |
| Combate | 2 | 3 | 3* | quadros N+20 e N+24 de `demo_*_quadros`: o por cima de B tem o arco maior e lê como ameaça; o pesado de A é bom no contato mas o arco é mais baixo (restrição do rosto). *C: melhor guarda de luta, só pose. |
| Diversão | 3 | 3 | 2 | brinquedo com marreta gigante (A) e sucata teimosa (B) fazem rir em pose; C é o mais sério. |
| Viabilidade | 3 | 1 | 3 | A e C são simétricos e casam com `_membro_pele` (membro = traço na cor do jogador). B pede braços e pés diferentes por lado → peças por lado no rig (mudança de código) e redução de 96 para ~80 px. |
| **Total** | **19** | **17** | **17** | |

## 5. Recomendação

**A · Operário de brinquedo como base.** É o que mais se lê a 1× (rosto e capacete), o mais divertido em pose e o mais
barato de ligar no rig. Para a próxima rodada, se aprovado: (1) braço ~15% mais longo (braço 11 / antebraço 11,5) para
o golpe por cima não cobrir o rosto e o arco do pesado crescer; (2) base mais larga e baixa na guarda, como a de C;
(3) textura de sucata só na marreta (amassados, fita) e o giroflex balançando, trazendo um pouco de B sem o ruído.

## 6. Referências (o que foi visto de verdade)

Lidas (texto): Astro Bot — evolução do design (blog.playstation.com, 2024-08-26): "big cute eyes", "waddle", "the
eyes are paramount", "low center of gravity and a compact frame" → olhos grandes e centro de massa baixo de A.
12 principles for game animation (gamedeveloper.com): teste de silhueta ("black-out… still readable"), "maintain their
volume", poses-chave fazem a atuação → linha de silhuetas e poses fortes. Dead Cells — armas (gamedeveloper.com):
"a hesitation in motion… sense of heft" → carga presa em N+20 sem atrasar o motor.

**Não vistos** (nenhuma imagem, GIF ou vídeo do dossiê): as mídias diretas e os trailers (Steam, YouTube,
Dailymotion) não puderam ser abertos — o YouTube pede login (verificação anti-robô) e o download das imagens/GIFs
pelo terminal foi bloqueado pelo controle de permissões desta sessão. Nenhuma minutagem foi citada porque nenhum
vídeo foi assistido. Nenhuma mídia externa entrou no jogo nem no repositório (só o dossiê que veio no zip).

## 7. Limitações e o que não foi testado

- A demo é um **animatic em Python** (mesmo boneco, relógio do motor), não o jogo: não há física, colisão, input nem
  câmera do jogo. A faixa 1× usa um quadro real do Canteiro como fundo, colado por cima.
- Nenhuma jogada manual; só Linux; nenhum .exe executado. C não foi animado.
- Proporção nova (perna 11/11 contra 18/18 da RC05) não foi testada no rig: o passo da corrida e o pé no chão do
  `rig_novo.gd` precisam ser medidos no laboratório.

## 8. Caminho de implementação (só depois da aprovação da direção)

1. Exportar as peças de A nas telas da pele oficial (cabeça 512 com pescoço em (259,305), tronco 512 âncora
   (256,400), mão, bota, marreta nas regiões que `_ferramenta_pele` lê) × 4 cores + rostos por expressão.
2. `data/rigs/marretao_dv01a.json` = cópia da RC05 com a tabela de `prova_rig_A.png` (proporção + `pele`);
   hitbox 48×72 e controller sem mudança.
3. Rodar o mesmo roteiro desta demo no laboratório do rig; `--so=rig` e `--so=desempenho`.
4. Pedir autorização separada para a única mudança de código prevista: mão por modelo (`robo/mao` hoje é uma só).
