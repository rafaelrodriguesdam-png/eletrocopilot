# Proposta de correção da G7

## Problema

A revisão recebida em 20/10/2026 classifica o item 5 como requerendo alteração:
a contagem deve representar pontos efetivamente previstos e a classificação
análoga deve possuir justificativa persistida e rastreável. Os demais itens
foram informados pelo usuário como corretos, nos limites de sua análise.
Este registro não acrescenta qualificação, assinatura ou fonte controlada não
informadas e não promove o ruleset a aprovação profissional.

Base remota inspecionada: PR #51, commit
`e7bb2926320f295f4b2786ed2a84db9d89ac2bd7`, ainda em rascunho.

## Achados confirmados no código

- A previsão soma apenas as quantidades mínimas calculadas por ambiente.
- A divisão de circuitos acrescenta cargas `TipoCarga.TUG` declaradas à
  previsão mínima, mas não as usa para determinar o limiar do projeto.
- `Carga.quantidade` representa unidades de carga; não é um contrato explícito
  de pontos físicos e não pode ser convertido silenciosamente para essa função.
- O formulário de cargas oferece TUE e equipamento específico. O caminho
  de TUG declarada existe no domínio/JSON, mas não como editor de pontos na UI.
- O ambiente possui descrição no domínio/DTO, mas não existe um campo próprio
  de justificativa de analogia no contrato de sessão e no JSON atual.

Reprodução executada em Python 3.13: cozinha com três pontos mínimos,
três banheiros de um ponto e uma carga TUG adicional de 100 VA/uma unidade.
O Ledger considera seis pontos e não aplica a alternativa; a previsão da
cozinha permanece 1.800 VA e seu circuito soma a carga declarada, totalizando
1.900 VA. Essa reprodução confirma o caminho atual, sem provar que a unidade
da carga adicional representa um ponto físico distinto.

## Resultado proposto

Adicionar total de pontos TUG previstos por ambiente e justificativa de analogia,
com fluxo completo por domínio, DTO, sessão, JSON, cálculo, Ledger e relatórios.
Apresentar separadamente quantidade mínima estimada e quantidade declarada.

## Escopo

- Novas entradas explícitas, sem inferência por nome ou quantidade de módulos.
- Potência e contagem coerentes no projeto e nos circuitos, sem duplicidade.
- JSON 1.4 com migração dirigida e preservação dos documentos históricos.
- Justificativa obrigatória para calcular ambiente análogo; ausência histórica
  deve ser apresentada para regularização, sem justificativa inventada.
- Assinatura, fingerprint, ruleset e testes de invalidação coerentes.

## Fora do escopo

Geometria, posicionamento físico, novas tabelas normativas, seleção de cabos,
proteções, fator de demanda, queda de tensão ou declaração de conformidade.
A mudança não transforma a previsão de potência de TUG em cálculo de demanda.

## Aprovação necessária

Aprovar o contrato proposto antes da implementação, em especial: total informado
em vez de número de adicionais; modo estimado para arquivos antigos; e bloqueio
da coexistência ambígua entre total de pontos e cargas TUG antigas. Essa escolha
altera contratos de domínio e persistência. Não fazer merge da G7 como aprovada
enquanto o item 5 permanecer aberto.
