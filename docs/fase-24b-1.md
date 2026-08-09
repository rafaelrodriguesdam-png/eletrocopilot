# Fase 24B-1 — Contrato estrutural de ligação de circuitos

## Objetivo

Introduzir um contrato de domínio imutável para representar explicitamente
quais fases de um sistema de alimentação são utilizadas por uma ligação de
circuito e se o neutro participa dessa ligação.

Esta fase é exclusivamente estrutural.

Ela não associa ainda a ligação a um circuito sugerido específico e não altera
o cálculo de corrente existente.

## Contexto

A Fase 24A introduziu o sistema de alimentação do projeto com:

- fases disponíveis;
- disponibilidade de neutro;
- tensão fase-neutro;
- tensão fase-fase;
- origem dos dados.

Esse contrato informa o que existe na alimentação, mas não define como cada
circuito está conectado.

A Fase 24B inicia essa segunda responsabilidade.

## Contrato `LigacaoCircuito`

O objeto contém:

- `fases_utilizadas: tuple[FaseAlimentacao, ...]`;
- `neutro_utilizado: bool`.

O contrato é:

- imutável;
- estrutural;
- determinístico;
- independente da interface;
- independente do cálculo de corrente;
- independente de balanceamento automático.

## Invariantes

A ligação deve possuir entre uma e três fases.

As fases:

- devem ser instâncias de `FaseAlimentacao`;
- não podem se repetir;
- são normalizadas para ordem canônica F1, F2 e F3.

`neutro_utilizado` deve ser booleano.

No modelo atual, uma ligação que utiliza somente uma fase precisa utilizar
neutro.

## Validação contra o sistema de alimentação

`LigacaoCircuito.validar_no_sistema()` verifica somente compatibilidade
estrutural.

A ligação é rejeitada quando:

- utiliza uma fase não disponível no sistema;
- utiliza neutro quando o sistema não disponibiliza neutro;
- recebe um objeto que não é `SistemaAlimentacao`.

A validação não escolhe automaticamente uma fase alternativa.

## Exemplos estruturais válidos

### Fase-neutro

- F1;
- neutro utilizado.

### Fase-fase

- F1 + F2;
- neutro não utilizado.

### Multifásica

- duas ou três fases utilizadas;
- neutro utilizado ou não, quando compatível com o sistema declarado.

## Fora de escopo

A Fase 24B-1 não implementa:

- vínculo persistente entre ligação e `SuggestedCircuit`;
- seleção automática de fases;
- balanceamento de fases;
- tensão resolvida a partir da ligação;
- corrente conforme tipo de ligação;
- polos de proteção;
- dimensionamento de condutores;
- disjuntores, DR ou DPS;
- queda de tensão;
- regras novas da NBR 5410;
- regras de concessionária;
- alterações de JSON;
- alterações no Streamlit.

## Decisão de modelagem

O identificador textual dos circuitos sugeridos, como `CIR-ESP-01`, não faz
parte de `LigacaoCircuito`.

A ligação representa somente a topologia estrutural usada pelo circuito.

A associação entre uma ligação e uma divisão concreta de circuitos será
tratada em etapa posterior da Fase 24B, junto de uma assinatura determinística
da divisão.

Isso evita que uma ligação antiga seja silenciosamente reutilizada para outro
circuito quando a composição ou a ordem das cargas mudar.

## Arquivos principais

- `src/eletrocopilot/domain/entities/ligacao_circuito.py`;
- `src/eletrocopilot/domain/entities/__init__.py`;
- `tests/unit/domain/test_ligacao_circuito.py`.

## Testes

A cobertura verifica:

- ligação fase-neutro;
- ligação entre fases;
- normalização da ordem;
- ausência e duplicidade de fases;
- tipos inválidos;
- uma fase sem neutro;
- compatibilidade com o sistema;
- fase indisponível;
- neutro indisponível;
- ligação multifásica sem neutro;
- objeto de sistema inválido;
- imutabilidade.

## Próxima etapa

A Fase 24B-2 deve introduzir o plano determinístico que associa circuitos
sugeridos às suas ligações declaradas e identifica quando esse plano ficou
obsoleto após uma mudança na divisão ou no sistema de alimentação.

A corrente conforme a ligação permanece reservada para a Fase 24C.
