# Revisão para publicação — EC-06

Base: `9f029b59c2bdb0ab4302588f370c9bae6354be35`.
Branch: `fix/align-json-upload-limit`.
Estado: implementação e validação locais concluídas; commit, PR e integração pendentes.

## Alteração e motivo

O importador anunciava o limite padrão do componente, embora a aplicação já
rejeitasse arquivos acima de 1.048.576 bytes. O componente agora declara 1 MiB
e mostra os bytes exatos antes do envio. As duas validações existentes permanecem.

A revisão R3 foi aprovada pelo usuário antes da implementação: o servidor usa 2
para acomodar o envelope multipart, enquanto widget e aplicação mantêm o arquivo
em 1 MiB. Na rota real do Streamlit 1.66.1, servidor=1 rejeitava um arquivo de
exatamente 1 MiB porque Content-Length inclui o envelope. Servidor=2 admite-o.
Isto não aumenta o tamanho de arquivo aceito pela aplicação.

Produção: somente `app.py` e `.streamlit/config.toml`. Documentação, testes e
contrato OpenSpec completam o diff. Não há nova dependência, cálculo ou schema.

## Matriz requisito e evidência

| Requisito | Verificação |
| --- | --- |
| R1: 1.048.576 bytes | JSON válido UTF-8 preenchido com whitespace: teto aceito, teto+1 rejeitado; constante intacta |
| R2: widget e orientação | AppTest em overview.py e project.py: protocolo de 1 MiB e legenda exata antes do envio |
| R3: transporte multipart | TOML preserva toolbarMode; rota real em processo aceita arquivo de 1 MiB e rejeita corpo acima de 2 MiB |
| R4: rejeição antecipada | UploadedFile excessivo não chama getvalue; payload excessivo com UTF-8 inválido é rejeitado pelo tamanho |
| R5: estado preservado | Rejeição mantém projeto, resultados, assinatura e plano parcial de ligações; importações válidas continuam passando |
| R6: escopo preservado | Comparação com a base: domínio, aplicação, engenharia, normas, schemas, pyproject.toml, uv.lock e json_local.py idênticos |

## Resultados

- Baseline: 224 testes passaram.
- Antes da correção: 3 falhas esperadas (duas páginas do widget e configuração), 227 passaram.
- Final focado: 233 passaram, incluindo nove casos novos e fortalecimento da preservação do plano.
- Suíte completa: 1.507 passaram; 24 ignorados porque PowerShell não está disponível.
- Black: 246 arquivos sem alteração; Ruff: passou.
- MyPy: sem erros em 245 arquivos; MkDocs strict: passou.
- Whitespace: sem erros; diff e manifesto preparados para revisão humana.

A suíte completa iniciou antes do ajuste de um alias de importação no novo teste
de transporte, necessário ao MyPy. Nenhum código produtivo mudou nesse intervalo;
a execução focada final, Black, Ruff e MyPy verificaram a versão final do teste.

## Segurança e limites da evidência

A rota multipart foi chamada em processo, com sessão fictícia, sem rede.
Somente a fixture substitui a checagem XSRF; a segurança produtiva não foi alterada.
AppTest verifica protocolo e legenda, mas seu upload programático não executa a
rejeição JavaScript do navegador. O teste que aceita teto+1 na rota demonstra a
margem de transporte; a aplicação continua rejeitando esse arquivo.

QA no beta, orientação visual, rejeição nativa do componente e importação pequena
permanecem pendentes de integração autorizada. Nenhum teste ofensivo remoto foi
feito. Esta alteração não demonstra proteção completa contra uploads arbitrários.

## Gate humano

O AGENTS.md exige “Before commit, a human must review”. Este pacote fornece o
contrato, branch, diff real, matriz, testes, qualidade, documentação e limites.
Solicitar autorização específica para commit e abertura do PR. Não integrar
nem reiniciar o beta nesta etapa.
