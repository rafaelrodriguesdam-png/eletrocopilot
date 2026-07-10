# Fase 12.5 - Revisao de UX e Validacoes da Interface Streamlit

## Objetivo

Melhorar a experiencia de uso da interface Streamlit MVP e reforcar validacoes
de entrada na camada de apresentacao, sem criar novas regras de engenharia.

Esta fase nao implementa PDF, IA, banco de dados, login, autenticacao, SaaS,
disjuntores, queda de tensao, DR, DPS, eletrodutos, diagrama unifilar, planta
eletrica, selecao final de cabos ou novas regras normativas.

## Decisao arquitetural

As validacoes foram colocadas em `presentation/streamlit/flow.py`, junto da
orquestracao testavel da interface.

Essa escolha mantem a interface visual simples e impede que o arquivo
`app.py` vire uma mistura de UI, validacao e regras de engenharia. O motor
deterministico continua sendo chamado pelas funcoes ja existentes.

## Melhorias de UX

A interface recebeu:

- titulo mais claro;
- descricao do MVP academico;
- aviso de responsabilidade mais explicito;
- instrucoes de preenchimento;
- mensagens de sucesso mais claras;
- aviso sobre condutores bloqueados;
- aviso de que disjuntores, queda de tensao e cabos finais nao existem no MVP;
- area controlada para detalhes tecnicos em caso de erro inesperado.

## Validacoes adicionadas

A camada Streamlit agora valida:

- nome do projeto obrigatorio;
- tensao padrao maior que zero;
- pelo menos um ambiente cadastrado;
- nome de ambiente obrigatorio;
- area maior que zero;
- perimetro maior que zero para previsao de TUG;
- nome de carga obrigatorio;
- potencia aparente maior que zero;
- quantidade maior que zero;
- tensao da carga maior que zero quando informada.

As validacoes retornam itens estruturados com campo e mensagem. A interface
exibe essas mensagens sem mostrar traceback cru ao usuario.

## Limites mantidos

A interface continua sem:

- calculo normativo duplicado;
- PDF;
- IA;
- banco de dados;
- login;
- disjuntores;
- queda de tensao;
- DR;
- DPS;
- eletrodutos;
- diagrama unifilar;
- planta eletrica;
- selecao final de cabos.

## Como executar localmente

Use:

```bash
uv run streamlit run streamlit_app.py
```

Os dados ficam apenas em `st.session_state` durante a sessao local.

## Testes

Foram adicionados ou ajustados testes para:

- projeto invalido;
- ambiente invalido;
- carga invalida;
- tensao invalida;
- fluxo valido;
- erro estruturado de validacao;
- ausencia de formulas normativas duplicadas na camada Streamlit;
- ausencia de dependencias ou chamadas de PDF, IA, banco, login, disjuntores e
  queda de tensao.

## Proxima etapa recomendada

A proxima etapa pode ser uma revisao visual assistida da interface em navegador
ou uma fase de preparacao para persistencia futura. Qualquer PDF, IA, banco,
login, protecao, queda de tensao ou selecao final de cabos deve continuar
bloqueado ate aprovacao explicita.

## Continuidade

A Fase 12.6 executa a revisao visual da interface e adiciona um checklist manual
de QA, preservando as validacoes e a separacao entre interface e motor de
engenharia.
