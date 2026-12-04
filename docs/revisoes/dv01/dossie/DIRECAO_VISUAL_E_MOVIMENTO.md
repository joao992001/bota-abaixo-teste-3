# BOTA ABAIXO — DV01
## Bíblia preliminar de direção artística e animação de personagem
**Versão:** 1.0 | **Data:** 04/12/2026 | **Status:** proposta de direção, não arte aprovada | **Destinatário:** Claude / equipe de desenvolvimento

> Um robô divertido, lutando e articulado. O jogador deve perceber um personagem de comédia física capaz de lutar, não um esqueleto técnico vestido de robô.

### 1. Decisão e problema de produto

A direção rejeitou a aparência e a movimentação da RC05 apresentada no vídeo. Reconheceu que o esqueleto evoluiu e está menos engessado, mas não aprovou o conjunto. Preservar a engenharia já construída é desejável; preservar obrigatoriamente o resultado artístico rejeitado não é.

A sequência de versões A/C/C2/C3/C3.1/R1 e os testes de regressão constituem uma base histórica, não uma linguagem visual obrigatória. Não apagar, sobrescrever ou alterar o ouro para disfarçar regressões. Não promover a RC05 atual a padrão da equipe.

**Mudança fundamental:** o trabalho seguinte deve começar pela identidade artística e pelo comportamento do personagem, e só depois escolher como realizá-los no rig. A qualidade precisa ser visível sem telemetria.

### 2. Diagnóstico do vídeo fornecido

Fonte: `../03_Diagnostico_RC05/rc05_comparacao_oficial_x_articulado_60fps.mp4` (1920×1080, 60 fps, 68,88 s). Seis quadros de referência e uma folha comparativa estão junto ao vídeo. Avaliação visual por quadros; não foi realizado teste jogável ou reprodução contínua externa.

| Evidência | Interpretação artística | Consequência |
|---|---|---|
| 00 s: oficial à esquerda, com cabeça compacta e olho visível; articulado à direita, mais alto, pernas compridas, visor escuro, marreta no ombro | A nova pele parece adaptar-se a uma anatomia pré-existente, em vez de constituir um personagem projetado junto com a anatomia | Explorar massa e proporções em conjunto com pivôs e capas de articulação |
| 10 s: os dois aparecem junto do alvo; a estrela do impacto ocupa região importante ao redor da ferramenta | A leitura do golpe depende de efeitos e da clareza da ferramenta; um quadro isolado não prova o ritmo | Mostrar com e sem VFX, e a 1×, em ação completa |
| RC04/R1: o relatório técnico anterior identifica volta longa, recuperação que pode parecer segundo ataque e ausência de silhueta própria de esquiva | O defeito é de gramática de movimento, não apenas de graus/quadro | Definir famílias de ação que tenham intenções e silhuetas distintas |
| Usuário rejeitou explicitamente a movimentação e o design da RC05 | A existência de testes verdes não autoriza aprovação estética | Novo marco artístico; não seguir direto para outro robô |

As seis amostras são evidências do projeto, não uma comparação quantitativa de proporções: cor, pose, câmera, VFX e equipamento podem diferir. As interpretações são recomendações, não causalidade comprovada.

### 3. Visão de produto: comédia mecânica de arena

O Bota Abaixo deve se distinguir por **robôs operários com personalidades, enfrentando-se em arenas destrutíveis**. Humor físico e habilidade devem coexistir. A proposta mantém o espírito de papel/giz e construção artesanal do projeto como direção a explorar, não como desculpa para acabamento pobre.

**Quatro pilares:**
1. **Carisma instantâneo:** reconhecer quem é o personagem e o que pretende fazer em poucos pixels de tela.
2. **Mecânica com atuação:** cada junta, massa e ferramenta contribui para expressar esforço, surpresa, confiança e desequilíbrio.
3. **Caos legível:** resultados engraçados, mas o jogador entende quem atacou, o que foi atingido e quando pode agir.
4. **Resposta gostosa:** a ação reage ao comando sem atrasos artificiais; peso não equivale a lentidão.

Não perseguir realismo de robótica industrial, anatomia humana perfeita, simulação de pêndulo ou combate sério de mecha militar. Também não transformar o personagem em um saco de borracha sem estrutura. O alvo é um desenho animado mecânico com massa e intenção.

### 4. Direção de design — Marretão

