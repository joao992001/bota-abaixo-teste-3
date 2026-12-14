# Piloto da animação de combate · sequência (2026-12-14)

Pedido do usuário: não colocar nada no jogo agora; refinar o combate e principalmente as ANIMAÇÕES no vídeo, com o
visual de verdade. **Proposta para aprovação.**

## O que é
| Peça | Arquivo | Como refazer |
|---|---|---|
| Vídeo (12 s, 1920×1080, 60 quadros/s) | `art/out/personagens/piloto_sequencia.mp4` | `python3 art/src/personagens/piloto.py` (~2 min) |
| Quadros soltos para conferir | `art/out/personagens/piloto/` | `python3 art/src/personagens/piloto.py 38,45,53` |

- **A cena é a 1 do animatic da C2:**
  - Azul cutuca;
  - Rosa esquiva atravessando e pune pelas costas: Cutucão → Batida → Revés.
- **A ordem do vídeo:** tempo real, depois a troca em câmera lenta ¼, depois o tempo real de novo.
- **A luta é a mesma simulação aprovada na C2,** com as regras de `golpes.json`, tick a tick. Só o desenho mudou.

## O que mudou em relação ao vídeo da C2
1. **Personagem:** a capivara aprovada (papel e giz, refino 1), com 1 desenho por tick, no lugar do boneco-palito.
2. **Expressões:**
   - esforço e grito em quem bate;
   - susto e "apanha" em quem leva;
   - esquiva com o rosto de mergulho.
3. **Efeitos da bíblia (§7 e §8):**
   - o traço do golpe é uma fita de papel, fina no rabo e grossa na ponta, com borda na cor do jogador. O Revés vira uma meia-lua;
   - estrela e raios no acerto; o Revés ganha estrela maior e lascas;
   - clarão branco na congelada, depois silhueta creme enquanto preso;
   - encolhe 2 ticks; tremor de tela;
   - o lançado gira com o rastro na cor do jogador;
   - "+3%" sobe do acerto, e só o último fica na tela.
4. **Câmera:** mais perto (a capivara com ~420 px), sobe quando alguém voa.
5. **Cenário do canteiro:** céu, fábricas ao fundo com paralaxe, laje com juntas.

## Refino 1 (2026-12-14): sobreposição e traço
O usuário aprovou a direção e pediu para corrigir a sobreposição e o traço.

**Sobreposição.** Tinha três causas:
1. **Nada separava os corpos.** Depois da esquiva, a Rosa terminava a 44 px do Azul e atacava dali.
   - Agora há uma **caixa de empurrão**, como nos jogos de luta: no chão, quem fica mais perto que a distância de corpo é afastado até 4 px por tick, metade para cada um.
   - Ela não age na esquiva, que continua atravessando, nem na congelada.
2. **O passo do golpe parava a 40 px.** Agora para a **88 px**, a largura da capivara desenhada.
   - É o mesmo número da caixa de empurrão: `G_ENCOSTA`, exportado como `encosta_px` e `empurra_vel`.
3. **Quem apanhava ficava a congelada inteira na pose de antes,** já virada para o atacante, com a marreta por cima da Rosa. Agora ele já entra na pose de "apanhando" no tick do acerto.

**Traço.**
- Começa no 1º tick ativo, e não no preparo.
- Aparece já no impacto e fica parado durante a congelada.
- Virou um "swoosh" da altura da cabeça da marreta: grosso na marreta, afinando até uma ponta. Antes era uma fita fina que parecia um risco solto.
- Não passa por baixo do chão.

**Conferido:**
- a prova estrita das 4 rotas passa no animatic, com limite em 92 px;
- `--so=combate2` passou na Godot, com 0 falhas;
- as 7 cenas têm os mesmos golpes e acertos de antes; só a esquiva da cena da Roda mudou 1 tick;
- os quadros foram vistos no mp4.

**Falta no jogo (quando o combate entrar):** o `robot.gd` já lê `encosta_px`, mas ainda não tem a caixa de empurrão.

## Refino 2 (2026-12-14): articulação ("os bonecos parecem muito duros")
**Diagnóstico** (tira de 24 ticks seguidos da Rosa):
- A coreografia da C2 foi feita para acertar o tempo com o boneco-palito: cada golpe tem ~6 poses-chave e o resto é interpolação mecânica.
- Em 24 ticks havia só ~10 poses diferentes.
- **Os pés nunca davam passo:** patinavam quando o golpe avançava, e o pé da frente pulava 10 px num tick.
- **O corpo era um bloco que só inclinava.**
- Cabeça, orelhas e capacete andavam colados no corpo.
- Não faltavam quadros (já são 60 por segundo), faltava atuação em cada quadro.

