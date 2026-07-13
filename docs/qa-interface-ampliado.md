# QA ampliado da interface

## Objetivo

Este roteiro complementa o checklist visual da interface com testes
automatizados de jornada. Ele protege os fluxos mais importantes do MVP local:
cadastro manual, exemplo residencial, validacoes, JSON, CSV, graficos e
regressoes de `session_state`.

## Ferramentas

- Streamlit AppTest para simular uso da interface sem navegador real.
- Testes unitarios de helpers puros para JSON, CSV, graficos e fluxo.
- `pytest-cov` como diagnostico informativo, sem falhar a fase por percentual.
- Smoke test manual antes de merge quando a interface for alterada.

## Jornadas cobertas

- Projeto manual com dois ambientes.
- Tres TUEs/cargas especificas em ambientes diferentes.
- Edicao e cancelamento de ambiente.
- Edicao, cancelamento, remocao e nova inclusao de TUE.
- Geracao de resultados.
- Conferencia de previsao, circuitos, correntes, graficos, CSV e JSON.
- Conferencia dos documentos Markdown refinados: memorial, levantamento
  preliminar e relatorio preliminar.
- Exportacao e reimportacao JSON preservando dados de entrada.
- Exemplo residencial carregado sem gerar resultados automaticamente.
- Confirmacao/cancelamento antes de substituir dados existentes pelo exemplo.
- Resumo compacto com contagens reais de ambientes e TUE/cargas especificas.
- Estados `Nao gerados`, `Atualizados` e `Desatualizados`.
- Bloqueio de graficos, CSV, memorial, materiais e relatorio antigos quando as
  entradas mudam apos a ultima geracao.

## Fluxo de erros

Os testes automatizados cobrem:

- ambiente sem nome, area invalida e perimetro invalido;
- carga sem nome, potencia invalida, quantidade invalida e tensao invalida;
- tentativa de gerar resultados sem ambientes;
- JSON malformado;
- JSON sem `schema_version`;
- preservacao do `session_state` apos falha de importacao;
- ausencia de sucesso quando a operacao falha.

## JSON

O JSON continua sendo apenas persistencia local de dados de entrada. Os testes
garantem que importacao invalida e tudo-ou-nada: se o arquivo falhar, o estado
anterior permanece. Campos derivados, resultados calculados, relatorios,
mensagens temporarias e estados de edicao nao devem ser exportados.

## CSV

Os CSVs continuam sendo saidas tabulares dos resultados ja calculados. A fase
protege a existencia dos botoes e a geracao das tabelas ja cobertas por testes
unitarios. Nao existe importacao CSV.

## Graficos

Os graficos continuam consumindo `StreamlitFlowResult`; eles nao calculam regras
de engenharia. A suite confere que os graficos aparecem apos resultados e que
os dados dos helpers permanecem coerentes com o fluxo.

## Session state

Os testes de regressao verificam:

- apenas um modo de edicao ativo por vez;
- cancelamento e salvamento limpam estado de edicao;
- carregamento confirmado do exemplo limpa edicao pendente;
- importacao JSON limpa confirmacao pendente do exemplo;
- formulario de carga permanece utilizavel apos remocao e rerun;
- contadores derivam da lista real de cargas.
- resultado salvo usa assinatura deterministica da entrada;
- mudancas em projeto, tensao, criterios, ambientes ou TUE deixam o resultado
  como desatualizado;
- cancelamento de edicao e erro de validacao nao alteram a assinatura gerada.

## Smoke test manual curto

1. Rodar `uv run streamlit run streamlit_app.py`.
2. Abrir `http://127.0.0.1:8501`.
3. Criar dois ambientes.
4. Adicionar tres TUEs pelo fluxo unico de carga.
5. Editar uma TUE.
6. Cancelar outra edicao.
7. Remover uma TUE.
8. Gerar resultados.
9. Conferir graficos.
10. Conferir botoes CSV.
11. Exportar JSON.
12. Importar JSON.
13. Carregar exemplo residencial.
14. Cancelar substituicao.
15. Confirmar substituicao.
16. Provocar um erro de validacao.
17. Confirmar que o erro fica visivel.
18. Conferir que o levantamento nao usa mais o titulo `Lista de Materiais
    Inicial`.
19. Conferir que `Nao calculada nesta fase mm2` nao aparece.
20. Conferir que `ECOP-*` fica no apendice de rastreabilidade.
21. Encerrar o servidor com `Ctrl+C`.
22. Confirmar que a porta 8501 ficou livre.

## Como rodar testes focados

```powershell
uv run pytest tests/unit/presentation/ -q
```

## Como rodar suite completa

```powershell
uv run pytest
```

## Cobertura informativa

```powershell
uv run pytest --cov=src/eletrocopilot --cov-report=term-missing
```

A cobertura nao substitui revisao tecnica. Linhas sem cobertura devem ser
avaliadas pelo risco real: validacao, JSON, CSV, graficos, `session_state` e
orquestracao de interface sao mais importantes que texto estatico.

## Limitacoes

Esta fase nao implementa nova interface, painel de QA, Playwright, axe-core,
PDF, IA, banco, login, deploy, disjuntores, queda de tensao, DR, DPS,
eletrodutos, diagrama unifilar, planta eletrica ou cabos finais.
