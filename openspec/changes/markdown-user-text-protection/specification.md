# Specification

## Current Behavior

Os renderizadores Markdown interpolam alguns valores de usuario diretamente em
listas e cabecalhos derivados. As tabelas escapavam apenas `|` e convertiam
quebras de linha para `<br>`, o que nao cobria links, imagens, titulos, listas,
blockquote, HTML, enfase, codigo inline, strikethrough e entidades HTML.

## Expected Behavior

Todo valor nao confiavel exibido em Markdown deve ser tratado como texto literal
na camada `infrastructure/reports`.

Valores de usuario devem:

- preservar texto legivel;
- neutralizar sintaxe de link e imagem;
- neutralizar URLs automaticas, `www.` e e-mails;
- neutralizar titulos, listas e blockquotes;
- neutralizar delimitadores de tabela;
- neutralizar enfase, codigo inline e strikethrough;
- neutralizar autolinks, tags HTML e entidades HTML;
- normalizar tabulacoes e quebras de linha para espaco simples;
- nao gerar `<br>` a partir de texto de usuario;
- nao alterar dominio, DTOs, JSON ou calculos.

## Acceptance Criteria

- [ ] Texto normal permanece legivel.
- [ ] String vazia permanece vazia.
- [ ] Link Markdown e exibido como texto literal.
- [ ] Imagem Markdown e exibida como texto literal.
- [ ] URL `https://` e exibida como texto literal em codigo inline.
- [ ] URL `http://` e exibida como texto literal em codigo inline.
- [ ] Endereco iniciado por `www.` e exibido como texto literal em codigo inline.
- [ ] E-mail e exibido como texto literal em codigo inline.
- [ ] E-mails com `_`, `.`, e `+tag` preservam o texto visivel.
- [ ] URLs com `_`, `*`, `#`, `~`, `&` e crase preservam o texto visivel.
- [ ] O conteudo dentro do codigo inline nao recebe barras extras por escape
      Markdown aplicado antes da hora.
- [ ] Tokens com crase interna usam delimitador de codigo inline seguro.
- [ ] Titulo Markdown nao cria heading.
- [ ] Blockquote nao cria citacao.
- [ ] Listas `-`, `+` e numeradas nao criam listas.
- [ ] Negrito e italico nao ativam enfase.
- [ ] Codigo inline nao ativa codigo.
- [ ] Strikethrough nao ativa tachado.
- [ ] Autolinks entre `< >` nao ativam links.
- [ ] Tags HTML nao sao interpretadas como HTML.
- [ ] Pipe nao cria coluna extra em tabela.
- [ ] Barras invertidas sao preservadas de modo literal.
- [ ] CRLF, CR, LF e tabulacoes nao criam blocos Markdown.
- [ ] Entidades HTML permanecem literais.
- [ ] Unicode e acentos permanecem legiveis.
- [ ] Numeros formatados permanecem iguais.
- [ ] O fluxo real nao aplica escape duplo.
- [ ] Conteudo nao e apagado.
- [ ] Memorial, levantamento preliminar e relatorio consolidado usam a politica.
- [ ] Estrutura Markdown interna, secoes, tabelas e Ledger permanecem preservados.
- [ ] APPSEC-003 so e marcado como totalmente mitigado depois de nova validacao remota.

## States

- Texto confiavel interno: usado para estrutura do documento.
- Texto nao confiavel inline: protegido por funcao de texto de usuario.
- Texto nao confiavel em tabela: protegido pela funcao de celula de tabela.

## Errors

A protecao nao deve gerar novos erros para textos validos no dominio. Erros de
validacao existentes continuam sendo tratados nas camadas atuais.

## Compatibility

Devem permanecer inalterados:

- calculos;
- ordem dos relatorios;
- headings internos;
- tabelas internas;
- snapshots de conteudo seguro;
- JSON local;
- CSV;
- graficos;
- interface Streamlit;
- dependencias.

## Non-Functional Requirements

- Sem dependencia nova.
- Politica centralizada.
- Sem sanitizacao do documento inteiro.
- Sem `st.html`, `components.html`, JavaScript ou HTML inseguro.
- Testes devem cobrir helper central e renderizadores reais.
