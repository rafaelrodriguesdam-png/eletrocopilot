# Fase 24UX-0 — Baseline de UX e arquitetura da apresentação

A Fase 24UX-0 estabelece a linha de base técnica e metodológica para a
reorganização da experiência do usuário do EletroCopilot.

Esta subfase não altera regras elétricas, não escolhe um novo framework e não
modifica comportamento de produção.

## Contexto

A Fase 24D foi concluída no commit de merge `ca11cb0`.

Durante a validação manual da interface, usuários relataram principalmente:

- excesso de rolagem;
- dificuldade para localizar funções;
- excesso de informação técnica no fluxo principal;
- baixa clareza sobre o próximo passo;
- interface visualmente densa e pouco hierarquizada.

A 24UX foi criada antes da Fase 24E para tratar esses problemas sem misturar
uma mudança estrutural de frontend com a futura sugestão determinística de
balanceamento.

## Baseline estrutural

O inventário da camada `presentation` no início da 24UX identificou:

- `presentation/streamlit/app.py`: aproximadamente 2912 linhas;
- `presentation/streamlit/flow.py`: aproximadamente 1314 linhas;
- apenas `app.py` possui import direto da biblioteca Streamlit dentro da
  camada de apresentação inventariada;
- `pages/`, `state/` e `widgets/` possuem apenas seus `__init__.py`;
- a suíte unitária de `tests/unit/presentation` passa integralmente;
- Black e Ruff passam;
- a branch da 24UX-0 nasceu diretamente de `ca11cb0`.

O conjunto inventariado da camada de apresentação possui aproximadamente
7282 linhas. Cerca de 60% dessas linhas não importam diretamente o framework
Streamlit.

Esse percentual não significa que todo esse código já esteja completamente
neutro: parte dele ainda depende de nomes, tipos ou módulos organizados sob o
namespace `presentation.streamlit`.

## Diagnóstico arquitetural

A investigação do código e uma auditoria independente do snapshot `ca11cb0`
convergiram para o mesmo diagnóstico:

O principal problema atual é a arquitetura da informação e a centralização da
interface, não uma limitação técnica inevitável do Streamlit.

`app.py` concentra:

- bootstrap da aplicação;
- widgets;
- formulários;
- navegação implícita;
- gerenciamento de `session_state`;
- importação e exportação;
- demonstração;
- execução;
- circuitos;
- ligações manuais;
- balanceamento;
- resultados;
- revisão;
- governança;
- rastreabilidade;
- relatórios.

Ao mesmo tempo, vários presenters e helpers localizados sob
`presentation/streamlit` são Python puro e não dependem diretamente do
framework.

## Classificação preliminar de acoplamento

### Classe A — compartilhável ou quase compartilhável

Código Python puro cuja responsabilidade já é compatível com múltiplos
frontends.

Exemplos:

- `governance_presenter.py`;
- `review_presenter.py`;
- `technical_state_presenter.py`;
- `phase_balance_presenter.py`;
- `circuit_connections.py`;
- `json_compatibility.py`;
- `json_connections.py`.

### Classe B — reutilizável após neutralização limitada

Código que não importa diretamente Streamlit, mas possui dependência nominal,
organizacional ou de contratos chamados `Streamlit*`.

Exemplos:

- `flow.py`;
- `charts.py`;
- `csv_export.py`;
- `demo.py`;
- `json_local.py`;
- barrel `presentation/streamlit/__init__.py`.

A 24UX não deve executar uma renomeação ampla apenas por estética.
Neutralizações serão feitas quando reduzirem risco ou duplicação concretos.

### Classe C — específico do framework

`app.py` é o principal módulo realmente dependente do Streamlit.

Ele concentra renderização, widgets, layout e acesso direto ao
`st.session_state`.

## Hipótese principal da 24UX

A hipótese a ser testada é:

> Uma reorganização correta da arquitetura da informação e do estado,
> preservando Streamlit, deve resolver uma parte material dos problemas de UX
> observados sem exigir migração de framework.

NiceGUI permanece uma alternativa técnica válida e será avaliada por meio de
um spike pequeno e controlado, sem implicar adoção ou migração.

Seu spike será pequeno e controlado, executado após a validação do Streamlit reorganizado, para comparar os
critérios definidos antes da decisão arquitetural.

## Arquitetura da informação candidata

A organização inicial a ser prototipada é:

1. Visão geral;
2. Projeto;
3. Ambientes e cargas;
4. Circuitos e fases;
5. Resultados;
6. Revisão técnica;
7. Relatórios e exportação;
8. Avançado / Auditoria.

### Fluxo principal

O usuário comum deve acessar diretamente:

- estado do projeto;
- próximo passo;
- dados do projeto;
- ambientes e cargas;
- circuitos;
- ligações;
- balanceamento manual;
- resultados;
- pendências;
- entregáveis.

### Avançado / Auditoria

Devem continuar disponíveis, mas fora do caminho principal:

- fingerprints;
- hashes;
- digests;
- freshness;
- estado técnico interno;
- gate de governança;
- informações históricas de rastreabilidade.

Nada é removido. A mudança é apenas de hierarquia de apresentação.

## Fluxos de referência

Os mesmos fluxos devem ser usados no baseline e na validação posterior.

### Fluxo A — cadastro até resultado

1. criar ou carregar um projeto;
2. cadastrar ambiente e cargas;
3. gerar resultados;
4. localizar a previsão de carga;
5. identificar o próximo passo.

### Fluxo B — circuitos e balanceamento manual

