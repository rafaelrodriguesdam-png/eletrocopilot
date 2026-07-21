# Fase 23C - Endurecimento das fronteiras numericas

## Objetivo

Corrigir os quatro comportamentos confirmados pela auditoria da Fase 23B sem
alterar calculos eletricos ou regras normativas:

- expoentes extremos atravessavam a importacao JSON;
- valores finitos enormes podiam quebrar assinatura, calculo ou apresentacao;
- temperatura fora de `-50..100` graus Celsius podia chegar ao estado antes da
  rejeicao no dominio;
- `CargaDTO` aceitava booleano como quantidade por coercao de `int`.

## Politica decimal operacional

A politica compartilhada fica em `domain/numeric_safety.py`. Ela classifica
separadamente numero invalido, valor nao finito, faixa computacional insegura,
valor nao positivo e intervalo especifico do campo.

Os limites sao exclusivamente operacionais:

| Verificacao | Limite |
| --- | ---: |
| Digitos significativos | ate 28 |
| Expoente armazenado | de -39 a 12 |
| Expoente ajustado | de -12 a 12 |
| Representacao fixa estimada | ate 64 caracteres |

O contexto `Decimal` observado usa precisao 28. O limite ajustado aceita
valores nao nulos de `1e-12` ate valores inferiores a `1e13`. Dois valores
maximos aceitos podem ser multiplicados e quantizados com duas casas dentro da
precisao 28, sem `Overflow` ou `InvalidOperation`. Com ate 28 digitos e expoente
minimo -39, a representacao fixa normal permanece pequena; o teto de 64
caracteres adiciona uma defesa independente.

Esses numeros nao sao limites de engenharia, nao derivam da ABNT NBR 5410 e
nao restringem grandezas calculadas de forma global. A politica e aplicada aos
dados externos no JSON, nos DTOs e no fluxo Streamlit. Os Value Objects mantem
suas invariantes fisicas existentes para que resultados derivados legitimos
nao sejam confundidos com entradas externas.

Os widgets positivos da interface tinham minimo zero, mas nao um teto geral;
somente a temperatura ja possuia intervalo visual. Por isso, a seguranca nao
depende do widget: o flow valida a magnitude antes do DTO e do motor, e a
assinatura representa qualquer valor inseguro de forma curta e deterministica.

## Comportamento corrigido

- os seis campos decimais persistidos rejeitam `NaN`, infinito, `1e308` e
  expoentes extremos antes de `normalize()` ou `format(..., "f")`;
- strings numericas normais continuam aceitas;
- a serializacao JSON continua usando strings decimais em formato fixo;
- a assinatura usa formato canonico para valores aceitos e um marcador curto e
  deterministico para uma entrada insegura ainda presente no widget;
- temperatura usa as mesmas constantes inclusivas `-50` e `100` no JSON, no
  dominio, no flow e no widget;
- importacao invalida continua atomica e preserva projeto, resultado e
  assinatura anteriores;
- `CargaDTO` rejeita `True` e `False`, preservando a coercao deliberada de `1`,
  `1.0` e `"1"` para inteiro positivo.

## Compatibilidade mantida

- `schema_version` permanece `1.0`;
- JSONs validos e enums textuais continuam aceitos;
- o round-trip exportar, importar e exportar preserva todos os valores
  decimais e o formato canonico;
- resultados desatualizados, importacao tudo-ou-nada e interface Streamlit
  mantem os contratos existentes;
- relatorios e formatadores continuam processando os valores normais cobertos
  pela suite completa;
- nenhuma dependencia foi atualizada.

## Arquivos de producao

- `domain/numeric_safety.py`: politica decimal e intervalo de temperatura;
- `application/dto/base.py`: protecao dos `PositiveDecimal` de entrada;
- `application/dto/carga_dto.py`: rejeicao explicita de booleano;
- `domain/entities/criterios_instalacao.py`: intervalo compartilhado da
  temperatura;
- `presentation/streamlit/json_local.py`: parsing, mensagens e serializacao
  segura;
- `presentation/streamlit/flow.py`: validacao estruturada e assinatura segura;
- `presentation/streamlit/app.py`: constantes compartilhadas no widget.

O motor de engenharia, as politicas normativas e as regras dos relatorios nao
foram alterados.

## Testes

Foram adicionados testes para:

- politica pura, motivos de rejeicao e estimativa sem alocacao gigante;
- todos os campos decimais com formas numericas e textuais;
- nao finitos, `1e308`, expoentes extremos e limites exatos da politica;
- temperatura inclusiva, rejeicao e preservacao atomica do `session_state`;
- quantidade booleana e compatibilidade das demais formas aceitas;
- round-trip completo e serializacao fixa limitada;
- assinatura deterministica e rejeicao anterior ao motor.

## Limitacoes restantes

- a revisao humana identificou que a quantidade inteira ainda precisava de um
  teto de magnitude; esse bloqueio foi posteriormente tratado pela Fase 23C.1;
- alterar unidade, escala esperada ou novos campos numericos exige revisar a
  politica e adicionar testes de fronteira;
- o limite operacional reduz risco de processamento, mas nao prova ausencia de
  toda falha numerica;
- nao houve nova regra eletrica, normativa ou afirmacao de conformidade
  completa com a NBR 5410.

## Validacao

| Portao | Resultado |
| --- | --- |
| Testes focados | 305 aprovados |
| Black | 132 arquivos inalterados |
| Ruff | aprovado |
| MyPy | 131 arquivos sem erros |
| Pytest completo | 775 aprovados em 93.10 s |
| MkDocs strict | aprovado |
| `git diff --check` | aprovado |
| `git-flow.ps1 verificar` | aprovado, sem escrita |

O MkDocs emitiu somente o aviso upstream ja conhecido do Material for MkDocs
sobre o futuro MkDocs 2.0. O aviso nao falhou o build e nao foi causado por
esta fase. Revisao humana, commit e integracao permanecem pendentes.
