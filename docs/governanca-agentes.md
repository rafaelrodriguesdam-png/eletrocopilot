# Governanca de agentes

## Objetivo

Esta pagina formaliza como agentes de IA podem apoiar o desenvolvimento do
EletroCopilot sem assumir decisao de engenharia, integracao Git ou aprovacao do
proprio trabalho.

## Fontes de instrucao

- `AGENTS.md`: fonte principal para Codex e agentes compativeis.
- `CLAUDE.md`: adaptador curto que aponta para `AGENTS.md`.
- `openspec/`: piloto leve para especificar mudancas futuras.
- `.agent/loops/`: loops supervisionados de implementacao, revisao, seguranca e
  feedback beta.

## Regras principais

- IA nao faz calculo de engenharia.
- O motor deterministico continua em Python.
- O agente nao altera `main` diretamente.
- O agente nao executa `git add`, commit, merge, rebase, checkout, push ou
  deploy sem autorizacao humana explicita.
- O agente deve usar o diff real como evidencia.
- O agente nao aprova sozinho o proprio trabalho.

## Invariantes arquiteturais

- Dominio nao importa Streamlit.
- Apresentacao nao implementa regra eletrica.
- JSON salva somente dados de entrada.
- CSV, graficos e renderizadores consomem resultados prontos.
- Campos de entrada que afetam resultados entram na assinatura deterministica.
- Condutores seguem bloqueados sem dados oficiais suficientes.

## OpenSpec em piloto

O OpenSpec nao foi instalado e nao reestruturou o projeto. A pasta `openspec/`
serve como piloto documental para mudancas futuras. As fases anteriores à Fase 21 não foram migradas.

## Loop Engineering supervisionado

Loops podem ajudar a manter ritmo e checklist, mas devem parar diante de:

- escopo ampliado;
- bloqueio tecnico;
- risco de seguranca;
- mudanca arquitetural nao prevista;
- necessidade de decisao humana.

## Auditorias separadas

Auditorias devem ser separadas da implementacao. A auditoria AppSec futura sera
somente leitura, sem ataque remoto, sem varredura de rede e sem correcao
automatica.
