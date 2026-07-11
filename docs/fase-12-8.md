# Fase 12.8 - Preparação de Entrega Acadêmica Local

## Objetivo

Preparar o EletroCopilot para apresentação acadêmica local com documentação
clara de instalação, execução, demonstração e explicação do MVP.

Esta fase é documental. Nenhuma nova regra de engenharia foi implementada.

## Entregas

Foram criados documentos para três públicos:

- quem vai rodar o projeto localmente;
- quem vai apresentar o MVP para professor e colegas;
- integrantes do grupo que ainda não trabalham diretamente com código.

## Documentos criados

- `docs/como-rodar.md`: guia de instalação e execução local.
- `docs/apresentacao-local.md`: guia de apresentação acadêmica.
- `docs/resumo-para-grupo.md`: explicação em linguagem simples para o grupo.
- `docs/fase-12-8.md`: registro desta fase.

## Atualizações

Também foram atualizados:

- `README.md`, com status atual e comandos principais.
- `docs/index.md`, para deixar a página inicial coerente com o MVP atual.
- `docs/roadmap.md`, com a Fase 12.8.
- `mkdocs.yml`, com os novos documentos na navegação.

## O que a entrega local cobre

A documentação explica como:

- preparar o ambiente com Python 3.13+ e `uv`;
- instalar dependências;
- abrir o projeto no PowerShell;
- rodar a interface Streamlit;
- acessar `http://127.0.0.1:8501`;
- carregar o exemplo residencial;
- gerar resultados;
- navegar pelas abas do MVP;
- parar o servidor;
- resolver problemas comuns, como porta `8501` ocupada.

## Avisos importantes

O acesso em `http://127.0.0.1:8501` funciona no próprio computador que está
rodando o Streamlit.

Para outro dispositivo acessar a interface, seria necessário usar o IP local da
máquina na mesma rede e possivelmente liberar o firewall. Isso não é deploy
online e não foi implementado nesta fase.

## Limitações preservadas

A Fase 12.8 não implementa:

- PDF;
- IA;
- banco de dados;
- login, autenticação, SaaS ou deploy online;
- disjuntores;
- queda de tensão;
- DR, DPS ou eletrodutos;
- diagrama unifilar ou planta elétrica;
- seleção final de cabos;
- novas regras normativas.

## Critério de conclusão

A fase é considerada concluída quando:

- a documentação de execução local está disponível;
- o roteiro acadêmico está claro;
- o resumo para o grupo está escrito em linguagem simples;
- a documentação compila com MkDocs;
- todos os testes e ferramentas de qualidade continuam passando.
