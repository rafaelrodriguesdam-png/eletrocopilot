# Fase 22C.4 — remoção de dependências sem uso atual

## Mudança e evidências

A revisão da main `a95184e685c529ecaa4607f03cf6fa54ed7cd1fc` não encontrou
imports de matplotlib, reportlab ou sqlalchemy em src, tests, scripts ou
experiments. As referências em testes verificam fronteiras/ausência de
integração. Os gráficos atuais usam st.bar_chart; PDF e banco são evoluções futuras.

Foram removidos somente os três requisitos diretos. O lockfile foi regenerado
com uv 0.12.3 e Python 3.13.16, preservando integralmente os registros dos
pacotes mantidos e o grupo dev. Não houve atualização geral de dependências.

As nove entradas removidas foram: matplotlib, reportlab, sqlalchemy,
contourpy, cycler, fonttools, greenlet, kiwisolver e pyparsing. Pacotes
compartilhados como numpy, pillow e typing-extensions permanecem no grafo.

## Validação

Instalação congelada em ambiente Python 3.13 novo, ausência dos três módulos,
importação do entrypoint e verificações de qualidade são os critérios do
contrato em openspec/changes/remove-unused-runtime-dependencies/.
Execução local em 26/10/2026 (America/Sao_Paulo): instalação congelada e
importação aprovadas; matplotlib, reportlab e sqlalchemy ausentes. Black
aprovou 241 arquivos em processo único (API, leitura UTF-8 com BOM), Ruff
passou e MyPy aprovou 240 arquivos. A suíte passou com 1.426 testes aprovados e
24 ignorados por indisponibilidade de PowerShell, em 69,81 segundos. MkDocs
estrito passou. Código, testes, schemas e snapshots foram comparados com a
base e permanecem intactos. A CI remota ainda não foi executada nesta fase.

## Limites e reversão

Esta entrega não mede redução de tempo ou tamanho de instalação e não constitui
nova auditoria de vulnerabilidades. Não altera cálculos, JSON, fingerprints,
interface ou relatórios. Uma necessidade futura de PDF, banco ou outro gráfico
deve justificar a biblioteca na própria fase. Reversão exige restaurar os
requisitos e o lockfile juntos em mudança revisada.