**O que mudou:**
1. **O tronco dobra na cintura** (`capivara.py`, chave `curva`): o peito arqueia para trás ou curva por cima do quadril, e braços e cabeça vão junto. Com `curva` 0 o desenho é idêntico ao aprovado.
2. **Camada de atuação** (`atuacao.py`), por cima da coreografia e só no corpo. Não mexe na marreta nem nos tempos, então caixas de acerto e combos não mudam.
   - **Pés plantados no chão,** que dão passo em arco. Dentro do golpe o pé mira 2 ticks à frente, para pousar junto com o acerto. Quando as pernas abrem, o quadril desce.
   - **Preparo mais carregado e acerto mais comprometido** (`EXAGERO` por golpe):
     - na Batida, arqueia para trás com a marreta no alto e curva por cima no impacto;
     - a pose do acerto cai exata no tick do acerto.
   - **Molas:**
     - depois do acerto o corpo passa do ponto e volta;
     - o peito atrasa do quadril;
     - a cabeça atrasa do tronco e do passo;
     - orelhas e capacete sacodem.
   - **Na congelada** tudo para e quem apanha treme. Quem apanha também arqueia para trás com o tranco.
   - **Respiração na guarda.**

**Comparação:** `art/out/personagens/piloto_antes_depois.mp4`, com o antes à esquerda e o depois à direita, na mesma luta e no mesmo tick.

**Refazer:**
- `python3 art/src/personagens/piloto.py` gera o vídeo com atuação.
- Com `PILOTO_SEM_ATUACAO=1`, gera só a coreografia.

**Falta no jogo (quando o combate entrar):** a camada de atuação e a dobra da cintura precisam existir também no visual da Godot.

**Ainda é limite:**
- os golpes continuam com as poses-chave da C2; a atuação só melhora o corpo entre elas;
- a marreta ainda vai do alto ao acerto em 1 tick, com o traço fazendo a passagem;
- na câmera lenta ¼ cada tick aparece 4 vezes, porque é o que o jogo mostra.

## Refino 3 (2026-12-14): um desenho por tick nos 3 golpes
Veredito do refino 2: "já melhorou, mas ainda tem muito a andar" (duro, pouca articulação, poucos quadros de verdade).

**Diagnóstico** — prancha `docs/revisoes/piloto_animacao/diagnostico_refino2.png` (tira da Rosa t34–72, trilha das juntas
e gráfico de quanto cada junta gira por tick; gerador `diagnostico.py` na mesma pasta):
- **Quadro parado:** o desenho do acerto se repetia igual por 3–4 ticks seguidos (congelada). Quase 40% da sequência.
- **Tudo vira junto:** quadril, peito, cabeça e marreta davam o salto no MESMO tick (picos alinhados no gráfico).
  Peito e cabeça giravam 50–80° num tick; a marreta, 150°.
- **Preparo em rampa reta:** cada tick andava a mesma fração para a pose seguinte, todas as juntas juntas.
- **Braço que pula de lado:** as duas mãos presas na marreta; quando ela gira, o cotovelo trocava de lado.
- **Revés sem giro:** só a marreta rodava; o corpo ficava parado (o "corpo dá a volta" da C2 nunca era desenhado).

**O que mudou:**
1. **Um desenho por tick** no preparo, no acerto e na segura dos 3 golpes (`coreografia.py`, listas `CU`, `BA`, `RV`).
   Antes eram 2–3 poses e interpolação reta.
2. **Antecipação de verdade:** recolhe e carrega (corpo para trás e para baixo) antes de soltar; a marreta sobe e
   desce por arcos (na Batida passa por cima da cabeça; no Revés vai por baixo, rente ao chão, para trás).
3. **Quebra em sequência:** no último tick do preparo o QUADRIL já foi para a frente e o PEITO ainda está arqueado
   para trás; no acerto o peito chega e a CABEÇA fica para trás; a cabeça alcança nos ticks seguintes.
4. **Quadro esticado:** no tick do acerto o corpo estica na direção do golpe e aparecem cópias da marreta no
   caminho que ela fez naquele 1 tick.
5. **Congelada viva:** a marreta fica cravada, mas o corpo continua (quadril, depois peito, depois cabeça) e as
   orelhas balançam; quem bate treme de leve.
6. **Mais juntas no boneco** (`capivara.py`): `ombro` (avança no acerto, recolhe no preparo), `pescoco` (estica e
   encolhe) e a mão de trás SOLTA no Revés (varre com uma mão, a outra abre para trás e volta a pegar).
7. **O Revés gira de verdade:** o corpo dá a volta inteira com a marreta esticada e um anel de rodopio; termina
   caindo no peso e assentando na guarda. **Giro sem estreitar** (pedido do usuário depois da 1ª proposta, que virava
   como recorte de papel e afinava): o corpo tem sempre a largura inteira e vira de costas de uma vez (espelha) no
   meio da volta; quem mostra o giro é a marreta em perspectiva, que encurta quando aponta para a câmera
   (`tool_sx`) e passa para trás do corpo quando aponta para o fundo. Os pés continuam plantados e dão passos girando.

**O que NÃO mudou:** tempos (`golpes.json`), a marreta nos ticks que viram caixa de acerto e o passo do corpo.
Conferido: caixas e passo idênticos aos de antes em `golpes_quadros.json`; `animatic.py garantias` (4 rotas em todas as
distâncias e %) e `--so=combate2` na Godot OK. A camada de atuação não soma mais exagero nem molas nestes 3 golpes
(o desenho já tem); continua com pés plantados, orelhas e capacete.

