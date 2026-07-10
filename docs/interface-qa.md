# Checklist de QA da interface Streamlit

Este checklist orienta a revisão visual/manual da interface MVP do
EletroCopilot. Ele não substitui testes automatizados nem validação técnica do
projeto elétrico.

## Preparação

- Confirmar que a branch correta está ativa.
- Rodar `uv run streamlit run streamlit_app.py`.
- Abrir `http://127.0.0.1:8501` no mesmo computador.
- Confirmar que a tela inicial abre sem erro.
- Confirmar que o endereço local não é tratado como deploy online.
- Confirmar que a toolbar nativa do Streamlit não apresenta o deploy online como
  fluxo principal do MVP.

## Cadastro básico

- Preencher nome do projeto.
- Informar tensão padrão válida.
- Confirmar que os critérios de condutores ficam em seção expansível.
- Confirmar que os critérios dizem que são apenas para rastreabilidade.

## Ambientes

- Tentar gerar resultados sem ambiente cadastrado.
- Confirmar que a interface orienta adicionar ao menos um ambiente.
- Cadastrar ambiente com nome, tipo, área e perímetro válidos.
- Confirmar que o ambiente aparece na tabela.
- Confirmar que labels aparecem como `Sala`, `Área`, `Perímetro` e não como
  identificadores de código.

## Cargas específicas

- Marcar a opção de adicionar TUE/carga específica.
- Preencher nome, tipo, potência, quantidade e tensão.
- Confirmar que `Equipamento específico`, `Potência` e `Tensão` aparecem com
  linguagem legível.
- Confirmar que tensão pode ser omitida quando a opção correspondente for
  desmarcada.

## Entradas inválidas

- Testar nome de projeto vazio.
- Testar nome de ambiente vazio.
- Testar potência inválida quando possível.
- Testar quantidade inválida quando possível.
- Confirmar que a interface mostra erro amigável.
- Confirmar que nenhum traceback cru aparece para o usuário.

## Resultados

- Clicar em `Gerar resultados do projeto`.
- Conferir cards de potência prevista, circuitos sugeridos e condutores
  pendentes.
- Conferir abas de `Previsão`, `Circuitos`, `Condutores`, `Memorial`,
  `Materiais` e `Relatório`.
- Confirmar que `Não declarada` aparece quando não houver TUE/carga específica.
- Confirmar que condutores aparecem como pendentes, com explicação técnica do
  bloqueio.

## Limitações visíveis

- Confirmar aviso de que o sistema é um copiloto técnico.
- Confirmar aviso de que não substitui validação profissional.
- Confirmar aviso de que a NBR 5410 completa não está implementada.
- Confirmar que cabos finais não são selecionados.
- Confirmar que disjuntores e queda de tensão não estão implementados.
- Confirmar que não há PDF, IA, banco, login, deploy online, DR, DPS,
  eletrodutos, diagrama unifilar ou planta elétrica.

## Encerramento

- Interromper o servidor local se ele foi iniciado apenas para QA.
- Revisar o diff antes de aceitar alterações de texto.
- Não aceitar alterações visuais que removam avisos de responsabilidade ou
  limitações do MVP.
