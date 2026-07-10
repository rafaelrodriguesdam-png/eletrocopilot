# Fase 12.6 - Revisão visual e QA da interface Streamlit

## Objetivo

Melhorar a usabilidade, a linguagem visual e a apresentação da interface
Streamlit MVP, sem criar novas regras de engenharia e sem alterar o motor de
cálculo.

Esta fase não implementa PDF, IA, banco de dados, login, autenticação, SaaS,
disjuntores, queda de tensão, DR, DPS, eletrodutos, diagrama unifilar, planta
elétrica, seleção final de cabos, novas regras normativas ou deploy online.

## Decisões de UX

A interface foi ajustada para usar linguagem mais próxima do usuário técnico:

- o botão principal passou de uma expressão interna para `Gerar resultados do projeto`;
- textos de aviso e instrução receberam acentos e linguagem mais direta;
- a tela orienta o usuário a clicar em `Adicionar ambiente` antes de gerar resultados;
- critérios de condutores foram movidos para uma seção expansível;
- condutores passaram a aparecer como `pendentes`, com explicação técnica do bloqueio;
- labels de enums passaram a ser exibidos como texto humano, por exemplo `Sala`,
  `Cobre`, `PVC`, `Eletroduto embutido`, `Interna` e `Não declarada`.
- a toolbar nativa do Streamlit foi configurada em modo mínimo para não sugerir
  deploy online como parte do MVP.

## Separação arquitetural

Os helpers de apresentação ficam em `presentation/streamlit/flow.py` para serem
testados sem execução visual do Streamlit. A camada visual em `app.py` apenas
coleta entradas, chama validações, chama o fluxo existente e apresenta resultados.

Nenhum cálculo normativo foi duplicado na interface.

A configuração visual do Streamlit fica em `.streamlit/config.toml`.

## Checklist de QA manual

O checklist detalhado está em `interface-qa.md` e cobre:

- abertura local da interface;
- cadastro de projeto válido;
- cadastro de ambiente válido;
- tentativa de gerar resultados sem ambiente;
- cadastro de TUE/carga específica;
- entradas inválidas;
- execução do fluxo completo;
- conferência dos cards e abas de resultados;
- conferência dos avisos e limitações;
- legibilidade para alguém sem conhecimento de programação.

## Como executar localmente

Use:

```bash
uv run streamlit run streamlit_app.py
```

O endereço `http://127.0.0.1:8501` funciona apenas no próprio computador onde a
interface está rodando.

Para acessar de outro dispositivo, é necessário que os dispositivos estejam na
mesma rede, que seja usado o IP local da máquina que executa o Streamlit e que o
firewall permita o acesso. Esta fase não implementa deploy online.

## Testes

Foram adicionados ou ajustados testes para:

- labels amigáveis de enums;
- formatação amigável de mensagens de validação;
- formatação amigável de motivos técnicos;
- configuração mínima da toolbar nativa do Streamlit;
- manutenção do fluxo válido;
- garantia de que a camada Streamlit não duplica fórmulas normativas;
- garantia de que PDF, IA, banco, login, disjuntores e queda de tensão continuam
  ausentes da camada Streamlit.

## Limitações mantidas

- Sem PDF.
- Sem IA.
- Sem banco de dados.
- Sem login ou autenticação.
- Sem deploy online.
- Sem disjuntores.
- Sem queda de tensão.
- Sem DR, DPS ou eletrodutos.
- Sem diagrama unifilar ou planta elétrica.
- Sem seleção final de cabos.

## Próxima etapa recomendada

A próxima etapa recomendada é uma fase curta de estabilização da interface ou
preparação de persistência futura. PDF, IA, banco, proteção, queda de tensão,
deploy e seleção final de cabos devem continuar separados até aprovação
explícita.

## Revisão corretiva posterior

A Fase 12.6.1 corrige bugs encontrados em teste manual: validações que ainda
permitiam cadastro inválido, fluxo de TUE dentro de formulário, múltiplas cargas
específicas e formatação visual de números e relatórios.
