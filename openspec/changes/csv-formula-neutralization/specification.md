# Specification

## Current Behavior

As exportacoes CSV usam `_write_csv`, que encaminha as linhas diretamente para
`csv.writer`. Campos textuais influenciados pelo usuario podem iniciar por
caracteres interpretados como formulas por aplicativos de planilha.

## Expected Behavior

Antes de escrever o CSV, cada celula textual deve ser avaliada. Strings cujo
primeiro caractere seja `=`, `+`, `-`, `@`, tabulacao, retorno de carro ou
quebra de linha devem receber um apostrofo literal no inicio.

Strings vazias, strings ja iniciadas por outros caracteres, strings iniciadas
por apostrofo e valores nao textuais devem ser preservados.

## Acceptance Criteria

- [ ] Texto iniciado por `=` recebe apostrofo.
- [ ] Texto iniciado por `+` recebe apostrofo.
- [ ] Texto iniciado por `-` recebe apostrofo.
- [ ] Texto iniciado por `@` recebe apostrofo.
- [ ] Texto iniciado por tabulacao recebe apostrofo.
- [ ] Texto iniciado por retorno de carro recebe apostrofo.
- [ ] Texto iniciado por quebra de linha recebe apostrofo.
- [ ] Texto normal permanece inalterado.
- [ ] String vazia permanece inalterada.
- [ ] Valor inteiro permanece nao textual antes de `csv.writer`.
- [ ] Valor decimal permanece nao textual antes de `csv.writer`.
- [ ] Texto iniciado por apostrofo nao recebe segundo apostrofo.
- [ ] Cabecalhos normais permanecem iguais.
- [ ] Todas as celulas de uma linha sao avaliadas.
- [ ] CSV continua decodificavel com UTF-8-SIG.
- [ ] Delimitador e estrutura atuais sao preservados.
- [ ] Exportacoes publicas ficam protegidas pelo ponto central.

## States

- Valor seguro: escrito sem alteracao.
- Valor textual perigoso: prefixado com apostrofo literal.
- Valor nao textual: preservado e entregue ao `csv.writer`.

## Errors

A neutralizacao nao deve gerar novos erros. Erros existentes do fluxo de calculo
ou exportacao continuam fora do escopo desta mudanca.

## Compatibility

Devem permanecer inalterados:

- nomes dos arquivos CSV;
- MIME type;
- codificacao UTF-8 com BOM;
- delimitador `;`;
- terminador de linha `\n`;
- ordem das colunas;
- API publica dos exportadores;
- calculos e dados semanticos dos resultados.

## Non-Functional Requirements

- Politica centralizada em um unico ponto.
- Sem dependencia nova.
- Sem regex complexa.
- Sem alteracao de JSON, Markdown, graficos ou interface.
- Testes focados e suite completa devem passar.
