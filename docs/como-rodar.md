# Como Rodar Localmente

Este guia mostra como executar o EletroCopilot no próprio computador para
apresentação acadêmica local.

## Requisitos

- Python 3.13 ou superior.
- `uv` instalado.
- PowerShell, Terminal ou outro shell equivalente.
- A pasta do projeto EletroCopilot no computador.

## Abrir a pasta do projeto

No PowerShell, entre na pasta do projeto:

```powershell
cd "<pasta-do-repositorio>"
```

Se o projeto estiver em outra pasta, ajuste o caminho.

## Preparar dependências

Na primeira execução, rode:

```powershell
uv sync --group dev
```

Esse comando instala as dependências do projeto no ambiente gerenciado pelo
`uv`.

## Rodar os testes

Antes de apresentar, é recomendável validar o projeto:

```powershell
uv run pytest
```

Resultado esperado:

```text
293 passed
```

O número pode aumentar em fases futuras.

## Abrir a interface Streamlit

Rode:

```powershell
uv run streamlit run streamlit_app.py
```

Depois abra no navegador:

```text
http://127.0.0.1:8501
```

Esse endereço funciona no próprio computador que está rodando o Streamlit.

## Usar a demonstração

Na interface:

1. Abra `Exemplos e demonstração`.
2. Clique em `Carregar exemplo residencial`.
3. Confira que o projeto e os ambientes foram carregados.
4. Clique em `Gerar resultados do projeto`.
5. Mostre as abas:
   - `Previsão`;
   - `Circuitos`;
   - `Condutores`;
   - `Memorial`;
   - `Materiais`;
   - `Relatório`.

## Abrir os CSVs em uma planilha

Ao importar os CSVs gerais, selecione UTF-8, ponto e vírgula como separador e
Português (Brasil) para interpretar a vírgula decimal. As unidades aparecem nos
cabeçalhos ou, na lista de materiais, em uma coluna própria. Campos de valores
sem dados ficam em branco.

Os arquivos registram os números completos. A planilha pode limitar a quantidade
de dígitos que trata como número. Para conferir todos os dígitos, abra o CSV em
um editor de texto.

## Parar o servidor

No terminal onde o Streamlit está rodando, pressione:

```text
Ctrl+C
```

Se o terminal perguntar se deseja encerrar, confirme.

## Porta 8501 ocupada

Se aparecer erro dizendo que a porta `8501` está ocupada, pode existir outro
Streamlit rodando.

Para verificar no PowerShell:

```powershell
Get-NetTCPConnection -LocalPort 8501 -State Listen
```

Para rodar em outra porta:

```powershell
uv run streamlit run streamlit_app.py --server.port 8502
```

Depois acesse:

```text
http://127.0.0.1:8502
```

## Acesso por outro dispositivo

`http://127.0.0.1:8501` é um endereço local. Ele só funciona no computador que
está executando o Streamlit.

Para outro dispositivo acessar a interface, seria necessário:

- estar na mesma rede;
- usar o IP local do computador que está rodando o Streamlit;
- configurar o Streamlit para aceitar acesso externo, se necessário;
- liberar o firewall do Windows, se necessário.

Isso não é deploy online. O acesso local continua útil para desenvolvimento e
apresentações, mesmo quando existir uma beta publica publicada em ambiente
remoto.

## O que ainda não existe

O MVP ainda não implementa:

- PDF;
- IA;
- banco de dados;
- login;
- deploy online;
- disjuntores;
- queda de tensão;
- DR, DPS ou eletrodutos;
- seleção final de cabos.

O sistema é um copiloto técnico e não substitui validação profissional.
