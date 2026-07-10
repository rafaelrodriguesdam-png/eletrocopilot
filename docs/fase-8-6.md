# Fase 8.6 - Registro da Fonte Normativa e Plano de Parametrizacao

## Objetivo

Registrar formalmente a fonte normativa adotada como referencia tecnica do MVP
e definir o plano de parametrizacao dos dados de condutores, sem copiar tabelas
da norma, sem versionar PDF licenciado e sem implementar novos calculos.

## Fonte normativa adotada

- Norma: ABNT NBR 5410.
- Edicao: 2004.
- Versao corrigida: 2008.
- Identificacao interna: `ABNT NBR 5410:2004 Versao Corrigida:2008`.
- Uso no EletroCopilot: referencia tecnica do MVP residencial.
- Limitacao: este registro nao representa implementacao completa da NBR 5410.

## Por que o PDF nao deve ser versionado

O PDF da norma e um documento oficial/licenciado. Ele nao deve ser adicionado ao
repositorio porque:

- pode conter conteudo protegido por licenca;
- nao e necessario para execucao do software;
- pode expor material que deve permanecer sob controle local do responsavel;
- dificulta auditoria de distribuicao do codigo;
- cria risco de o repositorio parecer uma copia da norma.

Caso seja necessario manter uma copia local para consulta tecnica, ela deve
ficar fora do controle de versao, por exemplo em `normas_privadas/`.

## Partes relevantes para proximas fases

As proximas fases de condutores e protecao deverao consultar exemplar
oficial/licenciado para parametrizar, com rastreabilidade:

- secoes normalizadas aplicaveis;
- secoes minimas por tipo de circuito e material;
- capacidade de conducao de corrente;
- metodos de instalacao;
- numero de condutores carregados;
- fatores de temperatura;
- fatores de agrupamento;
- criterios de coordenacao futura entre condutor e protecao;
- criterios que afetem verificacoes posteriores de queda de tensao.

Esta fase nao parametriza esses valores; apenas registra o plano e a fonte de
referencia.

## Plano de parametrizacao

Os dados normativos devem ser inseridos manualmente em estruturas
parametrizadas, nunca como copia extensa da norma. Cada conjunto de dados deve
conter:

- fonte oficial/licenciada;
- edicao normativa;
- data de parametrizacao;
- responsavel pela parametrizacao;
- criterios suportados;
- registros marcados como profissionais apenas apos revisao tecnica;
- limitacoes do escopo coberto.

A carga deve usar estruturas como `ConductorParameterSetMetadata`,
`SupportedConductorCriterion` e `carregar_parametros_condutores`.

## Politica padrao

A politica padrao continua bloqueada enquanto nao houver dados
oficiais/licenciados parametrizados e auditados. Dados demonstrativos continuam
permitidos apenas em testes, com flag explicita.

## Conformidade

O software nao deve afirmar conformidade completa com a NBR 5410. O MVP usa a
norma como referencia tecnica, mas implementa apenas partes selecionadas,
versionadas e testadas. Toda decisao de projeto permanece sob responsabilidade
do profissional habilitado.

## Escopo negativo

Esta fase nao implementa:

- disjuntores;
- queda de tensao;
- DR;
- DPS;
- eletrodutos;
- PDF;
- IA;
- banco de dados;
- Streamlit;
- interface.

## Verificacao local

Foi definida a pasta local ignorada `normas_privadas/` para documentos
oficiais/licenciados. O repositorio nao deve conter PDF da norma nem tabelas
normativas completas copiadas para o codigo.
