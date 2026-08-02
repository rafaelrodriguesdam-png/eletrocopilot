# Colaboracao Privada

> **Documento histórico:** este guia foi criado quando o repositório era
> privado. O repositório e a beta são públicos no corte pós-Fase 23J. As regras
> de branch, revisão e proteção de arquivos sensíveis continuam válidas, mas
> trechos sobre autorização de acesso devem ser lidos como registro histórico.

## Objetivo

Este guia orienta futuros integrantes do grupo sobre como acessar, rodar,
testar e contribuir com o EletroCopilot sem quebrar a `main`, sem subir arquivos
sensiveis e sem confundir GitHub privado com site online.

## O que e o EletroCopilot

O EletroCopilot e um MVP academico para apoiar a organizacao de projetos
eletricos residenciais.

Ele atua como copiloto tecnico: organiza dados, executa calculos deterministicos
ja implementados e gera resultados preliminares rastreaveis.

O sistema nao substitui validacao profissional e nao declara conformidade
completa com a ABNT NBR 5410.

## Quem deve ter acesso ao GitHub privado

O GitHub privado deve ser usado por pessoas que precisam trabalhar com codigo,
documentacao tecnica, testes ou organizacao do repositorio.

Exemplos:

- integrantes que vao programar;
- pessoas que vao revisar documentacao tecnica;
- responsaveis por testes;
- pessoas que vao organizar issues, branches ou revisoes.

Pessoas que querem apenas ver a demonstracao nao precisam acessar o GitHub.
Elas podem ver a interface em uma apresentacao local, video, print, roteiro ou
demonstracao conduzida por alguem do grupo.

## GitHub privado nao e site online

GitHub privado guarda codigo, documentacao e historico.

Ele nao publica automaticamente a interface Streamlit. O link
`http://127.0.0.1:8501` funciona apenas no computador que executa o servidor
local.

Deploy online e uma fase futura e separada. Nao deve ser configurado sem
aprovacao explicita.

## Como rodar localmente

### Requisitos

- Git instalado.
- Python compativel com o projeto.
- `uv` instalado.
- Acesso autorizado ao repositorio privado.

### Primeiro acesso

Clonar o repositorio privado:

```powershell
git clone https://github.com/rafaelrodriguesdam-png/eletrocopilot.git
```

Entrar na pasta:

```powershell
cd eletrocopilot
```

Instalar dependencias:

```powershell
uv sync --group dev
```

Rodar testes:

```powershell
uv run pytest
```

Abrir a interface:

```powershell
uv run streamlit run streamlit_app.py
```

Acessar no proprio computador:

```text
http://127.0.0.1:8501
```

Na interface, usar o botao `Carregar exemplo residencial` para demonstrar o
fluxo sem digitar dados manualmente.

## Fluxo recomendado para colaboradores

### Regra principal

Nao trabalhar direto na `main`.

A `main` deve representar uma base estavel. Mudancas devem acontecer em branches
de fase ou tarefa.

### Fluxo sugerido

1. Atualizar a base local:

   ```powershell
   git switch main
   git pull
   ```

2. Criar uma branch:

   ```powershell
   git switch -c fase-x-nome-curto
   ```

3. Fazer uma mudanca pequena e focada.
4. Rodar validacoes:

   ```powershell
   uv run black .
   uv run ruff check .
   uv run mypy src tests
   uv run pytest
   uv run mkdocs build --strict
   git diff --check
   ```

5. Revisar arquivos alterados:

   ```powershell
   git status
   git diff
   ```

6. Fazer commit pequeno e claro.
7. Pedir revisao antes de mergear.
8. Se o grupo adotar Pull Requests, abrir PR no GitHub para revisao.

## Boas praticas de branch e commit

- Uma branch deve ter um objetivo.
- Nao misturar varias funcionalidades na mesma branch.
- Commits devem ser pequenos e explicativos.
- O commit deve explicar o que mudou, nao apenas dizer "ajustes".
- Nao remover avisos de limitacao ou responsabilidade sem revisao tecnica.
- Nao alterar motor, regras normativas ou calculos sem fase aprovada.

Exemplos de commits:

```text
docs: adicionar guia de colaboracao privada
test: cobre validacao de carga especifica
fix: corrige mensagem de erro da interface
```

## Regras de seguranca para colaboradores

Nunca subir para o GitHub:

- PDF da ABNT NBR 5410;
- normas privadas/licenciadas;
- `.env`;
- senha;
- token;
- chave privada;
- API key;
- certificado;
- `.venv/`;
- `work/`;
- `site/`;
- caches;
- logs;
- arquivos pessoais;
- bancos locais.

Tambem nao implementar sem fase propria e aprovacao:

- PDF;
- IA;
- banco de dados;
- login;
- deploy online;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos;
- novas regras normativas.

## Como contribuir sem saber programar muito

Nem toda contribuicao precisa ser codigo.

Quem ainda nao programa muito pode ajudar em:

- testar a interface;
- revisar textos;
- conferir se as mensagens estao claras;
- ajudar no roteiro de apresentacao;
- procurar erros de usabilidade;
- sugerir melhorias;
- validar se uma explicacao faz sentido para pessoas leigas;
- organizar prints ou demonstracoes;
- ajudar a montar apresentacao.

Nesses casos, a pessoa deve evitar alterar codigo diretamente sem orientacao.
O ideal e relatar o problema ou sugestao para alguem responsavel pela fase.

## Como relatar bug

Um bom relato de bug deve informar:

- o que foi feito;
- o que era esperado;
- o que aconteceu;
- etapa em que ocorreu;
- dados usados;
- se o servidor Streamlit estava rodando;
- se o erro foi visual ou tecnico;
- print da tela, quando possivel;
- mensagem de erro, se aparecer.

Modelo simples:

```text
Titulo:

O que fiz:

O que eu esperava:

O que aconteceu:

Dados usados:

Tela/aba:

Print ou mensagem:
```

## Para quem apenas quer ver a demonstracao

Quem nao precisa mexer no codigo pode ver o EletroCopilot por:

- demonstracao local conduzida por alguem do grupo;
- video gravado;
- prints;
- roteiro de apresentacao;
- relatorio gerado em Markdown.

Dar acesso ao GitHub privado deve ser uma decisao consciente, nao o caminho
padrao para apresentar o projeto.
