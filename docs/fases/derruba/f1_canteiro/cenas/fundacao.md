# Cena 2 — FUNDAÇÃO (`fundacao`) · Canteiro de Obras (última cena)

**Ficha:** subsolo escuro, luz de lâmpadas e do poço · `etapa2: 0,26,40,18` · paleta concreto escuro `#5d6b7d`, ferrugem
`#a8582e`, água `#4f86a8`, luz `#ffe7a8` · fotografia: `art/out/fase1_etapa2.png` (revista em 2026-11-25).

| Estrutura | Tipo | Na conta? |
|---|---|---|
| 3 lajes de fundação sobre o vazio (tiles do `.lvl`, linha 41; vãos abertos = KO) | **BASE FIXA** | não |
| Blocos e baldrames (tiles) | **BASE FIXA** | não |
| 3 plataformas sobre estaca (hp 2) | destrutível | sim |
| 2 entulhos (pedaços da laje que caíram; hp 2) | destrutível, gerado | não (pedaço gerado) |

Perigos/mecanismos: M6 bate-estaca (torre), M7 água (cachoeiras e jorros do teto), M8 vagonete, M9 gerador.
Eventos: G14, G04, G06, G10, G03, G11, V2, V3. Última cena: sem transição e sem deterioração espontânea (D1).
Composição revista pelo usuário (2026-11-25): poço aberto na terra, placas e lâmpadas presas ao cenário, nada no ar.

## Auditoria visual (2026-12-03) — usuário: "muito confusa… coisas que não fazem sentido… sem característica própria; refazer do zero"
Captura: `art/out/fase1/auditoria/fundacao_atual.png`. Problemas:
1. Sem identidade: lê como "porão genérico" (canos, lâmpadas), não como a FUNDAÇÃO de uma obra; nenhuma regra/mecânica própria.
2. Plataformas em "T" (laje fina sobre um palito) soltas no meio do escuro: parecem abstratas, sem função de obra.
3. A torre do bate-estaca cruza a plataforma do centro e o "T" central: não se entende o que é cenário e o que se pisa.
4. Água em "aquários" (lâminas com paredes de vidro sobre as lajes de baixo) + placa "ALAGA!" pendurada: não se sabe se dá
   para cair, nem de onde vem a água.
5. Gerador verde numa prateleira e registro vermelho num poste: função ilegível.
6. Viga/cano de ferrugem atravessando a tela inteira sem apoio; placa "!" solta no ar.
7. Paleta cinza sobre cinza: plataformas e fundo com o mesmo tom (pouco contraste); KO (vãos escuros) não se distingue.
8. Muitos perigos de tipos diferentes (estaca, água, vagonete, gerador) sem relação entre si.