1. acessar circuitos e fases;
2. selecionar manualmente ligações de pelo menos dois circuitos;
3. salvar o plano;
4. visualizar correntes por fase;
5. visualizar métricas descritivas;
6. identificar circuitos pendentes;
7. acessar rastreabilidade somente quando desejado.

Nenhuma sugestão automática de fase pode ser introduzida.

### Fluxo C — persistência local

1. exportar o projeto em JSON;
2. importar novamente o arquivo;
3. recuperar os dados editáveis;
4. confirmar que resultados derivados não foram persistidos indevidamente.

## Critérios de avaliação

A solução deverá ser avaliada com os mesmos fluxos antes e depois.

### UX

- quantidade de ações para concluir cada fluxo;
- quantidade de rolagem necessária;
- tempo para localizar uma função;
- tempo total da tarefa;
- compreensão do próximo passo;
- compreensão das pendências;
- capacidade de encontrar auditoria quando solicitada;
- separação percebida entre operação e rastreabilidade.

### Arquitetura

- tamanho e responsabilidade dos módulos de frontend;
- quantidade de estado global concentrado em um único módulo;
- reaproveitamento de presenters e helpers existentes;
- ausência de duplicação de regras;
- quantidade de código realmente dependente do framework;
- facilidade de testar uma página isoladamente.

### Qualidade

- testes existentes permanecem aprovados;
- os fluxos críticos continuam cobertos;
- Black, Ruff, MyPy e Pytest permanecem aprovados;
- MkDocs strict permanece aprovado;
- nenhuma regra elétrica é implementada em `presentation`.

### Operação

- complexidade de deploy;
- custo operacional;
- manutenção por um único desenvolvedor;
- facilidade de diagnóstico e atualização.

## Estrategia para o spike NiceGUI

NiceGUI não será adotado automaticamente como frontend definitivo.

Após a reorganização Streamlit, os mesmos fluxos e critérios do baseline serão
medidos novamente.

Depois da validação do Streamlit reorganizado, será executado um spike NiceGUI
pequeno e controlado usando somente os mesmos fluxos de referência. A análise
deve observar especialmente problemas materiais como:

- dificuldade relevante para localizar tarefas;
- rolagem excessiva mesmo após separação multipágina;
- estado difícil de manter ou testar;
- limitação concreta de componente ou interação necessária ao projeto;
- necessidade real de responsividade que Streamlit não atenda;
- regressões ou complexidade de frontend que a decomposição não resolva.

A decisão não será tomada por preferência visual de framework.

## Subfases revisadas

### 24UX-0 — baseline e critérios

Estado atual, arquitetura, fluxos e método de avaliação.

### 24UX-1a — decomposição sem mudança funcional

Objetivo principal:

- reduzir responsabilidades de `app.py`;
- extrair gerenciamento de estado;
- utilizar `state/`;
- utilizar `widgets/` quando houver componente realmente reutilizável;
- preservar comportamento atual.

Renomeações amplas de `Streamlit*` não são objetivo obrigatório desta etapa.

### 24UX-1b — Streamlit multipágina

Utilizar `pages/` e a navegação apropriada para implementar a nova arquitetura
da informação, mantendo o motor técnico inalterado.

### 24UX-2 — validação do Streamlit reorganizado

Repetir os fluxos e comparar com o baseline.

Essa subfase funciona como gate técnico e de UX.

### 24UX-3 — spike NiceGUI controlado

Executar um protótipo mínimo com os mesmos fluxos de referência usados no
baseline e na validação do Streamlit reorganizado.

O spike não deve portar o aplicativo inteiro nem antecipar uma migração. Seu
objetivo é produzir evidência diretamente comparável para a decisão
arquitetural.

### 24UX-4 — ADR

Registrar formalmente:

- evidências;
- alternativas;
- trade-offs;
- decisão;
- consequências.

A ADR deve existir mesmo se a decisão final for permanecer no Streamlit.

### 24UX-5 — consolidação

Consolidar a arquitetura escolhida e remover estruturas temporárias criadas
durante os protótipos.

## Dívidas arquiteturais identificadas

Independentemente do frontend escolhido:

- reduzir o tamanho e as responsabilidades de `app.py`;
- separar estado de renderização;
- utilizar a estrutura já existente `pages/`, `state/` e `widgets/`;
- separar fluxo principal de auditoria;
- preservar presenters como fronteira de apresentação;
- evitar duplicação de formatação e lógica entre páginas;
- manter `domain`, `application` e `engineering` independentes do frontend.

## Restrições

Durante toda a 24UX:

- nenhuma regra elétrica será criada na UI;
- nenhuma sugestão automática de balanceamento será antecipada da 24E;
- `domain` não dependerá de frontend;
- `engineering` não dependerá de frontend;
- a apresentação consumirá resultados já calculados;
- resultados derivados continuarão fora da persistência editável;
- fingerprints e digests existentes continuarão sendo a fonte de
  reprodutibilidade;
- nenhuma migração ampla de framework ocorrerá sem evidência.

## Critério de saída da 24UX-0

A 24UX-0 estará concluída quando:

- o baseline estrutural estiver documentado;
- a causa provável do problema estiver registrada como hipótese testável;
- os fluxos de referência estiverem definidos;
- os critérios de avaliação estiverem definidos;
- a arquitetura da informação candidata estiver documentada;
- o escopo controlado do spike NiceGUI estiver registrado;
- nenhuma tecnologia nova tiver sido adicionada ao projeto.
