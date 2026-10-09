# Fase 2.5

## Objetivo

Revisar tecnicamente a previsao de carga da Fase 2, tornar a classificacao de
ambientes segura para evolucao e preparar o desenho da futura entrada de cargas
de uso especifico (TUE).

Nenhuma regra de TUE, circuitos, condutores, disjuntores ou queda de tensao foi
implementada nesta fase.

## Modulos Revisados

- `engineering/lighting/residential.py`: parametros e rastreabilidade da
  iluminacao.
- `engineering/outlets/residential.py`: selecao de criterios, formulas e
  rastreabilidade de TUG.
- `engineering/load_forecast/environment.py`: composicao das parcelas.
- `engineering/_ledger.py`: conversao de referencias em regras aplicadas.
- `standards/nbr5410/residential.py`: parametros e grupos de ambientes.
- `standards/nbr5410/references.py`: metadados normativos e internos.
- `standards/nbr5410/assumptions.py`: hipoteses e limites do MVP.

## Achados e Decisoes

### Parametrizacao

Os valores tecnicos permanecem centralizados em
`standards/nbr5410/residential.py`. O motor nao contem constantes numericas
normativas.

O conjunto `general_perimeter_types` existia, mas nao era consultado. Um tipo
novo poderia receber silenciosamente o criterio geral. Agora as politicas:

- exigem que todos os tipos estejam classificados;
- rejeitam sobreposicao entre criterios;
- fazem o motor consultar explicitamente o grupo geral;
- falham durante a inicializacao se a taxonomia e a politica divergirem.

### Calculation Ledger

Cada passo da previsao agora registra:

- as entradas efetivamente usadas pelo criterio selecionado;
- a formula especifica, inclusive arredondamento;
- a regra aplicada e sua fonte;
- a versao da politica interna;
- o resultado e a justificativa tecnica.

A potencia adicional por bloco, ausente no registro de iluminacao, foi
incluida. Contagens passaram a ser armazenadas como valores numericos. A soma
final usa uma referencia interna do EletroCopilot para nao ser apresentada
indevidamente como uma nova exigencia normativa.

O campo opcional `edicao_fonte` foi adicionado as referencias e ao Ledger. Ele
nao foi preenchido por inferencia. A edicao oficial adotada deve ser confirmada
em fonte licenciada antes de novas regras normativas.

## Taxonomia de Ambientes

Tipos suportados:

| Grupo funcional | Tipos |
| --- | --- |
| Cozinha e serviço | `COZINHA`, `COPA`, `COPA_COZINHA`, `AREA_SERVICO`, `LAVANDERIA`, `COZINHA_AREA_SERVICO`, `ANALOGO_COZINHA_SERVICO` |
| Banheiro | `BANHEIRO` |
| Varanda | `VARANDA` |
| Regra geral | `SALA`, `DORMITORIO`, `GARAGEM`, `OUTRO` |

Foram adicionados `COPA`, `COPA_COZINHA` e `LAVANDERIA`. Nenhum nome anterior
foi alterado, evitando migracao destrutiva de DTOs. O termo interno
`wet_area_types` foi removido: cozinha e area de servico formam um grupo
funcional para a politica de TUG, mas nao devem ser classificados genericamente
como ambientes molhados.

`OUTRO` foi mantido para compatibilidade. Seu uso exige revisao profissional,
pois um nome generico nao garante que o criterio geral seja adequado.
`COZINHA_AREA_SERVICO` representa a categoria explicitamente citada na NBR
5410. `ANALOGO_COZINHA_SERVICO` só deve ser escolhida após classificação
manual do projetista; o programa não infere analogia pelo nome do ambiente.
As duas categorias usam o grupo de política de cozinha e serviço já existente.

## Preparacao para TUE

### Fluxo Proposto

1. A interface futura envia dados simples por `CargaDTO`.
2. O caso de uso valida a origem dos dados e converte as grandezas em Value
   Objects.
3. `Carga` representa a TUE declarada pelo projetista com `TipoCarga.TUE`.
4. Um servico deterministico agrega potencia unitaria e quantidade sem alterar
   a entidade ou inventar dados ausentes.
5. A previsao do ambiente incorpora a parcela de TUE.
6. Cada carga e a agregacao final geram passos no `CalculationLedger`.

A potencia de placa e uma entrada profissional, nao uma decisao de IA. A IA
futura podera organizar o texto recebido, mas a confirmacao da grandeza e sua
unidade deve ocorrer antes do motor.

### Arquivos Propostos para a Fase 3

- `engineering/specific_loads/residential.py`: validacao e agregacao
  deterministica das TUE declaradas.
- `engineering/load_forecast/environment.py`: inclusao da parcela TUE no
  resultado do ambiente.
- `standards/nbr5410/references.py`: referencia compacta aplicavel a TUE,
  somente apos validacao da fonte oficial.
- `application/dto/carga_dto.py`: evolucao contratual apenas se forem aceitas
  formas alternativas de potencia de placa.
- `domain/entities/carga.py`: esclarecimento da semantica de potencia unitaria
  antes da agregacao por quantidade.

Um modulo normativo exclusivo para TUE somente deve ser criado se houver
parametros ou politicas reais a centralizar. Um arquivo vazio anteciparia uma
abstracao sem responsabilidade.

### Value Objects

- `PotenciaVA`: representacao canonica da potencia aparente usada na previsao.
- `TensaoV`: tensao nominal declarada, quando disponivel.
- `PotenciaW`: potencia ativa de placa, se o contrato futuro a aceitar.
- `CorrenteA`: corrente nominal declarada, sem derivacao nesta etapa.

Converter `PotenciaW` para `PotenciaVA` exige informacao adicional, como fator de
potencia. Enquanto esse contrato nao existir, o MVP deve exigir `PotenciaVA` e
nao assumir um fator.

### Registro no Ledger

Para cada TUE, o Ledger devera registrar identificador e nome da carga,
quantidade, potencia aparente unitaria, tensao nominal opcional, origem
declarada, formula de agregacao e potencia total da carga. Outro passo somara as
TUE do ambiente. Regras internas e referencias normativas devem continuar
separadas.

### Testes Esperados

- uma TUE e varias TUE no mesmo ambiente;
- quantidade maior que um e potencia total;
- ambiente sem TUE;
- rejeicao de potencia, quantidade ou unidade invalidas;
- rejeicao de conversao de W para VA sem dados suficientes;
- preservacao de iluminacao e TUG ao incluir TUE;
- Ledger completo por carga e na agregacao;
- limites de responsabilidade entre DTO, caso de uso, dominio e motor.

## Riscos e Pendencias

- Confirmar e registrar `edicao_fonte` a partir da norma oficial adotada.
- Definir se `Carga.potencia_va` e potencia unitaria e, se necessario, renomear
  o campo com migracao coordenada de DTOs e testes.
- Decidir se o MVP aceita somente VA ou tambem dados de placa em W.
- Evitar dupla contagem entre TUG prevista e uma carga especifica declarada.
- Manter `OUTRO` sujeito a confirmacao explicita do projetista.

## Conclusao

Os fundamentos da Fase 2 estao tecnicamente preparados para iniciar o trabalho
de TUE. A Fase 3 deve comecar pela confirmacao da edicao normativa e pelo
fechamento do contrato semantico de `Carga`, antes de qualquer novo algoritmo.
