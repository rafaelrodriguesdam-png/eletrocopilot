# Fase 24C-5 - apresentação e regressões finais da corrente conforme ligação

## Objetivo

Concluir a Fase 24C integrando à apresentação Streamlit o resultado reproduzível de corrente conforme o plano de ligações, preservando explicitamente o caminho histórico já consumido por memorial, materiais, gráficos e exportações.

A fase não altera a matemática validada nas Fases 24C-1 a 24C-4.

## Decisão de compatibilidade

`StreamlitFlowResult.correntes_circuitos` continua representando o resultado histórico do fluxo existente.

A Fase 24C-5 não troca esse campo por um novo tipo e não migra silenciosamente os consumidores já existentes.

A apresentação passa a diferenciar:

- **Corrente de referência do fluxo histórico**;
- **Corrente conforme ligação declarada**.

## Orquestração Streamlit

Foi adicionada ao `presentation/streamlit/flow.py` a função `calculate_streamlit_connection_plan_currents`.

Ela reconstrói o mesmo `CalculationFingerprint` usado pelo fluxo Streamlit e delega integralmente para `calcular_correntes_plano_ligacoes_reproduziveis`, sem alterar `execute_streamlit_mvp_flow` nem substituir `correntes_circuitos`.

## Apresentação

Sem plano, o fluxo histórico continua disponível e a interface solicita ao menos uma ligação manual.

Com plano parcial atualizado, apenas circuitos associados recebem corrente conforme ligação e os pendentes permanecem explícitos.

Com plano completo atualizado, todos os circuitos associados são apresentados pela tabela conforme ligação.

Plano obsoleto continua bloqueado pelo mecanismo de freshness existente.

Corrente trifásica permanece explicitamente bloqueada e é apresentada como indisponível, sem fallback para o valor histórico e sem introdução de `sqrt(3)`.

## Rastreabilidade

A interface apresenta:

- digest do `CalculationFingerprint`;
- digest do plano de ligações;
- `state_digest`.

Nenhum hash ou schema adicional foi criado. Esses identificadores registram entradas e escolha manual, mas não certificam conformidade normativa.

## Política de UX

A apresentação preserva a política existente de mensagens. Não foi introduzido `st.success` direto em `app.py`.

Um teste antigo que afirmava que a corrente ainda não era recalculada pelas ligações foi atualizado, pois esse contrato tornou-se tecnicamente obsoleto nesta fase.

## Validação

Os testes focados finais de apresentação e orquestração da Fase 24C-5 resultaram em `16 passed`.

O gate global final resultou em:

- Black: `199 files would be left unchanged`;
- Ruff: sem erros;
- MyPy: `198 source files` sem erros;
- Pytest: `1202 passed`;
- smoke import de `streamlit_app`: sucesso;
- MkDocs strict: sucesso;
- `git diff --check`: sem erros.

## Estado final da Fase 24C

Com a Fase 24C-5:

- 1F+N continua suportado no caminho explícito;
- 2F sem neutro continua suportado;
- corrente conforme plano está integrada ao estado reproduzível;
- a apresentação separa o resultado histórico do resultado conforme ligação;
- planos parciais permanecem explícitos;
- planos obsoletos permanecem bloqueados;
- corrente 3F continua fora do escopo;
- não existe balanceamento automático;
- não existe dimensionamento de proteção nesta fase.

A Fase 24C permanece limitada ao escopo declarado e não representa conformidade completa com a ABNT NBR 5410.

## Fora do escopo

A Fase 24C-5 não implementa corrente trifásica, escolha automática de fases, balanceamento, polos ou dimensionamento de proteção, queda de tensão, dimensionamento final de condutores, alterações de JSON ou persistência, novo schema de proveniência, novas regras normativas ou substituição do motor histórico.

## Próximo passo

A próxima evolução planejada é a Fase 24D, dedicada ao balanceamento manual de fases.
