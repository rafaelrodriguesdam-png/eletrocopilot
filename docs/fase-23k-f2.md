# Fase 23K-F2 — leitura técnica atual pós-24C

A Fase 23K-F2 cria um read model técnico pós-24C, determinístico, imutável e não normativo. Ele não altera a revisão normativa atual, não certifica conformidade e não substitui `ResidentialProjectReview`.

## Escopo e limites

- O read model lê o estado técnico efetivamente presente no projeto e nos resultados já produzidos.
- Ele não recalcula corrente, não escolhe condutores, não cria ligações automáticas e não altera o gate normativo.
- Ele reutiliza fingerprint, plano e frescor já existentes para expor o estado atual sem converter fatos técnicos em alegação de conformidade.
- O plano parcial permanece parcial. Circuitos sem associação continuam distintos de circuitos sem resultado de corrente.
- A mudança de tensão pode manter o frescor estrutural do plano e invalidar o digest do cálculo reproduzível, preservando essa distinção.
- A corrente trifásica continua fora do escopo atual do motor de corrente.

## O que a leitura expõe

- sistema de alimentação declarado;
- fases disponíveis e neutro;
- circuitos atuais;
- plano de ligações ausente, atualizado ou desatualizado;
- circuitos associados e ainda sem associação;
- existência ou ausência de resultado de corrente conforme ligação;
- circuitos efetivamente calculados e pendentes;
- fingerprint atual;
- digest do plano;
- state digest;
- frescor do plano e do estado reproduzível;
- reprodutibilidade e freshness do estado atual.

## Regras de integração

- A F2 não altera a interface Streamlit.
- A F2 não altera o gate normativo nem a revisão atual.
- A F2 não calcula nova engenharia; apenas lê os contratos já existentes.
- A F2 reutiliza `CalculationFingerprint`, `PlanoLigacoesCircuitos`, `ResidentialConnectionPlanFreshness`, `ResidentialReproducibleFreshness` e `ResidentialReproducibleState`.
- Quando não há resultado de corrente conforme ligação, o estado técnico representa ausência, não ausência de associação.
- Quando não há sistema de alimentação atual, a F2 não inventa frescor estrutural do plano: o campo correspondente é `None`.
- O read model é imutável e usa coleções determinísticas em tuplas.

## Integração futura

A integração Streamlit fica para a Fase 23K-F3. Esta F2 apenas define um read model técnico confiável para apresentar fatos do estado atual pós-24C em uma fase posterior de apresentação.
