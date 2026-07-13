# Estrutura dos relatórios Markdown

## Objetivo dos documentos

Os documentos Markdown do EletroCopilot organizam resultados já calculados pelo
motor determinístico. Eles são saídas preliminares para revisão técnica e base
textual para uma futura exportação PDF.

Eles não executam cálculos, não consultam IA, não acessam banco de dados e não
afirmam conformidade completa com a NBR 5410.

## Diferença entre os documentos

### Memorial descritivo e de cálculo preliminar

Registra o projeto, premissas, ambientes, cargas, previsão de carga, circuitos,
correntes, condutores pendentes, hipóteses, limitações e apêndices de
rastreabilidade.

É o documento mais próximo do raciocínio técnico do projeto.

### Levantamento preliminar de pontos, cargas e circuitos

Organiza pontos previstos, cargas específicas, circuitos preliminares e
materiais físicos ainda não quantificados.

Não é lista de compra definitiva e não inventa cabos, eletrodutos, proteções,
quadros ou acessórios.

### Relatório preliminar do projeto elétrico

Reúne as informações principais em sequência única:

1. identificação do projeto;
2. resumo executivo;
3. premissas, escopo e limitações;
4. ambientes e previsão de cargas;
5. cargas específicas;
6. circuitos preliminares;
7. correntes calculadas;
8. situação dos condutores;
9. levantamento preliminar;
10. observações técnicas;
11. apêndice de rastreabilidade.

## Resumo executivo

O resumo executivo deve ser curto e legível. Ele não deve conter identificadores
internos `ECOP-*`, fórmulas ou detalhes completos do Calculation Ledger.

## Limitações e avisos

O aviso geral deve aparecer uma vez no início do relatório. Avisos específicos
devem ficar na seção correspondente:

- condutores: seção de condutores;
- materiais não quantificados: levantamento preliminar;
- referências e ledger: apêndice de rastreabilidade.

Status individuais por circuito, como `Seção do condutor: não dimensionada`,
não são considerados repetição indevida: eles informam o estado técnico de cada
circuito. A repetição a evitar é a reapresentação do aviso geral completo em
várias seções.

## Situação dos condutores

Quando a seção do condutor não foi dimensionada, o texto deve ser explícito:

`Seção do condutor: não dimensionada.`

Não deve aparecer unidade solta, como `mm2` ou `mm²`, associada a valor
inexistente.

## Levantamento de pontos, cargas e circuitos

O levantamento deve separar:

- pontos previstos;
- cargas específicas/TUE;
- circuitos preliminares;
- materiais físicos ainda não quantificados.

Circuitos preliminares são organização lógica. Eles não devem ser tratados como
materiais físicos de compra.

Materiais físicos podem ser citados para registrar que ainda não foram
quantificados. O relatório não deve apresentar quantidade final de cabos,
eletrodutos, caixas, proteções, disjuntores ou acessórios enquanto essas fases
não existirem.

## Apêndice de rastreabilidade

As referências `ECOP-*`, fórmulas, justificativas detalhadas e entradas do
Calculation Ledger devem ficar no apêndice.

O corpo principal pode informar que existe rastreabilidade, mas não deve ser
dominado por identificadores internos.

## Formatação brasileira

Documentos para usuário devem usar:

- data em formato `dd/mm/aaaa às hh:mm`;
- vírgula como separador decimal;
- ponto como separador de milhar;
- unidade separada por espaço;
- acentos preservados em UTF-8.

Exemplos:

- `9.980 VA`;
- `1.250,50 VA`;
- `14,35 A`;
- `25,00 m²`.

## Pluralização

Novos textos devem cuidar de singular e plural:

- `1 ponto`, `2 pontos`;
- `1 ambiente`, `2 ambientes`;
- `1 circuito`, `3 circuitos`;
- `1 carga específica`, `4 cargas específicas`;
- `1 TUE`, `3 TUEs`.

## Regras para novos campos

Todo novo campo de entrada que afete resultados deve integrar a assinatura
determinística da interface e possuir teste de invalidação.

Se o campo aparecer em relatório, ele deve ser formatado por helper de
apresentação e não recalculado no renderizador.

## Regras para evitar duplicação

- Não repetir o aviso geral em todas as seções.
- Não duplicar integralmente tabelas de correntes se os valores já aparecem na
  tabela de circuitos.
- Não renderizar o ledger completo em mais de um lugar do mesmo documento.
- Não embutir memorial e levantamento inteiros em sequência quando o relatório
  consolidado puder organizar os mesmos dados em estrutura única.

## Preparação para PDF futuro

O Markdown foi organizado para servir como contrato textual de uma futura
exportação PDF. A fase atual não implementa PDF, biblioteca de PDF, HTML de
impressão ou layout paginado.

## Limitações atuais

- A NBR 5410 completa não está implementada.
- Dados normativos privados/licenciados não são copiados no repositório.
- Condutores permanecem bloqueados sem parametrização oficial/licenciada.
- Disjuntores, queda de tensão, DR, DPS e eletrodutos ainda não existem.
- O relatório continua preliminar e exige validação profissional.