**Personalidade sugerida:** operário confiante, forte, um pouco atrapalhado; carrega uma marreta exagerada como quem acredita ser capaz de resolver qualquer problema com uma pancada. É uma proposta de atuação, não narrativa definitiva.

- **Silhueta:** formas grandes reconhecíveis; privilegiar tronco e cabeça, mãos capazes de segurar a ferramenta, pés de sustentação. Evitar pernas longas e tubos finos dominando a leitura. Uma silhueta compacta é hipótese preferencial, não regra numérica.
- **Cabeça:** visor/olhos legíveis em guarda, corrida e ataque; expressão por olhos, direção do olhar, inclinação, pálpebras/forma do visor. O rosto não deve desaparecer com frequência porque a mão cruza sua frente. Capacete, antena e pequenas peças devem integrar o conceito, não parecer adesivos soltos.
- **Tronco:** volumes claros, com separação de peito e bacia quando útil; peças devem poder inclinar-se sem revelar buracos acidentais. Tratar articulação como design (capas, junções, recessos), não apenas círculo exposto.
- **Mãos e pés:** desenhar para os contatos e para a leitura em baixa resolução. A mão deve parecer uma garra ou manopla agarrando o cabo, não um ponto branco solto. Pés devem explicar apoio, freada e compressão.
- **Ferramenta:** marreta com cabeça inequívoca, silhueta própria e massa visual. Textura, faixas de segurança e desgaste selecionados para a leitura. O cabo não deve dominar o personagem como mastro. Não impor a mesma pega/orientação a todas as ações se isso sacrificar o design; adaptar apenas em cópia e documentar consequências.
- **Paleta e textura:** explorar cor principal por jogador, secundária de metal, sombra/contorno consistente e acento de segurança. Comparar todos os conceitos na mesma cor e luz. Preservar contraste em cenário de madeira, tijolo e fundo claro/escuro. Papel/giz como acabamento controlado: textura discreta, borda viva, manchas grandes, sem ruído que apague o rosto.
- **Profundidade:** considerar vista lateral com sugestões de 3/4 por componentes, usando peças frontal/lateral ou mudança de ordem de desenho. Evitar o efeito cartão fino da virada. Não obrigar 3D ou mudar o motor por antecipação.

### 5. Três direções de exploração (não selecionadas)

| Conceito | Linguagem | Potencial | Risco |
|---|---|---|---|
| A — Operário de brinquedo | compacto, cabeça grande e expressiva, manoplas e botas marcadas, marreta desproporcional | carisma e leitura rápida em arena | ficar infantil demais ou genérico |
| B — Sucata carismática | peças reaproveitadas, tronco assimétrico, acessórios de construção, juntas mecânicas robustas | identidade artesanal e humor material | excesso de detalhes e silhueta ruidosa |
| C — Atleta mecânico | volumes atléticos compactos, base larga, articulações fortes, expressão decidida | melhor leitura de luta e ação | aproximar-se de humano fantasiado de robô |

Produzir três **silhuetas genuinamente distintas**, e para cada uma um único estudo colorido em guarda + três poses de ação. Depois selecionar uma direção. Não fazer três bibliotecas completas. Nenhuma é aprovada de antemão. Preferência inicial: combinar a expressividade de A com a materialidade de B e a postura de C, se a comparação confirmar.

### 6. Gramática da animação

O robô precisa ter uma atuação reconhecível do repouso à derrota. Referências externas são indexadas pelos IDs Vxx/Txx em `../02_Referencias_Externas/REFERENCIAS.md`.

