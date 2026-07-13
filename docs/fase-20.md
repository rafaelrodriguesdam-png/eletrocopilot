# Fase 20 - Preparacao para beta remota

## Objetivo

A Fase 20 prepara o EletroCopilot para uma beta privada futura no Streamlit
Community Cloud, sem executar deploy e sem alterar regras de engenharia. O foco
foi revisar portabilidade, dependencias, seguranca, entrada principal,
identificacao de beta, roteiro de teste e plano de publicacao manual.

Estado da fase: **preparado para publicacao manual apos revisao**.

## Decisoes tomadas

- O entrypoint de deploy permanece `streamlit_app.py`, na raiz do repositorio.
- A interface recebeu um aviso unico e visivel: `Versao beta para testes`.
- O aviso orienta usar somente dados ficticios e reforca que os resultados sao
  preliminares.
- O CI recebeu smoke test de importacao do entrypoint usando ambiente congelado
  por `uv.lock`.
- `.streamlit/secrets.toml` foi adicionado ao `.gitignore`.
- `pyproject.toml` declara as dependencias e `uv.lock` fixa a resolucao
  reproduzivel.
- `requirements.txt` foi removido para evitar instalacoes divergentes.
- Nao foi criado `packages.txt`, pois nao ha dependencia externa de sistema
  comprovada nesta fase.

## Dependencias e versao de Python

Arquivos encontrados:

- `uv.lock`;
- `pyproject.toml`.

O projeto declara Python `>=3.13` em `pyproject.toml` e o CI roda com Python
`3.13`. Para a beta remota, selecionar manualmente **Python 3.13** nas
configuracoes avancadas do Streamlit Community Cloud. Se a versao nao for
selecionada, a plataforma pode usar outra versao padrao.

O `pyproject.toml` declara `streamlit>=1.36,<2.0`. O `uv.lock` registra a versao
resolvida do Streamlit usada no ambiente travado: **1.59.0**.

`uv.lock` e a fonte esperada para a instalacao no Streamlit Community Cloud. A
confirmacao real deve ser feita nos logs do primeiro deploy, verificando a
versao de Python usada e a versao do Streamlit instalada. A Fase 20 nao afirma
que essa verificacao remota ja aconteceu.

`requirements.txt` foi removido porque continha apenas `-e .`, nao congelava
versoes e podia resolver uma versao diferente de Streamlit. O fluxo oficial do
projeto passa a ser `uv` com `pyproject.toml` e `uv.lock`.

## Estados do deploy

O estado atual continua sendo: **Preparado para publicacao manual apos
revisao**.

Definicoes usadas na documentacao:

- **Preparado para publicacao**: codigo e documentacao revisados, mas ainda sem
  app remoto validado.
- **Publicado**: deploy iniciado e URL criada, ainda com validacoes funcionais
  pendentes.
- **Validado**: smoke remoto, logs, versoes, exemplo, JSON, CSV, graficos,
  relatorios e controle de resultados desatualizados conferidos.

## Portabilidade e Linux

A revisao confirmou que o codigo de producao da interface nao depende de:

- caminho absoluto do Windows;
- diretorio local do desenvolvedor;
- Git instalado no servidor;
- variavel local nao documentada;
- arquivo fora do repositorio;
- segredo para inicializar o smoke test.

Os testes novos verificam que o entrypoint e importavel, que assets basicos
existem e que o codigo de producao nao contem caminhos absolutos locais.

## Seguranca e privacidade

O MVP continua sem banco remoto, sem persistencia compartilhada, sem login e sem
segredos obrigatorios. Cada usuario do Streamlit trabalha em sua propria sessao
do `session_state`; dados so persistem se forem exportados manualmente em JSON.

Orientacao para testadores:

- usar somente dados ficticios;
- nao inserir dados pessoais;
- nao anexar PDFs de normas;
- exportar JSON antes de encerrar a sessao se quiser preservar o teste;
- nao usar os resultados como projeto executivo.

## Testes adicionados

Foram criados testes de beta-readiness para:

- importacao do entrypoint `streamlit_app.py`;
- aviso de beta visivel;
- aviso de dados ficticios visivel;
- ausencia de repeticao excessiva do aviso;
- fluxo do exemplo residencial com resultados, JSON, CSV e relatorios;
- bloqueio de saidas antigas quando os resultados ficam `Desatualizados`;
- existencia de assets e configuracao Streamlit;
- ausencia de caminhos absolutos Windows no codigo de producao;
- ausencia de segredo obrigatorio no smoke test;
- garantia de que a identificacao beta nao e exportada no JSON.

## Escopo nao alterado

Esta fase nao implementa:

- deploy;
- PDF;
- IA;
- banco de dados;
- login ou autenticacao;
- analytics;
- feedback externo integrado;
- API, FastAPI ou Docker;
- novos calculos eletricos;
- disjuntores, queda de tensao, DR, DPS, eletrodutos ou cabos finais;
- alteracao de schema JSON;
- alteracao de CSV.

## Reversao conceitual

Para reverter a fase, remover:

- o aviso beta em `src/eletrocopilot/presentation/streamlit/app.py`;
- o smoke de entrypoint em `.github/workflows/ci.yml`;
- os testes de `tests/unit/presentation/test_streamlit_beta_readiness.py`;
- os documentos de beta remota;
- a entrada `.streamlit/secrets.toml` do `.gitignore`, se a equipe optar por
  voltar ao estado anterior.

Nenhum modulo de engenharia precisa ser revertido, pois a fase nao alterou
motor, dominio, calculos, JSON ou CSV.

## Riscos pendentes

- A beta remota ainda depende de configuracao manual correta no Streamlit
  Community Cloud.
- Testadores podem inserir dados reais apesar dos avisos; o roteiro reforca uso
  de dados ficticios.
- A sessao do Streamlit e temporaria; sem JSON exportado, dados podem ser
  perdidos.
- A validacao visual em celular deve ser repetida manualmente apos deploy.
- Futuras dependencias ou assets precisam continuar portaveis para Linux.
