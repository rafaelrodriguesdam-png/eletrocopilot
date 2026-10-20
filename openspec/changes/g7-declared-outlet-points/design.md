# Desenho proposto

## Fronteiras

O domínio recebe as duas novas entradas e valida seus tipos. O motor calcula
o mínimo, resolve a origem da quantidade, valida sua suficiência, conta os
pontos abrangidos e calcula a potência. A apresentação apenas coleta entradas
e exibe resultados/erros. Renderizadores e CSV não refazem o cálculo.

Resolver mínimo e total uma vez por ambiente antes da soma do projeto. Essa
resolução deve ser compartilhada pela previsão e divisão de circuitos, sem
duas implementações da política. Preservar o cálculo isolado de ambiente como
estimativa sem conhecimento do total global, com limitação explícita.

O resultado passa a distinguir quantidade mínima e quantidade efetivamente usada,
sua origem e a existência de estimativas no conjunto. Projetos com total explícito
e TUG histórica no mesmo ambiente devem falhar de forma controlada antes de
produzir resultados parciais. Não tratar unidades de carga como pontos físicos.

## Persistência e rastreabilidade

Atualizar entidade `Ambiente`, `AmbienteDTO`, caso de uso, contratos de sessão,
edição/assinatura, adaptadores de proveniência, JSON e schema público 1.4.
Não usar a descrição genérica do ambiente como substituto implícito da justificativa.
O campo dedicado torna validação, migração e exibição verificáveis.

A mudança de política efetiva exige atualizar o manifesto/ruleset e suas
evidências. Não manter fingerprint antigo depois da mudança de significado de
quantidade. Históricos preservam seus schemas e identificação de origem.

## Arquivos e áreas afetadas

- `src/eletrocopilot/domain/entities/ambiente.py` e validações relacionadas.
- `src/eletrocopilot/application/dto/ambiente_dto.py` e conversão no caso de uso.
- `engineering/load_forecast/environment.py`, `engineering/outlets/residential.py`
  e `engineering/circuits/residential.py`, sob `src/eletrocopilot/`.
- `engineering/provenance/residential.py`, manifesto e versão de política.
- `presentation/streamlit/flow.py`, estado, formulário, `json_local.py`,
  `json_compatibility.py`, exportações e exemplos, sob `src/eletrocopilot/`.
- `schemas/`, renderizadores, testes unitários, integração, AppTest e snapshots.
- `docs/fase-24j.md`, matriz normativa e documentação de compatibilidade.

## Alternativas consideradas

- Somar `Carga.quantidade`: rejeitada como alteração automática, pois o contrato
  atual não garante equivalência entre unidade de carga, módulo e ponto físico.
- Campo apenas para adicionais: não escolhido; o total explícito evita dúvidas
  sobre a inclusão do mínimo e pode ser conferido diretamente na planta.
- Reescrever automaticamente cargas antigas: rejeitada por risco de dupla
  contagem, perda de potência declarada ou conversão sem base física.

## Limites e reversão

Não implementar tabela de condutores, proteções nem nova geometria. Manter o
aviso de conferência da bancada já existente. Validar em uma branch de correção
aprovada. Não publicar JSON 1.4 nem modificar a branch remota antes da revisão
do diff e da autorização aplicável. Não descartar dados 1.4 em uma reversão.
