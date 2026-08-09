# Roteiro de Demonstração

## Objetivo da apresentação

Demonstrar o MVP do EletroCopilot como copiloto técnico para projetos elétricos
residenciais, destacando que os cálculos são determinísticos e que o sistema não
substitui validação profissional.

## Roteiro de 3 a 5 minutos

### 1. Problema

Projetos elétricos residenciais exigem organização de ambientes, cargas,
circuitos, correntes e documentação técnica. Mesmo em projetos pequenos, é fácil
perder rastreabilidade entre dados de entrada, resultados e justificativas.

### 2. Ideia do EletroCopilot

O EletroCopilot é um assistente para apoiar técnicos e engenheiros na
organização de projetos residenciais. Ele não substitui o profissional e não
declara conformidade completa com a NBR 5410.

### 3. IA versus motor determinístico

A filosofia do projeto separa responsabilidades:

- a IA, futuramente, poderá interpretar linguagem natural e explicar resultados;
- os cálculos de engenharia são feitos por algoritmos determinísticos em Python;
- o Calculation Ledger registra entradas, regras internas, fórmulas e
  resultados.

Nesta versão, não há IA implementada.

### 4. Demonstração da interface

1. Abrir a interface Streamlit local.
2. Abrir `Exemplos e demonstração`.
3. Clicar em `Carregar exemplo residencial`.
4. Mostrar que a interface preenche projeto, sistema de alimentação, ambientes e cargas específicas.
5. Clicar em `Gerar resultados do projeto`.
6. Navegar pelas abas:
   - previsão;
   - circuitos;
   - condutores;
   - memorial;
   - materiais;
   - relatório.

Antes de navegar pelas abas, mostre o `Resumo do projeto`: apos carregar o
exemplo ele deve indicar `Nao gerados`; depois de clicar em
`Gerar resultados do projeto`, deve indicar `Atualizados`. Se algum dado for
alterado depois da geracao, explique que o estado muda para `Desatualizados` e
que as saidas antigas ficam ocultas ate nova geracao.

Antes de gerar, destaque o cartão `Sistema de alimentação`: no exemplo
acadêmico ele mostra F1/F2, neutro disponível, 127 V fase-neutro e 220 V
fase-fase. Explique que são dados fictícios declarados para demonstração,
não uma seleção automática de fornecimento.

### 5. Resultados gerados

Durante a apresentação, destacar:

- previsão de carga por ambiente;
- cargas específicas declaradas;
- divisão lógica inicial de circuitos;
- corrente por circuito;
- condutores pendentes por ausência de dados oficiais/licenciados;
- memorial descritivo e de cálculo preliminar;
- levantamento preliminar de pontos, cargas e circuitos;
- relatório preliminar do projeto elétrico.

### 6. Limitações atuais

Deixar claro que o MVP ainda não implementa:

- PDF;
- IA;
- banco de dados;
- login ou deploy online;
- disjuntores;
- queda de tensão;
- DR, DPS ou eletrodutos;
- diagrama unifilar ou planta elétrica;
- seleção final de cabos.

### 7. Próximos passos

Os próximos passos técnicos devem ser tratados em fases separadas, com revisão
cuidadosa:

- empacotamento local e material de entrega acadêmica;
- parametrização oficial/licenciada para condutores;
- disjuntores;
- queda de tensão;
- PDF;
- integração futura de IA apenas para interpretação e explicação, nunca para
  cálculo de engenharia.

## Checklist da demonstração

Para o ensaio final, use `docs/checklist-ensaio-final.md` como checklist
operacional. Esta seção continua como resumo do fluxo da fala.

Antes de apresentar:

- confirmar que a branch correta está aberta;
- rodar `uv run pytest`;
- abrir a interface com `uv run streamlit run streamlit_app.py`;
- confirmar que `http://127.0.0.1:8501` abre no navegador;
- deixar a página inicial carregada.

Durante a apresentação:

- abrir `Exemplos e demonstração`;
- clicar em `Carregar exemplo residencial`;
- conferir ambientes carregados;
- conferir que há TUE/cargas específicas;
- clicar em `Gerar resultados do projeto`;
- mostrar a aba `Previsão`;
- mostrar a aba `Circuitos`;
- mostrar a aba `Condutores`;
- explicar o bloqueio por ausência de dados oficiais/licenciados;
- mostrar `Memorial`;
- mostrar `Materiais`;
- mostrar `Relatório`;
- explicar que `Materiais` agora é um levantamento preliminar, não lista final
  de compra;
- mostrar que o relatório concentra referências `ECOP-*` no apêndice;
- reforçar as limitações do MVP.

Depois da apresentação:

- encerrar o servidor Streamlit;
- não versionar caches, `site/` ou artefatos locais;
- registrar feedback do professor/colegas como futuras tarefas.
