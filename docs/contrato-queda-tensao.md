# Contrato proposto para queda de tensão

Estado em 20/11/2026 — núcleo, vinculação e persistência integrados nos PRs
#79 a #81; interface no #82; mensagens e QA no #83; CSV próprio no #84.
Base integrada: `main` em `226eb7ac0f3b64ce71a31d92ca30fdf207afa57f`.
O download CSV foi validado em computador na beta; celular real, tela estreita
e outras verificações remotas permanecem no [registro de QA](qa-queda-tensao.md).

## Objetivo e primeira entrega

Estimar a queda no trecho do quadro até a carga equivalente de um circuito,
com entradas explícitas, memória de cálculo e identificação das hipóteses.
O painel de preparação fornece parte das entradas. A base integrada possui
o núcleo, a vinculação por circuito e a persistência. Os escopos originais
de cada entrega estão registrados abaixo. A interface e o CSV próprio já
estão publicados; o registro de QA distingue os cenários executados dos pendentes.

A primeira versão cobrirá um circuito de dois condutores ativos, em corrente
alternada, com ligação 1F+N ou 2F sem neutro. O retorno deve ter o mesmo percurso
e os mesmos parâmetros elétricos da ida. Um único condutor por polo, sem
paralelismo. A carga equivalente será concentrada no fim do percurso informado,
em regime permanente e com corrente senoidal atrasada ou em fase com a tensão.

Essa representação é uma hipótese acadêmica explícita para o circuito inteiro.
Não representa a geometria das derivações nem resolve cargas distribuídas.
Não deve ser apresentada como queda total da instalação ou como comprovação de
atendimento à NBR 5410. A concentração da carga não justifica alegar um limite
superior válido para qualquer instalação.

## Referências da fórmula

