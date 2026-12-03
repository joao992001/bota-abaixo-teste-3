# 05 — Rubrica de revisão independente de animação

Avaliar a versão ANTERIOR e NOVA sem a justificativa do criador. Usar vídeo a 60 fps primeiro. Usar ¼ para investigar, não como julgamento principal.

**Escala:** 0 = reprovado / prejudica a leitura; 1 = fraco; 2 = aceitável experimental; 3 = bom; 4 = referência do projeto. Dê evidência com segundo/quadro, não adjetivo solto.

| Eixo | Pergunta obrigatória | Pontuação |
|---|---|---|
| Intenção | mesmo sem legendas, o jogador prevê uma marretada pesada? | 0–4 |
| Apoio | os pés e a bacia sustentam o esforço visivelmente? | 0–4 |
| Corpo inteiro | peito, braços e ferramenta compartilham a ação sem parecer bloco? | 0–4 |
| Inércia | o peso da marreta aparece ao iniciar e frear o arco? | 0–4 |
| Contato | face da marreta, alvo, hitstop e VFX coincidem? | 0–4 |
| Legibilidade | a 1x, preparação e contato são silhuetas distintas? | 0–4 |
| Recuperação | o personagem retorna ao controle e à guarda sem estalo? | 0–4 |
| Responsividade | feedback no frame do input; timings do jogo preservados? | 0–4 |
| Continuidade | corrida→golpe e virada→golpe não desmontam a pose? | 0–4 |
| Qualidade visual | melhora é clara sem setas e justificativas? | 0–4 |

## Regras de aprovação
- Itens **Contato**, **Responsividade**, **Legibilidade** e **Qualidade visual** devem atingir pelo menos **3/4** na opinião do usuário para avançar ao próximo conjunto de ações. Isso é uma meta experimental de revisão, não uma lei de animação.
- Se a nova versão perder para a anterior em dois eixos relevantes, não aprovar mesmo que o somatório seja alto.
- Se o revisor não conseguir ver os vídeos, registrar **NÃO INSPECIONADO**; não atribuir notas inventadas.
- A opinião do usuário prevalece na decisão de aprovação; não confundir métricas com autorização.

## Registro padrão
```
Versão / commit / data / assets inspecionados:
Controles e parâmetros mantidos? [SIM / NÃO / NÃO VERIFICADO]
Notas por eixo: ...
Evidências com timestamps: ...
3 pontos em que NOVO supera ANTERIOR: ...
3 problemas mais graves que restam: ...
Conflitos entre referência e projeto: ...
Veredito: APROVA / NÃO APROVA / INSUFICIENTE PARA JULGAR
Próximo experimento MÍNIMO: ...
```
