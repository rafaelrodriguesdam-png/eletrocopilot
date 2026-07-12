# Apresentação Acadêmica Local

Este guia ajuda a apresentar o EletroCopilot em sala, banca ou reunião de grupo.

## Objetivo do projeto

O EletroCopilot é um assistente para apoiar a organização de projetos elétricos
residenciais. Ele ajuda a cadastrar ambientes e cargas, executar cálculos
determinísticos já implementados e gerar resultados rastreáveis.

O sistema não substitui o técnico ou engenheiro responsável.

## Problema que o projeto resolve

Projetos elétricos residenciais envolvem muitas informações:

- ambientes;
- áreas e perímetros;
- cargas;
- pontos de iluminação;
- tomadas de uso geral;
- cargas específicas;
- circuitos;
- correntes;
- critérios de documentação.

Sem organização, fica difícil explicar de onde veio cada resultado. O
EletroCopilot organiza esse fluxo e registra rastreabilidade.

## IA versus motor determinístico

A filosofia do projeto é separar responsabilidades:

- IA, futuramente, poderá interpretar texto e explicar resultados.
- Matemática de engenharia fica em algoritmos determinísticos em Python.
- O Calculation Ledger registra entradas, fórmulas, regras internas e resultados.

No MVP atual não há IA implementada.

## O que já funciona

O MVP atual possui:

- interface Streamlit local;
- botão `Carregar exemplo residencial`;
- cadastro de projeto;
- cadastro de ambientes;
- cadastro de TUE/cargas específicas;
- previsão de iluminação;
- previsão de TUG;
- soma de cargas específicas;
- divisão lógica inicial de circuitos;
- corrente por circuito;
- condutores bloqueados sem dados oficiais/licenciados;
- memorial de cálculo inicial;
- lista de materiais preliminar;
- relatório consolidado em Markdown.

## O que ainda não funciona

O MVP ainda não implementa:

- PDF;
- IA;
- banco de dados;
- login;
- deploy online;
- dimensionamento de disjuntores;
- queda de tensão;
- DR, DPS ou eletrodutos;
- diagrama unifilar;
- planta elétrica;
- seleção final de cabos.

## Checklist final de apresentação

Para ensaio detalhado antes da apresentação, use também
`docs/checklist-ensaio-final.md`.

Antes de apresentar:

1. Abra o PowerShell.
2. Entre na pasta do projeto:

   ```powershell
   cd "C:\Users\Rafael\Desktop\Projeto integrador"
   ```

3. Rode os testes:

   ```powershell
   uv run pytest
   ```

4. Inicie a interface:

   ```powershell
   uv run streamlit run streamlit_app.py
   ```

5. Abra:

   ```text
   http://127.0.0.1:8501
   ```

Durante a apresentação:

1. Mostre o aviso de responsabilidade do sistema.
2. Abra `Exemplos e demonstração`.
3. Clique em `Carregar exemplo residencial`.
4. Mostre que ambientes e cargas foram carregados.
5. Clique em `Gerar resultados do projeto`.
6. Mostre a aba `Previsão`.
7. Mostre a aba `Circuitos`.
8. Mostre a aba `Condutores`.
9. Explique que condutores estão pendentes por falta de dados
   oficiais/licenciados parametrizados.
10. Mostre `Memorial`.
11. Mostre `Materiais`.
12. Mostre `Relatório`.

Depois de apresentar:

1. Volte ao terminal.
2. Pressione `Ctrl+C` para parar o Streamlit.
3. Anote dúvidas e sugestões para fases futuras.

## Frase curta para abrir a apresentação

O EletroCopilot é um copiloto técnico para projetos elétricos residenciais. Ele
não substitui o profissional, mas organiza dados, executa cálculos
determinísticos e gera resultados rastreáveis para apoiar a tomada de decisão.

## Frase curta para fechar a apresentação

O MVP demonstra a arquitetura e o fluxo principal. As próximas fases devem
aprofundar dados oficiais de condutores, disjuntores, queda de tensão, PDF e
possível IA explicativa, sempre mantendo cálculos de engenharia fora da IA.
