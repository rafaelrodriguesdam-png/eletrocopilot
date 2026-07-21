# Fase 23C.1 - Limite de quantidade e assinatura segura

## Objetivo

Fechar dois bloqueios encontrados na revisao humana da Fase 23C:

- quantidades inteiras sem teto atravessavam JSON, DTO, entidade e flow;
- o marcador parcial de `Decimal` inseguro admitia colisoes deterministicas.

A correcao protege fronteiras computacionais. Ela nao cria limite eletrico, nao
implementa regra normativa e nao altera calculos da ABNT NBR 5410.

## Teto operacional

`MAX_LOAD_QUANTITY` foi definido como `1_000_000`, com intervalo inclusivo de
`1` a `1_000_000` unidades por carga declarada.

O teto foi escolhido depois de executar candidatos `1`, `10^3`, `10^6`,
`10^9`, `10^12`, `10^15` e `10^16` com a maior potencia unitaria aceita pela
politica decimal: `9.999999999999999999999999999e12 VA`.

Depois da correcao da observacao estruturada da lista de materiais, candidatos
ate `10^12` completaram o cenario individual. `10^15` e `10^16` produziram
`InvalidOperation`. O teto de `1_000_000` foi preferido porque:

- e simples e legivel;
- supera amplamente o uso academico e residencial esperado;
- mantem uma carga individual abaixo de `1e19 VA` no pior caso aceito;
- mantem 500 cargas no pior envelope estrutural abaixo de `5e21 VA`;
- preserva margem para formatacao decimal, conversao para `float` e agregacao;
- reduz a superficie aceita sem transformar o teto em criterio de engenharia.

No ensaio estrutural com 500 cargas no limite, o fluxo criou 502 circuitos,
manteve graficos finitos e terminou em aproximadamente 1 segundo no ambiente
local. O volume de relatorios continua dependendo principalmente da quantidade
de cargas cadastradas, que ja possui limites proprios no JSON.

## Aplicacao uniforme

A mesma constante e a mesma politica pura protegem:

- modelo Pydantic do JSON;
- `CargaDTO`;
- entidade `Carga`;
- validacao do flow Streamlit;
- widget de quantidade, cujo `max_value` e apenas apoio de UX.

O JSON continua exigindo inteiro JSON real. O DTO preserva a coercao deliberada
de `1`, `1.0` e `"1"` para o inteiro `1`, mas rejeita booleanos e aplica o teto
depois da coercao. Entidade e flow permanecem estritos quanto ao tipo.

Quantidade acima do teto e rejeitada antes de chegar ao motor. Uma importacao
rejeitada nao substitui projeto, resultado ou assinatura no `session_state`.
O `schema_version` permanece `1.0`.

## Resultados derivados

O teste ponta a ponta combina a maior potencia unitaria aceita com
`MAX_LOAD_QUANTITY` e percorre DTO, entidade, previsao, circuitos, corrente,
Calculation Ledger, assinatura, memoriais, lista de materiais, relatorio
consolidado, CSV e graficos.

O ensaio confirmou:

- ausencia de `Overflow` e `InvalidOperation`;
- ausencia de `float inf` e `NaN`;
- textos e CSVs limitados no cenario de regressao;
- ausencia de excecao inesperada;
- preservacao dos Value Objects e dos ledgers.

A observacao estruturada de materiais passou a aceitar ate 500 caracteres. O
conteudo normal nao mudou; o ajuste apenas permite representar, sem falha, os
resultados finitos ja aceitos pela politica decimal.

## Assinatura defensiva

O marcador parcial foi substituido por `unsafe:sha256:<digest>`. O digest:

- inclui sinal, expoente e todos os digitos do `Decimal`;
- e atualizado em blocos de ate 4096 digitos;
- nao usa `hash()` nativo, timestamp, UUID ou aleatoriedade;
- nao usa `format(value, "f")`;
- nao inclui o valor completo no marcador;
- e deterministico e diferente para os dois valores antes colidentes.

A assinatura de projeto agora possui `is_valid`. Mesmo que uma assinatura
insegura seja comparada com outra assinatura insegura identica,
`determine_streamlit_result_state` nunca retorna `Atualizados`. Resultados
anteriores permanecem ocultos e a geracao continua bloqueada pela validacao.

## Testes adicionados

- politica pura no minimo, maximo e acima do maximo;
- matrizes com booleanos, zero, negativo, `1.0`, `"1"`, `10^12`, `10^28` e
  inteiro de 1000 digitos;
- JSON, DTO, entidade, flow e widget Streamlit;
- preservacao atomica do `session_state` em importacao acima do teto;
- digest deterministico e regressao dos valores antes colidentes;
- entrada insegura repetida nunca classificada como atualizada;
- fluxo completo no maior valor aceito.

## Limitacoes

- o teto e uma decisao operacional do MVP e deve ser revisto se o modelo de
  entrada ou os limites estruturais mudarem;
- SHA-256 reduz colisao a um nivel pratico, mas a seguranca do estado nao depende
  apenas do digest, pois `is_valid` e verificado separadamente;
- a politica nao deve ser aplicada indiscriminadamente a resultados derivados;
- novos campos numericos exigem analise de magnitude e testes ponta a ponta.

## Escopo preservado

Nao houve mudanca em regra eletrica, politica normativa, versao do JSON,
dependencia, lockfile, CI ou deploy. Revisao humana e commit permanecem
pendentes.

## Validacao

| Portao | Resultado |
| --- | --- |
| Testes focados | 362 coletados e aprovados |
| Black | 133 arquivos inalterados |
| Ruff | aprovado |
| MyPy | 132 arquivos sem erros |
| Pytest completo | 834 aprovados |
| MkDocs strict | aprovado; somente aviso upstream conhecido |
| `git diff --check` | aprovado |
| `git-flow.ps1 verificar` | aprovado, sem escrita |
