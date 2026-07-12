# Fase 18.1a - Correcao de multiplas TUEs e QA de regressao

Esta subfase corrige um problema de uso na interface Streamlit: depois de
cadastrar um ambiente, o caminho para adicionar novas TUEs/cargas especificas
nao estava claro. Na pratica, o usuario tinha a impressao de precisar cadastrar
outro ambiente para informar outra carga especifica.

## Sintoma

- O usuario cadastrava um ambiente.
- Para cadastrar TUE/carga especifica, a interface tinha dois caminhos:
  o checkbox dentro do formulario de novo ambiente e a secao de carga para
  ambiente existente.
- Depois que o ambiente ja existia, era possivel editar ou remover cargas, mas
  faltava uma area explicita para adicionar outra carga ao ambiente existente.
- A lista e a quantidade de cargas pareciam nao aumentar no fluxo manual.

## Causa encontrada

A adicao de cargas tinha duas fontes visuais. O formulario de ambiente podia
criar cargas durante o cadastro do ambiente, enquanto a nova secao tambem
adicionava cargas ao ambiente ja cadastrado. Manter dois formularios para criar
a mesma entidade aumentava confusao, dificultava QA e deixava o fluxo manual
menos previsivel.

O problema nao estava no motor de engenharia. O motor ja recebia cargas
especificas quando elas existiam. A falha era de fluxo visual e estado da camada
Streamlit.

## Solucao implementada

O formulario `Adicionar novo ambiente` agora cadastra somente o ambiente. A
unica fonte oficial para criar TUE/carga especifica e a secao
`Adicionar carga especifica/TUE a ambiente existente`.

O usuario agora pode:

1. cadastrar um ambiente;
2. ver o ambiente disponivel imediatamente no seletor de carga;
3. adicionar a primeira TUE;
4. adicionar a segunda e a terceira TUE sem cadastrar novo ambiente;
5. editar, cancelar edicao ou remover uma carga especifica.

Quando um novo ambiente e cadastrado, o seletor de carga passa a apontar para o
ambiente recem-criado. Essa escolha usa apenas o indice da lista atual de
ambientes e nao introduz UUID, IDs persistentes ou mudanca no schema JSON.

A manipulacao de dados fica em helpers puros da camada
`presentation/streamlit/flow.py`, mantendo separacao entre interface e motor de
engenharia.

## Chaves de widgets

A solucao usa chaves estaveis no formulario de adicao de TUE. Um ensaio com
chaves dinamicas apos `st.rerun` mostrou fragilidade em testes de regressao com
Streamlit AppTest. Como nao ha necessidade de IDs persistentes, UUID ou mudanca
de schema JSON nesta fase, a alternativa mais simples e comprovada foi manter as
chaves previsiveis.

## Contador

O contador de TUEs nao usa uma variavel independente de contagem. Ele e derivado
diretamente da lista real de cargas especificas cadastradas nos ambientes. Isso
evita dessincronizacao entre exibicao e estado.

## Testes de regressao

Foram adicionados testes com Streamlit AppTest e testes puros de fluxo para
garantir:

- adicao de 1, 2 e 3 TUEs no mesmo ambiente sem criar outro ambiente;
- ausencia de controle duplicado de TUE no formulario de novo ambiente;
- disponibilidade imediata do ambiente recem-criado no seletor de cargas;
- lista e quantidade derivadas do estado real;
- edicao da TUE correta sem duplicacao;
- cancelamento de edicao sem alterar dados;
- remocao apenas da carga selecionada;
- nova adicao apos remocao;
- geracao de resultados com multiplas TUEs;
- round-trip JSON preservando multiplas TUEs;
- CSV e graficos funcionando apos multiplas TUEs;
- remocao de ambiente tratando as cargas associadas conforme comportamento ja
  definido.

## Limites da subfase

Esta fase nao alterou o motor de engenharia, DTOs de aplicacao, schema JSON,
calculos eletricos ou regras normativas. Tambem nao implementou PDF, IA, Excel,
banco de dados, deploy, Docker, FastAPI, marketplace, fornecedores, orcamento,
planta visual, IDs persistentes, disjuntores, queda de tensao, DR, DPS,
eletrodutos ou selecao final de cabos.
