# Specification — EC-06

## Requisitos

- R1: manter o teto de 1_048_576 bytes; o limite exato é aceito pela validação de
  tamanho e limite+1 é rejeitado. Aceitação de tamanho não dispensa JSON válido.
- R2: seletor JSON configura o teto correspondente a 1 MiB e apresenta orientação
  portuguesa com bytes exatos. O texto de 200 MB não representa mais a política.
- R3 (revisão aprovada): configurar server.maxUploadSize=2 no TOML
  para admitir o envelope multipart de um arquivo de 1 MiB. O widget continua
  configurado em 1 e o limite da aplicação permanece 1_048_576 bytes. Não remover
  client.toolbarMode nem mudar outros limites ou opções de segurança.
  A validação da aplicação continua rejeitando arquivos maiores que 1 MiB mesmo
  que alcancem o servidor. O teto de transporte não é o teto do arquivo aceito.
- R4: preservar rejeição antes de getvalue() quando o metadado size ultrapassa o
  teto e rejeição do payload antes de decode/parse. Não confiar somente em size,
  extensão do arquivo ou validação no navegador.
- R5: rejeição do arquivo não altera projeto, resultados ou plano de ligações
  existentes. Falhas de JSON/schema e demais limites mantêm seus contratos.
- R6: sem dependência, cálculo, schema, migração ou alteração normativa.

## Aceite

- [x] Conferir unidade/teto no código da versão Streamlit fixada no lockfile.
- [x] Componente declara limite correspondente ao teto em bytes da aplicação.
- [x] TOML define margem de transporte em 2; widget e aplicação mantêm 1 MiB.
- [x] Upload multipart de arquivo com exatamente 1 MiB não é rejeitado pelo envelope.
- [x] Texto do limite é visível junto ao importador, inclusive antes do envio.
- [x] Testes locais cobrem teto exato e teto+1, com bytes UTF-8 e JSON válido
      preenchido com whitespace quando necessário; não confundir bytes/caracteres.
- [x] Excesso é bloqueado antes de ler conteúdo; payload excessivo não é parseado.
- [x] Rejeição na aplicação preserva projeto, resultados e plano; protocolo do widget conferido.
- [ ] Conferir rejeição nativa do widget em navegador (AppTest não executa JavaScript).
- [x] Importação JSON válida pequena continua funcionando nos caminhos existentes.
- [x] Testes não são enfraquecidos para aceitar novos limites ou apagar estado.
- [x] Testes focados/completos, Black, Ruff, MyPy, MkDocs e whitespace passam.
- [ ] QA posterior no beta confere orientação e importação pequena após integração.

## Compatibilidade e erros

MAX_JSON_UPLOAD_BYTES continua 1_048_576. O componente pode bloquear um excesso
antes de chegar à aplicação e exibir sua própria mensagem; a validação da
aplicação mantém a mensagem controlada atual quando alcançada.
Não converter erros em sucesso nem capturar falhas silenciosamente.

## Segurança

O alinhamento melhora orientação e restringe o envio normal do componente;
não é prova de proteção completa contra uploads arbitrários. Manter validações
em profundidade e não realizar testes ofensivos no beta.

## Motivo da revisão de R3 — aprovada pelo usuário

O contrato original foi aprovado com servidor=1. A inspeção e o teste local da
rota de upload do Streamlit 1.66.1 mostraram que o primeiro teste de Content-Length
compara o corpo multipart completo contra esse limite, antes da leitura.

| Servidor | Arquivo | Corpo multipart | Resposta local |
| --- | --- | --- | --- |
| 1 | 1.048.576 bytes | 1.048.741 bytes | 413, rejeitado antes da leitura |
| 1 | 1.047.552 bytes | 1.047.717 bytes | 204, aceito |
| 2 | 1.048.576 bytes | 1.048.741 bytes | 204, aceito |

Evidência obtida invocando a rota real em processo com sessão/arquivo fictícios,
sem rede. A fixture isolada substitui a verificação XSRF apenas para exercitar a
rota; nenhuma configuração de segurança da aplicação foi alterada.

O teto de arquivo de 1 MiB NÃO muda nesta proposta. A mudança de R3 foi aprovada pelo usuário antes da implementação, conforme
a regra de parada do design desta fase.

## Evidência e limite de QA

AppTest confere o protocolo do widget e o texto anterior ao envio nas duas
páginas. O upload programático de AppTest não executa a rejeição do JavaScript
do navegador; ele é usado para conferir as validações da aplicação e seu estado.
A rota multipart real foi exercitada em processo, sem rede. A orientação visível
no beta e sua importação pequena permanecem para QA após integração autorizada.
