# BOTA ABAIXO — MARRETÃO

**Versão compacta (até 30 MB):** as 40 imagens (39 recursos aprovados + 1 referência histórica) foram convertidas para WebP com qualidade RGB 95, mantendo resolução e canal alfa original pixel a pixel. A compressão RGB é com perdas; os PNGs originais não estão neste ZIP e continuam preservados no pacote integral de 87,4 MB no Drive. O MP4 foi mantido byte a byte. Os caminhos, tamanhos e hashes do inventário referem-se aos WebP entregues; os hashes e tamanhos dos PNGs fonte também foram registrados. Para edição, decodifique os WebP em RGBA/PNG se necessário (sem recuperar informação RGB perdida). Preserve estes arquivos como fontes imutáveis da edição compacta; produza derivados para o jogo.

## MP13 — Novo corpo articulado e primeira versão jogável
### Ordem de execução — V1.0

## 1. Missão

Implemente um novo Marretão visualmente convincente, expressivo, articulado e agradável de controlar no Bota Abaixo. O objetivo é fazer o personagem realmente ganhar vida dentro do jogo — não criar mais uma sequência interminável de estudos estáticos ou ajustes de uma marretada isolada.

A direção artística está definida: robô operário de sucata, brigão, carismático, engraçado, robusto e surpreendentemente ágil; giz pastel seco sobre papel, textura artesanal, contornos irregulares, cores industriais, monitor com rosto turquesa, ombreiras assimétricas, lenço vermelho e marreta pesada. O resultado precisa parecer um personagem de um jogo 2D independente profissional, não um manequim mecânico nem um conjunto de sprites que apenas gira.

Este pacote contém 16 poses MP11, 17 componentes físicos MP12, 6 expressões e o vídeo conceitual MP13-EXP01. Leia README, CATÁLOGO (CATALOGO.md), INVENTARIO e NOTAS_TECNICAS antes de implementar. Use MP11-01 como modelo mestre. O vídeo é referência experimental, não meta final: queremos superá-lo. Não use a arte pré-giz como padrão atual.

## 2. Preservação do projeto e escopo

Leia as instruções e o estado atuais do repositório, BASTAO, ESTADO, revisões RC04 e skill de direção de animação quando presentes. Trabalhe em branch experimental, mantendo a versão jogável anterior intacta e acessível por uma opção de seleção/comparação. Preserve o trabalho já realizado, inclusive C3.1 e R1, como referência/retorno. Confirme a versão Godot realmente utilizada no projeto.

Não modifique regras de combate, hitboxes, alcance, dano, cooldowns, hitstop, física global, controller, modos ou demais personagens. Um adaptador visual para consumir estados/eventos existentes é permitido; se faltar um evento, prefira expor um sinal somente de leitura sem alterar comportamento. Registre qualquer incompatibilidade mecânica e apresente proposta separada se for necessário alterar a jogabilidade; não faça essa alteração nesta etapa. Não inicie uma refatoração global. Não desenvolva um sistema universal antes de validar o Marretão.

## 3. Preparação da arte e montagem mestre

1. Verifique o inventário e mantenha originais imutáveis. Crie derivados para jogo, tratando alfa e halos de forma não destrutiva. Use filtros adequados à textura (não pixel art por padrão), teste resolução real e desempenho. Não gerar novas artes, não redesenhar o personagem com primitivas, não trocar texturas pelas poses inteiras.
2. Reconstrua as proporções a partir da guarda MP11-01: cabeça grande, corpo compacto, membros curtos e robustos, botas pesadas e ferramenta proporcional. Identifique e registre pivôs, escala relativa e ordem de desenho de cada peça. A anatomia da arte define o esqueleto; aproveite a lógica anterior somente quando servir ao novo corpo. Não comprima ou estique segmentos rígidos para caber no rig antigo.
3. Crie rig hierárquico próprio em Godot, usando Skeleton2D/Bone2D, Node2D ou composição equivalente conforme avaliação técnica. Separe estado do jogo, pose, resolução de articulações e renderização. Mantenha parâmetros editáveis e um único conjunto de recursos para todas as ações.
4. Estrutura mínima sugerida (adapte a implementação e documente as decisões): raiz visual → pelve → tronco → cabeça/rosto/antena e ombros; pelve → coxas → canelas → botas; ombros → braços superiores → antebraços → mãos; base do lenço presa ao tronco/pescoço, extensão deformável; marreta rígida em referência própria, com pontos locais de pegada. O rig deve poder espelhar o sentido de movimento sem alterar a física.
5. Use ordenação coerente de membros próximos/distantes, ombreiras, tronco, lenço, cabo e dedos. Teste cruzamento das mãos, sobreposição nas articulações e agachamento. Não duplicar discos nem deixar membros desconectados. Use restrições articulares e IK onde ajudam, sem reduzir a naturalidade do movimento. Se houver incompatibilidade material de uma peça, mostre o caso e sugira a menor correção necessária.
6. Monte as seis expressões com mesma âncora e máscara dentro da tela. Faça os estados faciais refletirem o movimento e os eventos. Permita troca de mão de pegada, mão aberta e punho fechado sem salto na conexão do punho.
7. A marreta é um corpo rígido de tamanho constante; não alongar o cabo nem mover sua cabeça independentemente. Defina duas âncoras de empunhadura e uma região de contato visual. Resolva as mãos em relação ao cabo e os braços em relação às mãos. Quando for usada com uma mão, mantenha a outra livre e expressiva. Evite corrigir o contato com teleporte da ferramenta ou alongamento dos braços.