- [Schneider Electric — Electrical Installation Guide, figura G29](https://www.electrical-installation.org/enwiki/Calculation_of_voltage_drop_in_steady_load_conditions).
- [ABB — Installation and dimensioning of cables, seção Voltage drop calculation](https://library.e.abb.com/public/ae2141fea4bfa9d748257a700024a579/1SDC010002D0206.pdf).

Consultadas em 17/11/2026. As fontes sustentam a expressão aproximada para
circuitos fase-neutro e fase-fase. Não fornecem automaticamente o limite
brasileiro aplicável ao projeto. Nenhuma tabela será copiada para o motor.
As restrições e os estados abaixo são decisões do modelo acadêmico proposto.

## Entradas por circuito

| Entrada | Unidade e validação | Origem e tratamento |
| --- | --- | --- |
| Identidade e composição | Circuito da divisão atual | Reusar a assinatura de composição existente |
| Ligação | 1F+N ou 2F sem neutro | Plano manual atual, validado contra a alimentação |
| Comprimento de ida L | m, estritamente positivo | Declaração atual, sem duplicar o percurso informado |
| Corrente I | A, maior ou igual a zero | Resultado atual conforme ligação, com sua proveniência |
| Tensão U | V, estritamente positiva | Mesmo resultado e mesma ligação usados para a corrente |
| Resistência R | Ω/km por condutor, estritamente positiva | Declarada para o cabo e a temperatura de operação adotados |
| Reatância X | Ω/km por condutor, maior ou igual a zero | Declarada para a frequência e a disposição dos condutores adotadas |
| cos φ | Adimensional, maior que zero e até um | Fator de deslocamento equivalente explicitamente declarado |
| Hipótese do trecho | Dois condutores com parâmetros iguais, carga concentrada e regime senoidal | Confirmação explícita da aplicabilidade do modelo |
| Fonte dos parâmetros | Identificador e revisão da referência | Fabricante, documento técnico ou exemplo acadêmico identificado |
| Condições dos parâmetros | Temperatura do condutor, frequência e disposição | Devem corresponder aos valores de R e X utilizados |
| Cabo de referência | Material, seção e identificação do cabo | Dados declarados para rastrear R e X, sem seleção automática |
| Limite do trecho, opcional | %, maior que zero e menor que 100 | Critério declarado, com referência e justificativa do escopo |

Os campos numéricos passam pela política de segurança decimal existente.
NaN, infinito, booleanos e amplitudes computacionalmente inseguras são rejeitados.
Os limites operacionais de representação não são limites elétricos.

Não presumir R, X, cos φ, temperatura, frequência, seção ou limite.
Temperaturas iguais ou inferiores ao zero absoluto são rejeitadas como
valores fisicamente incompatíveis, sem definir faixa normativa de operação.
Declarar X igual a zero exige justificativa para desprezar sua contribuição.
O módulo não corrige temperatura nem converte reatância entre frequências.
Parâmetros incompatíveis com as condições declaradas exigem revisão.

cos φ é fator de deslocamento no modelo senoidal. Não converter automaticamente
um fator de potência total de equipamento não linear em cos φ. O modelo atual
não tem dados para resolver harmônicos ou compor fasorialmente várias cargas.
A equivalência do circuito deve ser declarada como hipótese, sem inferência por
tipo de ambiente ou equipamento.

## Equações e precisão

Para L em metros e R e X em Ω/km, o núcleo executa

```text
L_km = L / 1000
sin_phi = sqrt(1 - cos_phi * cos_phi)
delta_u_v = 2 * I * L_km * (R * cos_phi + X * sin_phi)
delta_u_percentual = 100 * delta_u_v / U
```

O fator dois representa os dois condutores do percurso. Na ligação 2F,
U é a tensão entre fases. Em 1F+N, U é a tensão entre fase e neutro.
Não multiplicar por dois outra vez nem aplicar o fator trifásico.

Essa é uma aproximação longitudinal em regime permanente, sem resolver fluxo
de potência ou atualizar a corrente em função da tensão na carga. O uso das
correntes aparentes atuais mantém as hipóteses de carga do motor existente,
que devem acompanhar a saída.

Usar `Decimal` e raiz decimal, sem passagem por `float`, em contexto local
explícito com precisão 28 e `ROUND_HALF_EVEN`, conforme a ADR 0008.
A comparação usa o valor interno, antes do arredondamento visual.
A apresentação segue os formatadores existentes e explicita quando valores
visualmente iguais ficam em lados diferentes do limite por arredondamento.
Não alterar o contexto global nem recalcular no Streamlit, CSV ou PDF.

Se a estimativa atingir ou exceder a tensão nominal, registrar o resultado
bruto como fora da aplicabilidade e exigir revisão. Não limitar o valor a 100%,
não construir `QuedaTensaoPercentual` com valor incompatível e não apresentar
uma tensão final negativa como tensão física válida. Para a primeira versão,
o resultado bruto ficará em um DTO de engenharia, preservando o VO existente.
Resultados menores que 100% também continuam sujeitos às hipóteses da aproximação.

## Resultado e estados

| Estado | Condição e apresentação |
| --- | --- |
| Pendente de dados | Falta entrada obrigatória, ligação suportada ou declaração da hipótese |
| Requer revisão | Comprimento, plano, corrente ou parâmetros não correspondem ao estado atual |
| Calculado sem comparação | Entradas válidas, sem limite explicitamente declarado |
| Dentro do limite declarado do trecho | Estimativa menor ou igual ao critério declarado |
| Acima do limite declarado do trecho | Estimativa maior que o critério declarado |
| Fora da aplicabilidade | Topologia ou hipótese não suportada, ou estimativa maior ou igual à tensão nominal |

Entradas malformadas são erros de validação, sem resultado numérico. Estados
pendentes não recebem zero nem dados históricos como substitutos. Em plano
parcial, cada circuito elegível pode ter resultado próprio e os demais ficam
pendentes. Falha em um circuito não deve produzir resultado para ele nem ocultar
as pendências dos outros.

O limite opcional compara apenas o trecho modelado. Não haverá valor padrão,
rotulagem de conformidade normativa ou aprovação do projeto. A queda a montante
não será presumida como zero nem descontada silenciosamente de um limite total.

A saída será imutável, com identificação do circuito, modelo e versão,
entradas efetivas, hipótese, fontes, queda em V e %, estado de comparação e Ledger.
A memória registra também a conversão de unidade e o uso da ligação correta.

## Identidade, persistência e integração

O módulo de engenharia receberá dados validados. A camada de aplicação deverá
vincular corrente, tensão e ligação ao mesmo estado reproduzível atual.
Comprimento e parâmetros serão vinculados à composição do circuito.
Uma mudança de carga pode manter o percurso, mas sempre exige recalcular a queda.

Na integração, a assinatura efetiva deverá incluir todos os dados que alteram
o resultado ou sua interpretação, incluindo comprimento, R, X, cos φ, limite,
hipóteses e metadados das fontes. O estado reproduzível deve incorporar também
o modelo versionado e a identidade do resultado manual utilizado.
Mudanças apenas visuais não entram como entradas elétricas.

As primeiras etapas do motor não alterarão JSON ou interface. A persistência
das novas entradas terá contrato e versão próprios antes de sua exposição na
beta. JSON 1.0 a 1.5 continuarão importáveis, com novos campos ausentes,
sem inventar parâmetros. Resultados e Ledger não entram no JSON do projeto.
CSV, memorial e gráficos atuais serão preservados até integração específica.

## Casos de aceitação para implementar

| Grupo | Evidência exigida |
| --- | --- |
| Regime resistivo | cos φ igual a um elimina a parcela reativa, sem arredondamento prematuro |
| Parcela reativa | Caso com seno exato e caso de raiz não terminante, com referência independente |
| Unidades | Percurso de ida em metros convertido uma única vez, com fator de ida e volta único |
| Ligação | Mesmas entradas de trecho e tensão resolvida corretamente em 1F+N e 2F |
| Zero e fronteiras | Corrente zero, X zero justificado, extremos aceitos e limites rejeitados |
| Comparação | Abaixo, igualdade e acima do limite, incluindo valores visualmente iguais |
| Aplicabilidade | Estimativa igual ou maior que U não é truncada e não aprova comparação |
| Topologias | 3F, 2F+N, neutro compartilhado e condutores diferentes ficam bloqueados |
| Dados inválidos | Ausências, duplicatas, NaN, infinito, booleanos e escala insegura |
| Invalidação | Alterar cada entrada relevante invalida o resultado anterior |
| Plano e percurso | Plano parcial, obsoleto, removido, percurso revisado e circuito removido |
| Persistência futura | Round-trip de entradas novas e migração sem defaults elétricos |
| Determinismo | Mesmo estado gera os mesmos valores, ordem e conteúdo técnico do Ledger, sem depender do contexto decimal externo |
| Regressão | Correntes, arquivos exportados e proteções já existentes preservados |

Casos numéricos de referência serão calculados por scripts determinísticos e
verificados de forma independente antes de congelar os testes. Não usar apenas
uma cópia da fórmula da implementação como oráculo.

## Escopo do primeiro núcleo local

`engineering.voltage_drop` exporta as entradas imutáveis, os parâmetros do cabo,
o critério opcional e a função `calcular_queda_tensao`. A função aceita somente
uma entrada completa e válida. Ausências e topologias não suportadas geram
`EngineeringCalculationError`, sem resultado numérico.

O núcleo recebe corrente e tensão explícitas. Ainda não verifica sua identidade
contra o plano, a alimentação, a composição ou o estado reproduzível do projeto.
Essa vinculação pertence à próxima entrega de aplicação. O enum da hipótese
representa a declaração do chamador, sem comprovar a instalação física ou a
compatibilidade da documentação do cabo com os valores digitados.

A saída inclui valores brutos, estado, entrada completa, modelo versionado e
quatro passos de Ledger. Os identificadores e horários de execução seguem o
Ledger existente e não são hashes do conteúdo. Repetições preservam as entradas,
as fórmulas e os resultados técnicos, sem exigir igualdade desses metadados.

Não há cache ou estado de sessão novo. O módulo ainda não é chamado pelo fluxo
residencial. Por isso, assinaturas do fluxo, RulesetManifest, JSON e resultados
existentes permanecem inalterados. A integração futura deve incluir todas as
entradas relevantes na sua identidade antes de habilitar o cálculo na beta.

As referências numéricas dos testes foram conferidas por caminhos independentes
em scripts determinísticos. Para o caso resistivo, a resistência do laço é
0,2 Ω e a corrente é 10 A. Para o caso reativo, a impedância do laço é
0,2 + j0,15 Ω e a corrente é 8 - j6 A. A componente longitudinal resultante
é 2,5 V, obtida com aritmética racional exata. O terceiro caso usa a altura
relativa de um triângulo equilátero e precisão de 90 dígitos como referência
para a raiz não terminante. Esses dados são sintéticos, sem tabela normativa.

Os testes cobrem também comparação antes do arredondamento visual, estimativas
iguais ou superiores à tensão nominal, contexto decimal externo com traps,
imutabilidade, metadados obrigatórios, frequência, justificativa de X zero,
valores não finitos e limites operacionais. Planos parciais, frescor, migração
JSON, exportações e interação continuam reservados às entregas de integração.

## Vinculação por circuito implementada localmente

`avaliar_queda_tensao_circuitos` recebe divisão, plano manual opcional,
fingerprint residencial e declarações completas por circuito. Cada declaração
vincula comprimento, parâmetros e hipótese à assinatura de composição existente.
Não depende de tipos do Streamlit. A adaptação dos campos já cadastrados e a
persistência das novas declarações ficam para a integração com a interface e JSON.

O serviço reconstrói o fingerprint do projeto, preservando sua versão e seus
parâmetros explícitos. Também confronta os totais e a composição da divisão com
uma nova divisão produzida pelo motor atual. Isso impede combinar uma divisão
antiga com um fingerprint novo após mutação do projeto. A verificação reutiliza
a divisão e a previsão existentes, sem reimplementar suas regras. Nesta versão,
ela tem o custo de refazer a divisão e a previsão durante a checagem de contexto.
Divisões manuais ou políticas de divisão futuras exigirão contrato próprio.

Para cada circuito elegível, a corrente e a tensão são derivadas juntas pela
função existente de corrente conforme ligação. O serviço não aceita correntes
armazenadas ou históricas como entradas. Não há resultado elétrico quando faltam
alimentação, ligação ou declaração completa, quando o plano está desatualizado
ou quando a composição mudou. Ligações não suportadas ficam identificadas como
fora da aplicabilidade. Conflitos entre tensão da carga e ligação exigem revisão.
Estimativas que atingem a tensão nominal preservam o resultado bruto e o estado
de fora da aplicabilidade retornado pelo núcleo.

Uma incompatibilidade esperada gera estado apenas para o circuito afetado.
Erros internos inesperados continuam propagados para o chamador. Declarações
duplicadas ou malformadas são rejeitadas, sem escolher um valor silenciosamente.
Declarações de circuitos removidos são listadas como órfãs e não são aplicadas
a outros circuitos.

A identidade específica da queda de tensão combina versão do contrato,
modelo, fonte da fórmula, estado reproduzível residencial, divisão efetiva e
todas as declarações, inclusive órfãs. Ela inclui as grandezas e os metadados
que afetam a interpretação, como fonte, revisão, seção, material, temperatura,
frequência, disposição e justificativas. A ordem das declarações não altera a
identidade. O nome de exibição do projeto não é uma entrada elétrica.
O hash identifica o contexto e não certifica a instalação ou a veracidade dos
parâmetros declarados. O fingerprint residencial e o RulesetManifest existentes
não são substituídos ou ampliados silenciosamente.

`queda_tensao_circuitos_esta_atualizada` compara essa identidade com o contexto
atual. Revalida o projeto e a divisão, mas não executa novamente as funções de
corrente ou queda de tensão. Um resultado pendente pode corresponder ao contexto
atual e continuar sem dados suficientes para calcular. Portanto, atualidade do
resultado não equivale a aprovação do circuito nem a prontidão das entradas.

A derivação das correntes, a validação da divisão e o cálculo de queda usam um
contexto decimal local explícito. Configurações e sinalizadores públicos do
chamador são preservados. Os resultados e as declarações são imutáveis. Esta
etapa ainda não muda JSON, formulários, relatórios, exportações ou a execução
do cálculo na beta.

As regressões cobrem dados ausentes, planos parciais, plano obsoleto, composição
alterada, origem manual de corrente e tensão, mudanças de alimentação e potência,
divisão antiga com fingerprint novo, totais adulterados, conflitos isolados,
órfãos, duplicatas e atualização da identidade para cada entrada relevante.
Também cobrem reordenação canônica, troca de fase sem alteração da corrente,
versão do modelo, contexto decimal externo e preservação de falhas inesperadas.

## Persistência 1.6 implementada localmente

O contrato de [JSON 1.6](json-schema-projeto-1.6.md) separa os parâmetros da queda
do comprimento já persistido. A coleção `parametros_queda_tensao` mantém uma
configuração completa por circuito, com a assinatura de composição, parâmetros
do cabo, fator de deslocamento, hipótese e critério opcional. O percurso continua
em `comprimentos_circuitos`, sem segunda cópia nos parâmetros.

A importação valida tipos, finitude, faixa operacional, campos obrigatórios e
restrições do núcleo, inclusive justificativa de reatância zero. Os modelos de
JSON rejeitam campos extras e dados derivados. A migração não presume entradas.
A sessão, o backup e a exportação preservam as configurações, inclusive antigas
ou órfãs. Nesta fase os dados ainda não são usados pelo cálculo na interface.
A futura adaptação ao avaliador deve verificar as assinaturas dos parâmetros e
do percurso antes de construir cada declaração de engenharia.

## Interface implementada nesta etapa

Em **Circuitos e fases**, após a verificação de atualidade dos resultados,
o editor permite declarar todos os parâmetros, confirmar a hipótese, salvar,
remover e revisar configurações. Não há valores elétricos padrão. Campos
decimais aceitam vírgula ou ponto, com a mesma validação do JSON 1.6. A seção
do cabo é uma referência de R e X, sem seleção ou aprovação de condutor final.

O adaptador `voltage_drop_flow` confronta separadamente as assinaturas do
percurso e dos parâmetros com a composição atual antes de combiná-los.
Configurações órfãs permanecem no JSON até remoção explícita. Dados com
composição antiga são mostrados para consulta e precisam ser informados
novamente, com confirmação da hipótese. Duplicatas são rejeitadas.

O avaliador de engenharia deriva corrente e tensão do plano atual. A tela
mostra resultados e pendências independentes por circuito, comparação opcional
somente com o limite declarado do trecho e memória com entradas efetivas,
condições, fontes, fórmulas e passos retornados pelo motor. Estimativas que
atingem a tensão nominal são brutas e fora da aplicabilidade; não são truncadas.
A visão resumida mostra aproximações com quatro casas decimais, identificadas
como apresentação para leitura. Valores não nulos menores que 0,0001 não são
apresentados como zero. A comparação e a situação continuam vindas do motor,
antes do arredondamento: resumos visualmente iguais podem ter classificações
diferentes. A seção **Ver memória e valores completos** preserva todos os
valores integrais e as referências. CSV e PDF próprios mantêm o contrato de
precisão integral; o JSON continua somente com entradas.

Para leitura em tela estreita, as entradas e os resultados dos passos da
memória são apresentados em linhas de texto, com quebra, em vez de tabelas
largas. As fórmulas permitem quebra de linha. Estados internos conhecidos são
exibidos com os rótulos de comparação já existentes. A alteração trata apenas
a apresentação e precisa de nova conferência visual no Chrome do celular.

Cada renderização reavalia as entradas salvas. Não há cache de queda nem
armazenamento de seus resultados na sessão. A identidade do resultado interno
do motor abrange as declarações completas elegíveis; os dados ausentes,
desatualizados e órfãos são tratados pelo adaptador sem reutilizar essa
identidade como assinatura de cache da interface. A validade dos resultados
residenciais continua protegida pelo bloqueio já existente antes do painel.

JSON continua persistindo somente entradas. CSV, PDF, memorial geral e
gráficos não recebem queda nesta entrega. O núcleo, a fórmula e o modelo
versionado permanecem os mesmos. O [roteiro dirigido](qa-queda-tensao.md)
inclui computador e tela estreita. Os cenários remotos de computador estão
registrados; tela estreita e celular real permanecem pendentes. AppTest cobre
os fluxos locais automatizados.

## Exportação CSV integrada no PR #84

O [contrato CSV de queda](csv-queda-tensao.md) define um download próprio no
painel, alimentado pela mesma avaliação pronta da tabela. O arquivo inclui
resultados, entradas efetivas, hipóteses, fontes e limites declarados, sem
recalcular nem usar correntes históricas. Circuitos pendentes ou que exigem
revisão não recebem zero nem valores antigos. Parâmetros de circuitos ausentes
têm registros próprios sem valores aplicados. Estados e orientações usam os
mesmos rótulos da tela.

O novo arquivo não altera os quatro CSVs históricos. JSON continua somente com
entradas; PDF, memorial geral, Ledger em arquivo e gráficos de queda ficam para
integrações específicas. O novo download foi validado na beta em computador,
com pendências, cálculo e rascunho não salvo. O teste em celular real, tela
estreita e os demais casos remotos indicados no registro permanecem pendentes.

A saída de memorial/PDF tem [contrato próprio aprovado](contrato-pdf-queda-tensao.md)
no PR #86. A implementação está preparada localmente para revisão e publicação.

## Sequência de entregas

1. Revisar este contrato, suas hipóteses, unidades e restrições.
2. Implementar e testar tipos e cálculo puro no motor, ainda sem interface.
3. Integrar por circuito com proveniência, planos parciais e invalidação.
4. Introduzir contrato JSON para as novas entradas, mantendo o legado.
5. Expor formulário, resultados e memória na beta e executar QA dirigido.
6. Integrar às exportações em uma etapa específica.

Ficam para fases futuras trifásico, alimentadores em cascata, queda acumulada,
partida de motores, harmônicos, carga distribuída, neutro compartilhado,
condutores assimétricos, cabos em paralelo e seleção automática de seção.
A definição de um critério normativo brasileiro exige referência aplicável e
revisão própria. O modelo acadêmico não libera cabos, disjuntores ou execução.
