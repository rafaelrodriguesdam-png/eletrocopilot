# Fase 24A-2A — Integração dos contratos internos

## Objetivo

Fazer o sistema de alimentação criado na Fase 24A-1 atravessar as fronteiras
internas do EletroCopilot sem alterar o JSON público ou a interface visual.

## Integrações

A subfase conecta `SistemaAlimentacao` a:

- DTO de aplicação;
- caso de uso de criação do projeto residencial;
- entrada pura do fluxo Streamlit;
- validação interna da apresentação;
- assinatura de frescor dos resultados;
- extração de entradas técnicas;
- fingerprint do cálculo residencial.

## Determinismo

As fases disponíveis são normalizadas em ordem canônica no DTO, no domínio e na
assinatura da interface. Inverter a ordem de fases equivalentes não deixa os
resultados desatualizados e não cria fingerprint diferente.

O sistema de alimentação só entra no payload técnico do fingerprint quando foi
declarado. Projetos antigos sem esse dado preservam o payload e os fingerprints
anteriores.

## Compatibilidade

Nesta subfase:

- `tensao_padrao_v` continua obrigatória no fluxo visual atual;
- `sistema_alimentacao` é opcional;
- cálculos continuam usando a resolução de tensão já existente;
- o schema e o exportador JSON continuam em `1.0`;
- arquivos e migração para JSON `1.1` ficam para a Fase 24A-2B.

Essa separação impede misturar a evolução interna com uma mudança de contrato
público.

## Fora do escopo

A Fase 24A-2A não implementa:

- campos visuais;
- ligação de circuito;
- seleção ou balanceamento de fases;
- corrente conforme ligação;
- nova regra normativa;
- condutores, proteções ou queda de tensão.

## Próxima etapa

A Fase 24A-2B criará o JSON `1.1`, manterá o schema histórico `1.0` e adicionará
uma migração dirigida de `1.0` para `1.1` sem inferir fases, neutro ou tensões
não declaradas.