## 4. Primeira montagem e prova visual

Antes de multiplicar animações, obtenha uma guarda reconhecível e compare diretamente à MP11-01. Faça a montagem com as peças reais, incluindo regiões de sobreposição, não uma nova imagem gerada. Mostre as poses de guarda, corrida, compressão do salto, preparação pesada, impacto pesado e comemoração, com o mesmo rig e os mesmos sprites. Verifique todas as expressões e mãos. Use o tamanho real de gameplay, fundo do jogo, e uma ampliação para revelar encaixes. Esta checagem deve ser breve e servir à primeira versão em movimento, não virar outro ciclo longo de aprovações de pranchas.

## 5. Direção de animação

Construa movimentos com intenção e leitura rápida: antecipação, compressão/extensão por articulação, arcos, transferência de peso, aceleração, desaceleração, recuperação, assimetria e movimentos secundários. Priorize a sensação de jogo, não animações longas e bonitas que travam o controle. O corpo inteiro deve participar: quadril e tronco iniciam ou acompanham o esforço, pernas sustentam o peso, cabeça reage, antena e lenço seguem com atraso controlado.

- Guarda: postura viva, respiração mecânica discreta, rosto travesso, pequenas variações sem ruído constante.
- Corrida, partida, virada e freio: passadas claras e plantações coerentes, tronco inclinado, quadril ativo, pés sem escorregar indevidamente; ferramenta e acessórios reagem à inércia. Mudar direção sem espasmos ou troca de mão impossível.
- Salto/queda/aterrissagem: distinguir as fases pela silhueta; compressão rápida, impulso, preparação da queda e absorção do impacto; não atrasar o salto em nome da antecipação.
- Ataque rápido e combo: pancada curta com intenção corporal, leitura da face de impacto, recuperação responsiva. Diferenciar golpes do combo quando isso for possível sem alterar mecânica. Preservar instante de acerto existente e evitar aparência de segundo golpe na volta.
- Ataque pesado, erro e carregado: antecipação clara quando o estado permitir, arco expressivo, peso e retorno natural. Durante o carregamento manter pose sustentável, cancelar quando o jogo autorizar. Não deixar a marreta parecer outro ataque na recuperação. Contato visual deve representar o tipo de golpe real (não necessariamente no chão).
- Esquiva: silhueta baixa, rápida e própria, não apenas corrida; responder imediatamente ao controle.
- Dano, arremesso, queda e recuperação: expressões e reações claramente diferentes, perda de equilíbrio cômica, retorno controlado conforme estados existentes.
- Comemoração: gesto orgulhoso, uso de mão alternativa, rosto alegre; não prejudicar comandos ativos. Se o estado de vitória não existir, demonstrar em modo de laboratório.
- Outros estados existentes (ataque aéreo, direcional, etc.): inventariar e mapear o visual sem criar novas mecânicas. Caso não haja tempo para todos, priorizar os estados frequentes e indicar explicitamente os que mantêm o visual antigo ou fallback.

Anime o lenço e a antena com atraso e amortecimento moderados, evitando oscilações exageradas. O rosto deve mudar de acordo com ações e eventos, não por temporizador aleatório desconectado do gameplay. Preserve cores e silhueta em ambos os sentidos.

## 6. Jogabilidade: integração experimental

