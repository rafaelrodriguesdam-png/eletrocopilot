# Fase 23K-F1 — reconciliação histórica do gate pré-24A

## Objetivo

Registrar e reconciliar a apresentação do gate criado na Fase 23K-E, preservando
inteiramente seu resultado original e seu `release_target` (fase-24a), e evitando
que a interface sugira que aquele gate represente o estado operacional atual
do roadmap.

## Contexto

O gate produzido em 23K-E era um checkpoint determinístico e imutável usado
como ponto formal de parada e acompanhamento humano antes do início da Fase
24A. As Fases 24A, 24B e 24C já foram executadas posteriormente no projeto,
portanto a exibição desse gate na interface passou a ser semanticamente
obsoleta quando apresentada como uma decisão operacional atual.

Este documento descreve a intervenção mínima da Fase 23K-F1: tratar o gate
como um marco histórico de governança na apresentação e na documentação,
sem alterar o resultado do gate, suas contagens, evidências ou o `release_target`.

## O que foi alterado nesta Fase (F1)

- A interface trata o gate como "Marco histórico da fundação — pré-Fase 24A", com
  texto explicativo que esclarece que se trata de um registro histórico.
- As métricas visuais foram rotuladas como "Verificações do marco aprovadas",
  "Verificações do marco pendentes" e "Verificações do marco bloqueadas".
- As mensagens do presenter foram redigidas em linguagem histórica ("neste
  checkpoint histórico...") preservando referência a revisão humana/professor.
- A documentação foi atualizada com uma página explicando a reconciliação e o
  `mkdocs.yml` foi atualizado para incluir esta página imediatamente após
  `Fase 23K-E`.

## O que não foi alterado

- Nenhuma regra elétrica, cálculo, fingerprint, JSON, ruleset ou decisão do
  motor de governança foi alterada.
- `ResidentialGovernanceGate` e `engineering/review/governance.py` permanecem
  inalterados.
- O `release_target` do gate continua sendo `fase-24a`.
- Não foi criada aprovação humana retroativa nem alteração de evidências.

## Próximos passos (F2/F3)

- F2: futura leitura técnica pós-24C (não implementada aqui).
- F3: reconciliação final de revisão/documentação/UX (não implementada aqui).

## Fora do escopo desta F1

- Revisão técnica pós-24C;
- inclusão de `PlanoLigacoesCircuitos` na revisão técnica;
- inclusão da corrente conforme ligação na revisão técnica;
- persistência de revisão humana ou aprovação do professor;
- Fase 24D e balanceamento de fases;
- alteração de ruleset, cálculos, JSON, memorial ou persistência;
- marcar fases posteriores como concluídas.