| Ação | O que o jogador deve sentir | Orientação visual | Referências |
|---|---|---|---|
| Guarda/idle | vivo, confiante, pronto | respiração mecânica curta; ajuste de pega; olhar acompanha ameaça; capacete/antena com reação discreta | V01–V04 |
| Caminhada/corrida | robô tem massa, mas é ágil | inclinação conforme aceleração; passadas contrastantes, pés fazem contato; ferramenta oscila com atraso controlado | V10, V15, T05 |
| Frenagem/virada | impulso sendo contido | base se abre, corpo comprime, cabeça/ferramenta terminam de acompanhar; virada com volume, não desaparecimento | V10, V11, T05 |
| Salto/queda | impulso e suspensão | compressão visual sem retardar salto; joelhos e ferramenta mudam de silhueta; no ar, olhar para destino | V03, V10, T05 |
| Pouso | peso gostoso | compressão coordenada, recuperação legível; manter controle conforme motor | V10, T05 |
| Rápido | tapa mecânico decidido | gesto compacto ou variante de cabo conforme alcance; evitar mini-pesado, antecipação fictícia ou ataque impossível a N+2 | V07–V09, T01, T04 |
| Pesado | golpe anunciado, forte e engraçado | contraste claro entre preparação e impacto; ferramenta atrasa e corpo transfere esforço; evitar giro ornamental na volta | V06–V08, V10, T01, T04 |
| Combo | ações relacionadas, não repetição mecânica | alternar direções e posturas quando coerente; encadeamento respeita o estado do motor | V07, V09, T01 |
| Erro | consequência engraçada | pequeno desequilíbrio, esforço para recuperar a marreta; não criar segundo ataque ou impacto que não ocorreu | V02, V03, T06 |
| Esquiva | escapou! | silhueta baixa e distinta; ferramenta protegida/recolhida; olhos e corpo orientados para fuga; não parecer caminhada | V11, V12, T05 |
| Dano/knockback | surpresa, impacto, perda de equilíbrio | pose legível de vítima, olhos mudam, peças oscilam; recuperar de forma clara; humor sem mascarar estado lógico | V02, V10, T06 |
| Vitória/derrota | personalidade além da luta | gesto autoral curto: confiança exagerada, alívio, indignação; quando o motor realmente indicar o estado | V02, V03, V14 |

**Regra de atuação:** postura e olhar vêm primeiro, braços e ferramenta seguem ou lideram conforme a ação; não sincronizar rigidamente todos os componentes. Usar antecipação, contraste de poses, overshoot seletivo e ação secundária. Squash/stretch pode existir no conjunto ou em elementos flexíveis, sem deformar peças metálicas arbitrariamente. Smear ou rastro é auxílio opcional, nunca substituto de uma pose clara.

Pranchas esquemáticas locais: `../04_Pranchas_Didaticas/01_Linguagem_corporal.png` e `02_Combate_e_transicoes.png`. São analogias de acting sem escala, não desenhos finais ou keyframes executáveis.

### 7. Referências de estudo — síntese de aplicação

- **Astro Bot (V01–V03):** estudar expressão, personalidade e alegria em ações breves. O material oficial descreve a evolução do mascote e a filosofia de diversão. Não copiar seu rosto, proporção exata ou universo.
- **SteamWorld Heist II (V04–V05):** estudar como formas mecânicas, adereços e ocupações criam personagens distinguíveis. Imagens pesquisadas mostram robôs com volumes industriais e acessórios característicos. Não copiar o design steampunk ou o ritmo tático.
- **Brawlhalla (V06–V08):** Kor é um golem que usa martelo; o repertório da arma ajuda a separar funções de golpes. Comparar ataques na prática, sem importar frames, dano ou alcance.
- **Super Smash Bros. Ultimate / R.O.B. (V09):** a página de frame data lista jab e down tilt com startup curto; os GIFs vinculados são material para estudo da economia gestual. Não adotar os números como contrato do Bota Abaixo.
- **Rivals of Aether / Kragg (V10):** as capturas de repouso, agachamento e hitstun e de forward strong exemplificam diferenças de silhueta e região de ação. Rivals II (V11) é referência complementar de arena e leitura.
- **SpiderHeck / Boomerang Fu / Bopl Battle (V12–V14):** estudar a diversão emergente, a clareza da arma e as consequências engraçadas; não copiar física, perspectiva ou personagens.
- **Biped / Rustbucket Rumble (V15–V16):** estudar robôs carismáticos e identificação em ambientes de jogo; distinguir as necessidades de uma luta lateral das de uma aventura cooperativa ou arena 3D.
- **Skullgirls (T01–T02), Dead Cells (T03–T04) e princípios de animação (T05):** estudar poses fortes em poucos quadros, economia de animação e feedback distintivo. O material GDC discute explicitamente limitações de frames.
- **Game Feel e Brawl Stars (T06–T07):** estudar impacto perceptível e comédia como atributo do personagem. Não adicionar partículas para encobrir deficiência de atuação.

Esta seção é síntese de pesquisa documental e recomendações de direção. Os vídeos externos ainda precisam ser assistidos pelo responsável pela produção; não foram avaliados quadro a quadro neste dossiê.

### 8. Viabilidade técnica e limites do escopo

