# Fase 24A-1 — Contrato de domínio do sistema de alimentação

## Objetivo

Criar o modelo estrutural e imutável do sistema de alimentação residencial,
sem escolher a ligação dos circuitos e sem alterar os cálculos existentes.

## Modelo criado

`SistemaAlimentacao` registra:

- fases disponíveis, identificadas como `fase_1`, `fase_2` e `fase_3`;
- disponibilidade de neutro;
- tensão fase-neutro, quando aplicável;
- tensão fase-fase, quando aplicável;
- origem declarada dos dados;
- tipo monofásico, bifásico ou trifásico derivado da quantidade de fases.

O tipo de alimentação não é digitado separadamente. Ele é derivado do conjunto
de fases para impedir estados contraditórios.

## Validações estruturais

O modelo verifica:

- uma a três fases;
- ausência de fases duplicadas;
- ordenacao canonica das fases para serializacao e fingerprints futuros;
- tipos corretos;
- coerência entre neutro e tensão fase-neutro;
- necessidade de ao menos duas fases para tensão fase-fase;
- necessidade de tensão fase-fase quando existem duas ou três fases.

Essas validações protegem a consistência física básica do modelo. Elas não
selecionam padrão de concessionária, não aplicam demanda e não declaram
conformidade normativa.

## Compatibilidade temporária

`Projeto.tensao_padrao_v` permanece durante a transição. Quando um projeto
possui também `sistema_alimentacao`, a tensão padrão antiga precisa estar entre
as tensões declaradas como disponíveis.

A remoção ou substituição definitiva dessa tensão depende das fases 24B e 24C,
que tratarão ligação dos circuitos e corrente conforme a ligação.

## Fora do escopo

Esta subfase não altera:

- interface Streamlit;
- JSON público `1.0`;
- fingerprint;
- relatórios;
- divisão de circuitos;
- corrente calculada;
- ligação fase-neutro ou fase-fase por circuito;
- seleção ou balanceamento de fases;
- condutores, proteções ou queda de tensão.

## Próximas subfases

- **24A-2:** DTO, caso de uso, assinatura, fingerprint e evolução compatível do
  JSON.
- **24A-3:** campos e resumo visual no Streamlit, exemplo acadêmico e documentos.

A mudança visual para acompanhamento do professor será entregue na 24A-3.
