# Desenho da reconciliação

## Base e isolamento

Partir da main atual, conferindo novamente seu SHA antes de alterar qualquer
referência. Reaproveitar seletivamente a intenção da PR #49; não substituir
arquivos inteiros por versões da branch antiga nem forçar atualização de refs.

## Núcleo técnico

Concentrar a contribuição fixa e o score em
`engineering/balancing/phase_suggestion.py`. Usar correntes já calculadas e
ligações do estado reproduzível. Validar a base fixa e manter precisão Decimal
compatível com o contrato existente. Verificar o patch antigo contra o código
atual antes de reaproveitá-lo, inclusive assinaturas e identidades.

## Apresentação

O presenter recebe totais prontos, com referência anterior opcional. Integrar
a tabela na página atual de circuitos/fases e no caminho de compatibilidade
existente quando necessário. Não ampliar a migração dos AppTests legados nesta
entrega e não mover regras elétricas para a interface.

## Testes

Reaproveitar e revisar os testes de sugestão, métricas reproduzíveis e presenter
da PR #49. Adaptar o teste de aplicação à interface e aos contratos atuais.
O oracle deve ser independente do score de produção; a comparação pós-aplicação
deve usar o agregador técnico, não repetir apenas a mesma função testada.

## Documentação

Atualizar as seções de balanceamento e sua evidência, preservando as seções da
G7 e o estado atual do produto. A comparação GitHub entre branches divergentes
serve à triagem; o diff revisado da entrega será contra a main atual.
