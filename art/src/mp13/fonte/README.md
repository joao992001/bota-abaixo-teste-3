# BOTA ABAIXO — MARRETÃO | Pacote de produção MP13 v1.0

**Versão compacta (até 30 MB):** as 40 imagens (39 recursos aprovados + 1 referência histórica) foram convertidas para WebP com qualidade RGB 95, mantendo resolução e canal alfa original pixel a pixel. A compressão RGB é com perdas; os PNGs originais não estão neste ZIP e continuam preservados no pacote integral de 87,4 MB no Drive. O MP4 foi mantido byte a byte. Os caminhos, tamanhos e hashes do inventário referem-se aos WebP entregues; os hashes e tamanhos dos PNGs fonte também foram registrados. Para edição, decodifique os WebP em RGBA/PNG se necessário (sem recuperar informação RGB perdida). Preserve estes arquivos como fontes imutáveis da edição compacta; produza derivados para o jogo.


**Direção visual:** giz pastel seco sobre papel, sucata carismática, combate lateral 2D.  
**Destino:** Claude, responsável pela implementação Godot.  
**Estado:** 39 recursos aprovados artisticamente, não homologados tecnicamente; vídeo experimental de referência.  
**Data:** 04/12/2026.

## Comece aqui

1. Extraia o ZIP mantendo a estrutura de pastas.
2. Leia [PROMPT_CLAUDE.md](PROMPT_CLAUDE.md) integralmente e use-o como ordem de execução.
3. Abra a guarda MP11-01 e o vídeo de `04_Animacao/` antes de trabalhar no rig.
4. Consulte [CATALOGO.md](CATALOGO.md) para localizar cada arte e [NOTAS_TECNICAS.md](NOTAS_TECNICAS.md) para as limitações verificadas.
5. Preserve os WebP entregues e consulte os PNG originais do pacote integral caso necessário. Trabalhe em derivados, em branch/cena experimental; não sobrescreva o personagem estável.

## Conteúdo

| Pasta / arquivo | Finalidade |
|---|---|
| `01_MP11_Poses/` | 16 referências de linguagem corporal; não são frames de animação a reproduzir em sequência. |
| `02_MP12_Componentes/` | 17 sprites compactados para montagem do novo rig. |
| `03_MP12_Expressoes/` | 6 expressões faciais intercambiáveis. |
| `04_Animacao/` | Vídeo experimental original de 15 s, 1280 × 720, 60 fps. |
| `05_Referencia_Historica/` | Conceito anterior ao giz, apenas para histórico. Não usar como padrão cromático ou anatômico atual. |
| `CATALOGO.md` | Índice de códigos, nomes, versões e arquivos. |
| `INVENTARIO.csv` / `.json` | Inventário dos 39 WebP e dados de origem, dimensões, opacidade e SHA-256. |
| `SHA256SUMS.txt` | Integridade dos arquivos do pacote. |
| `PROMPT_CLAUDE.md` | Ordem de execução, direção artística, escopo e critérios de entrega. |
| `NOTAS_TECNICAS.md` | Observações dos recursos, do vídeo e proposta de solução. |

**Fonte de verdade:** guarda MP11-01 + biblioteca MP11 para a aparência e o movimento desejado; MP12 para os recursos físicos; motor do jogo para regras de controle e eventos de combate. O vídeo é referência exploratória, não padrão final nem prova de integração.

As versões rejeitadas e substituídas não entram na biblioteca de produção. A arte histórica é identificada separadamente. Não há rig ou build já implementados neste pacote.