O rig existente é um ponto de partida valioso, não um desenho obrigatório. Testar o conceito escolhido sobre o rig, sem mudar a mecânica de jogo. Primeiro adaptar o recorte, pivôs, desenho e sobreposição. Se uma proporção artística exigir outro alcance, provar a incompatibilidade com uma demonstração curta; propor alternativa visual e, se necessário, proposta separada de combate. Não ajustar hitbox, velocidade, startup, dano ou controle silenciosamente.

O rápido R1 respeita N+2 nos casos previstos, mas a guarda e a geometria podem restringir contatos muito próximos; não disfarçar com teleporte/IK. A esquiva precisa ser visível como ação própria. A recuperação baixa e seus giros acumulados são uma solução experimental, não obrigação. Uma nova guarda pode simplificar vários ataques simultaneamente, porém deve ser avaliada como decisão de personagem e testada antes de substituir referências.

Preservar as versões e testes existentes; executar regressões pertinentes depois de integração. Não confundir igualdade de hash com sucesso artístico. Registrar falhas intermitentes, plataforma real de teste, e ausência de teste manual quando aplicável.

### 9. Próxima entrega — direção visual, não integração prematura

**Marco DV01:**
- 3 conceitos em silhueta + guarda colorida + 3 poses-chave (corrida, golpe, reação) cada; também a 1× na arena com o mesmo tamanho e cor.
- Um comparativo atual × propostas, sem VFX e com arte consistente.
- Uma demonstração animada breve para as duas melhores direções, usando pelo menos guarda → corrida → golpe → esquiva/dano, sem obrigar perfeição técnica. Se a esquiva ainda não existir, marcar claramente como blocking experimental.
- Prova simples de recorte/articulação (peças, pivôs, sobreposição) para a direção recomendada.
- Recomendação visual objetiva, o que ainda não foi testado, arquivos de origem e caminho para implementar.

A equipe deve assistir as referências e citar os trechos efetivamente usados, com timestamp quando possível. Não fazer 80 pranchas nem criar uma nova infraestrutura. Uma entrega integrada e legível deve permitir ao usuário escolher a direção sem ter de interpretar logs. **Não consolidar pele, rig, animação ou integrar a partida antes da aprovação artística deste marco.** Depois da aprovação, produzir a primeira versão jogável com design escolhido, aproveitando o motor e as ações já existentes; refinar em contexto real.

### 10. Critérios de aprovação (artísticos, não substituem os testes)

Pontuar de 0 a 4: 0 = falha; 1 = fraco; 2 = promissor; 3 = bom; 4 = referência de projeto. Para cada eixo, mostrar uma evidência visual e uma observação concreta. Não atribuir nota à fluidez/responsividade se não houver reprodução/teste apropriado.

| Eixo | Pergunta decisiva |
|---|---|
| Carisma | O robô tem personalidade mesmo parado e sem efeitos? |
| Silhueta | É reconhecível a 1×, inclusive com outros jogadores na arena? |
| Coerência mecânica | Peças, juntas e ferramenta parecem pertencer ao mesmo personagem? |
| Atuação | Consigo ler intenção, esforço, surpresa e reação sem legenda? |
| Combate | Rápido, pesado, esquiva, erro e dano possuem formas distintas? |
| Diversão | A movimentação desperta vontade de jogar, sem virar um espetáculo ilegível? |
| Viabilidade | A proposta tem caminho concreto para ser implementada sem comprometer regras do motor? |

A decisão final pertence à direção. A nota técnica da RC04 continua válida como filtro; esta rubrica não a substitui. Em caso de conflito entre número e imagem, investigar e apresentar a escolha, não manipular a métrica. Se o usuário não gostar do conceito, não avançar para acabamento ou integração.

### 11. Riscos e ações preventivas

- **Rig dirigindo design:** redesenhar formas/pivôs quando necessário, em cópias isoladas; não apenas recolorir o boneco cinza.
- **Humor como efeito:** criar expressão e atuação antes de adicionar partículas.
- **Referência virando cópia:** estudar princípios e produzir desenhos originais; não extrair sprites licenciados para o jogo.
- **Nova paralisação:** três direções, uma decisão de conceito, um piloto integrado. Não reabrir todas as animações em separado.
- **Escala:** testar sempre em tamanho de jogo, além do recorte ampliado.
- **Contato lógico incompatível:** documentar a discrepância e separar proposta artística de mudança do combate.

**Resultado esperado:** uma nova direção reconhecível e convincente do Marretão, que sirva de base para os demais robôs sem que todos tenham a mesma anatomia ou personalidade.
