# Design — EC-06

## Base e isolamento

Snapshot `fix_ec06`, base `9f029b59c2bdb0ab4302588f370c9bae6354be35`.
Branch autorizada e criada: `fix/align-json-upload-limit`. Continua apontando
para a base. Nenhum commit, push de conteúdo, PR ou integração realizado.

## Arquivos candidatos

- `src/eletrocopilot/presentation/streamlit/app.py`: limite do file_uploader e caption.
- `.streamlit/config.toml`: server.maxUploadSize.
- `tests/unit/presentation/test_streamlit_json_local.py`: widget, bytes e estado.
- Testes de configuração se necessários e roteiro `docs/interface-qa.md`.
- OpenSpec desta fase.

## Fluxo

1. Conferir na versão fixada que o valor 1 corresponde ao teto esperado em bytes.
2. Manter o limite canônico em json_local.py e as validações existentes.
3. Definir explicitamente o limite do widget a partir desse contrato; evitar
   arredondar um valor diferente silenciosamente. Cobrir concordância por teste.
4. Conforme revisão R3 aprovada, definir 2 no TOML como margem de transporte,
   mantendo 1 no widget e 1 MiB nas validações do arquivo. Cobrir a rota multipart
   real com arquivo no teto, sem enfraquecer os limites da aplicação.
5. Orientar em português com 1 MiB e número exato de bytes.
6. Testar caminhos de rejeição do framework e da aplicação separadamente.

## Arquitetura

Somente apresentação/configuração. Não transferir regra elétrica à interface,
nem conteúdo derivado para JSON. Mudança do limite aceito não faz parte da fase.

## Alternativas

- Somente texto: corrige a orientação, mas mantém o seletor aceitando envio maior.
- Aumentar o parser a 200 MB: altera o contrato e o risco de memória, fora do escopo.
- Somente widget: pode ser suficiente na UI, mas não alinha o padrão do servidor.
- Apenas TOML: pode ser sobreposto por configuração de execução; limite por widget
  torna o contrato visível junto do componente.

## Reversão

Diff isolado; sem migração. Reversão Git depende de autorização específica.
Se unidade/implementação não corresponder ao teto aprovado, parar e revisar o
contrato antes de alterar o limite em bytes da aplicação.

## Bloqueio confirmado antes de editar código

A unidade do framework é 1024*1024 bytes, mas o limite de Content-Length conta o
multipart completo. A proposta original de servidor=1 rejeita o arquivo no teto.
A regra de parada foi aplicada; a alternativa servidor=2 foi validada somente em
fixture local. A revisão foi aprovada pelo usuário; a implementação local aplica essa margem.
