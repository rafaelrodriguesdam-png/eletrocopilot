"""Streamlit MVP interface for EletroCopilot."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
from typing import cast
from uuid import uuid4

import streamlit as st

from eletrocopilot.domain.entities import SistemaAlimentacao
from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.numeric_safety import (
    MAX_AMBIENT_TEMPERATURE_C,
    MAX_LOAD_QUANTITY,
    MIN_AMBIENT_TEMPERATURE_C,
    DecimalSafetyError,
    coerce_safe_decimal,
    safe_decimal_to_fixed_string,
)
from eletrocopilot.domain.value_objects import ComprimentoM
from eletrocopilot.engineering.balancing import (
    PhaseBalanceSuggestion,
    ResidentialPhaseMetricsReproducibleResult,
    apply_phase_balance_suggestion,
    suggest_reproducible_monophase_balance,
)
from eletrocopilot.engineering.circuits import (
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
)
from eletrocopilot.engineering.circuits.connections import (
    criar_assinatura_composicao_circuito,
)
from eletrocopilot.engineering.currents import (
    ResidentialConnectionPlanCurrentReproducibleResult,
)
from eletrocopilot.engineering.exceptions import (
    EngineeringCalculationError,
    OutletPointReviewRequiredError,
)
from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropDeclaration,
)
from eletrocopilot.infrastructure.reports.formatting import escape_markdown_user_text
from eletrocopilot.infrastructure.reports.memorial_pdf import build_memorial_pdf
from eletrocopilot.presentation.error_handling import (
    PresentationOperation,
    log_unexpected_presentation_error,
    safe_unexpected_error_message,
)
from eletrocopilot.presentation.streamlit.charts import (
    ChartRow,
    build_current_by_circuit_chart_data,
    build_load_type_distribution_chart_data,
    build_power_by_circuit_chart_data,
    build_power_by_environment_chart_data,
)
from eletrocopilot.presentation.streamlit.circuit_connections import (
    StreamlitCircuitConnectionPlanState,
    StreamlitCircuitConnectionSelection,
    StreamlitCircuitConnectionValidationError,
    build_streamlit_circuit_connection_options,
    build_streamlit_circuit_connection_plan,
    determine_streamlit_circuit_connection_plan_state,
    format_streamlit_circuit_connection,
)
from eletrocopilot.presentation.streamlit.csv_export import (
    CIRCUITS_CSV_FILE_NAME,
    CURRENTS_CSV_FILE_NAME,
    LOAD_FORECAST_CSV_FILE_NAME,
    PRELIMINARY_MATERIALS_CSV_FILE_NAME,
    STREAMLIT_CSV_MIME_TYPE,
    export_circuits_csv,
    export_currents_csv,
    export_load_forecast_csv,
    export_preliminary_materials_csv,
)
from eletrocopilot.presentation.streamlit.demo import build_residential_demo_scenario
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitCircuitLengthInput,
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitFlowResult,
    StreamlitInputValidationError,
    StreamlitLoadInput,
    StreamlitProjectInput,
    StreamlitProjectInputSignature,
    StreamlitProjectSummary,
    StreamlitResultState,
    StreamlitSupplySystemInput,
    StreamlitValidationIssue,
    add_streamlit_environment,
    add_streamlit_load,
    build_streamlit_input_signature,
    build_streamlit_post_24c_technical_state,
    build_streamlit_project_summary,
    calculate_streamlit_manual_phase_balance,
    can_display_streamlit_outputs,
    execute_streamlit_mvp_flow,
    format_streamlit_area_m2,
    format_streamlit_current_a,
    format_streamlit_issue,
    format_streamlit_label,
    format_streamlit_length_m,
    format_streamlit_power_va,
    format_streamlit_reason,
    format_streamlit_voltage_v,
    remove_streamlit_environment,
    remove_streamlit_load,
    replace_streamlit_environment,
    replace_streamlit_load,
    summarize_streamlit_loads,
    validate_streamlit_load_input,
    validate_streamlit_project_input,
    validate_streamlit_supply_system_input,
)
from eletrocopilot.presentation.streamlit.governance_presenter import (
    StreamlitGovernanceGateView,
    build_streamlit_governance_table_rows,
)
from eletrocopilot.presentation.streamlit.json_local import (
    MAX_JSON_TEXT_LENGTH,
    STREAMLIT_PROJECT_JSON_FILE_NAME,
    STREAMLIT_PROJECT_JSON_MIME_TYPE,
    export_streamlit_project_to_json,
    import_streamlit_project_bundle_from_json,
    validate_json_uploaded_file_size,
)
from eletrocopilot.presentation.streamlit.navigation import run_navigation
from eletrocopilot.presentation.streamlit.phase_balance_presenter import (
    StreamlitManualPhaseBalanceView,
    StreamlitPhaseBalanceSuggestionView,
    build_streamlit_manual_phase_balance_view,
    build_streamlit_phase_balance_suggestion_view,
)
from eletrocopilot.presentation.streamlit.project_limits import MAX_CIRCUIT_LENGTHS
from eletrocopilot.presentation.streamlit.review_presenter import (
    REVIEW_SEVERITY_FILTER_OPTIONS,
    REVIEW_STATUS_FILTER_OPTIONS,
    StreamlitReviewView,
    build_streamlit_review_table_rows,
    filter_streamlit_review_findings,
    format_review_severity_filter,
    format_review_status_filter,
)
from eletrocopilot.presentation.streamlit.state import editing as editing_state
from eletrocopilot.presentation.streamlit.state import (
    environments as environments_state,
)
from eletrocopilot.presentation.streamlit.state import flash as flash_state
from eletrocopilot.presentation.streamlit.state.json_replacement import (
    CANDIDATE_STATE_KEY,
    JsonReplacementCandidate,
    ReplacementContext,
)
from eletrocopilot.presentation.streamlit.technical_state_presenter import (
    StreamlitPost24CTechnicalStateView,
    build_streamlit_post_24c_technical_state_view,
)
from eletrocopilot.presentation.streamlit.upstream_view import (
    render_upstream_panel,
    reset_upstream_editor,
)
from eletrocopilot.presentation.streamlit.voltage_drop_inputs import (
    StreamlitVoltageDropParametersInput,
)
from eletrocopilot.presentation.streamlit.voltage_drop_view import (
    render_voltage_drop_panel,
)

_SUPPLY_SYSTEM_STATE_KEY = "eletrocopilot_streamlit_supply_system"
_SUPPLY_EDITOR_RESET_PENDING_STATE_KEY = (
    "eletrocopilot_streamlit_supply_editor_reset_pending"
)
_SUPPLY_PHASE_1_EDITOR_STATE_KEY = "eletrocopilot_streamlit_supply_phase_1_editor"
_SUPPLY_PHASE_2_EDITOR_STATE_KEY = "eletrocopilot_streamlit_supply_phase_2_editor"
_SUPPLY_PHASE_3_EDITOR_STATE_KEY = "eletrocopilot_streamlit_supply_phase_3_editor"
_SUPPLY_NEUTRAL_EDITOR_STATE_KEY = "eletrocopilot_streamlit_supply_neutral_editor"
_SUPPLY_PHASE_NEUTRAL_VOLTAGE_EDITOR_STATE_KEY = (
    "eletrocopilot_streamlit_supply_phase_neutral_voltage_editor"
)
_SUPPLY_PHASE_PHASE_VOLTAGE_EDITOR_STATE_KEY = (
    "eletrocopilot_streamlit_supply_phase_phase_voltage_editor"
)
_RESULT_STATE_KEY = "eletrocopilot_streamlit_result"
_RESULT_INPUT_SIGNATURE_STATE_KEY = "eletrocopilot_streamlit_result_input_signature"
_CIRCUIT_CONNECTION_PLAN_STATE_KEY = "eletrocopilot_streamlit_circuit_connection_plan"
_PHASE_SUGGESTION_CONFIRMATION_PENDING_STATE_KEY = (
    "eletrocopilot_streamlit_phase_suggestion_confirmation_pending"
)
_CIRCUIT_CONNECTION_EDITOR_STATE_PREFIX = (
    "eletrocopilot_streamlit_circuit_connection_editor_"
)
_UPSTREAM_VOLTAGE_DROP_STATE_KEY = "eletrocopilot_upstream_voltage_drop"
_VOLTAGE_DROP_PARAMETERS_STATE_KEY = "eletrocopilot_voltage_drop_parameters"
_CIRCUIT_LENGTHS_STATE_KEY = "eletrocopilot_circuit_lengths"
_PROJECT_NAME_STATE_KEY = "eletrocopilot_streamlit_project_name"
_PROJECT_VOLTAGE_STATE_KEY = "eletrocopilot_streamlit_project_voltage"
_PROJECT_VOLTAGE_NUMBER_KEY = "eletrocopilot_streamlit_project_voltage_number"
_PROJECT_VOLTAGE_SELECT_KEY = "eletrocopilot_streamlit_project_voltage_select"
_CONDUCTOR_MATERIAL_STATE_KEY = "eletrocopilot_streamlit_conductor_material"
_CONDUCTOR_INSULATION_STATE_KEY = "eletrocopilot_streamlit_conductor_insulation"
_CONDUCTOR_METHOD_STATE_KEY = "eletrocopilot_streamlit_conductor_method"
_CONDUCTOR_LOADED_STATE_KEY = "eletrocopilot_streamlit_conductor_loaded"
_CONDUCTOR_INSTALLATION_STATE_KEY = "eletrocopilot_streamlit_conductor_installation"
_CONDUCTOR_TEMPERATURE_STATE_KEY = "eletrocopilot_streamlit_conductor_temperature"
_ENVIRONMENT_ACTION_INDEX_STATE_KEY = "eletrocopilot_streamlit_environment_action_index"
_LOAD_ACTION_INDEX_STATE_KEY = "eletrocopilot_streamlit_load_action_index"
_LOAD_CREATE_ENVIRONMENT_INDEX_STATE_KEY = (
    "eletrocopilot_streamlit_load_create_environment_index"
)
_PROJECT_JSON_UPLOAD_GENERATION_KEY = "eletrocopilot_streamlit_json_upload_generation"
_DEMO_LOAD_CONFIRMATION_PENDING_STATE_KEY = (
    "eletrocopilot_streamlit_demo_load_confirmation_pending"
)
_PENDING_PROJECT_INPUT_LOAD_STATE_KEY = (
    "eletrocopilot_streamlit_pending_project_input_load"
)
_PENDING_CIRCUIT_CONNECTION_PLAN_LOAD_STATE_KEY = (
    "eletrocopilot_streamlit_pending_circuit_connection_plan_load"
)
BETA_VERSION = "Beta fechada 0.1"
BETA_NOTICE_TITLE = "Versão beta para testes"
BETA_NOTICE_TEXT = (
    "Use somente dados fictícios. Esta versão produz resultados preliminares "
    "e não substitui validação profissional."
)


def _session_state() -> editing_state.SessionState:
    """Adapt Streamlit SessionStateProxy to the extracted state contract."""

    return cast(editing_state.SessionState, st.session_state)


def _current_environment_edit_index(
    environments: list[StreamlitEnvironmentInput],
) -> int | None:
    return editing_state.current_environment_edit_index(
        _session_state(),
        environments,
    )


def _current_load_edit_target(
    environments: list[StreamlitEnvironmentInput],
) -> tuple[int, int] | None:
    return editing_state.current_load_edit_target(
        _session_state(),
        environments,
    )


def _current_edit_target(
    environments: list[StreamlitEnvironmentInput],
) -> editing_state.EditTarget | None:
    return editing_state.current_edit_target(
        _session_state(),
        environments,
    )


def _has_active_edit(environments: list[StreamlitEnvironmentInput]) -> bool:
    return editing_state.has_active_edit(
        _session_state(),
        environments,
    )


def _set_environment_edit_target(environment_index: int) -> None:
    editing_state.set_environment_edit_target(
        _session_state(),
        environment_index,
    )


def _set_load_edit_target(environment_index: int, load_index: int) -> None:
    editing_state.set_load_edit_target(
        _session_state(),
        environment_index,
        load_index,
    )


def _clear_edit_state() -> None:
    editing_state.clear_edit_state(_session_state())


def _clear_out_of_range_index(key: str, length: int) -> None:
    editing_state.clear_out_of_range_index(
        _session_state(),
        key,
        length,
    )


def main() -> None:
    """Run the Streamlit multipage shell."""

    st.set_page_config(
        page_title="EletroCopilot MVP",
        page_icon="EC",
        layout="wide",
    )
    _initialize_session_state()
    _apply_pending_project_input_load()
    _render_sidebar(_environment_state())
    _invalidate_json_replacement_if_changed()
    run_navigation()


def _current_project_controls() -> tuple[str, Decimal, StreamlitConductorCriteriaInput]:
    """Read the project controls already rendered by the global sidebar."""

    project_name = cast(
        str,
        st.session_state[_PROJECT_NAME_STATE_KEY],
    )
    voltage = _current_project_voltage()

    conductor_criteria = StreamlitConductorCriteriaInput(
        material=cast(
            MaterialCondutor,
            st.session_state[_CONDUCTOR_MATERIAL_STATE_KEY],
        ),
        tipo_isolacao=cast(
            TipoIsolacao,
            st.session_state[_CONDUCTOR_INSULATION_STATE_KEY],
        ),
        metodo_instalacao=cast(
            MetodoInstalacao,
            st.session_state[_CONDUCTOR_METHOD_STATE_KEY],
        ),
        numero_condutores_carregados=cast(
            NumeroCondutoresCarregados,
            st.session_state[_CONDUCTOR_LOADED_STATE_KEY],
        ),
        tipo_instalacao=cast(
            TipoInstalacao,
            st.session_state[_CONDUCTOR_INSTALLATION_STATE_KEY],
        ),
        temperatura_ambiente_c=_decimal_from_number(
            cast(
                float,
                st.session_state[_CONDUCTOR_TEMPERATURE_STATE_KEY],
            )
        ),
    )

    return (
        project_name,
        voltage,
        conductor_criteria,
    )


def render_legacy_application() -> None:
    """Render the pre-24UX-1b interface during incremental migration."""

    st.title("EletroCopilot - MVP acadêmico")
    _render_beta_notice()
    _render_intro()
    _render_flash_message()

    environments = _environment_state()
    project_name, voltage, conductor_criteria = _current_project_controls()
    project_input = _build_current_project_input(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )
    result = cast(StreamlitFlowResult | None, st.session_state.get(_RESULT_STATE_KEY))
    generated_signature = cast(
        StreamlitProjectInputSignature | None,
        st.session_state.get(_RESULT_INPUT_SIGNATURE_STATE_KEY),
    )
    project_summary = build_streamlit_project_summary(
        data=project_input,
        result=result,
        generated_signature=generated_signature,
    )
    _render_project_summary(project_summary)
    _render_supply_system_summary(project_input.sistema_alimentacao)
    _render_environment_input(environments)
    _render_environment_table(environments)
    _render_json_import()
    _render_json_export(project_name, voltage, conductor_criteria, environments)
    _render_examples_and_demo(environments)
    _render_execution(project_input, project_summary.estado_resultados)
    _render_result(result, project_summary.estado_resultados)


def render_multipage_placeholder(
    title: str,
    description: str,
) -> None:
    """Render an intentionally minimal page during the migration."""

    st.title(title)
    _render_beta_notice()
    _render_flash_message()
    st.caption(description)
    st.info(
        "Esta area ja esta registrada na navegacao multipagina. "
        "O conteudo existente sera migrado de forma incremental nesta "
        "subfase, sem alterar o motor tecnico."
    )


def render_project_page() -> None:
    """Render the project data page using the existing official state."""

    st.title("Projeto")
    _render_beta_notice()
    _render_flash_message()
    st.caption(
        "Configure os dados gerais e o sistema de alimentacao, "
        "ou carregue um projeto existente."
    )

    environments = _environment_state()

    project_name, voltage, conductor_criteria = _current_project_controls()

    project_input = _build_current_project_input(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )

    result = cast(
        StreamlitFlowResult | None,
        st.session_state.get(_RESULT_STATE_KEY),
    )
    generated_signature = cast(
        StreamlitProjectInputSignature | None,
        st.session_state.get(_RESULT_INPUT_SIGNATURE_STATE_KEY),
    )

    project_summary = build_streamlit_project_summary(
        data=project_input,
        result=result,
        generated_signature=generated_signature,
    )

    _render_project_summary(project_summary)
    _render_supply_system_summary(project_input.sistema_alimentacao)

    st.subheader("Arquivo e demonstracao")
    _render_json_import()
    _render_json_export(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )
    _render_examples_and_demo(environments)


def render_environments_page() -> None:
    """Render environment and specific-load editing."""

    st.title("Ambientes e cargas")
    _render_beta_notice()
    _render_flash_message()
    st.caption(
        "Cadastre ambientes, informe area e perimetro e registre "
        "as cargas especificas conhecidas."
    )

    environments = _environment_state()

    _render_environment_input(environments)
    _render_environment_table(environments)


def render_results_page() -> None:
    """Render result generation and result-only visualizations."""

    st.title("Resultados")
    _render_beta_notice()
    _render_flash_message()
    st.caption(
        "Gere os resultados determin\u00edsticos do projeto e consulte "
        "previs\u00e3o, gr\u00e1ficos e o estado de dimensionamento "
        "dos condutores."
    )

    environments = _environment_state()

    project_name, voltage, conductor_criteria = _current_project_controls()

    project_input = _build_current_project_input(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )

    result = cast(
        StreamlitFlowResult | None,
        st.session_state.get(_RESULT_STATE_KEY),
    )
    generated_signature = cast(
        StreamlitProjectInputSignature | None,
        st.session_state.get(_RESULT_INPUT_SIGNATURE_STATE_KEY),
    )

    project_summary = build_streamlit_project_summary(
        data=project_input,
        result=result,
        generated_signature=generated_signature,
    )

    _render_project_summary(project_summary)
    _render_execution(
        project_input,
        project_summary.estado_resultados,
    )
    _render_results_page_content(
        result,
        project_summary.estado_resultados,
    )


def render_circuits_page() -> None:
    """Render circuit organization and manual phase connections."""

    st.title("Circuitos e fases")
    _render_beta_notice()
    _render_flash_message()

    st.caption(
        "Consulte os circuitos produzidos pelo motor tecnico, "
        "registre manualmente suas ligacoes ao sistema de "
        "alimentacao e acompanhe as correntes e metricas "
        "descritivas decorrentes desse plano."
    )

    environments = _environment_state()

    project_name, voltage, conductor_criteria = _current_project_controls()

    project_input = _build_current_project_input(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )

    result = cast(
        StreamlitFlowResult | None,
        st.session_state.get(_RESULT_STATE_KEY),
    )

    generated_signature = cast(
        StreamlitProjectInputSignature | None,
        st.session_state.get(_RESULT_INPUT_SIGNATURE_STATE_KEY),
    )

    project_summary = build_streamlit_project_summary(
        data=project_input,
        result=result,
        generated_signature=generated_signature,
    )

    _render_project_summary(project_summary)

    result_state = project_summary.estado_resultados

    if result_state == StreamlitResultState.NAO_GERADOS:
        st.info(
            "Os circuitos ainda nao estao disponiveis. "
            "Gere os resultados do projeto antes de definir "
            "ligacoes manuais."
        )
        return

    if not can_display_streamlit_outputs(result_state) or result is None:
        st.warning(
            "Os dados do projeto foram alterados após a última "
            "geração. Gere os resultados novamente antes de "
            "consultar circuitos ou editar o plano de ligações."
        )
        st.page_link(
            "src/eletrocopilot/presentation/streamlit/pages/results.py",
            label="Ir para Resultados",
        )
        return

    st.info(
        "As ligações podem ser definidas manualmente. Quando houver uma "
        "sugestão de balanceamento disponível, revise a comparação "
        "antes/depois. O plano só muda após sua confirmação."
    )

    _render_circuit_lengths(result.divisao_circuitos)
    manual_currents = _render_circuits(result)
    _render_voltage_drop_preparation(result.divisao_circuitos, manual_currents)
    render_voltage_drop_panel(
        result,
        _current_circuit_connection_plan(),
        _current_circuit_lengths(),
        cast(
            tuple[StreamlitVoltageDropParametersInput, ...],
            st.session_state.get(_VOLTAGE_DROP_PARAMETERS_STATE_KEY, ()),
        ),
        state_key=_VOLTAGE_DROP_PARAMETERS_STATE_KEY,
    )
    render_upstream_panel(
        result.divisao_circuitos,
        _current_circuit_connection_plan(),
        project_input.quedas_montante,
        state_key=_UPSTREAM_VOLTAGE_DROP_STATE_KEY,
        notify=_set_flash_message,
    )


def render_review_page() -> None:
    """Render technical review independently from page visit order."""

    st.title("Revisao tecnica")
    _render_beta_notice()
    _render_flash_message()

    st.caption(
        "Consulte os achados estruturados, o estado tecnico atual "
        "e a rastreabilidade do escopo implementado. Esta pagina "
        "nao declara conformidade normativa integral."
    )

    environments = _environment_state()

    project_name, voltage, conductor_criteria = _current_project_controls()

    project_input = _build_current_project_input(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )

    result = cast(
        StreamlitFlowResult | None,
        st.session_state.get(_RESULT_STATE_KEY),
    )

    generated_signature = cast(
        StreamlitProjectInputSignature | None,
        st.session_state.get(_RESULT_INPUT_SIGNATURE_STATE_KEY),
    )

    project_summary = build_streamlit_project_summary(
        data=project_input,
        result=result,
        generated_signature=generated_signature,
    )

    _render_project_summary(project_summary)

    result_state = project_summary.estado_resultados

    if result_state == StreamlitResultState.NAO_GERADOS:
        st.info(
            "A revisao tecnica ainda nao esta disponivel. "
            "Gere os resultados do projeto primeiro."
        )
        return

    if not can_display_streamlit_outputs(result_state) or result is None:
        st.warning(
            "Os dados do projeto foram alterados após a última "
            "geração. Gere os resultados novamente antes de "
            "consultar a revisão técnica."
        )
        st.page_link(
            "src/eletrocopilot/presentation/streamlit/pages/results.py",
            label="Ir para Resultados",
        )
        return

    _render_review(result.revisao)


def _rebuild_connection_current_result_for_review(
    result: StreamlitFlowResult,
) -> ResidentialConnectionPlanCurrentReproducibleResult | None:
    """Rebuild connection currents from official result and manual plan."""

    plan = _current_circuit_connection_plan()

    if plan is None:
        return None

    try:
        phase_calculation = calculate_streamlit_manual_phase_balance(
            result,
            plan,
        )
    except EngineeringCalculationError:
        # Plano inexistente, incompat?vel ou desatualizado n?o deve ser
        # reaproveitado silenciosamente pela revis?o.
        return None

    return ResidentialConnectionPlanCurrentReproducibleResult(
        correntes=phase_calculation.correntes,
        estado_reproduzivel=phase_calculation.estado_reproduzivel,
    )


def _render_results_page_content(
    result: StreamlitFlowResult | None,
    result_state: StreamlitResultState,
) -> None:
    """Render only the outputs owned by the Results page."""

    st.subheader("Resultados t\u00e9cnicos")

    if result_state == StreamlitResultState.NAO_GERADOS:
        st.info(
            "Os resultados ainda n\u00e3o foram gerados. "
            "Revise os dados do projeto e clique em "
            "Gerar resultados do projeto."
        )
        st.info(
            "Previs\u00e3o, gr\u00e1ficos e condutores ficam "
            "dispon\u00edveis depois da gera\u00e7\u00e3o."
        )
        return

    if not can_display_streamlit_outputs(result_state) or result is None:
        st.warning(
            "Os dados do projeto foram alterados ap\u00f3s a "
            "\u00faltima gera\u00e7\u00e3o. Gere os resultados "
            "novamente para atualizar esta p\u00e1gina."
        )
        st.info(
            "Previs\u00e3o, gr\u00e1ficos e condutores ficam "
            "ocultos enquanto os resultados estiverem "
            "desatualizados."
        )
        return

    st.caption(
        "Esta p\u00e1gina apresenta somente resultados "
        "determin\u00edsticos j\u00e1 produzidos pelo motor "
        "t\u00e9cnico. Circuitos, revis\u00e3o e relat\u00f3rios "
        "possuem \u00e1reas pr\u00f3prias na navega\u00e7\u00e3o."
    )

    col_power, col_circuits, col_blocks = st.columns(3)

    col_power.metric(
        "Pot\u00eancia prevista",
        format_streamlit_power_va(result.previsao_carga.potencia_total),
    )

    col_circuits.metric(
        "Circuitos sugeridos",
        len(result.divisao_circuitos.circuitos),
    )

    col_blocks.metric(
        "Condutores pendentes",
        sum(
            1
            for status in result.status_dimensionamento_condutores
            if status.status.value == "bloqueado"
        ),
    )

    tabs = st.tabs(
        [
            "Previs\u00e3o",
            "Gr\u00e1ficos",
            "Condutores",
        ]
    )

    with tabs[0]:
        _render_forecast(result)

    with tabs[1]:
        _render_charts(result)

    with tabs[2]:
        _render_conductors(result)


def render_reports_page() -> None:
    """Render editable project export and fresh derived deliverables."""

    st.title("Relatorios e exportacao")
    _render_beta_notice()
    _render_flash_message()

    st.caption(
        "Salve os dados editaveis do projeto em JSON e consulte "
        "os entregaveis derivados quando os resultados estiverem atuais."
    )

    environments = _environment_state()

    project_name, voltage, conductor_criteria = _current_project_controls()

    project_input = _build_current_project_input(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )

    result = cast(
        StreamlitFlowResult | None,
        st.session_state.get(_RESULT_STATE_KEY),
    )

    generated_signature = cast(
        StreamlitProjectInputSignature | None,
        st.session_state.get(_RESULT_INPUT_SIGNATURE_STATE_KEY),
    )

    project_summary = build_streamlit_project_summary(
        data=project_input,
        result=result,
        generated_signature=generated_signature,
    )

    _render_project_summary(project_summary)

    st.subheader("Projeto editavel")
    st.caption(
        "O JSON contem dados de entrada e o plano manual de ligacoes, "
        "quando presente. Resultados calculados nao sao persistidos nele."
    )

    _render_json_export(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )

    st.subheader("Entregaveis derivados")

    result_state = project_summary.estado_resultados

    if result_state == StreamlitResultState.NAO_GERADOS:
        st.info(
            "CSV, memorial, materiais e relatorio ficam disponiveis "
            "depois que os resultados do projeto forem gerados."
        )
        return

    if not can_display_streamlit_outputs(result_state) or result is None:
        st.warning(
            "Os dados do projeto foram alterados após a última geração. "
            "O JSON editável continua disponivel, mas os entregáveis "
            "derivados ficam ocultos até que os resultados sejam gerados "
            "novamente."
        )
        st.page_link(
            "src/eletrocopilot/presentation/streamlit/pages/results.py",
            label="Ir para Resultados",
        )
        return

    _render_csv_exports(result)

    tabs = st.tabs(
        [
            "Memorial",
            "Materiais",
            "Relatorio",
        ]
    )

    with tabs[0]:
        _render_memorial_download(result.memorial_markdown)
        _render_markdown_output(
            result.memorial_markdown,
            PresentationOperation.RENDER_MEMORIAL,
        )

    with tabs[1]:
        _render_markdown_output(
            result.lista_materiais_markdown,
            PresentationOperation.RENDER_MATERIALS,
        )

    with tabs[2]:
        _render_markdown_output(
            result.relatorio_consolidado_markdown,
            PresentationOperation.RENDER_CONSOLIDATED_REPORT,
        )


def render_audit_page() -> None:
    """Render technical state, traceability and historical governance."""

    st.title("Avancado / Auditoria")
    _render_beta_notice()
    _render_flash_message()

    st.caption(
        "Consulte estado tecnico, fingerprints, digests, freshness "
        "e registros historicos de governanca. Estes identificadores "
        "servem para rastreabilidade e nao representam certificacao "
        "ou conformidade normativa."
    )

    environments = _environment_state()

    project_name, voltage, conductor_criteria = _current_project_controls()

    project_input = _build_current_project_input(
        project_name,
        voltage,
        conductor_criteria,
        environments,
    )

    result = cast(
        StreamlitFlowResult | None,
        st.session_state.get(_RESULT_STATE_KEY),
    )

    generated_signature = cast(
        StreamlitProjectInputSignature | None,
        st.session_state.get(_RESULT_INPUT_SIGNATURE_STATE_KEY),
    )

    project_summary = build_streamlit_project_summary(
        data=project_input,
        result=result,
        generated_signature=generated_signature,
    )

    _render_project_summary(project_summary)

    result_state = project_summary.estado_resultados

    if result_state == StreamlitResultState.NAO_GERADOS:
        st.info(
            "A auditoria tecnica derivada ainda nao esta disponivel. "
            "Gere os resultados do projeto primeiro."
        )
        return

    if not can_display_streamlit_outputs(result_state) or result is None:
        st.warning(
            "Os dados do projeto foram alterados após a última "
            "geração. Gere os resultados novamente antes de "
            "consultar fingerprints, digests e o estado técnico."
        )
        st.page_link(
            "src/eletrocopilot/presentation/streamlit/pages/results.py",
            label="Ir para Resultados",
        )
        return

    connection_current_result = _rebuild_connection_current_result_for_review(result)

    technical_state = build_streamlit_post_24c_technical_state(
        result,
        plano=_current_circuit_connection_plan(),
        resultado_correntes=connection_current_result,
    )

    technical_state_view = build_streamlit_post_24c_technical_state_view(
        technical_state
    )

    st.subheader("Estado tecnico e freshness")
    _render_post_24c_technical_state(technical_state_view)

    st.subheader("Rastreabilidade da revisao")
    _render_review_traceability(result.revisao)

    st.subheader("Governanca historica")
    _render_governance_gate(result.governance_gate)


def _render_beta_notice() -> None:
    st.info(
        f"**{BETA_NOTICE_TITLE}** - {BETA_VERSION}. {BETA_NOTICE_TEXT}",
        icon=":material/science:",
    )


def _render_intro() -> None:
    st.caption(
        "Copiloto técnico para organizar dados de projetos elétricos residenciais "
        "e apresentar resultados determinísticos já implementados."
    )
    st.warning(
        "Resultados preliminares: o sistema não substitui validação profissional, "
        "não implementa a NBR 5410 completa e ainda não calcula disjuntores, "
        "queda acumulada da instalação ou cabos finais."
    )
    with st.expander("O que este MVP faz", expanded=False):
        col_scope, col_limits = st.columns(2)
        with col_scope:
            st.markdown("**Fluxo disponível**")
            st.markdown(
                "- Cadastro local de projeto, ambientes e cargas específicas.\n"
                "- Previsão de iluminação, TUG e TUE/equipamentos.\n"
                "- Divisão lógica de circuitos e corrente aparente por circuito.\n"
                "- Estimativa acadêmica de queda no trecho com parâmetros declarados.\n"
                "- Memorial, materiais preliminares, relatório, gráficos, JSON e CSV."
            )
        with col_limits:
            st.markdown("**Limites importantes**")
            st.markdown(
                "- Sem IA, banco, PDF, autenticação ou acesso público aberto.\n"
                "- Sem disjuntores, queda acumulada, DR, DPS ou eletrodutos.\n"
                "- Condutores permanecem bloqueados sem dados oficiais/licenciados.\n"
                "- A lista de materiais não é lista definitiva de compra."
            )


def _render_project_summary(summary: StreamlitProjectSummary) -> None:
    with st.container(border=True):
        st.markdown("**Resumo do projeto**")
        col_environments, col_loads, col_results = st.columns(3)
        col_environments.metric("Ambientes", summary.quantidade_ambientes)
        col_loads.metric(
            "Cargas específicas/TUEs",
            summary.quantidade_cargas_especificas,
        )
        col_results.metric("Resultados", summary.estado_resultados.value)
        st.caption(f"Próximo passo: {summary.proximo_passo}")
        if summary.quantidade_ambientes == 0:
            st.info(
                "Nenhum ambiente cadastrado. Cadastre o primeiro ambiente para "
                "iniciar o projeto."
            )
        elif summary.quantidade_cargas_especificas == 0:
            st.info(
                "Nenhuma carga específica/TUE cadastrada. Você pode adicionar "
                "equipamentos como chuveiro, forno ou ar-condicionado, ou "
                "continuar caso o projeto não possua cargas específicas."
            )


def _initialize_session_state() -> None:
    st.session_state.setdefault(_PROJECT_NAME_STATE_KEY, "Projeto residencial")
    st.session_state.setdefault(_PROJECT_VOLTAGE_STATE_KEY, 127.0)
    environments_state.initialize_environment_state(_session_state())
    st.session_state.setdefault(_SUPPLY_SYSTEM_STATE_KEY, None)
    st.session_state.setdefault(
        _SUPPLY_EDITOR_RESET_PENDING_STATE_KEY,
        False,
    )
    if st.session_state[_SUPPLY_EDITOR_RESET_PENDING_STATE_KEY]:
        _sync_supply_editor_state(_current_supply_system())
        st.session_state[_SUPPLY_EDITOR_RESET_PENDING_STATE_KEY] = False
    elif any(key not in st.session_state for key in _supply_editor_keys()):
        _sync_supply_editor_state(_current_supply_system())
    st.session_state.setdefault(_RESULT_INPUT_SIGNATURE_STATE_KEY, None)
    st.session_state.setdefault(_CIRCUIT_CONNECTION_PLAN_STATE_KEY, None)
    st.session_state.setdefault(
        _PHASE_SUGGESTION_CONFIRMATION_PENDING_STATE_KEY,
        False,
    )
    st.session_state.setdefault(_CONDUCTOR_MATERIAL_STATE_KEY, MaterialCondutor.COBRE)
    st.session_state.setdefault(_CONDUCTOR_INSULATION_STATE_KEY, TipoIsolacao.PVC)
    st.session_state.setdefault(
        _CONDUCTOR_METHOD_STATE_KEY,
        MetodoInstalacao.ELETRODUTO_EMBUTIDO,
    )
    st.session_state.setdefault(
        _CONDUCTOR_LOADED_STATE_KEY,
        NumeroCondutoresCarregados.DOIS,
    )
    st.session_state.setdefault(
        _CONDUCTOR_INSTALLATION_STATE_KEY, TipoInstalacao.INTERNA
    )
    st.session_state.setdefault(_CONDUCTOR_TEMPERATURE_STATE_KEY, 30.0)
    editing_state.initialize_edit_state(_session_state())
    st.session_state.setdefault(_ENVIRONMENT_ACTION_INDEX_STATE_KEY, 0)
    st.session_state.setdefault(_LOAD_ACTION_INDEX_STATE_KEY, 0)
    st.session_state.setdefault(_LOAD_CREATE_ENVIRONMENT_INDEX_STATE_KEY, 0)
    st.session_state.setdefault(_DEMO_LOAD_CONFIRMATION_PENDING_STATE_KEY, False)
    st.session_state.setdefault(_PENDING_PROJECT_INPUT_LOAD_STATE_KEY, None)
    st.session_state.setdefault(
        _PENDING_CIRCUIT_CONNECTION_PLAN_LOAD_STATE_KEY,
        None,
    )


def _render_examples_and_demo(environments: list[StreamlitEnvironmentInput]) -> None:
    with st.expander("Exemplos e demonstração", expanded=False):
        st.markdown("**Modo apresentação**")
        st.caption(
            "Roteiro curto para demonstrar o MVP em sala sem precisar digitar "
            "todos os dados manualmente."
        )
        st.markdown(
            "1. Clique em **Carregar exemplo residencial**.\n"
            "2. Confira o **Sistema de alimentação**, os ambientes e as cargas "
            "específicas carregadas.\n"
            "3. Clique em **Gerar resultados do projeto**.\n"
            "4. Mostre as abas **Previsão**, **Gráficos**, **Circuitos** e "
            "**Condutores**.\n"
            "5. Abra **Revisar projeto** e mostre estados, fontes, evidências e "
            "bloqueios.\n"
            "6. Mostre **Memorial**, **Materiais**, **Relatório**, JSON e CSV.\n"
            "7. Mostre que a ligação manual dos circuitos às fases já pode "
            "ser definida. Proteções e queda acumulada permanecem para fases "
            "futuras."
        )

        st.markdown("**Demonstração rápida**")
        st.caption(
            "O exemplo residencial usa dados acadêmicos fictícios, incluindo "
            "alimentação F1/F2 com neutro e tensões declaradas de 127/220 V. "
            "Ao carregá-lo, os dados atuais do projeto serão substituídos."
        )
        st.button(
            "Carregar exemplo residencial",
            icon=":material/home:",
            on_click=_request_demo_project_load,
            args=(list(environments),),
        )

        if st.session_state.get(_DEMO_LOAD_CONFIRMATION_PENDING_STATE_KEY, False):
            st.warning(
                "Este projeto já possui dados cadastrados. Confirme para "
                "substituir os dados atuais (sistema de alimentação, ambientes "
                "e cargas) pelo exemplo residencial.",
                icon=":material/warning:",
            )
            col_confirm, col_cancel = st.columns(2)
            col_confirm.button(
                "Confirmar carregamento",
                type="primary",
                icon=":material/check:",
                on_click=_confirm_demo_project_load,
            )
            col_cancel.button(
                "Cancelar",
                icon=":material/close:",
                on_click=_clear_demo_load_confirmation,
            )

        st.caption(
            "O exemplo é apenas dado de entrada. Ele não ativa IA, banco, PDF, "
            "disjuntores, queda de tensão, resultados automáticos, ligação dos "
            "circuitos às fases ou seleção final de cabos."
        )


def _request_demo_project_load(
    environments: list[StreamlitEnvironmentInput],
) -> None:
    if _project_has_demo_replacement_risk(environments):
        st.session_state[_DEMO_LOAD_CONFIRMATION_PENDING_STATE_KEY] = True
        return

    _confirm_demo_project_load()


def _confirm_demo_project_load() -> None:
    demo = build_residential_demo_scenario()
    _load_demo_project(demo.projeto)
    _set_flash_message(
        "success",
        "Exemplo residencial carregado. Revise os ambientes e clique em "
        "Gerar resultados do projeto.",
    )


def _project_has_demo_replacement_risk(
    environments: list[StreamlitEnvironmentInput],
) -> bool:
    supply = cast(
        StreamlitSupplySystemInput | None,
        st.session_state.get(_SUPPLY_SYSTEM_STATE_KEY),
    )
    return (
        bool(environments)
        or supply is not None
        or bool(_current_circuit_lengths())
        or bool(st.session_state.get(_UPSTREAM_VOLTAGE_DROP_STATE_KEY, ()))
    )


def _clear_demo_load_confirmation() -> None:
    st.session_state[_DEMO_LOAD_CONFIRMATION_PENDING_STATE_KEY] = False


def _apply_pending_project_input_load() -> None:
    project = cast(
        StreamlitProjectInput | None,
        st.session_state.get(_PENDING_PROJECT_INPUT_LOAD_STATE_KEY),
    )
    if project is None:
        return

    pending_plan = cast(
        PlanoLigacoesCircuitos | None,
        st.session_state.get(_PENDING_CIRCUIT_CONNECTION_PLAN_LOAD_STATE_KEY),
    )

    st.session_state[_PENDING_PROJECT_INPUT_LOAD_STATE_KEY] = None
    st.session_state[_PENDING_CIRCUIT_CONNECTION_PLAN_LOAD_STATE_KEY] = None

    _load_project_input(project)

    st.session_state[_CIRCUIT_CONNECTION_PLAN_STATE_KEY] = pending_plan


def _load_demo_project(project: StreamlitProjectInput) -> None:
    st.session_state.pop(CANDIDATE_STATE_KEY, None)
    st.session_state[_PENDING_PROJECT_INPUT_LOAD_STATE_KEY] = project
    st.session_state[_PENDING_CIRCUIT_CONNECTION_PLAN_LOAD_STATE_KEY] = None


def _load_project_input(project: StreamlitProjectInput) -> None:
    st.session_state.pop(CANDIDATE_STATE_KEY, None)
    st.session_state[_UPSTREAM_VOLTAGE_DROP_STATE_KEY] = project.quedas_montante
    reset_upstream_editor(_UPSTREAM_VOLTAGE_DROP_STATE_KEY)
    upstream_project_generation = (
        _UPSTREAM_VOLTAGE_DROP_STATE_KEY + "_project_generation"
    )
    st.session_state[upstream_project_generation] = (
        int(st.session_state.get(upstream_project_generation, 0)) + 1
    )
    st.session_state[_VOLTAGE_DROP_PARAMETERS_STATE_KEY] = (
        project.parametros_queda_tensao
    )
    st.session_state[_CIRCUIT_LENGTHS_STATE_KEY] = project.comprimentos_circuitos
    st.session_state[_PROJECT_NAME_STATE_KEY] = project.nome
    st.session_state[_PROJECT_VOLTAGE_STATE_KEY] = project.tensao_padrao_v
    environments_state.set_environment_state(
        _session_state(),
        project.ambientes,
    )
    st.session_state[_SUPPLY_SYSTEM_STATE_KEY] = project.sistema_alimentacao
    _sync_supply_editor_state(project.sistema_alimentacao)
    st.session_state[_CONDUCTOR_MATERIAL_STATE_KEY] = (
        project.criterios_condutor.material
    )
    st.session_state[_CONDUCTOR_INSULATION_STATE_KEY] = (
        project.criterios_condutor.tipo_isolacao
    )
    st.session_state[_CONDUCTOR_METHOD_STATE_KEY] = (
        project.criterios_condutor.metodo_instalacao
    )
    st.session_state[_CONDUCTOR_LOADED_STATE_KEY] = (
        project.criterios_condutor.numero_condutores_carregados
    )
    st.session_state[_CONDUCTOR_INSTALLATION_STATE_KEY] = (
        project.criterios_condutor.tipo_instalacao
    )
    st.session_state[_CONDUCTOR_TEMPERATURE_STATE_KEY] = float(
        project.criterios_condutor.temperatura_ambiente_c
    )
    st.session_state[_LOAD_CREATE_ENVIRONMENT_INDEX_STATE_KEY] = 0
    _clear_demo_load_confirmation()
    _clear_edit_state()
    st.session_state.pop(_RESULT_STATE_KEY, None)
    st.session_state[_RESULT_INPUT_SIGNATURE_STATE_KEY] = None
    st.session_state[_CIRCUIT_CONNECTION_PLAN_STATE_KEY] = None
    _clear_circuit_connection_editor_state()


def _render_json_import() -> None:
    with st.expander("Carregar projeto JSON local", expanded=False):
        st.subheader("Arquivo JSON local")
        st.caption(
            "Importe arquivos JSON compatíveis do EletroCopilot com dados de "
            "entrada e o plano manual de ligações, quando persistido. "
            "O arquivo não deve conter PDF, norma, senha, token ou resultado "
            "calculado."
        )
        st.caption("Limite: 1 MiB (1.048.576 bytes) por arquivo JSON.")
        upload_generation = st.session_state.get(_PROJECT_JSON_UPLOAD_GENERATION_KEY, 0)
        uploaded_file = st.file_uploader(
            "Importar projeto JSON",
            type=("json",),
            max_upload_size=1,
            key=f"eletrocopilot_streamlit_project_json_upload_{upload_generation}",
            help=(
                "Carrega nome do projeto, tensão, sistema de alimentação quando "
                "declarado, ambientes, cargas específicas, critérios de "
                "condutores e o plano manual de ligações, quando persistido."
            ),
            width="stretch",
        )
        if uploaded_file is None:
            st.session_state.pop(CANDIDATE_STATE_KEY, None)
            return

        requested = st.button("Carregar JSON importado", icon=":material/upload_file:")
        candidate = cast(
            JsonReplacementCandidate | None,
            st.session_state.get(CANDIDATE_STATE_KEY),
        )
        if not requested and candidate is None:
            return

        try:
            validate_json_uploaded_file_size(uploaded_file.size)
            payload = uploaded_file.getvalue()
            upload_identity = (uploaded_file.file_id, sha256(payload).hexdigest())
            if requested:
                # A new request never reuses an earlier confirmation control.
                st.session_state.pop(CANDIDATE_STATE_KEY, None)
                candidate = None
                imported_bundle = import_streamlit_project_bundle_from_json(payload)
        except StreamlitInputValidationError as exc:
            st.session_state.pop(CANDIDATE_STATE_KEY, None)
            _show_validation_issues(exc.issues)
            return
        except Exception as exc:
            st.session_state.pop(CANDIDATE_STATE_KEY, None)
            _show_unexpected_error(PresentationOperation.IMPORT_PROJECT_JSON, exc)
            return

        context = _json_replacement_context()
        if candidate is not None and (
            candidate.upload_identity != upload_identity or candidate.context != context
        ):
            st.session_state.pop(CANDIDATE_STATE_KEY, None)
            candidate = None
            st.info(
                "Arquivo ou projeto alterado. Clique em Carregar JSON importado "
                "novamente."
            )

        if _has_active_edit(_environment_state()):
            st.session_state.pop(CANDIDATE_STATE_KEY, None)
            st.warning(
                "Salve ou cancele a edição em andamento antes de importar o JSON."
            )
            return

        if requested and context.has_work:
            candidate = JsonReplacementCandidate(
                bundle=imported_bundle,
                upload_identity=upload_identity,
                context=context,
                token=uuid4().hex,
            )
            st.session_state[CANDIDATE_STATE_KEY] = candidate

        if candidate is not None:
            st.warning(
                "O carregamento substituirá as entradas e o plano do projeto atual "
                "e descartará os resultados calculados. Confirme para continuar."
            )
            _render_json_replacement_backup(context)
            if st.button("Cancelar importação", key=f"json_cancel_{candidate.token}"):
                st.session_state.pop(CANDIDATE_STATE_KEY, None)
                st.session_state[_PROJECT_JSON_UPLOAD_GENERATION_KEY] = (
                    upload_generation + 1
                )
                _set_flash_message(
                    "info", "Importação cancelada. O projeto atual foi mantido."
                )
                st.rerun()
            if not st.button(
                "Confirmar substituição",
                key=f"json_confirm_{candidate.token}",
                type="primary",
            ):
                return
            # Recheck immediately before scheduling; reruns alone never confirm.
            if candidate.context != _json_replacement_context():
                st.session_state.pop(CANDIDATE_STATE_KEY, None)
                return
            imported_bundle = candidate.bundle
        elif not requested:
            return

        st.session_state.pop(CANDIDATE_STATE_KEY, None)
        st.session_state[_PENDING_PROJECT_INPUT_LOAD_STATE_KEY] = (
            imported_bundle.project
        )
        st.session_state[_PENDING_CIRCUIT_CONNECTION_PLAN_LOAD_STATE_KEY] = (
            imported_bundle.plano_ligacoes_circuitos
        )
        if imported_bundle.plano_ligacoes_circuitos is None:
            message = (
                "Projeto JSON importado com sucesso. Revise os dados "
                "antes de gerar resultados."
            )
        else:
            message = (
                "Projeto JSON e plano manual de ligações importados. "
                "Gere os resultados para verificar se o plano continua "
                "atualizado para a divisão e alimentação carregadas."
            )
        _set_flash_message("success", message)
        st.rerun()


def _json_replacement_context() -> ReplacementContext:
    project_name, voltage, criteria = _current_project_controls()
    return ReplacementContext(
        project=_build_current_project_input(
            project_name, voltage, criteria, _environment_state()
        ),
        plan=_current_circuit_connection_plan(),
        result=cast(
            StreamlitFlowResult | None, st.session_state.get(_RESULT_STATE_KEY)
        ),
        signature=cast(
            StreamlitProjectInputSignature | None,
            st.session_state.get(_RESULT_INPUT_SIGNATURE_STATE_KEY),
        ),
    )


def _invalidate_json_replacement_if_changed() -> None:
    candidate = cast(
        JsonReplacementCandidate | None, st.session_state.get(CANDIDATE_STATE_KEY)
    )
    if candidate is not None and (
        candidate.context != _json_replacement_context()
        or _has_active_edit(_environment_state())
    ):
        st.session_state.pop(CANDIDATE_STATE_KEY, None)


def _render_json_replacement_backup(context: ReplacementContext) -> None:
    st.caption(
        "O backup salva as entradas e o plano manual suportado pelo exportador. "
        "Não inclui resultados calculados nem edições ainda não salvas. "
        "Baixar o backup não confirma a substituição."
    )
    try:
        payload = export_streamlit_project_to_json(
            context.project, plano_ligacoes_circuitos=context.plan
        ).encode("utf-8")
    except StreamlitInputValidationError as exc:
        st.warning(
            "Backup indisponível: os dados atuais não atendem aos requisitos "
            "da exportação JSON. Você pode cancelar ou confirmar sem backup."
        )
        _show_validation_issues(exc.issues)
        return
    except Exception as exc:
        st.warning("Backup indisponível. Você pode cancelar ou confirmar sem backup.")
        _show_unexpected_error(PresentationOperation.EXPORT_PROJECT_JSON, exc)
        return
    st.download_button(
        "Baixar backup do projeto atual",
        data=payload,
        file_name=STREAMLIT_PROJECT_JSON_FILE_NAME,
        mime=STREAMLIT_PROJECT_JSON_MIME_TYPE,
        icon=":material/download:",
        on_click="ignore",
        key="json_replacement_backup",
    )


def _render_json_export(
    project_name: str,
    voltage: Decimal,
    conductor_criteria: StreamlitConductorCriteriaInput,
    environments: list[StreamlitEnvironmentInput],
) -> None:
    with st.expander("Salvar projeto JSON local", expanded=False):
        st.subheader("Exportar projeto JSON")
        st.caption(
            "O arquivo exportado contém os dados de entrada e, quando "
            "presentes, os comprimentos dos circuitos e o plano manual de ligações. "
            "Resultados calculados, memorial renderizado, "
            "relatório, cache e demais dados de sessão não são salvos."
        )
        project_input = _build_current_project_input(
            project_name,
            voltage,
            conductor_criteria,
            environments,
        )
        issues = validate_streamlit_project_input(project_input)
        if issues:
            st.info(
                "Cadastre um projeto válido com ao menos um ambiente para habilitar "
                "a exportação JSON."
            )
            return

        try:
            json_payload = export_streamlit_project_to_json(
                project_input,
                plano_ligacoes_circuitos=(_current_circuit_connection_plan()),
            )
            json_data = json_payload.encode("utf-8")
        except StreamlitInputValidationError as exc:
            _show_validation_issues(exc.issues)
            return
        except Exception as exc:
            _show_unexpected_error(
                PresentationOperation.EXPORT_PROJECT_JSON,
                exc,
            )
            return

        st.download_button(
            "Exportar projeto JSON",
            data=json_data,
            file_name=STREAMLIT_PROJECT_JSON_FILE_NAME,
            mime=STREAMLIT_PROJECT_JSON_MIME_TYPE,
            icon=":material/download:",
            width="stretch",
            on_click="ignore",
        )


def _build_current_project_input(
    project_name: str,
    voltage: Decimal,
    conductor_criteria: StreamlitConductorCriteriaInput,
    environments: list[StreamlitEnvironmentInput],
) -> StreamlitProjectInput:
    return StreamlitProjectInput(
        nome=project_name,
        tensao_padrao_v=voltage,
        ambientes=tuple(environments),
        sistema_alimentacao=cast(
            StreamlitSupplySystemInput | None,
            st.session_state.get(_SUPPLY_SYSTEM_STATE_KEY),
        ),
        criterios_condutor=conductor_criteria,
        comprimentos_circuitos=_current_circuit_lengths(),
        quedas_montante=cast(
            tuple[UpstreamVoltageDropDeclaration, ...],
            st.session_state.get(_UPSTREAM_VOLTAGE_DROP_STATE_KEY, ()),
        ),
        parametros_queda_tensao=cast(
            tuple[StreamlitVoltageDropParametersInput, ...],
            st.session_state.get(_VOLTAGE_DROP_PARAMETERS_STATE_KEY, ()),
        ),
    )


def _current_project_voltage() -> Decimal:
    return Decimal(str(st.session_state[_PROJECT_VOLTAGE_STATE_KEY]))


def _save_project_voltage(widget_key: str) -> None:
    selected = st.session_state[widget_key]
    if selected is not None:
        st.session_state[_PROJECT_VOLTAGE_STATE_KEY] = selected


def _supply_voltage_options(supply: StreamlitSupplySystemInput) -> tuple[Decimal, ...]:
    return tuple(
        dict.fromkeys(
            voltage
            for voltage in (supply.tensao_fase_neutro_v, supply.tensao_fase_fase_v)
            if voltage is not None
        )
    )


def _format_voltage_option(voltage: Decimal) -> str:
    label = format(voltage, "f")
    if "." in label:
        label = label.rstrip("0").rstrip(".")
    return label.replace(".", ",") + " V"


def _render_project_voltage() -> Decimal:
    voltage = _current_project_voltage()
    supply = _current_supply_system()
    help_text = "Usada quando o circuito ou a carga não declara tensão."
    if supply is None:
        st.session_state[_PROJECT_VOLTAGE_NUMBER_KEY] = float(voltage)
        st.sidebar.number_input(
            "Tensão padrão (V)",
            min_value=0.0,
            step=1.0,
            key=_PROJECT_VOLTAGE_NUMBER_KEY,
            help=help_text,
            on_change=_save_project_voltage,
            args=(_PROJECT_VOLTAGE_NUMBER_KEY,),
        )
    else:
        options = _supply_voltage_options(supply)
        st.session_state[_PROJECT_VOLTAGE_SELECT_KEY] = (
            voltage if voltage in options else None
        )
        st.sidebar.selectbox(
            "Tensão padrão (V)",
            options=options,
            index=None,
            format_func=_format_voltage_option,
            key=_PROJECT_VOLTAGE_SELECT_KEY,
            help=help_text + " As opções vêm da alimentação salva.",
            placeholder="Selecione uma tensão da alimentação",
            on_change=_save_project_voltage,
            args=(_PROJECT_VOLTAGE_SELECT_KEY,),
        )
    return voltage


def _render_sidebar(
    environments: list[StreamlitEnvironmentInput],
) -> tuple[str, Decimal, StreamlitConductorCriteriaInput]:
    st.sidebar.header("Projeto")
    project_name = st.sidebar.text_input(
        "Nome do projeto",
        key=_PROJECT_NAME_STATE_KEY,
        help="Campo obrigatório usado no memorial e no relatório consolidado.",
        max_chars=MAX_JSON_TEXT_LENGTH,
    )
    voltage = _render_project_voltage()

    with st.sidebar.expander("Critérios de condutores", expanded=False):
        st.caption(
            "Dados registrados apenas para rastreabilidade. O MVP ainda não "
            "seleciona cabos finais."
        )
        material = st.selectbox(
            "Material",
            options=tuple(MaterialCondutor),
            format_func=format_streamlit_label,
            key=_CONDUCTOR_MATERIAL_STATE_KEY,
        )
        insulation = st.selectbox(
            "Isolação",
            options=tuple(TipoIsolacao),
            format_func=format_streamlit_label,
            key=_CONDUCTOR_INSULATION_STATE_KEY,
        )
        method = st.selectbox(
            "Método de instalação",
            options=tuple(MetodoInstalacao),
            format_func=format_streamlit_label,
            key=_CONDUCTOR_METHOD_STATE_KEY,
        )
        loaded_conductors = st.selectbox(
            "Condutores carregados",
            options=tuple(NumeroCondutoresCarregados),
            format_func=format_streamlit_label,
            key=_CONDUCTOR_LOADED_STATE_KEY,
        )
        installation_type = st.selectbox(
            "Tipo de instalação",
            options=tuple(TipoInstalacao),
            format_func=format_streamlit_label,
            key=_CONDUCTOR_INSTALLATION_STATE_KEY,
        )
        temperature = _decimal_from_number(
            st.number_input(
                "Temperatura ambiente (°C)",
                min_value=float(MIN_AMBIENT_TEMPERATURE_C),
                max_value=float(MAX_AMBIENT_TEMPERATURE_C),
                step=1.0,
                key=_CONDUCTOR_TEMPERATURE_STATE_KEY,
            )
        )

    conductor_criteria = StreamlitConductorCriteriaInput(
        material=material,
        tipo_isolacao=insulation,
        metodo_instalacao=method,
        numero_condutores_carregados=loaded_conductors,
        tipo_instalacao=installation_type,
        temperatura_ambiente_c=temperature,
    )

    _render_supply_system_editor(
        project_name=project_name,
        voltage=voltage,
        conductor_criteria=conductor_criteria,
        environments=environments,
    )

    return project_name, voltage, conductor_criteria


def _supply_editor_keys() -> tuple[str, ...]:
    return (
        _SUPPLY_PHASE_1_EDITOR_STATE_KEY,
        _SUPPLY_PHASE_2_EDITOR_STATE_KEY,
        _SUPPLY_PHASE_3_EDITOR_STATE_KEY,
        _SUPPLY_NEUTRAL_EDITOR_STATE_KEY,
        _SUPPLY_PHASE_NEUTRAL_VOLTAGE_EDITOR_STATE_KEY,
        _SUPPLY_PHASE_PHASE_VOLTAGE_EDITOR_STATE_KEY,
    )


def _sync_supply_editor_state(
    supply: StreamlitSupplySystemInput | None,
) -> None:
    phases = set(supply.fases_disponiveis) if supply is not None else set()
    st.session_state[_SUPPLY_PHASE_1_EDITOR_STATE_KEY] = (
        FaseAlimentacao.FASE_1 in phases
    )
    st.session_state[_SUPPLY_PHASE_2_EDITOR_STATE_KEY] = (
        FaseAlimentacao.FASE_2 in phases
    )
    st.session_state[_SUPPLY_PHASE_3_EDITOR_STATE_KEY] = (
        FaseAlimentacao.FASE_3 in phases
    )
    st.session_state[_SUPPLY_NEUTRAL_EDITOR_STATE_KEY] = (
        supply.neutro_disponivel if supply is not None else False
    )
    st.session_state[_SUPPLY_PHASE_NEUTRAL_VOLTAGE_EDITOR_STATE_KEY] = (
        float(supply.tensao_fase_neutro_v)
        if supply is not None and supply.tensao_fase_neutro_v is not None
        else 0.0
    )
    st.session_state[_SUPPLY_PHASE_PHASE_VOLTAGE_EDITOR_STATE_KEY] = (
        float(supply.tensao_fase_fase_v)
        if supply is not None and supply.tensao_fase_fase_v is not None
        else 0.0
    )


def _current_supply_system() -> StreamlitSupplySystemInput | None:
    return cast(
        StreamlitSupplySystemInput | None,
        st.session_state.get(_SUPPLY_SYSTEM_STATE_KEY),
    )


def _render_supply_system_editor(
    *,
    project_name: str,
    voltage: Decimal,
    conductor_criteria: StreamlitConductorCriteriaInput,
    environments: list[StreamlitEnvironmentInput],
) -> None:
    current_supply = _current_supply_system()

    with st.sidebar.expander("Sistema de alimentação", expanded=False):
        if current_supply is None:
            st.caption(
                "Nenhum sistema de alimentação foi declarado. Preencha os "
                "campos e salve somente quando os dados forem conhecidos."
            )
        else:
            st.caption(
                "Os valores abaixo representam o sistema atualmente salvo no "
                "projeto. Alterações só entram no projeto ao clicar em Salvar."
            )

        st.markdown("**Fases disponíveis**")
        col_f1, col_f2, col_f3 = st.columns(3)
        phase_1 = col_f1.checkbox(
            "F1",
            key=_SUPPLY_PHASE_1_EDITOR_STATE_KEY,
        )
        phase_2 = col_f2.checkbox(
            "F2",
            key=_SUPPLY_PHASE_2_EDITOR_STATE_KEY,
        )
        phase_3 = col_f3.checkbox(
            "F3",
            key=_SUPPLY_PHASE_3_EDITOR_STATE_KEY,
        )

        phases = tuple(
            phase
            for phase, selected in (
                (FaseAlimentacao.FASE_1, phase_1),
                (FaseAlimentacao.FASE_2, phase_2),
                (FaseAlimentacao.FASE_3, phase_3),
            )
            if selected
        )

        neutral_available = st.checkbox(
            "Neutro disponível",
            key=_SUPPLY_NEUTRAL_EDITOR_STATE_KEY,
        )

        phase_neutral_voltage = _decimal_from_number(
            st.number_input(
                "Tensão fase-neutro (V)",
                min_value=0.0,
                step=1.0,
                key=_SUPPLY_PHASE_NEUTRAL_VOLTAGE_EDITOR_STATE_KEY,
                disabled=not neutral_available,
                help="Informe somente quando o neutro estiver disponível.",
            )
        )

        phase_phase_voltage = _decimal_from_number(
            st.number_input(
                "Tensão fase-fase (V)",
                min_value=0.0,
                step=1.0,
                key=_SUPPLY_PHASE_PHASE_VOLTAGE_EDITOR_STATE_KEY,
                disabled=len(phases) < 2,
                help="Exige duas ou três fases disponíveis.",
            )
        )

        candidate = StreamlitSupplySystemInput(
            fases_disponiveis=phases,
            neutro_disponivel=neutral_available,
            tensao_fase_neutro_v=(phase_neutral_voltage if neutral_available else None),
            tensao_fase_fase_v=(phase_phase_voltage if len(phases) >= 2 else None),
            origem_dados=OrigemDadosAlimentacao.DECLARADA_USUARIO,
        )
        candidate_options = _supply_voltage_options(candidate)
        candidate_voltage = voltage
        if (
            voltage not in candidate_options
            and not validate_streamlit_supply_system_input(candidate)
        ):
            replacement_voltage = st.selectbox(
                "Tensão padrão para esta alimentação (V)",
                options=candidate_options,
                index=None,
                format_func=_format_voltage_option,
                placeholder="Selecione uma tensão",
                help="Ao salvar, a tensão padrão muda junto com a alimentação.",
            )
            if replacement_voltage is not None:
                candidate_voltage = replacement_voltage

        st.caption(
            "Dados salvos manualmente recebem origem 'Informado pelo usuário'. "
            "O MVP não escolhe fases nem padrão de concessionária."
        )

        col_save, col_remove = st.columns(2)
        save_clicked = col_save.button(
            "Salvar",
            type="primary",
            icon=":material/save:",
        )
        remove_clicked = col_remove.button(
            "Remover",
            icon=":material/delete:",
            disabled=current_supply is None,
        )

    if remove_clicked:
        st.session_state[_SUPPLY_SYSTEM_STATE_KEY] = None
        st.session_state[_SUPPLY_EDITOR_RESET_PENDING_STATE_KEY] = True
        _set_flash_message(
            "success",
            "Sistema de alimentação removido do projeto.",
        )
        st.rerun()

    if not save_clicked:
        return

    candidate_project = StreamlitProjectInput(
        nome=project_name,
        tensao_padrao_v=candidate_voltage,
        ambientes=tuple(environments),
        sistema_alimentacao=candidate,
        criterios_condutor=conductor_criteria,
    )

    issues = tuple(
        issue
        for issue in validate_streamlit_project_input(candidate_project)
        if issue.campo == "projeto.tensao_padrao_v"
        or issue.campo.startswith("projeto.sistema_alimentacao")
    )
    if issues:
        _show_validation_issues(issues)
        return

    # A alimentação e a tensão padrão são gravadas juntas após a validação.
    st.session_state[_PROJECT_VOLTAGE_STATE_KEY] = candidate_voltage
    st.session_state[_SUPPLY_SYSTEM_STATE_KEY] = candidate
    st.session_state[_SUPPLY_EDITOR_RESET_PENDING_STATE_KEY] = True
    _set_flash_message(
        "success",
        "Sistema de alimenta\u00e7\u00e3o salvo no projeto.",
    )
    st.rerun()


def _format_supply_phases(
    supply: StreamlitSupplySystemInput,
) -> str:
    labels = {
        FaseAlimentacao.FASE_1: "F1",
        FaseAlimentacao.FASE_2: "F2",
        FaseAlimentacao.FASE_3: "F3",
    }
    return " · ".join(labels[phase] for phase in supply.fases_disponiveis)


def _format_supply_origin(
    origin: OrigemDadosAlimentacao,
) -> str:
    if origin == OrigemDadosAlimentacao.EXEMPLO_ACADEMICO:
        return "Exemplo acadêmico"
    return "Informado pelo usuário"


def _format_optional_supply_voltage(
    value: Decimal | None,
) -> str:
    if value is None:
        return "—"
    return format_streamlit_voltage_v(value)


def _render_supply_system_summary(
    supply: StreamlitSupplySystemInput | None,
) -> None:
    with st.container(border=True):
        st.markdown("**Sistema de alimentação**")

        if supply is None:
            st.metric("Alimentação", "Não declarada")
            st.caption(
                "Nenhuma fase ou tensão foi presumida. Use o editor na barra "
                "lateral quando os dados da alimentação forem conhecidos."
            )
            return

        col_phases, col_neutral, col_origin = st.columns(3)
        col_phases.metric(
            "Fases disponíveis",
            _format_supply_phases(supply),
        )
        col_neutral.metric(
            "Neutro",
            "Disponível" if supply.neutro_disponivel else "Não disponível",
        )
        col_origin.metric(
            "Origem",
            _format_supply_origin(supply.origem_dados),
        )

        col_phase_neutral, col_phase_phase = st.columns(2)
        col_phase_neutral.metric(
            "Tensão F-N",
            _format_optional_supply_voltage(supply.tensao_fase_neutro_v),
        )
        col_phase_phase.metric(
            "Tensão F-F",
            _format_optional_supply_voltage(supply.tensao_fase_fase_v),
        )

        st.caption(
            "Dados estruturais da alimentação. A ligação dos circuitos às "
            "fases pode ser definida manualmente na aba Circuitos, sem "
            "balanceamento automático."
        )


def _render_environment_input(
    environments: list[StreamlitEnvironmentInput],
) -> None:
    st.subheader("Ambientes")
    st.caption(
        "Informe área e perímetro, adicione cargas específicas quando existirem "
        "e clique em Adicionar ambiente antes de gerar os resultados."
    )

    edit_index = _current_environment_edit_index(environments)
    current_environment = environments[edit_index] if edit_index is not None else None
    editing_other_item = (
        _current_edit_target(environments) is not None and current_environment is None
    )
    form_suffix = "new" if current_environment is None else f"edit_{edit_index}"

    if current_environment is not None:
        st.info(f"Modo edição ativo - Ambiente: {current_environment.nome}")
    elif editing_other_item:
        st.info(
            "Modo edição ativo - salve ou cancele a edição atual antes de "
            "cadastrar outro ambiente."
        )

    with st.form("environment_editor_form", border=True):
        if current_environment is None:
            st.markdown("**Adicionar novo ambiente**")
        else:
            st.markdown(f"**Modo edição ativo - Ambiente: {current_environment.nome}**")
            st.caption(
                "As cargas específicas deste ambiente são editadas na seção "
                "Cargas específicas cadastradas."
            )
            if any(
                measurement != _decimal_from_number(float(measurement))
                for measurement in (
                    current_environment.area_m2,
                    current_environment.perimetro_m,
                )
            ):
                st.caption(
                    "Medidas não alteradas preservam a precisão original do projeto."
                )

        col_name, col_type = st.columns(2)
        with col_name:
            name = st.text_input(
                "Nome do ambiente",
                value=current_environment.nome if current_environment else "Sala",
                help="Obrigatório para identificar resultados por ambiente.",
                key=f"environment_name_{form_suffix}",
                max_chars=MAX_JSON_TEXT_LENGTH,
            )
        with col_type:
            environment_options = tuple(TipoAmbiente)
            environment_type = st.selectbox(
                "Tipo",
                options=environment_options,
                index=environment_options.index(
                    current_environment.tipo
                    if current_environment
                    else TipoAmbiente.SALA
                ),
                format_func=format_streamlit_label,
                key=f"environment_type_{form_suffix}",
                help=(
                    "Use 'Cozinha-área de serviço' para esse ambiente integrado. "
                    "Selecione 'Análogo ao grupo cozinha/serviço' somente quando a "
                    "classificação técnica do projeto justificar a analogia. "
                    "'Outro' continua usando a regra geral e requer revisão."
                ),
            )

        col_area, col_perimeter = st.columns(2)
        with col_area:
            area = _decimal_from_number(
                st.number_input(
                    "Área (m²)",
                    min_value=0.0,
                    value=(
                        float(current_environment.area_m2)
                        if current_environment
                        else 12.0
                    ),
                    step=0.5,
                    key=f"environment_area_{form_suffix}",
                ),
                original=(current_environment.area_m2 if current_environment else None),
            )
        with col_perimeter:
            perimeter = _decimal_from_number(
                st.number_input(
                    "Perímetro (m)",
                    min_value=0.0,
                    value=(
                        float(current_environment.perimetro_m)
                        if current_environment
                        else 14.0
                    ),
                    step=0.5,
                    key=f"environment_perimeter_{form_suffix}",
                ),
                original=(
                    current_environment.perimetro_m if current_environment else None
                ),
            )

        declared_points = st.number_input(
            "Total de pontos TUG previstos",
            min_value=1,
            max_value=MAX_LOAD_QUANTITY,
            step=1,
            value=(
                current_environment.quantidade_pontos_tug_prevista
                if current_environment
                else None
            ),
            placeholder="Não informado: usar estimativa mínima",
            key=f"environment_tug_points_{form_suffix}",
            help=(
                "Informe o total de pontos físicos, incluindo os mínimos. "
                "Não são módulos nem unidades de carga. "
                "Deixe vazio para manter a estimativa."
            ),
        )
        analogy_justification = st.text_area(
            "Justificativa de analogia",
            value=(
                current_environment.justificativa_analogia or ""
                if current_environment
                else ""
            ),
            max_chars=500,
            key=f"environment_analogy_{form_suffix}",
            help=(
                "Obrigatória antes de calcular um ambiente análogo ao grupo "
                "cozinha/serviço. Será preservada no projeto e nos relatórios."
            ),
        )

        loads = current_environment.cargas if current_environment else ()

        submitted = st.form_submit_button(
            "Salvar alterações" if current_environment else "Adicionar ambiente",
            type="primary",
            disabled=editing_other_item,
        )
        cancelled = (
            st.form_submit_button("Cancelar edição") if current_environment else False
        )

    if cancelled:
        _clear_edit_state()
        _set_flash_message("info", "Edição de ambiente cancelada.")
        st.rerun()

    if not submitted:
        return

    candidate = StreamlitEnvironmentInput(
        nome=name,
        tipo=environment_type,
        area_m2=area,
        perimetro_m=perimeter,
        cargas=loads,
        quantidade_pontos_tug_prevista=declared_points,
        justificativa_analogia=analogy_justification.strip() or None,
    )
    try:
        updated_environments = (
            add_streamlit_environment(environments, candidate)
            if edit_index is None
            else replace_streamlit_environment(environments, edit_index, candidate)
        )
    except StreamlitInputValidationError as exc:
        _show_validation_issues(exc.issues)
        return

    _replace_environment_state(environments, updated_environments)
    if edit_index is None:
        st.session_state[_LOAD_CREATE_ENVIRONMENT_INDEX_STATE_KEY] = (
            len(updated_environments) - 1
        )
        _set_flash_message("success", "Ambiente adicionado ao projeto.")
        st.rerun()

    _clear_edit_state()
    _set_flash_message("success", "Ambiente atualizado com sucesso.")
    st.rerun()


def _render_load_fields(
    index: int,
    *,
    key_prefix: str,
    initial_load: StreamlitLoadInput | None = None,
) -> StreamlitLoadInput:
    st.markdown(f"**Carga específica {index + 1}**")
    col_name, col_type = st.columns(2)
    with col_name:
        name = st.text_input(
            "Nome da carga",
            value=initial_load.nome if initial_load else "Forno elétrico",
            help="Obrigatório para identificar a TUE ou equipamento específico.",
            key=f"{key_prefix}_name_{index}",
            max_chars=MAX_JSON_TEXT_LENGTH,
        )
    with col_type:
        load_type_options: tuple[TipoCarga, ...] = (
            TipoCarga.TUE,
            TipoCarga.EQUIPAMENTO_ESPECIFICO,
        )
        if initial_load is not None and initial_load.tipo not in load_type_options:
            # Keep legacy input editable without silently reclassifying its units.
            load_type_options = (initial_load.tipo,)
        load_type = st.selectbox(
            "Tipo da carga",
            options=load_type_options,
            index=load_type_options.index(initial_load.tipo) if initial_load else 0,
            format_func=format_streamlit_label,
            key=f"{key_prefix}_type_{index}",
        )

    if initial_load is not None and initial_load.tipo == TipoCarga.TUG:
        st.caption(
            "Esta TUG legada registra unidades de carga, não pontos físicos. "
            "Reconcilie seu conteúdo antes de informar um total de pontos no ambiente."
        )
    col_power, col_quantity, col_voltage = st.columns(3)
    with col_power:
        power = _decimal_from_number(
            st.number_input(
                "Potência aparente unitária (VA)",
                min_value=0.0,
                value=float(initial_load.potencia_va) if initial_load else 2200.0,
                step=100.0,
                key=f"{key_prefix}_power_{index}",
            )
        )
    with col_quantity:
        quantity = int(
            st.number_input(
                "Quantidade",
                min_value=0,
                max_value=MAX_LOAD_QUANTITY,
                value=initial_load.quantidade if initial_load else 1,
                step=1,
                key=f"{key_prefix}_quantity_{index}",
            )
        )
    with col_voltage:
        inform_voltage = st.checkbox(
            "Informar tensão da carga",
            value=initial_load.tensao_v is not None if initial_load else True,
            key=f"{key_prefix}_inform_voltage_{index}",
        )
        voltage = (
            _decimal_from_number(
                st.number_input(
                    "Tensão da carga (V)",
                    min_value=0.0,
                    value=(
                        float(initial_load.tensao_v)
                        if initial_load and initial_load.tensao_v is not None
                        else 220.0
                    ),
                    step=1.0,
                    key=f"{key_prefix}_voltage_{index}",
                )
            )
            if inform_voltage
            else None
        )

    return StreamlitLoadInput(
        nome=name,
        tipo=load_type,
        potencia_va=power,
        quantidade=quantity,
        tensao_v=voltage,
    )


def _render_environment_table(
    environments: list[StreamlitEnvironmentInput],
) -> None:
    if not environments:
        st.info(
            "Nenhum ambiente cadastrado. Cadastre o primeiro ambiente para "
            "iniciar o projeto."
        )
        return

    rows = []
    for ambiente in environments:
        rows.append(
            {
                "Ambiente": ambiente.nome,
                "Tipo": format_streamlit_label(ambiente.tipo),
                "Área (m²)": format_streamlit_area_m2(ambiente.area_m2),
                "Perímetro (m)": format_streamlit_length_m(ambiente.perimetro_m),
                "Pontos TUG previstos": (
                    str(ambiente.quantidade_pontos_tug_prevista)
                    if ambiente.quantidade_pontos_tug_prevista is not None
                    else "Não informado"
                ),
                "Origem dos pontos": (
                    "Declarada"
                    if ambiente.quantidade_pontos_tug_prevista is not None
                    else "Mínima estimada"
                ),
                "Justificativa de analogia": ambiente.justificativa_analogia
                or "Não informada",
                "Cargas específicas": summarize_streamlit_loads(ambiente.cargas),
            }
        )
    st.dataframe(rows, width="stretch", hide_index=True)
    if any(
        item.tipo == TipoAmbiente.ANALOGO_COZINHA_SERVICO
        and not item.justificativa_analogia
        for item in environments
    ):
        st.warning(
            "Há ambiente análogo sem justificativa. Edite o cadastro "
            "antes de gerar resultados."
        )
    _render_environment_actions(environments)
    _render_add_load_to_environment(environments)
    _render_load_actions(environments)
    _render_load_editor(environments)


def _render_environment_actions(
    environments: list[StreamlitEnvironmentInput],
) -> None:
    with st.container(border=True):
        st.markdown("**Editar ou remover ambiente cadastrado**")
        active_edit = _has_active_edit(environments)
        if active_edit:
            st.info(
                "Modo edição ativo - salve ou cancele a edição atual antes de "
                "editar ou remover outro ambiente."
            )
        _clear_out_of_range_index(
            _ENVIRONMENT_ACTION_INDEX_STATE_KEY, len(environments)
        )
        selected_index = int(
            st.selectbox(
                "Selecionar ambiente",
                options=range(len(environments)),
                format_func=lambda index: environments[index].nome,
                key=_ENVIRONMENT_ACTION_INDEX_STATE_KEY,
            )
        )

        col_edit, col_remove = st.columns(2)
        if col_edit.button(
            "Editar ambiente selecionado",
            icon=":material/edit:",
            disabled=active_edit,
        ):
            _set_environment_edit_target(selected_index)
            _set_flash_message(
                "info",
                "Modo edição ativo - ajuste o ambiente no formulário e salve "
                "as alterações.",
            )
            st.rerun()

        if col_remove.button(
            "Remover ambiente selecionado",
            icon=":material/delete:",
            disabled=active_edit,
        ):
            try:
                updated_environments = remove_streamlit_environment(
                    environments,
                    selected_index,
                )
            except StreamlitInputValidationError as exc:
                _show_validation_issues(exc.issues)
                return

            removed_name = environments[selected_index].nome
            _replace_environment_state(environments, updated_environments)
            _clear_edit_state()
            _set_flash_message(
                "success",
                f"Ambiente removido com sucesso: {removed_name}.",
            )
            st.rerun()


def _render_add_load_to_environment(
    environments: list[StreamlitEnvironmentInput],
) -> None:
    if not environments:
        return

    load_targets = _specific_load_targets(environments)
    environment_key = _LOAD_CREATE_ENVIRONMENT_INDEX_STATE_KEY
    st.session_state.setdefault(environment_key, 0)
    _clear_out_of_range_index(environment_key, len(environments))

    with st.container(border=True):
        st.markdown("**Adicionar carga específica/TUE a ambiente existente**")
        active_edit = _has_active_edit(environments)
        st.caption(
            "Use esta seção para incluir uma ou mais TUEs sem cadastrar outro "
            "ambiente."
        )
        if active_edit:
            st.info(
                "Modo edição ativo - salve ou cancele a edição atual antes de "
                "adicionar nova carga."
            )
        st.metric("Cargas específicas cadastradas", len(load_targets))

        with st.form("specific_load_add_form", border=False):
            environment_index = int(
                st.selectbox(
                    "Ambiente da carga",
                    options=range(len(environments)),
                    format_func=lambda index: environments[index].nome,
                    key=environment_key,
                )
            )
            load = _render_load_fields(
                0,
                key_prefix="existing_specific_load",
            )
            submitted = st.form_submit_button(
                "Adicionar carga específica",
                type="primary",
                disabled=active_edit,
            )

    if not submitted:
        return

    try:
        updated_environments = add_streamlit_load(
            environments,
            environment_index,
            load,
        )
    except StreamlitInputValidationError as exc:
        _show_validation_issues(exc.issues)
        return

    _replace_environment_state(environments, updated_environments)
    _clear_edit_state()
    _set_flash_message("success", f"Carga específica adicionada: {load.nome}.")
    st.rerun()


def _render_load_actions(environments: list[StreamlitEnvironmentInput]) -> None:
    load_targets = _specific_load_targets(environments)
    with st.container(border=True):
        st.markdown("**Cargas específicas cadastradas**")
        if not load_targets:
            st.info(
                "Nenhuma carga específica/TUE cadastrada. Você pode adicionar "
                "equipamentos como chuveiro, forno ou ar-condicionado, ou "
                "continuar caso o projeto não possua cargas específicas."
            )
            return
        active_edit = _has_active_edit(environments)
        if active_edit:
            st.info(
                "Modo edição ativo - salve ou cancele a edição atual antes de "
                "editar ou remover outra carga."
            )

        _clear_out_of_range_index(_LOAD_ACTION_INDEX_STATE_KEY, len(load_targets))
        selected_target_index = int(
            st.selectbox(
                "Selecionar carga específica/TUE",
                options=range(len(load_targets)),
                format_func=lambda index: _format_load_target(
                    environments,
                    load_targets[index],
                ),
                key=_LOAD_ACTION_INDEX_STATE_KEY,
            )
        )
        environment_index, load_index = load_targets[selected_target_index]

        col_edit, col_remove = st.columns(2)
        if col_edit.button(
            "Editar carga selecionada",
            icon=":material/edit:",
            disabled=active_edit,
        ):
            _set_load_edit_target(environment_index, load_index)
            _set_flash_message(
                "info",
                "Modo edição ativo - ajuste a carga específica no formulário "
                "abaixo e salve as alterações.",
            )
            st.rerun()

        if col_remove.button(
            "Remover carga selecionada",
            icon=":material/delete:",
            disabled=active_edit,
        ):
            try:
                updated_environments = remove_streamlit_load(
                    environments,
                    environment_index,
                    load_index,
                )
            except StreamlitInputValidationError as exc:
                _show_validation_issues(exc.issues)
                return

            removed_load = environments[environment_index].cargas[load_index]
            _replace_environment_state(environments, updated_environments)
            _clear_edit_state()
            _set_flash_message(
                "success",
                f"Carga removida com sucesso: {removed_load.nome}.",
            )
            st.rerun()


def _render_load_editor(environments: list[StreamlitEnvironmentInput]) -> None:
    target = _current_load_edit_target(environments)
    if target is None:
        return

    environment_index, load_index = target
    environment = environments[environment_index]
    current_load = environment.cargas[load_index]

    st.info(f"Modo edição ativo - Carga específica/TUE: {current_load.nome}")
    st.caption(f"Ambiente: {environment.nome}")

    with st.form("specific_load_editor_form", border=True):
        st.markdown(
            f"**Modo edição ativo - Carga específica/TUE: {current_load.nome}**"
        )
        st.caption(f"Ambiente associado: {environment.nome}")
        edited_load = _render_load_fields(
            load_index,
            key_prefix=f"edit_specific_load_{environment_index}_{load_index}",
            initial_load=current_load,
        )
        submitted = st.form_submit_button("Salvar alterações", type="primary")
        cancelled = st.form_submit_button("Cancelar edição")

    if cancelled:
        _clear_edit_state()
        _set_flash_message("info", "Edição de carga cancelada.")
        st.rerun()

    if not submitted:
        return

    issues = validate_streamlit_load_input(edited_load)
    if issues:
        _show_validation_issues(issues)
        return

    try:
        updated_environments = replace_streamlit_load(
            environments,
            environment_index,
            load_index,
            edited_load,
        )
    except StreamlitInputValidationError as exc:
        _show_validation_issues(exc.issues)
        return

    _replace_environment_state(environments, updated_environments)
    _clear_edit_state()
    _set_flash_message("success", "Carga atualizada com sucesso.")
    st.rerun()


def _render_execution(
    project_input: StreamlitProjectInput,
    result_state: StreamlitResultState,
) -> None:
    with st.container(border=True):
        st.subheader("Gerar resultados")
        st.caption(
            "Executa o fluxo determinístico já implementado e atualiza as abas "
            "de previsão, gráficos, circuitos, condutores e relatórios."
        )
        if result_state == StreamlitResultState.DESATUALIZADOS:
            st.warning(
                "Os dados do projeto foram alterados após a última geração. "
                "Gere os resultados novamente para atualizar tabelas, gráficos "
                "e exportações."
            )
        if not project_input.ambientes:
            st.info(
                "Adicione ao menos um ambiente para habilitar a geração dos "
                "resultados."
            )

        if st.button("Gerar resultados do projeto", type="primary"):
            issues = validate_streamlit_project_input(project_input)
            if issues:
                _show_validation_issues(issues)
                return

            try:
                result = execute_streamlit_mvp_flow(
                    project_input,
                    gerado_em=datetime.now(UTC),
                )
            except StreamlitInputValidationError as exc:
                _show_validation_issues(exc.issues)
                return
            except OutletPointReviewRequiredError as exc:
                st.error(escape_markdown_user_text(str(exc)))
                return
            except Exception as exc:
                _show_unexpected_error(
                    PresentationOperation.GENERATE_RESULTS,
                    exc,
                )
                return

            st.session_state[_RESULT_STATE_KEY] = result
            st.session_state[_RESULT_INPUT_SIGNATURE_STATE_KEY] = (
                build_streamlit_input_signature(project_input)
            )
            _clear_circuit_connection_editor_state()
            reset_upstream_editor(_UPSTREAM_VOLTAGE_DROP_STATE_KEY)
            _set_flash_message("success", "Resultados do projeto gerados com sucesso.")
            st.rerun()


def _render_result(
    result: StreamlitFlowResult | None,
    result_state: StreamlitResultState,
) -> None:
    st.subheader("Resultados")
    if result_state == StreamlitResultState.NAO_GERADOS:
        st.info(
            "Os resultados ainda não foram gerados. Revise os dados e clique em "
            "Gerar resultados do projeto."
        )
        st.info("Os gráficos ficam disponíveis depois que os resultados forem gerados.")
        st.info(
            "As exportações CSV ficam disponíveis depois que os resultados forem "
            "gerados."
        )
        return

    if not can_display_streamlit_outputs(result_state) or result is None:
        st.warning(
            "Os dados do projeto foram alterados após a última geração. Gere os "
            "resultados novamente para atualizar tabelas, gráficos e exportações."
        )
        st.info(
            "Gráficos, revisão, CSV, memorial, materiais e relatório ficam "
            "ocultos até uma nova geração de resultados."
        )
        return

    st.caption(
        "Use as abas para explicar o caminho do MVP: previsão, visualização, "
        "circuitos lógicos, bloqueios, revisão técnica e relatórios preliminares."
    )
    col_power, col_circuits, col_blocks = st.columns(3)
    col_power.metric(
        "Potência prevista",
        format_streamlit_power_va(result.previsao_carga.potencia_total),
    )
    col_circuits.metric("Circuitos sugeridos", len(result.divisao_circuitos.circuitos))
    col_blocks.metric(
        "Condutores pendentes",
        sum(
            1
            for status in result.status_dimensionamento_condutores
            if status.status.value == "bloqueado"
        ),
    )
    _render_demonstration_progress(result)
    _render_result_guidance()
    _render_csv_exports(result)

    tabs = st.tabs(
        [
            "Previsão",
            "Gráficos",
            "Circuitos",
            "Condutores",
            "Revisar projeto",
            "Memorial",
            "Materiais",
            "Relatório",
        ]
    )
    with tabs[0]:
        _render_forecast(result)
    with tabs[1]:
        _render_charts(result)
    with tabs[2]:
        _render_circuits(result)
    with tabs[3]:
        _render_conductors(result)
    with tabs[4]:
        _render_review(result.revisao)
    with tabs[5]:
        _render_markdown_output(
            result.memorial_markdown,
            PresentationOperation.RENDER_MEMORIAL,
        )
    with tabs[6]:
        _render_markdown_output(
            result.lista_materiais_markdown,
            PresentationOperation.RENDER_MATERIALS,
        )
    with tabs[7]:
        _render_markdown_output(
            result.relatorio_consolidado_markdown,
            PresentationOperation.RENDER_CONSOLIDATED_REPORT,
        )


def _render_demonstration_progress(
    result: StreamlitFlowResult,
) -> None:
    environment_count = len(result.previsao_carga.ambientes)
    specific_load_count = len(result.pacote_relatorios.memorial_calculo.cargas)
    circuit_count = len(result.divisao_circuitos.circuitos)

    with st.container(border=True):
        st.markdown("**Progresso visível para acompanhamento**")
        st.caption(
            "Esta versão já transforma os dados cadastrados em resultados, "
            "visualizações, revisão técnica e documentos preliminares."
        )
        col_environments, col_loads, col_circuits = st.columns(3)
        col_environments.metric(
            "Ambientes processados",
            environment_count,
        )
        col_loads.metric(
            "Cargas específicas",
            specific_load_count,
        )
        col_circuits.metric(
            "Circuitos organizados",
            circuit_count,
        )
        st.caption(
            "A ligação de cada circuito ao sistema de alimentação já pode ser "
            "declarada manualmente na aba Circuitos, sem escolha ou "
            "balanceamento automático de fases."
        )


def _render_result_guidance() -> None:
    with st.expander("Como ler estes resultados", expanded=False):
        st.markdown(
            "- **Previsão** mostra as cargas mínimas e cargas específicas já "
            "declaradas.\n"
            "- **Gráficos** transforma os mesmos resultados em visualizações "
            "rápidas para apresentação.\n"
            "- **Circuitos** mostra o agrupamento lógico e permite registrar "
            "ligações manuais às fases, sem recalcular corrente, proteção ou "
            "condutor final.\n"
            "- **Condutores** registra o bloqueio por ausência de dados "
            "oficiais/licenciados parametrizados.\n"
            "- **Revisar projeto** organiza achados, fontes, evidências, "
            "hipóteses e dependências sem recalcular o motor.\n"
            "- **Memorial**, **Materiais** e **Relatório** são saídas "
            "preliminares para revisão técnica."
        )


def _render_review(
    review: StreamlitReviewView,
) -> None:
    try:
        _render_review_content(review)
    except Exception as exc:
        _show_unexpected_error(PresentationOperation.RENDER_REVIEW, exc)


def _render_governance_gate(gate: StreamlitGovernanceGateView) -> None:
    with st.container(border=True):
        st.markdown("**Marco histórico da fundação — pré-Fase 24A**")
        st.caption(
            "Este registro preserva o gate de governança usado antes do início "
            "da Fase 24A. Seu resultado representa aquele checkpoint histórico "
            "e não define a próxima fase do desenvolvimento. Não "
            "representa aprovação normativa ou profissional."
        )
        if gate.status == "liberado":
            st.toast(gate.mensagem)
        elif gate.status == "bloqueado":
            st.error(gate.mensagem)
        else:
            st.warning(gate.mensagem)

        col_approved, col_pending, col_blocked = st.columns(3)
        col_approved.metric("Verificações do marco aprovadas", gate.aprovadas)
        col_pending.metric("Verificações do marco pendentes", gate.pendentes)
        col_blocked.metric("Verificações do marco bloqueadas", gate.bloqueadas)
        st.caption(
            f"Estado registrado no marco: {gate.status_rotulo}. "
            f"Destino histórico: {gate.release_target}."
        )
        with st.expander(
            "Detalhes das verificações do marco histórico",
            expanded=False,
        ):
            st.dataframe(
                build_streamlit_governance_table_rows(gate.verificacoes),
                width="stretch",
                hide_index=True,
                column_config={
                    "Verificação": st.column_config.TextColumn(
                        "Verificação",
                        width="medium",
                    ),
                    "Estado": st.column_config.TextColumn(
                        "Estado",
                        width="small",
                    ),
                    "Descrição": st.column_config.TextColumn(
                        "Descrição",
                        width="large",
                    ),
                },
            )


def _render_review_traceability(
    review: StreamlitReviewView,
) -> None:
    with st.expander("Governança e rastreabilidade", expanded=False):
        st.caption(
            f"Ruleset: {review.ruleset_id} — versão {review.ruleset_version} — "
            f"estado {review.ruleset_status_rotulo}."
        )
        st.caption(
            f"Contrato da revisão: {review.review_schema_version}. "
            f"Fingerprint: {review.fingerprint_algorithm}."
        )
        st.caption(
            "O hash identifica conteúdo versionado e o fingerprint identifica "
            "os dados técnicos considerados. Nenhum deles certifica correção "
            "ou conformidade normativa."
        )
        st.markdown("**Hash do ruleset**")
        st.code(review.ruleset_content_hash)
        st.markdown("**Fingerprint do projeto**")
        st.code(review.fingerprint_digest)
        st.markdown("**Identificação técnica do projeto**")
        st.code(review.identificacao_tecnica_projeto)
        st.markdown("**Fontes controladas**")
        for source in review.fontes:
            st.markdown(
                f"- **{source.titulo}** — {source.edicao}; "
                f"estado: {source.status_rotulo}; "
                f"referência: `{source.referencia_controlada}`."
            )


def _render_review_content(
    review: StreamlitReviewView,
) -> None:
    st.markdown("**Revisão normativa do escopo implementado**")
    st.warning(
        "Esta revisão apresenta verificações determinísticas dentro do escopo "
        "implementado. Ela não representa certificação, aprovação profissional "
        "ou declaração de conformidade normativa integral."
    )
    st.caption(
        "Os estados abaixo vêm do caso de uso de revisão. A interface apenas "
        "organiza os achados e não recalcula regras elétricas."
    )
    st.info(
        "A revisão humana permanece externa ao aplicativo nesta versão. A "
        "interface é somente leitura e não registra identidade, decisão ou "
        "assinatura de revisor."
    )
    st.caption(
        "Identificadores e hashes servem somente para rastreabilidade; "
        "não são alegações de conformidade."
    )

    summary = review.resumo
    col_total, col_met, col_pending = st.columns(3)
    col_total.metric("Total de achados", summary.total)
    col_met.metric("Achados atendidos", summary.atendidos)
    col_pending.metric("Achados pendentes", summary.pendentes)

    col_not_met, col_blocked, col_not_applicable = st.columns(3)
    col_not_met.metric(
        "Achados não atendidos",
        summary.nao_atendidos,
    )
    col_blocked.metric(
        "Achados bloqueados",
        summary.bloqueados,
    )
    col_not_applicable.metric(
        "Achados não aplicáveis",
        summary.nao_aplicaveis,
    )

    col_status, col_severity = st.columns(2)
    with col_status:
        status_filter = st.selectbox(
            "Filtrar achados por estado",
            options=REVIEW_STATUS_FILTER_OPTIONS,
            format_func=format_review_status_filter,
            key="eletrocopilot_review_status_filter",
        )
    with col_severity:
        severity_filter = st.selectbox(
            "Filtrar achados por severidade",
            options=REVIEW_SEVERITY_FILTER_OPTIONS,
            format_func=format_review_severity_filter,
            key="eletrocopilot_review_severity_filter",
        )

    filtered_findings = filter_streamlit_review_findings(
        review.achados,
        status=status_filter,
        severidade=severity_filter,
    )
    st.caption(
        f"Exibindo {len(filtered_findings)} de {summary.total} achados estruturados."
    )

    if filtered_findings:
        st.dataframe(
            build_streamlit_review_table_rows(filtered_findings),
            width="stretch",
            hide_index=True,
            column_config={
                "Achado": st.column_config.TextColumn(
                    "Achado",
                    width="large",
                ),
                "Estado": st.column_config.TextColumn(
                    "Estado",
                    width="small",
                ),
                "Severidade": st.column_config.TextColumn(
                    "Severidade",
                    width="small",
                ),
                "Alvo": st.column_config.TextColumn(
                    "Alvo",
                    width="large",
                ),
                "Revisão humana": st.column_config.TextColumn(
                    "Revisão humana",
                    width="medium",
                ),
            },
        )
    else:
        st.info("Nenhum achado corresponde aos filtros selecionados.")

    for finding in filtered_findings:
        title = (
            f"{finding.status_rotulo} · {finding.severidade_rotulo} — "
            f"{finding.titulo}"
        )
        with st.expander(title, expanded=False):
            st.write(finding.descricao)
            st.caption(
                f"Alvo: {finding.alvo_tipo_rotulo} — "
                f"{finding.alvo_rotulo or finding.alvo_identificacao}."
            )
            st.caption(f"Revisão humana: {finding.estado_revisao_rotulo}.")
            st.caption(
                "Identificadores técnicos servem para rastreabilidade e não "
                "são alegações de conformidade."
            )
            st.code(
                f"Achado: {finding.identificacao}\n"
                f"Capacidade: {finding.capacidade_id}\n"
                f"Alvo: {finding.alvo_identificacao}"
            )

            st.markdown("**Fontes**")
            for source in finding.fontes:
                st.markdown(
                    f"- {source.titulo} — {source.edicao} " f"({source.status_rotulo})."
                )

            st.markdown("**Evidências**")
            for evidence in finding.evidencias:
                st.markdown(
                    f"- **{evidence.tipo_rotulo}:** {evidence.descricao} "
                    f"Referência: `{evidence.referencia}`."
                )
                if evidence.sha256_digest is not None:
                    st.code(evidence.sha256_digest)

            if finding.hipoteses:
                st.markdown("**Hipóteses e limites**")
                for assumption in finding.hipoteses:
                    st.markdown(f"- {assumption.descricao}")

            if finding.dependencias_bloqueantes:
                st.markdown("**Dependências bloqueantes**")
                for dependency in finding.dependencias_bloqueantes:
                    st.warning(f"{dependency.tipo_rotulo}: {dependency.descricao}")


def _render_post_24c_technical_state(
    state: StreamlitPost24CTechnicalStateView,
) -> None:
    st.markdown("**Estado técnico atual pós-24C**")
    st.caption(
        "Leitura técnica do estado atualmente implementado. Não é revisão "
        "normativa, certificação ou aprovação profissional."
    )
    cols = st.columns(4)
    cols[0].metric("Sistema de alimentação", state.supply_status_label)
    cols[1].metric("Circuitos atuais", state.circuit_count)
    cols[2].metric("Plano de ligações", state.plan_freshness_label)
    cols[3].metric("Corrente conforme ligação", state.current_result_status_label)
    cols = st.columns(4)
    cols[0].metric("Circuitos associados", state.associated_circuit_count)
    cols[1].metric("Sem associação", state.without_association_count)
    cols[2].metric("Correntes calculadas", state.calculated_current_count)
    cols[3].metric("Correntes pendentes", state.pending_current_count)
    st.caption(
        f"Fases disponíveis: {state.phases_label}. Neutro: {state.neutral_label}. "
        f"F-N: {state.phase_neutral_voltage_label}; "
        f"F-F: {state.phase_phase_voltage_label}."
    )
    if not state.has_plan:
        st.info("Nenhuma ligação manual foi registrada; o plano não está definido.")
    if state.circuits_without_association:
        st.caption(
            "Circuitos sem associação: "
            + ", ".join(state.circuits_without_association)
            + "."
        )
    if state.has_current_result:
        st.caption(
            "Correntes calculadas: "
            + (", ".join(state.calculated_current_circuit_ids) or "nenhuma")
            + ". Pendentes: "
            + (", ".join(state.pending_current_circuit_ids) or "nenhuma")
            + "."
        )
    with st.expander("Rastreabilidade técnica pós-24C", expanded=False):
        st.caption(
            "Fingerprints e digests são identificadores de rastreabilidade, "
            "não selos de conformidade."
        )
        st.markdown(f"**Schema do read model:** {state.schema_version}")
        st.markdown("**Fingerprint atual**")
        st.code(state.fingerprint_digest)
        st.markdown("**Digest do plano**")
        st.code(state.connection_plan_digest or "Plano não definido")
        st.markdown("**State digest**")
        st.code(state.state_digest)
        if state.calculation_fingerprint_matches is not None:
            st.caption(
                "Freshness reproduz\u00edvel \u2014 fingerprint: "
                f"{_format_optional_bool(state.calculation_fingerprint_matches)}; "
                "plano: "
                f"{_format_optional_bool(state.connection_plan_digest_matches)}; "
                "estado: "
                f"{_format_optional_bool(state.state_digest_matches)}."
            )


def _format_optional_bool(value: bool | None) -> str:
    if value is None:
        return "N\u00e3o avali\u00e1vel"
    return "Sim" if value else "N\u00e3o"


def _render_csv_exports(result: StreamlitFlowResult) -> None:
    with st.expander("Exportar tabelas CSV", expanded=False):
        st.subheader("Exportar CSV")
        st.caption(
            "CSV é uma saída tabular para conferência em planilhas. Para salvar "
            "e carregar projeto, continue usando JSON local."
        )
        try:
            csv_payloads = _build_csv_export_payloads(result)
        except Exception as exc:
            _show_unexpected_error(PresentationOperation.EXPORT_CSV, exc)
            return

        st.caption(
            "O CSV de correntes contém os valores de referência da geração dos "
            "resultados. Ele não inclui as correntes calculadas pelo plano manual "
            "de ligações, exibidas em Circuitos e fases."
        )
        load_forecast_csv, circuits_csv, currents_csv, materials_csv = csv_payloads
        col_forecast, col_circuits = st.columns(2)
        col_forecast.download_button(
            "Baixar quadro de cargas CSV",
            data=load_forecast_csv,
            file_name=LOAD_FORECAST_CSV_FILE_NAME,
            mime=STREAMLIT_CSV_MIME_TYPE,
            icon=":material/download:",
            width="stretch",
            key="eletrocopilot_download_load_forecast_csv",
            on_click="ignore",
        )
        col_circuits.download_button(
            "Baixar circuitos CSV",
            data=circuits_csv,
            file_name=CIRCUITS_CSV_FILE_NAME,
            mime=STREAMLIT_CSV_MIME_TYPE,
            icon=":material/download:",
            width="stretch",
            key="eletrocopilot_download_circuits_csv",
            on_click="ignore",
        )
        col_currents, col_materials = st.columns(2)
        col_currents.download_button(
            "Baixar correntes de referência CSV",
            data=currents_csv,
            file_name=CURRENTS_CSV_FILE_NAME,
            mime=STREAMLIT_CSV_MIME_TYPE,
            icon=":material/download:",
            width="stretch",
            key="eletrocopilot_download_currents_csv",
            on_click="ignore",
        )
        col_materials.download_button(
            "Baixar materiais CSV",
            data=materials_csv,
            file_name=PRELIMINARY_MATERIALS_CSV_FILE_NAME,
            mime=STREAMLIT_CSV_MIME_TYPE,
            icon=":material/download:",
            width="stretch",
            key="eletrocopilot_download_materials_csv",
            on_click="ignore",
        )


def _build_csv_export_payloads(
    result: StreamlitFlowResult,
) -> tuple[bytes, bytes, bytes, bytes]:
    return (
        export_load_forecast_csv(result),
        export_circuits_csv(result),
        export_currents_csv(result),
        export_preliminary_materials_csv(result),
    )


def _render_memorial_download(markdown: str) -> None:
    panel = st.expander(
        "Exportar memorial em PDF",
        key="eletrocopilot_memorial_pdf_panel",
        on_change="rerun",
    )
    if not panel.open:
        return

    with panel:
        try:
            data = build_memorial_pdf(markdown)
        except Exception as exc:
            _show_unexpected_error(PresentationOperation.EXPORT_MEMORIAL_PDF, exc)
            return

        st.download_button(
            "Baixar memorial PDF",
            data=data,
            file_name="eletrocopilot-memorial-preliminar.pdf",
            mime="application/pdf",
            icon=":material/download:",
            width="stretch",
            on_click="ignore",
        )


def _render_markdown_output(
    markdown: str,
    operation: PresentationOperation,
) -> None:
    try:
        with st.container(border=True):
            st.caption(
                "Documento preliminar para leitura e revisão. "
                "Os dados técnicos de origem não são recalculados nesta aba."
            )
            st.markdown(_compact_markdown_headings(markdown))
    except Exception as exc:
        _show_unexpected_error(operation, exc)


def _compact_markdown_headings(markdown: str) -> str:
    lines: list[str] = []
    inside_fence = False

    for line in markdown.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            inside_fence = not inside_fence
            lines.append(line)
            continue

        if not inside_fence:
            leading = line[: len(line) - len(stripped)]
            heading_size = len(stripped) - len(stripped.lstrip("#"))
            if (
                1 <= heading_size <= 5
                and len(stripped) > heading_size
                and stripped[heading_size] == " "
            ):
                line = leading + "#" * (heading_size + 1) + stripped[heading_size:]

        lines.append(line)

    return "".join(lines)


def _render_forecast(result: StreamlitFlowResult) -> None:
    rows = [
        {
            "Ambiente": item.ambiente.nome,
            "Iluminação (VA)": format_streamlit_power_va(item.potencia_iluminacao),
            "TUG mínima (pontos)": item.quantidade_minima_tug,
            "TUG (pontos)": item.quantidade_tug,
            "Origem dos pontos": (
                "Declarada"
                if item.origem_quantidade_tug == "declarada"
                else "Mínima estimada"
            ),
            "Total abrangido contém estimativa": (
                "Sim"
                if item.total_abrangido_contem_estimativa
                else (
                    "Não"
                    if item.total_abrangido_contem_estimativa is not None
                    else "Não se aplica"
                )
            ),
            "TUG (VA)": format_streamlit_power_va(item.potencia_tug),
            "TUE/equipamentos (VA)": (
                format_streamlit_power_va(item.potencia_cargas_especificas)
                if item.potencia_cargas_especificas is not None
                else "Não declarada"
            ),
            "Total (VA)": format_streamlit_power_va(item.potencia_total),
        }
        for item in result.previsao_carga.ambientes
    ]
    st.dataframe(
        rows,
        width="stretch",
        hide_index=True,
        column_config={
            "Ambiente": st.column_config.TextColumn(
                "Ambiente",
                width="medium",
            ),
            "Iluminação (VA)": st.column_config.TextColumn(
                "Iluminação (VA)",
                width="small",
            ),
            "TUG (pontos)": st.column_config.NumberColumn(
                "TUG (pontos)",
                width="small",
            ),
            "TUG (VA)": st.column_config.TextColumn(
                "TUG (VA)",
                width="small",
            ),
            "TUE/equipamentos (VA)": st.column_config.TextColumn(
                "TUE/equipamentos (VA)",
                width="medium",
            ),
            "Total (VA)": st.column_config.TextColumn(
                "Total (VA)",
                width="small",
            ),
        },
    )


def _render_charts(result: StreamlitFlowResult) -> None:
    st.caption(
        "Visualizações preliminares geradas a partir dos resultados já calculados. "
        "Os gráficos não adicionam regras de engenharia nem substituem validação "
        "profissional."
    )
    col_environment, col_load_type = st.columns(2)
    with col_environment:
        _render_bar_chart(
            title="Potência por ambiente",
            caption="Potência aparente total prevista para cada ambiente.",
            data=build_power_by_environment_chart_data(result),
            x="Ambiente",
            y="Potência total (VA)",
            y_label="Potência (VA)",
        )
    with col_load_type:
        _render_bar_chart(
            title="Distribuição por tipo de carga",
            caption="Soma visual das parcelas de iluminação, TUG e TUE/equipamentos.",
            data=build_load_type_distribution_chart_data(result),
            x="Tipo de carga",
            y="Potência (VA)",
            y_label="Potência (VA)",
        )

    col_current, col_circuit_power = st.columns(2)
    with col_current:
        _render_bar_chart(
            title="Corrente por circuito",
            caption="Corrente aparente já calculada para cada circuito sugerido.",
            data=build_current_by_circuit_chart_data(result),
            x="Circuito",
            y="Corrente (A)",
            y_label="Corrente (A)",
        )
    with col_circuit_power:
        _render_bar_chart(
            title="Potência por circuito",
            caption="Potência aparente total associada aos circuitos sugeridos.",
            data=build_power_by_circuit_chart_data(result),
            x="Circuito",
            y="Potência total (VA)",
            y_label="Potência (VA)",
        )


def _render_bar_chart(
    *,
    title: str,
    caption: str,
    data: list[ChartRow],
    x: str,
    y: str,
    y_label: str,
) -> None:
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.caption(caption)
        if not data:
            st.info("Não há dados suficientes para exibir este gráfico.")
            return

        st.bar_chart(
            data,
            x=x,
            y=y,
            x_label=x,
            y_label=y_label,
            width="stretch",
        )


def _render_circuits(
    result: StreamlitFlowResult,
) -> ResidentialConnectionPlanCurrentReproducibleResult | None:
    st.markdown("**Corrente de referência do fluxo histórico**")
    st.caption(
        "Esta tabela preserva o resultado histórico usado pelo memorial, "
        "materiais, gráficos e exportações atuais. A corrente conforme a "
        "ligação manual é apresentada separadamente abaixo."
    )

    current_by_id = {
        corrente.identificacao: corrente
        for corrente in result.correntes_circuitos.circuitos
    }
    rows = []
    for circuito in result.divisao_circuitos.circuitos:
        current = current_by_id[circuito.identificacao]
        rows.append(
            {
                "Circuito": circuito.identificacao,
                "Tipo": format_streamlit_label(circuito.tipo),
                "Ambientes": ", ".join(
                    ambiente.nome for ambiente in circuito.ambientes
                ),
                "Potência (VA)": format_streamlit_power_va(circuito.potencia_total),
                "Tensão (V)": format_streamlit_voltage_v(current.tensao),
                "Corrente (A)": format_streamlit_current_a(current.corrente),
            }
        )
    st.dataframe(
        rows,
        width="stretch",
        hide_index=True,
        column_config={
            "Circuito": st.column_config.TextColumn(
                "Circuito",
                width="medium",
            ),
            "Tipo": st.column_config.TextColumn(
                "Tipo",
                width="medium",
            ),
            "Ambientes": st.column_config.TextColumn(
                "Ambientes",
                width="large",
            ),
            "Potência (VA)": st.column_config.TextColumn(
                "Potência (VA)",
                width="small",
            ),
            "Tensão (V)": st.column_config.TextColumn(
                "Tensão (V)",
                width="small",
            ),
            "Corrente (A)": st.column_config.TextColumn(
                "Corrente (A)",
                width="small",
            ),
        },
    )

    return _render_circuit_connection_editor(result)


def _render_voltage_drop_preparation(
    division: CircuitDivisionResult,
    manual_currents: ResidentialConnectionPlanCurrentReproducibleResult | None,
) -> None:
    """Display input availability using the current manual-plan result only."""
    if not division.circuitos:
        return

    lengths = {item.identificacao_circuito: item for item in _current_circuit_lengths()}
    currents = (
        {item.identificacao: item for item in manual_currents.correntes.circuitos}
        if manual_currents is not None
        else {}
    )
    rows = []
    for circuit in division.circuitos:
        length = lengths.get(circuit.identificacao)
        current = currents.get(circuit.identificacao)
        length_status = "Não informado"
        length_text = "—"
        actions = []
        if length is None:
            actions.append("Informar percurso")
        elif length.assinatura_composicao != criar_assinatura_composicao_circuito(
            circuit
        ):
            length_status = "Revisar"
            actions.append("Revisar percurso em Comprimentos dos circuitos")
        else:
            length_status = "Informado"
            length_text = format_streamlit_length_m(length.comprimento_m)
        if current is None:
            actions.append("Definir ou revisar ligação e sistema de alimentação")
        rows.append(
            {
                "Circuito": circuit.identificacao,
                "Comprimento (m)": length_text,
                "Situação do percurso": length_status,
                "Tensão da ligação (V)": (
                    format_streamlit_voltage_v(current.tensao) if current else "—"
                ),
                "Corrente da ligação (A)": (
                    format_streamlit_current_a(current.corrente) if current else "—"
                ),
                "Próxima ação": (
                    " · ".join(actions)
                    if actions
                    else "Conferir parâmetros no painel de queda de tensão"
                ),
            }
        )

    with st.expander("Preparação para queda de tensão"):
        st.caption(
            "Confira o percurso e os resultados da ligação manual de cada circuito. "
            "Percursos que precisam de revisão ficam sem valor nesta tabela. "
            "A tensão e a corrente aparecem somente quando o plano manual atual "
            "permite calculá-las."
        )
        st.dataframe(rows, width="stretch", hide_index=True)
        st.info(
            "O painel de queda de tensão abaixo exige os parâmetros elétricos "
            "dos condutores e a confirmação das hipóteses. O limite do trecho "
            "é opcional e deve ser declarado. Os dados desta tabela, sozinhos, "
            "não liberam o dimensionamento de condutores."
        )


def _current_circuit_lengths() -> tuple[StreamlitCircuitLengthInput, ...]:
    return cast(
        tuple[StreamlitCircuitLengthInput, ...],
        st.session_state.get(_CIRCUIT_LENGTHS_STATE_KEY, ()),
    )


def _render_circuit_lengths(division: CircuitDivisionResult) -> None:
    if not division.circuitos:
        return

    signatures = {
        circuit.identificacao: criar_assinatura_composicao_circuito(circuit)
        for circuit in division.circuitos
    }
    stored = {item.identificacao_circuito: item for item in _current_circuit_lengths()}
    statuses = {
        identification: (
            "Informado"
            if signatures.get(identification) == item.assinatura_composicao
            else "Revisar"
        )
        for identification, item in stored.items()
    }
    with st.expander("Comprimentos dos circuitos"):
        st.caption(
            "Informe em metros o percurso de ida do quadro até o ponto mais "
            "distante do circuito. A estimativa de queda usa a carga equivalente "
            "concentrada nesse ponto; confira essa hipótese antes de calcular."
        )
        stale_count = sum(status == "Revisar" for status in statuses.values())
        if stale_count:
            st.warning(
                f"Revise {stale_count} comprimento(s) cuja composição mudou "
                "ou cujo circuito saiu da divisão atual."
            )

        orphaned = stored.keys() - signatures.keys()
        if orphaned:
            st.caption(
                "Circuitos fora da divisão atual: "
                + ", ".join(escape_markdown_user_text(key) for key in sorted(orphaned))
            )
            if st.button("Remover comprimentos de circuitos ausentes"):
                st.session_state[_CIRCUIT_LENGTHS_STATE_KEY] = tuple(
                    item
                    for identification, item in stored.items()
                    if identification not in orphaned
                )
                st.rerun()

        selected = st.selectbox(
            "Circuito para informar comprimento",
            options=tuple(signatures),
            format_func=lambda identification: (
                f"{identification} · {statuses.get(identification, 'Não informado')}"
            ),
        )
        if selected is None:
            return
        signature = signatures[selected]
        item = stored.get(selected)
        previous = (
            safe_decimal_to_fixed_string(item.comprimento_m.valor).replace(".", ",")
            if item is not None
            else ""
        )
        if statuses.get(selected) == "Revisar":
            st.info(f"Comprimento anterior: {previous} m. Informe o percurso revisado.")
            previous = ""

        with st.form("eletrocopilot_circuit_length_" + signature):
            text = st.text_input("Comprimento (m)", value=previous, max_chars=60)
            save = st.form_submit_button("Salvar comprimento")
            remove = st.form_submit_button("Remover comprimento", disabled=item is None)

        if save:
            if item is None and len(stored) >= MAX_CIRCUIT_LENGTHS:
                st.error(
                    "Remova comprimentos de circuitos ausentes para liberar espaço."
                )
                return
            try:
                length = ComprimentoM(
                    coerce_safe_decimal(text.strip().replace(",", "."))
                )
            except (DecimalSafetyError, DomainValidationError):
                st.error("Informe um comprimento em metros maior que zero.")
                return
            stored[selected] = StreamlitCircuitLengthInput(selected, signature, length)
        elif remove:
            stored.pop(selected, None)
        else:
            return
        st.session_state[_CIRCUIT_LENGTHS_STATE_KEY] = tuple(stored.values())
        _set_flash_message(
            "success", "Comprimento removido." if remove else "Comprimento salvo."
        )
        st.rerun()


def _render_circuit_connection_editor(
    result: StreamlitFlowResult,
) -> ResidentialConnectionPlanCurrentReproducibleResult | None:
    plan = _current_circuit_connection_plan()
    supply = result.projeto.sistema_alimentacao

    plan_state = determine_streamlit_circuit_connection_plan_state(
        plano=plan,
        divisao=result.divisao_circuitos,
        sistema=supply,
    )

    with st.container(border=True):
        st.markdown("**Ligação manual dos circuitos**")
        st.caption(
            "Defina explicitamente a ligação estrutural de cada circuito ao "
            "sistema de alimentação. Nenhuma fase é escolhida ou balanceada "
            "automaticamente."
        )

        st.metric("Plano de ligações", plan_state.value)

        if plan is not None:
            _render_circuit_connection_plan_table(plan)

        if plan_state == StreamlitCircuitConnectionPlanState.DESATUALIZADO:
            st.warning(
                "O plano salvo pertence a outra divisão de circuitos ou "
                "topologia de alimentação. Ele não será reaproveitado "
                "silenciosamente."
            )
            if st.button(
                "Descartar plano desatualizado",
                icon=":material/delete:",
            ):
                _discard_circuit_connection_plan(
                    "Plano de ligações desatualizado descartado."
                )
            return None

        if supply is None:
            st.info(
                "Declare o sistema de alimentação e gere novamente os "
                "resultados para habilitar as ligações manuais."
            )
            return None

        st.caption(
            "A tabela acima preserva a corrente de referência do fluxo "
            "histórico. O resultado conforme a ligação manual é calculado "
            "separadamente e não substitui silenciosamente esse contrato."
        )

        if plan is None:
            st.info(
                "Salve ao menos uma ligação manual para calcular a corrente "
                "conforme a ligação declarada."
            )
        else:
            connection_current_result = _render_connection_plan_currents(result, plan)

        connection_options = build_streamlit_circuit_connection_options(supply)

        saved_connections = (
            {
                association.identificacao_circuito: association.ligacao
                for association in plan.associacoes
            }
            if plan is not None
            else {}
        )

        selections: list[StreamlitCircuitConnectionSelection] = []

        for circuit in result.divisao_circuitos.circuitos:
            saved_connection = saved_connections.get(circuit.identificacao)

            default_index = 0
            if saved_connection is not None:
                try:
                    default_index = connection_options.index(saved_connection) + 1
                except ValueError:
                    default_index = 0

            selected_index = int(
                st.selectbox(
                    f"Ligação de {circuit.identificacao}",
                    options=range(len(connection_options) + 1),
                    index=default_index,
                    format_func=lambda option_index: (
                        "Não definida"
                        if option_index == 0
                        else format_streamlit_circuit_connection(
                            connection_options[option_index - 1]
                        )
                    ),
                    key=(
                        _CIRCUIT_CONNECTION_EDITOR_STATE_PREFIX + circuit.identificacao
                    ),
                    help=(
                        "Escolha manualmente uma ligação disponível ou "
                        "mantenha este circuito sem ligação definida."
                    ),
                )
            )

            selections.append(
                StreamlitCircuitConnectionSelection(
                    identificacao_circuito=circuit.identificacao,
                    ligacao=(
                        None
                        if selected_index == 0
                        else connection_options[selected_index - 1]
                    ),
                )
            )

        st.caption(
            "O plano pode ser parcial: circuitos mantidos como "
            "'Não definida' não recebem ligação automaticamente."
        )

        col_save, col_remove = st.columns(2)

        if col_save.button(
            "Salvar plano de ligações",
            type="primary",
            icon=":material/save:",
        ):
            try:
                updated_plan = build_streamlit_circuit_connection_plan(
                    divisao=result.divisao_circuitos,
                    sistema=supply,
                    selecoes=selections,
                )
            except (
                StreamlitCircuitConnectionValidationError,
                EngineeringCalculationError,
            ) as exc:
                st.error(str(exc))
                return None

            st.session_state[_CIRCUIT_CONNECTION_PLAN_STATE_KEY] = updated_plan
            _clear_phase_suggestion_confirmation()
            _clear_circuit_connection_editor_state()

            if updated_plan is None:
                _set_flash_message(
                    "info",
                    "Nenhuma ligação foi definida; o plano permanece " "não definido.",
                )
            else:
                _set_flash_message(
                    "success",
                    "Plano manual de ligações salvo na sessão.",
                )
            st.rerun()

        if col_remove.button(
            "Remover plano de ligações",
            icon=":material/delete:",
            disabled=plan is None,
        ):
            _discard_circuit_connection_plan(
                "Plano manual de ligações removido da sessão."
            )
        return connection_current_result if plan is not None else None


def _render_connection_plan_currents(
    result: StreamlitFlowResult,
    plan: PlanoLigacoesCircuitos,
) -> ResidentialConnectionPlanCurrentReproducibleResult | None:
    st.markdown("**Corrente conforme ligação declarada**")
    st.caption(
        "Resultado determinístico calculado somente para circuitos com "
        "ligação manual explícita. Circuitos pendentes não recebem associação "
        "nem corrente automaticamente."
    )

    try:
        phase_calculation = calculate_streamlit_manual_phase_balance(result, plan)
    except EngineeringCalculationError as exc:
        st.warning(
            "Corrente conforme ligação indisponível para o plano atual: " f"{exc}"
        )
        return None
    except Exception as exc:
        _show_unexpected_error(PresentationOperation.GENERATE_RESULTS, exc)
        return None

    calculation = ResidentialConnectionPlanCurrentReproducibleResult(
        correntes=phase_calculation.correntes,
        estado_reproduzivel=phase_calculation.estado_reproduzivel,
    )

    connection_by_id = {
        association.identificacao_circuito: association.ligacao
        for association in plan.associacoes
    }
    rows = [
        {
            "Circuito": current.identificacao,
            "Ligação declarada": format_streamlit_circuit_connection(
                connection_by_id[current.identificacao]
            ),
            "Tensão resolvida (V)": format_streamlit_voltage_v(current.tensao),
            "Corrente conforme ligação (A)": format_streamlit_current_a(
                current.corrente
            ),
        }
        for current in calculation.correntes.circuitos
    ]

    st.dataframe(
        rows,
        width="stretch",
        hide_index=True,
        column_config={
            "Circuito": st.column_config.TextColumn(
                "Circuito",
                width="medium",
            ),
            "Ligação declarada": st.column_config.TextColumn(
                "Ligação declarada",
                width="medium",
            ),
            "Tensão resolvida (V)": st.column_config.TextColumn(
                "Tensão resolvida (V)",
                width="small",
            ),
            "Corrente conforme ligação (A)": st.column_config.TextColumn(
                "Corrente conforme ligação (A)",
                width="medium",
            ),
        },
    )

    if calculation.correntes.circuitos_pendentes:
        st.info(
            "Circuitos sem ligação definida: "
            + ", ".join(calculation.correntes.circuitos_pendentes)
            + "."
        )
    else:
        st.info("Todos os circuitos possuem ligação manual explícita.")

    state = calculation.estado_reproduzivel
    with st.expander(
        "Rastreabilidade da corrente conforme ligação",
        expanded=False,
    ):
        st.caption(
            "Os identificadores abaixo registram as entradas técnicas e a "
            "escolha manual do plano. Eles não certificam conformidade normativa."
        )
        st.markdown("**Fingerprint do projeto**")
        st.code(state.calculation_fingerprint.fingerprint_digest)
        st.markdown("**Digest do plano de ligações**")
        st.code(state.connection_plan_digest or "Plano não definido")
        st.markdown("**Digest do estado reproduzível**")
        st.code(state.state_digest)
    _render_manual_phase_balance_metrics(
        build_streamlit_manual_phase_balance_view(phase_calculation)
    )
    supply = result.projeto.sistema_alimentacao
    assert supply is not None
    calculated_ids = {
        current.identificacao for current in calculation.correntes.circuitos
    }
    has_calculated_monophase = any(
        association.identificacao_circuito in calculated_ids
        and len(association.ligacao.fases_utilizadas) == 1
        for association in plan.associacoes
    )
    if not has_calculated_monophase:
        st.info(
            "Não há circuitos monofásicos elegíveis para sugestão de balanceamento. "
            "As correntes calculadas e o editor manual continuam disponíveis."
        )
        return calculation

    try:
        suggestion = suggest_reproducible_monophase_balance(phase_calculation)
        _render_phase_balance_suggestion(
            suggestion=suggestion,
            view=build_streamlit_phase_balance_suggestion_view(suggestion),
            calculation=phase_calculation,
            plan=plan,
            division=result.divisao_circuitos,
            supply=supply,
        )
    except EngineeringCalculationError:
        st.info(
            "Sugestão de balanceamento indisponível para o plano atual. "
            "As correntes calculadas e o editor manual continuam disponíveis."
        )
    except Exception as exc:
        _show_unexpected_error(PresentationOperation.SUGGEST_PHASE_BALANCE, exc)
    return calculation


def _render_manual_phase_balance_metrics(
    view: StreamlitManualPhaseBalanceView,
) -> None:
    st.markdown("**Balanceamento manual — leitura descritiva**")
    st.caption(
        "As métricas abaixo descrevem somente o plano manual atualmente "
        "salvo. A tela não recomenda fase, não aplica limite normativo e "
        "não classifica o resultado como adequado ou inadequado."
    )

    phase_columns = st.columns(len(view.correntes_fases))
    for column, phase_current in zip(
        phase_columns,
        view.correntes_fases,
        strict=True,
    ):
        column.metric(
            f"Corrente {phase_current.fase}",
            phase_current.corrente,
        )

    col_minimum, col_maximum, col_amplitude = st.columns(3)
    col_minimum.metric(
        "Corrente mínima",
        view.corrente_minima,
    )
    col_maximum.metric(
        "Corrente máxima",
        view.corrente_maxima,
    )
    col_amplitude.metric(
        "Amplitude entre fases",
        view.amplitude,
    )

    st.caption(
        f"Fases com menor corrente: {view.fases_minimas}. "
        f"Fases com maior corrente: {view.fases_maximas}."
    )

    if view.diferencas_pares:
        st.markdown("**Diferenças absolutas entre fases**")
        st.dataframe(
            [
                {
                    "Par de fases": item.fases,
                    "Diferença de corrente": item.diferenca,
                }
                for item in view.diferencas_pares
            ],
            width="stretch",
            hide_index=True,
            column_config={
                "Par de fases": st.column_config.TextColumn(
                    "Par de fases",
                    width="medium",
                ),
                "Diferença de corrente": st.column_config.TextColumn(
                    "Diferença de corrente",
                    width="medium",
                ),
            },
        )

    if view.circuitos_pendentes:
        st.info(
            "Circuitos ainda sem ligação: " + ", ".join(view.circuitos_pendentes) + "."
        )
    else:
        st.info("Todos os circuitos considerados possuem ligação manual explícita.")

    st.caption(
        "Esta seção descreve o plano atual. Para comparar outro arranjo, "
        "edite e salve as ligações ou revise a sugestão de balanceamento "
        "abaixo, quando disponível. Aplicar a sugestão exige confirmação."
    )

    with st.expander(
        "Rastreabilidade do balanceamento manual",
        expanded=False,
    ):
        st.caption(
            "O digest identifica o estado técnico reproduzível usado nestas "
            "métricas; não representa aprovação ou conformidade normativa."
        )
        st.code(view.state_digest)


def _render_phase_balance_suggestion(
    *,
    suggestion: PhaseBalanceSuggestion,
    view: StreamlitPhaseBalanceSuggestionView,
    calculation: ResidentialPhaseMetricsReproducibleResult,
    plan: PlanoLigacoesCircuitos,
    division: CircuitDivisionResult,
    supply: SistemaAlimentacao,
) -> None:
    st.markdown("**Sugestão de balanceamento — revisão manual necessária**")
    st.caption(
        "A proposta não altera o plano até a confirmação humana, não é "
        "instrução de execução e não declara conformidade normativa."
    )
    st.info(view.optimality_notice)
    if view.current_comparison:
        st.caption(
            "Antes/depois: soma das magnitudes estimadas dos circuitos por fase; "
            "não representa soma fasorial nem corrente resultante."
        )
        st.dataframe(
            [
                {"Fase": item.fase, "Antes (A)": item.antes, "Depois (A)": item.depois}
                for item in view.current_comparison
            ],
            width="stretch",
            hide_index=True,
        )
    if view.status == "no_improvement":
        st.info("Não foi encontrada melhoria em relação ao plano manual atual.")
        return
    if not view.changes:
        st.info("A proposta mantém as fases atuais.")
        return
    st.dataframe(
        [
            {"Circuito": circuit, "Fase atual": before, "Fase sugerida": after}
            for circuit, before, after in view.changes
        ],
        width="stretch",
        hide_index=True,
    )
    st.caption(
        "Aplicar altera somente o plano manual desta sessão. O JSON não é "
        "alterado automaticamente; exporte-o normalmente se desejar salvá-lo."
    )

    if not st.session_state[_PHASE_SUGGESTION_CONFIRMATION_PENDING_STATE_KEY]:
        if st.button(
            "Aplicar sugestão",
            icon=":material/published_with_changes:",
        ):
            st.session_state[_PHASE_SUGGESTION_CONFIRMATION_PENDING_STATE_KEY] = True
            st.rerun()
        return

    st.warning(
        "Confirme a aplicação. Os resultados atuais serão invalidados e você "
        "deverá gerar os resultados novamente."
    )
    confirm_column, cancel_column = st.columns(2)
    if confirm_column.button(
        "Confirmar aplicação",
        type="primary",
        icon=":material/check:",
    ):
        try:
            application = apply_phase_balance_suggestion(
                suggestion,
                plan=plan,
                division=division,
                supply=supply,
                current_state_digest=calculation.estado_reproduzivel.state_digest,
            )
        except EngineeringCalculationError:
            st.session_state[_PHASE_SUGGESTION_CONFIRMATION_PENDING_STATE_KEY] = False
            st.error(
                "A sugestão está desatualizada. Gere uma nova sugestão antes "
                "de aplicar."
            )
            return

        st.session_state[_PHASE_SUGGESTION_CONFIRMATION_PENDING_STATE_KEY] = False
        if application.status == "no_change":
            st.info("A sugestão não introduz alterações no plano manual.")
            return
        st.session_state[_CIRCUIT_CONNECTION_PLAN_STATE_KEY] = application.plan
        st.session_state[_RESULT_STATE_KEY] = None
        st.session_state[_RESULT_INPUT_SIGNATURE_STATE_KEY] = None
        _clear_circuit_connection_editor_state()
        _set_flash_message(
            "success",
            "Sugestão aplicada ao plano da sessão. Gere os resultados novamente.",
        )
        st.rerun()

    if cancel_column.button("Cancelar", icon=":material/close:"):
        st.session_state[_PHASE_SUGGESTION_CONFIRMATION_PENDING_STATE_KEY] = False
        st.rerun()


def _render_circuit_connection_plan_table(
    plan: PlanoLigacoesCircuitos,
) -> None:
    rows = [
        {
            "Circuito": association.identificacao_circuito,
            "Ligação declarada": format_streamlit_circuit_connection(
                association.ligacao
            ),
        }
        for association in plan.associacoes
    ]
    st.dataframe(
        rows,
        width="stretch",
        hide_index=True,
        column_config={
            "Circuito": st.column_config.TextColumn(
                "Circuito",
                width="medium",
            ),
            "Ligação declarada": st.column_config.TextColumn(
                "Ligação declarada",
                width="medium",
            ),
        },
    )


def _current_circuit_connection_plan() -> PlanoLigacoesCircuitos | None:
    value = st.session_state.get(_CIRCUIT_CONNECTION_PLAN_STATE_KEY)
    if value is None:
        return None
    if not isinstance(value, PlanoLigacoesCircuitos):
        st.session_state[_CIRCUIT_CONNECTION_PLAN_STATE_KEY] = None
        _clear_circuit_connection_editor_state()
        return None
    return value


def _clear_phase_suggestion_confirmation() -> None:
    st.session_state[_PHASE_SUGGESTION_CONFIRMATION_PENDING_STATE_KEY] = False


def _clear_circuit_connection_editor_state() -> None:
    for key in tuple(st.session_state.keys()):
        if isinstance(key, str) and key.startswith(
            _CIRCUIT_CONNECTION_EDITOR_STATE_PREFIX
        ):
            st.session_state.pop(key, None)


def _discard_circuit_connection_plan(message: str) -> None:
    st.session_state[_CIRCUIT_CONNECTION_PLAN_STATE_KEY] = None
    _clear_phase_suggestion_confirmation()
    _clear_circuit_connection_editor_state()
    _set_flash_message("success", message)
    st.rerun()


def _render_conductors(
    result: StreamlitFlowResult,
) -> None:
    rows = [
        {
            "Circuito": status.identificacao_circuito,
            "Status": format_streamlit_label(status.status),
            "Motivo": format_streamlit_reason(status.motivo),
        }
        for status in result.status_dimensionamento_condutores
    ]
    st.dataframe(
        rows,
        width="stretch",
        hide_index=True,
        column_config={
            "Circuito": st.column_config.TextColumn(
                "Circuito",
                width="medium",
            ),
            "Status": st.column_config.TextColumn(
                "Status",
                width="small",
            ),
            "Motivo": st.column_config.TextColumn(
                "Motivo",
                width="large",
            ),
        },
    )

    with st.expander(
        "Detalhes dos bloqueios",
        expanded=False,
    ):
        st.caption("Mensagens completas preservadas para consulta tecnica.")
        for status in result.status_dimensionamento_condutores:
            st.markdown(f"**{status.identificacao_circuito}**")
            st.write(status.mensagem)

    st.info(
        "Condutores aparecem como pendentes porque a politica padrao nao usa "
        "tabelas normativas protegidas sem parametrizacao oficial/licenciada. "
        "Esta tela nao seleciona cabos finais, disjuntores ou queda de tensao."
    )


def _environment_state() -> list[StreamlitEnvironmentInput]:
    return environments_state.environment_state(_session_state())


def _replace_environment_state(
    environments: list[StreamlitEnvironmentInput],
    updated_environments: tuple[StreamlitEnvironmentInput, ...],
) -> None:
    environments_state.replace_environment_state(
        _session_state(),
        environments,
        updated_environments,
    )
    _clear_demo_load_confirmation()


def _specific_load_targets(
    environments: list[StreamlitEnvironmentInput],
) -> list[tuple[int, int]]:
    return [
        (environment_index, load_index)
        for environment_index, environment in enumerate(environments)
        for load_index, _load in enumerate(environment.cargas)
    ]


def _format_load_target(
    environments: list[StreamlitEnvironmentInput],
    target: tuple[int, int],
) -> str:
    environment_index, load_index = target
    environment = environments[environment_index]
    load = environment.cargas[load_index]
    return f"{environment.nome} - {load.nome}"


def _set_flash_message(kind: str, message: str) -> None:
    flash_state.set_flash_message(
        _session_state(),
        kind,
        message,
    )


def _render_flash_message() -> None:
    message = flash_state.pop_flash_message(_session_state())
    if message is None:
        return

    kind, text = message
    if kind == "success":
        _show_success_notification(text)
    elif kind == "warning":
        st.warning(text)
    elif kind == "error":
        st.error(text)
    else:
        st.info(text)


def _show_success_notification(message: str) -> None:
    st.toast(message, icon=":material/check_circle:")


def _show_unexpected_error(
    operation: PresentationOperation,
    exc: Exception,
) -> None:
    log_unexpected_presentation_error(operation, exc)
    st.error(safe_unexpected_error_message(operation))


def _decimal_from_number(
    value: int | float, *, original: Decimal | None = None
) -> Decimal:
    """Preserve an unchanged Decimal input across its float widget projection."""

    if original is not None and value == float(original):
        return original
    return Decimal(str(value))


def _show_validation_issues(issues: tuple[StreamlitValidationIssue, ...]) -> None:
    st.error("Revise os dados informados antes de continuar.")
    for issue in issues:
        st.warning(format_streamlit_issue(issue))
