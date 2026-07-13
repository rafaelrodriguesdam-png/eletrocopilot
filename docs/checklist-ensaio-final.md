# Checklist de Ensaio Final

Use este checklist antes da apresentacao para reduzir improviso e confirmar que
o fluxo local esta pronto.

## Preparacao

- Confirmar que a branch correta esta ativa.
- Confirmar que nao ha alteracoes inesperadas no Git.
- Abrir o PowerShell.
- Entrar na pasta do projeto:

  ```powershell
  cd "<pasta-do-repositorio>"
  ```

- Rodar os testes:

  ```powershell
  uv run pytest
  ```

- Iniciar a interface:

  ```powershell
  uv run streamlit run streamlit_app.py
  ```

- Abrir no navegador:

  ```text
  http://127.0.0.1:8501
  ```

## Demonstracao

- Confirmar que a pagina inicial carregou sem erro.
- Confirmar que o aviso `Versao beta para testes` aparece uma unica vez.
- Confirmar que o aviso orienta usar somente dados ficticios.
- Explicar que o endereco `127.0.0.1` e local e funciona apenas no computador
  que esta executando o Streamlit.
- Explicar que GitHub privado guarda o codigo, mas nao publica a interface como
  site online.
- Abrir `Exemplos e demonstracao`.
- Clicar em `Carregar exemplo residencial`.
- Conferir que projeto, tensao, ambientes e cargas especificas foram
  carregados.
- Conferir o `Resumo do projeto` e explicar que os resultados ainda aparecem
  como `Nao gerados`.
- Clicar em `Gerar resultados do projeto`.
- Conferir que o resumo mudou para `Atualizados`.
- Conferir a aba `Previsao`.
- Conferir a aba `Circuitos`.
- Conferir a aba `Condutores`.
- Explicar que condutores estao pendentes porque dependem de dados
  oficiais/licenciados parametrizados.
- Conferir a aba `Memorial`.
- Conferir a aba `Materiais`.
- Conferir a aba `Relatorio`.
- Confirmar que `Materiais` apresenta
  `Levantamento preliminar de pontos, cargas e circuitos`.
- Confirmar que `Relatorio` apresenta
  `Relatorio preliminar do projeto eletrico`.
- Confirmar data em formato brasileiro, plurais corretos e acentuacao legivel.
- Confirmar que condutores aparecem como `Secao do condutor: nao dimensionada`.
- Confirmar que `Nao calculada nesta fase mm2` nao aparece.
- Confirmar que referencias `ECOP-*` ficam no apendice de rastreabilidade.

## Smoke test ampliado opcional

- Criar dois ambientes manualmente.
- Adicionar tres TUEs pelo fluxo unico de carga especifica.
- Editar uma TUE e salvar.
- Iniciar edicao de outra TUE e cancelar.
- Remover uma TUE e adicionar uma nova.
- Gerar resultados e conferir graficos.
- Conferir botoes CSV.
- Alterar um dado de entrada e confirmar que o resumo muda para
  `Desatualizados`.
- Confirmar que graficos, CSV, memorial, materiais e relatorio antigos ficam
  ocultos ate nova geracao.
- Gerar resultados novamente.
- Exportar JSON e importar o mesmo JSON.
- Tentar carregar o exemplo residencial sobre dados existentes.
- Cancelar a substituicao e confirmar que os dados foram preservados.
- Repetir o carregamento do exemplo e confirmar a substituicao.
- Provocar um erro de validacao e confirmar que a mensagem fica visivel.

## Pontos de fala obrigatorios

- O EletroCopilot e um MVP academico.
- O sistema e um copiloto tecnico e nao substitui profissional habilitado.
- A IA nao faz calculos de engenharia.
- Os calculos existentes sao deterministicos e executados em Python.
- O sistema nao implementa a NBR 5410 completa.
- Condutores finais, protecoes e queda de tensao ainda nao estao implementados.
- A lista de materiais e preliminar e nao e lista final de compra.

## Conferencia de escopo

Confirmar verbalmente que ainda nao existe:

- PDF;
- IA integrada;
- banco de dados;
- login;
- deploy online;
- disjuntores;
- queda de tensao;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos.

## Encerramento

- Voltar ao terminal onde o Streamlit esta rodando.
- Encerrar com:

  ```text
  Ctrl+C
  ```

- Confirmar que o servidor parou.
- Anotar perguntas, dificuldades e sugestoes para fases futuras.
- Nao aceitar mudancas que removam avisos de responsabilidade ou limitacoes do
  MVP.
