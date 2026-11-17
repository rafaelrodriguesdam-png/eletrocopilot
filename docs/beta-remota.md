# Beta remota

## Estado atual

O EletroCopilot possui uma beta no Streamlit Community Cloud:

```text
https://eletrocopilot-beta.streamlit.app
```

O repositório privado armazena código e documentação. O Streamlit Community
Cloud hospeda a interface. A visibilidade do código e o compartilhamento do
aplicativo são configurações independentes; manter o código privado não comprova
que o acesso à beta também seja privado.

A beta continua sendo acadêmica, preliminar e não comercial.

## Configuração registrada

- repositório: privado, reconferido via GitHub em 01/11/2026;
- branch: `main`;
- entrypoint: `streamlit_app.py`;
- Python: `3.13`;
- dependências: `pyproject.toml` e `uv.lock`;
- acesso: a beta abriu sem login na sessão de QA de 31/10/2026; a política de
  compartilhamento e os usuários autorizados não foram confirmados no painel;
- persistência: somente sessão do Streamlit;
- banco de dados: inexistente;
- autenticação própria: inexistente.

## Estado integrado em 01/11/2026

- EC-01 a EC-06 integradas; EC-08 integrada pelo [PR #66](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/66).
- Main em `f6c8a8b00ad92a1874d40a79d62ff74e8607e076`, reconferida em 01/11/2026.
- [CI da main nº 198](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/41262155936) aprovada: 1.585 testes.
- A EC-08 foi observada no beta em testes dirigidos de importação, cancelamento,
  backup, substituição e preservação de rascunho de ambiente.
- EC-07 permanece pendente: os controles operacionais não constituem proteção
  técnica da main. Manter o repositório privado e sem novos custos.

Ver [encerramento da EC-08](encerramento-ec08.md) para cenários e limites. O painel
não mostrou o SHA exato do processo implantado; sua correspondência com a main
é inferida dos registros de inicialização e do comportamento observado. O QA
registrado não significa execução integral do roteiro abaixo nem garante o
estado atual de uma sessão do beta.

## Validação do memorial PDF em 14/11/2026

O [PR #73](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/73)
integrou a exportação na `main` no commit `1db7c4e`, com
[CI aprovada](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/43638236036).
No beta, a conferência usou o exemplo residencial fictício. O arquivo baixado
em **Relatórios e exportação → Memorial** tinha 17 páginas A4, registrava
13.580 VA de potência aparente prevista e incluía o aviso de validação profissional.

Em 15/11/2026, o teste no navegador de desktop confirmou que alterar o nome
do projeto deixa os resultados desatualizados e oculta o download do PDF.
Depois de gerar novamente, o botão reapareceu e o novo PDF trouxe o nome
atualizado. O mesmo fluxo foi confirmado no celular pelo testador,
incluindo a abertura do PDF.

## Validação do cadastro de comprimentos

O [PR #76](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/76)
integrou o cadastro de comprimentos na `main` no commit `c48c4c4`, com
[CI pós-merge aprovada](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/43969833133).

- No exemplo residencial fictício, foram salvos **18,25 m** em `CIR-ILU-01`.
- O JSON 1.5 exportado continha o valor salvo. Após reimportar o arquivo e
  gerar os resultados, o campo voltou preenchido e o circuito constava como
  **Informado**.
- Depois de adicionar um ambiente e gerar novamente, o circuito passou
  para **Revisar**. A interface mostrou o comprimento anterior de **18,25 m**
  e deixou o campo vazio para informar o percurso revisado.

## Uso responsável

- utilizar somente dados fictícios;
- não inserir endereços, dados pessoais ou projetos reais;
- exportar JSON antes de encerrar uma sessão quando for necessário preservar
  dados de teste;
- não usar os resultados como base única para executar uma instalação;
- submeter resultados a revisão profissional.

## Estados de publicação

- **Preparado**: branch e checks aprovados, ainda sem confirmação remota;
- **Publicado**: commit disponível na URL;
- **Validado**: smoke remoto, logs e fluxos principais conferidos;
- **Suspenso**: acesso interrompido por manutenção, risco ou falha.

## Smoke remoto

Verificar:

1. abertura da página pública;
2. carregamento do exemplo;
3. geração de resultados;
4. circuitos TUG segregados;
5. gráficos;
6. exportação e importação JSON;
7. CSV;
8. memorial, materiais e relatório, incluindo o download do memorial em PDF;
9. estado de resultados desatualizados;
10. tela estreita;
11. ausência de traceback público;
12. correspondência entre commit e deploy.

## Limites

A beta não entrega projeto executivo completo, IA, banco, login,
disjuntores, DR, DPS, queda de tensão, eletrodutos, diagrama unifilar, planta
automática ou seleção final de cabos.

## Suspensão

Diante de risco ou falha relevante:

1. suspender ou tornar o app privado;
2. registrar commit, horário e comportamento;
3. reproduzir localmente com dados fictícios;
4. corrigir em branch própria;
5. executar gates;
6. revisar;
7. publicar novamente;
8. repetir o smoke remoto.
