# Fase 12.7 - Dados de Demonstração e Roteiro de Apresentação

## Objetivo

Facilitar a apresentação do MVP do EletroCopilot com um cenário residencial
pronto, sem criar novas regras de engenharia e sem alterar o motor
determinístico.

## Implementação

Foi criado um cenário de demonstração em
`src/eletrocopilot/presentation/streamlit/demo.py`.

O cenário contém:

- projeto residencial acadêmico;
- tensão padrão de entrada;
- ambientes de exemplo: sala, quarto, cozinha, banheiro e lavanderia;
- cargas específicas declaradas pelo usuário, incluindo forno elétrico,
  chuveiro elétrico e máquina de lavar;
- critérios de condutores usados apenas para rastreabilidade;
- bloqueio de condutores pela política padrão sem dados oficiais/licenciados.

Os valores de potência das cargas específicas são dados de entrada do exemplo.
Eles não representam tabela normativa nova e não alteram a política da NBR 5410.

## Interface

A interface Streamlit recebeu a seção `Demonstração rápida` com o botão:

`Carregar exemplo residencial`

Ao clicar, a interface preenche:

- nome do projeto;
- tensão padrão;
- ambientes;
- cargas específicas;
- critérios de condutores.

Depois disso, o usuário ainda deve clicar em `Gerar resultados do projeto`.
Essa decisão mantém a demonstração clara e evita executar fluxo de cálculo sem
ação explícita.

## Arquitetura

Os dados de demonstração são construídos como `StreamlitProjectInput`.
Assim, o exemplo passa pelas mesmas validações, DTOs, casos de uso e motores já
existentes.

A camada Streamlit apenas carrega dados no `session_state`. Ela não calcula
iluminação, TUG, TUE, circuitos, correntes ou condutores diretamente.

## Limitações

Esta fase não implementa:

- PDF;
- IA;
- banco de dados;
- login, autenticação, SaaS ou deploy online;
- disjuntores;
- queda de tensão;
- DR, DPS ou eletrodutos;
- diagrama unifilar ou planta elétrica;
- seleção final de cabos;
- novas regras normativas.

## Testes

Foram adicionados testes para garantir que:

- os dados de demonstração são válidos;
- o exemplo contém os ambientes esperados;
- o exemplo contém TUE/cargas específicas;
- o exemplo passa pelo DTO e pelo fluxo determinístico existente;
- os condutores continuam bloqueados sem dados oficiais/licenciados;
- a interface expõe o botão de carregamento do exemplo;
- não foram adicionadas dependências de PDF, IA, banco, login, deploy,
  disjuntores ou queda de tensão.

## Próximos passos

A próxima fase recomendada é uma revisão de empacotamento local e preparação
para entrega acadêmica: instruções de instalação, execução, screenshots e
roteiro final de demonstração, ainda sem deploy online.