Após obter a montagem base, conecte o novo visual a uma cena jogável do Bota Abaixo usando o controller e as regras existentes. Não pare apenas em uma demonstração renderizada. Ofereça seleção entre o Marretão estável e o novo visual, com mesma física, mesma entrada e mesmos eventos. Integre animações às transições reais, incluindo interrupções, contato, retorno de controle e recuperação. Use o relógio do motor como referência de sincronização; não introduza atraso de input ou root motion que altere deslocamento físico. A antecipação artística deve caber no tempo existente.

Prioridade: guarda/corrida, salto/queda/aterrissagem, ataque rápido/pesado e esquiva funcionando em gameplay. Em seguida, reações e demais estados. Produza uma rodada integrada e uma rodada curta de correções de problemas realmente visíveis ou jogáveis; não investir sucessivas rodadas em métricas isoladas sem benefício perceptível.

Teste com alvo parado e alvo em movimento, distâncias próximas e normais, corrida e virada, combo, acerto/erro, carga/cancelamento, esquiva, dano, aterrissagem e transições rápidas. Se a geometria impedir contato numa situação, preserve as mecânicas e documente a divergência; não mascarar com aumento de alcance. Reutilize a infraestrutura de testes existente onde aplicável, preserve as regressões protegidas e não confunda um teste intermitente antigo com nova regressão sem evidência.

## 7. Evidência e qualidade de aprovação

A revisão deve ser visual e jogável, além de técnica. Entregue captura contínua em tempo real a 60 fps se possível, com gameplay na escala normal e uma versão ampliada; mostre uma comparação antigo × novo com o mesmo roteiro de entrada. Inclua um trecho de luta real com movimentação livre e transições, não só poses ou sequência programada. Mostre também o personagem sobre fundo contrastante para evidenciar transparência. Os vídeos precisam vir da execução do rig, não de gerador de vídeo.

Avalie objetivamente:
- fidelidade à guarda e à identidade de giz/papel; silhueta legível sem depender de efeitos;
- articulações conectadas e empunhadura convincente, sem esticar metal ou ferramenta; rosto contido na tela;
- peso, humor, intenção, movimento de corpo inteiro e diferenciação de ações;
- contato sincronizado ao motor e recuperação sem ataques fantasmas;
- resposta aos comandos equivalente à versão estável, sem bloqueios acrescentados;
- transições, inversão de direção, corrida, aterrissagem, esquiva e interrupções sem saltos grosseiros;
- desempenho aceitável em cena normal, sem custo desnecessário de texturas gigantes;
- nenhuma regressão introduzida em combate ou controller.

Se usar a rubrica existente 0–4, mantenha-a: 0 ruim, 1 fraco, 2 experimental, 3 bom, 4 referência. Contato, Responsividade, Legibilidade e Qualidade visual devem atingir pelo menos 3 para propor aprovação final, mas não atribua nota a itens não observados. Folhas estáticas não comprovam fluidez ou jogabilidade. Não declarar aprovação final sem evidência e avaliação humana. Identifique plataformas efetivamente executadas, distinguindo editor, binário Linux e Windows; exportar não equivale a testar. Não invente resultados.

## 8. Entrega concreta

Entregue ao final desta execução, na medida em que o ambiente permitir:
- commit/branch identificados; recursos originais preservados e derivados organizados;
- cena/rig modular reutilizando as artes, com pivôs, hierarquia, escala, máscaras e camadas documentados;
- demonstração jogável experimental, launcher e build ou instruções reproduzíveis, sem substituir a versão estável;
- seis montagens de referência e vídeo contínuo do novo rig em movimento, comparação antigo × novo e trecho de gameplay real;
- relatório curto com o que funciona, o que falta, plataformas/testes efetivos, problemas visuais e técnicos, ações propostas, caminhos dos arquivos e como reproduzir. Atualizar BASTAO e ESTADO conforme convenções do repositório.

Se houver bloqueio para executar algum item, entregue tudo que estiver funcional e informe exatamente o bloqueio; não substitua implementação por relatório teórico. Se houver necessidade de nova arte, envie a evidência e um pedido pontual, sem inventar outro personagem.

## 9. Princípio final da direção

Não queremos apenas um esqueleto tecnicamente correto. Queremos um robô divertido de olhar, divertido de controlar e divertido de usar em combate. O esqueleto é um meio para alcançar essa qualidade. O próximo resultado precisa ser uma evolução concreta e visível dentro do Bota Abaixo, preservando o que já funciona e permitindo comparação e retorno. Priorize a experiência de jogar.
