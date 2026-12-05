# MP13 — Notas de pré-produção e validação

**Versão compacta (até 30 MB):** as 40 imagens (39 recursos aprovados + 1 referência histórica) foram convertidas para WebP com qualidade RGB 95, mantendo resolução e canal alfa original pixel a pixel. A compressão RGB é com perdas; os PNGs originais não estão neste ZIP e continuam preservados no pacote integral de 87,4 MB no Drive. O MP4 foi mantido byte a byte. Os caminhos, tamanhos e hashes do inventário referem-se aos WebP entregues; os hashes e tamanhos dos PNGs fonte também foram registrados. Para edição, decodifique os WebP em RGBA/PNG se necessário (sem recuperar informação RGB perdida). Preserve estes arquivos como fontes imutáveis da edição compacta; produza derivados para o jogo.


## 1. Auditoria dos arquivos

Foram abertos e verificados 39 PNGs originais: 16 poses, 17 peças e 6 expressões. O inventário foi conferido pelas miniaturas dos arquivos e pelos códigos das versões aprovadas. No pacote integral anterior, todos os arquivos foram copiados byte a byte; o catálogo mantém o número original no nome. Os PNGs possuem canal RGBA, mas suas dimensões variam. Os seis rostos têm 1536 × 1024. A simples presença de alfa não garante qualidade do recorte: há grandes áreas de opacidade parcial e halos visíveis em algumas peças. A coluna `pct_alpha_255` registra a porcentagem efetiva de pixels totalmente opacos, sem arredondamento inteiro. Não se deve inferir que todo pixel parcialmente transparente seja defeituoso.

O arquivo `82609.png` é a queda aprovada; `82610.png` é a tentativa de aterrissagem que foi rejeitada. As versões finais do impacto pesado e da esquiva são 82627 e 82626. As seis peças da prancha 82652 foram substituídas pelas versões individuais 82653–82658. Os demais itens corrigidos foram substituídos conforme catálogo. Não misturar versões antigas com as atuais.

## 2. Vídeo experimental

Arquivo 82671.mp4, H.264, 1280 × 720, 60 fps, 900 quadros, 15,0 s, sem canal alfa (yuv420p). O vídeo original foi preservado sem recodificação. Uma amostragem visual de um quadro por segundo mostrou: guarda inicial, mudança de postura e deslocamento, salto, marreta erguida, posição rebaixada, reação/arremesso, posição no chão, recuperação e gesto final. Os quadros mostram o novo acabamento e a modularidade aparente, mas o corpo fica pequeno no enquadramento; proporções, silhueta e amplitude das poses ainda podem melhorar. O vídeo não comprova a qualidade das transições, a sincronização com hitboxes, os contatos das mãos ou a resposta ao controle; não houve teste jogável ou análise temporal integral nesta preparação.

**Direção:** superar o vídeo, não copiá-lo quadro a quadro. Mostrar o personagem em escala real e em ampliação; dar ao corpo participação nas ações, evitar postura vertical repetitiva, preservar o peso da ferramenta sem atrasar o comando do jogador.

## 3. Tratamento dos sprites — proposta para execução

- Preservar originais; gerar PNGs derivados RGBA. Comparar em fundo claro, escuro e no cenário real. Eliminar apenas resíduos fora da silhueta, não a granulação interna; restaurar opacidade de regiões sólidas quando necessário. Não fazer limiar global cego, pois destrói bordas, furos e textura. Não dilatar o fundo ou converter para RGB opaco.
- A caixa de cada imagem é diferente da dimensão física do objeto. Definir escala por referências anatômicas e distâncias entre pivôs, nunca normalizar todas as texturas para a mesma largura. Calibrar pela guarda e registrar o fator de cada peça.
- Os encaixes desenhados não necessariamente correspondem ao centro mecânico real. Usar sobreposição e, se necessário, máscaras/ordem de camadas; avaliar em rotação. O braço e a coxa já possuem discos de cotovelo/joelho; não duplicar essas tampas. Tronco, quadril e mão foram aceitos provisoriamente, sujeitos a prova de montagem. Não acrescentar peças visíveis genéricas para esconder falhas.
- A mão de pegada é uma vista fechada. Para o cabo, pode ser necessário dividir derivado em camadas de palma e dedos, ou usar máscara para oclusão. Não separar dedos com recortes que criem vazios. Fazer ambas as mãos seguir o cabo rígido por alvos locais; o ponto de rotação do punho é distinto do ponto de pegada.
- O lenço tem base e extensão. A extensão pode usar malha/ossos com movimento secundário moderado, preservando o furo e as pontas. A antena pode receber pequena deformação localizada na haste, mantendo lâmpada e base reconhecíveis.
- Os rostos têm halos e ocupações distintas apesar do canvas comum. Registrar região útil do monitor, ajustar os seis overlays a um sistema local comum e mascarar rigorosamente dentro da tela. Não recortar cada expressão e simplesmente centralizá-la; isso produz saltos. Preservar a textura, a cor e a legibilidade.
- Manter as duas ombreiras distintas e a leitura em três quartos. Reutilizar braços/pernas com camadas próximas e distantes; espelhar a montagem no sentido de movimento sem perder a lógica da empunhadura. Avaliar o resultado nos dois sentidos.

## 4. Referência de movimento

| Grupo | Poses MP11 | Intenção |
|---|---|---|
| Guarda / locomoção | 01–03 | Atitude travessa, passada ampla e frenagem com inércia |
| Salto / queda | 04–07 | Antecipação, impulso, queda claramente distinta e absorção do impacto |
| Ataque rápido | 08 | Pancada curta, corpo acompanha; contato coincide com o evento do motor |
| Ataque pesado | 09–11 | Preparação ampla, impacto decisivo, recuperação expressiva |
| Esquiva | 12 | Silhueta baixa e alongada; não apenas corrida ou guarda agachada |
| Reações | 13–15 | Perda de equilíbrio, arremesso e recuperação do chão |
| Comemoração | 16 | Alegria e orgulho, gesto com mão livre |

Os desenhos são referência de intenção, não coordenadas exatas nem tempos obrigatórios. A marretada no chão é uma pose conceitual: adaptar o ponto de contato ao golpe efetivo do jogo, sem mover hitboxes por conveniência artística. Reproduzir a leitura, não forçar correspondência pixel a pixel.

## 5. Limites desta preparação

Não foi feito tratamento definitivo do alfa, montagem de sprites, teste de rig, teste de colisões ou execução do jogo. O repositório não foi alterado. As sugestões acima são decisões de direção técnica para o Claude validar na implementação; não são fatos de um rig já pronto.
