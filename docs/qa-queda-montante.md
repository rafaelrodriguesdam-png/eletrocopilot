# QA da entrada de queda a montante — PR #94

Registro pré-integração de 12/12/2026. Candidata funcional testada:
`2a34640dbdfc14e37b189329d294692674b1d647`, branch
`feat/queda-montante-entrada`, [PR #94](https://github.com/rafaelrodriguesdam-png/eletrocopilot/pull/94).
Base conferida: `a64b2f75d9e097e7fd674746d1f40a0d150d5ae3`.
Na revisão, a PR estava em rascunho, sem merge, e a main permanecia intacta.
Este registro não constitui aceite humano, autorização de merge ou publicação.

## Evidências automatizadas e independentes

- [CI nº 257](https://github.com/rafaelrodriguesdam-png/eletrocopilot/actions/runs/48665605708):
  instalação, importação Streamlit, Black, Ruff, MyPy (279 arquivos), Pytest
  (1978 aprovados em 141,51 s) e MkDocs strict aprovados.
- CI 253: 9 arquivos Black; CI 254: 3 diagnósticos Ruff; CI 255: 17
  diagnósticos MyPy; CI 256: um AppTest com acesso incompatível a
  `filtered_state`. Correções verificadas pela CI 257.
- QA Subfase 06: registro local de 108 testes focados e seis comparações
  adicionais em 1F+N e 2F (zero, decimal de alta precisão e valor igual à
  tensão de referência). Avaliação técnica, cinco CSVs, memorial, lista de
  materiais e conteúdo/renderização do PDF por trecho preservados; UUID e
  horário do ledger variam normalmente. Evidência histórica, não reexecução.
- QA independente (Muse): 12 cenários em Chromium/Playwright, 1280×900 e
  390×844 emulado; 59 verificações positivas e oito verificações iniciais
  malsucedidas atribuídas a seletores/textos dos scripts, com confirmação
  posterior por nova execução ou captura, conforme relatório. Suíte local
  informada: 1954 aprovados, 24 ignorados, sem falhas; não equivale a 1978
  aprovados localmente. CSV de trecho antes/depois idêntico byte a byte.
- QA em aparelho físico (Muse, Sauce Labs): 19/19 verificações no Galaxy A23
  5G, Android 13 informado pelo fornecedor, Chrome 159, largura CSS 384 px.
  Cadastro, edição, troca de fase, confirmação, remoção, JSON 1.7 e
  responsividade verificados. Clique por elemento não marcava a caixa;
  toque por coordenada marcou nas três ocorrências, sem forçar estado JS.
  O status passed do job é informado no relatório; a consulta ao job no
  JSON de evidência retornou HTTP 404. Não houve confirmação independente
  no painel do fornecedor; logs, resultados e capturas sustentam o fluxo.

## Matriz de critérios de aceite

Os resultados abaixo registram evidências, não certificação profissional.
Os nomes de testes são das suítes `test_upstream_voltage_drop.py`,
`test_upstream_editor.py`, `test_upstream_voltage_drop_json.py` e
`test_upstream_view.py`, sob `tests/unit/engineering` e
`tests/unit/presentation`.

| Critério | Evidência principal | Situação |
| --- | --- | --- |
| M01 — ausência e zero | `test_zero_is_distinct_from_absence_and_no_drop_calculation_is_called`, `test_round_trip_exact_and_schema`; QA independente de zero e ausência | Evidenciado |
| M02 — números inválidos | `test_invalid_drop_is_rejected`, `test_invalid_edit_preserves_saved_entry`; negativo, NaN, infinito e texto rejeitados no navegador | Evidenciado |
| M03 — unidade e base | `test_missing_plan_and_unsupported_connection_are_rejected`, `test_context_must_match_reference_fields_not_only_digest`; QA 1F+N e 2F | Evidenciado |
| M04 — coerência | `test_raw_value_at_or_above_reference_is_retained_for_review`; 200 V em contexto de 127 V preservado em revisão no QA independente | Evidenciado |
| M05 — proveniência | `test_required_provenance_fields`, `test_confirmation_requires_current_context`; data inválida, ausência de fonte e confirmação rejeitadas | Evidenciado |
| M06 — atualidade | `test_phase_and_neutral_changes_invalidate_even_when_voltage_is_equal`, `test_supply_voltage_change_requires_review_despite_valid_old_plan`, `test_changed_composition_and_orphan_preservation`; troca F1→F2 no aparelho | Evidenciado |
| M07 — identidade | `test_duplicate_entries_and_immutability`, `test_stale_context_and_orphan_survive_import_without_reassociation`, `test_switching_circuits_drops_unsubmitted_draft`; órfãos no navegador | Evidenciado |
| M08 — assinatura | `test_all_persisted_fields_change_freshness_without_changing_calculations`; assinatura de contexto não autentica JSON | Evidenciado |
| M09 — compatibilidade | `test_legacy_import_does_not_invent_or_accept_upstream`, `test_invalid_or_derived_values_rejected`, `test_duplicate_and_collection_limit_are_rejected`; round-trip 1.7 e importação 1.0/1.4 no navegador | Evidenciado |
| M10 — integridade | Seis regressões Subfase 06 e CSV de trecho idêntico no QA independente | Evidenciado |
| M11 — relatórios | Cinco CSVs, memorial, lista e conteúdo/renderização PDF preservados nos cenários Subfase 06; downloads no QA independente | Evidenciado |
| M12 — uso real | Três AppTests, teclado e QA Chromium, 19 verificações em aparelho físico; limites abaixo | Evidenciado com ressalvas |

## Limitações e pendências não encerradas por inferência

- Apenas um aparelho físico e navegador móvel; nenhum leitor de tela.
  Teclado no desktop: 29 Tabs até o painel, sem auditoria completa de
  acessibilidade. Cabeçalho da tabela truncado em tela estreita.
- Importação no aparelho físico via DataTransfer, não pelo seletor nativo
  Android; exportação conferida pelo conteúdo capturado na página, não pela
  pasta de downloads. Não confundir round-trip com teste do seletor nativo.
- Limites 503 registros/1 MiB, duplicatas, assinatura adulterada e versões
  1.1/1.2/1.3/1.5/1.6 não foram exercitados individualmente na interface
  independente; há evidência automatizada, não aceite manual desses casos.
- A execução física aprovada durou 13,6 min, acima do maxDuration configurado
  de 600 s. Relatório informa dez sessões, 35/60 min consumidos, custo zero.
- Mensagem genérica de validação, necessidade de regenerar resultados para
  visualizar a declaração, cabeçalho truncado, nome lateral truncado e
  caminho de foco longo: propostas futuras de usabilidade, não alterações
  desta entrega. Manter precisão integral de CSV/PDF e a invalidação atual.
- Aviso de descontinuação de Node.js 20 nas actions: manutenção separada.
- Não há avaliação de conformidade normativa completa nem validação da
  informação elétrica externa. Não há cálculo acumulado, alimentadores,
  trifásico, seleção final de cabos ou proteção nesta entrega.

## Segurança e guarda de evidências

Conforme relato de encerramento e confirmação humana na conversa, túnel,
servidor e sessões encerrados, permissão de aparelhos públicos desativada,
access key regenerada e trial sem cartão ou assinatura. Não registrar
credenciais, identificadores de conta, dados pessoais ou capturas brutas no
repositório. A verificação do encerramento é relatada, não acesso ao painel.

Os pacotes de evidência ficam sob custódia do responsável fora do repositório.
SHA-256 dos arquivos recebidos, com CRC do ZIP conferido:

| Pacote | SHA-256 |
| --- | --- |
| EletroCopilot_QA_Subfase_06.zip | `3c06792ddd092969fc810b3362031d82d1197b70da97f60562f42712a6bed481` |
| Evidências da validação — PR #94 (1).zip | `54e57b5e664a457955fb2cb8ea5fef5fa345a6c77e0e8dd309d8a47a445f9a29` |
| Evidências M12.zip | `5826be7d73321453a4570f252d3e097c8496eb0759296f8caaf1619617030599` |

## Portão de integração

A documentação deve passar novamente pela CI após a atualização. Revisão
humana do escopo, diff, matriz, testes e ressalvas é obrigatória. A PR deve
permanecer em rascunho até autorização específica para alterar seu estado e
integrar. A publicação e a verificação pós-integração são operações distintas.

Referência: [contrato da entrada a montante](contrato-entrada-queda-montante.md)
e [contrato JSON 1.7](json-schema-projeto-1.7.md).
