# EC-06 — Alinhar o limite de upload JSON

## Problema confirmado

Base main: `9f029b59c2bdb0ab4302588f370c9bae6354be35` (EC-05 integrado).
A aplicação define MAX_JSON_UPLOAD_BYTES=1_048_576 (1 MiB) e rejeita o excesso
antes de getvalue() e antes de decodificar o payload. O seletor não recebe um
limite próprio e a configuração atual não define server.maxUploadSize.
O beta exibiu `200MB per file`, divergente do contrato da aplicação.

## Resultado proposto

Manter o limite atual de 1 MiB e alinhar o componente/configuração a ele.
Adicionar orientação em português: `Limite: 1 MiB (1.048.576 bytes) por arquivo JSON.`
O rótulo nativo do framework pode usar MB; a orientação informa a unidade exata.

A documentação oficial do Streamlit oferece `max_upload_size` por widget e
`server.maxUploadSize` na configuração:
https://docs.streamlit.io/develop/api-reference/widgets/st.file_uploader
A equivalência em bytes deve ser conferida na versão fixada 1.66.1 antes de editar.

## Escopo

Único seletor JSON, configuração Streamlit, testes dos limites/estado e roteiro
QA. Revisão proposta: widget=1, server.maxUploadSize=2 como margem para multipart,
validações explícitas de arquivo mantidas em 1 MiB. A revisão foi aprovada pelo usuário nesta conversa.
Preservar as duas validações explícitas em bytes da aplicação.

## Fora do escopo

Aumentar tamanho aceito, migrar schemas, ampliar tipos de arquivo, mudar cálculos,
implementar confirmação de substituição de projeto, mudar permissões, ativar
HTML ou alterar limites gerais de mensagens/websocket.

## Limites da afirmação

Não alegar que o controle do widget impede todo recebimento de corpo no servidor.
Configurações de execução podem sobrepor o TOML; verificar a configuração efetiva
quando possível. A validação em bytes continua necessária independentemente da UI.

## Aprovação

Contrato original e criação de `fix/align-json-upload-limit` autorizados.
Branch criada na base aprovada; 224 testes de baseline passaram. Implementação local concluída após a aprovação da revisão de R3. Commit, PR e
integração mantêm suas autorizações específicas.