**Comparação:** `art/out/personagens/piloto_antes_depois.mp4` — agora o giro de papel (em cima) × o giro sem
estreitar (embaixo), mesma luta e mesmo tick. A comparação refino 2 × refino 3 está no commit d9fb2af.
Prancha nova: `piloto_animacao/diagnostico_refino3.png`.

**Ainda é limite:**
- no meio do giro a cabeça da marreta, vista de ponta, vira uma faixa fina (o desenho só encurta, não mostra a face);
- os outros golpes ainda usam a coreografia da C2 com a atuação do refino 2.

## Refino 4 (2026-12-14): todos os golpes e as 7 cenas
Pedido: "Sim, pode seguir para os outros golpes".

**O que mudou:** os outros 8 golpes também têm um desenho por tick (`coreografia.py`, listas `NOVAS` e `PESADOS`,
montadas por `_desenho`), com a mesma receita do refino 3 (antecipação, quadril → peito → cabeça, esticado no golpe,
passa do ponto e assenta):
- **Gancho:** agacha enrolado; o quadril sobe antes do peito e da cabeça; estica no golpe e passa do ponto arqueado;
  no ar encolhe as pernas, estica para pousar e amassa no chão.
- **Rasteira:** sobe antes de descer; enrola; deita comprido na varrida e a cabeça chega por último; levanta o tronco
  primeiro.
- **Aríete:** encolhe para trás com a marreta na barriga; o quadril mergulha; corre quicando; freia arqueado e a
  cabeça passa do ponto para a frente.
- **Roda:** vira bola, estica no golpe, encolhe girando, abre as pernas e assenta no ar.
- **Meteoro:** estica para cima com as pernas encolhidas; o quadril vira antes do peito; crava com as pernas esticadas
  e passa do ponto enrolado.
- **Marretada e Emenda:** agacha fundo; a marreta sobe por último e passa do ponto; na SEGURA a marreta balança no
  alto, os joelhos cedem com o peso, a cabeça treme e o corpo arqueia cada vez mais; no PÁ o quadril vai na frente
  esticado e o corpo amassa passando do ponto.
- **Erro da Marretada:** geme preso; agacha antes de cada puxão; puxa arqueando; solta de uma vez, cai para trás e
  cambaleia.
- **Pilão:** sobe encolhendo as pernas, passa do ponto e assenta; arqueia cada vez mais no brilho; despenca esticado
  com orelha e capacete batendo no vento; amassa ao pousar e quica.

**Proteção:** onde o desenho novo não diz a marreta, vale a da C2; e nos ticks de acerto (e enquanto a marreta está
presa no chão) a marreta é SEMPRE a da C2 (`quadros()` recoloca). A camada de atuação trata todos os golpes como no
refino 3 (sem exagero nem molas no tronco; congelada viva; quadro esticado). `piloto.py` faz qualquer cena
(`PILOTO_CENA=1..7`).

**Câmera do piloto:** antes ficava presa ao chão; quando os dois subiam (Roda → Meteoro, perseguição no ar) eles viravam
pontinhos. Agora, quando todos estão no alto, a câmera sobe junto (o chão sai da tela, as nuvens ficam), olha 6 ticks à
frente de quem sobe rápido e nunca deixa cabeça ou pé sair do quadro. Vale igual no antes e no depois da comparação.

**O que NÃO mudou:** tempos, caixas e passo idênticos em `golpes_quadros.json` (só `quadros` mudou);
`animatic.py garantias` (4 rotas, todas as distâncias e %) e `--so=combate2` na Godot OK.

**Comparação:** `art/out/personagens/piloto_7cenas_antes_depois.mp4` (72 s) — cenas 2 a 7, antes (refino 3: só os 3
golpes da cena 1 desenhados) em cima × depois embaixo, mesma luta, mesmo tick e mesma câmera. A cena 1 não muda (Azul
só usa o Cutucão). Onde mais aparece: preparo da Rasteira e do Gancho (agacha enrolado), Roda virando bola, Meteoro
esticando para cima, o PÁ da Marretada e o choque pesado × pesado (amassa mais), a segura com a marreta bamba,
os puxões do erro, o Aríete correndo quicando.

**Ainda é limite:**
- quando um voa alto e o outro fica no chão, a câmera ainda afasta para caber os dois (cenas 4 e 6);
- o Pilão vira a marreta de trás para a frente num tick só (218°), como na C2;
- em tempo real a diferença é menor que na câmera lenta; o ganho maior está nos preparos e nos amassos.

## O que ainda quero refinar (honesto)
- **No impacto, o focinho de quem bate ainda encosta em quem apanha.** É contato, não fusão.
- **A estrela do Revés** nasce baixa, perto do pé, porque fica no ponto de contato da caixa.
- **O cenário ainda é simples:** fábricas chapadas, sem as máquinas do canteiro.
- **Sem som.**

## Próximo passo
O usuário aprova o refino 4 (todos os golpes, 7 cenas) ou aponta o que mudar. Depois:
1. refinar as cenas até ficarem perfeitas (lista acima);
2. só então, o jogo (levar a coreografia desenhada e a atuação para a Godot).
