"""Streamlit MVP interface for EletroCopilot."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import cast

import streamlit as st

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitFlowResult,
    StreamlitInputValidationError,
    StreamlitLoadInput,
    StreamlitProjectInput,
    StreamlitValidationIssue,
    execute_streamlit_mvp_flow,
    validate_streamlit_environment_input,
    validate_streamlit_project_input,
)

_ENVIRONMENTS_STATE_KEY = "eletrocopilot_streamlit_environments"
_RESULT_STATE_KEY = "eletrocopilot_streamlit_result"


def main() -> None:
    """Run the Streamlit MVP interface."""

    st.set_page_config(
        page_title="EletroCopilot MVP",
        page_icon="EC",
        layout="wide",
    )
    st.title("EletroCopilot - Interface MVP")
    st.caption(
        "Assistente academico para organizar dados e executar o motor "
        "deterministico residencial ja implementado."
    )
    st.warning(
        "Copiloto tecnico: nao substitui validacao profissional, nao implementa "
        "a NBR 5410 completa e nao calcula disjuntores, queda de tensao ou "
        "cabos finais."
    )
    st.info(
        "Preencha os dados do projeto, adicione ambientes e execute o fluxo. "
        "Os resultados exibidos vem dos casos de uso e motores existentes."
    )

    environments = _environment_state()
    project_name, voltage, conductor_criteria = _render_sidebar()
    _render_environment_input(environments)
    _render_environment_table(environments)
    _render_execution(project_name, voltage, conductor_criteria, environments)
    _render_result(
        cast(StreamlitFlowResult | None, st.session_state.get(_RESULT_STATE_KEY))
    )


def _render_sidebar() -> tuple[str, Decimal, StreamlitConductorCriteriaInput]:
    st.sidebar.header("Projeto")
    project_name = st.sidebar.text_input(
        "Nome do projeto",
        value="Projeto residencial",
        help="Campo obrigatorio usado no memorial e no relatorio consolidado.",
    )
    voltage = _decimal_from_number(
        st.sidebar.number_input(
            "Tensao padrao (V)",
            min_value=1.0,
            value=127.0,
            step=1.0,
            help="Valor nominal usado quando o circuito ou a carga nao declara tensao.",
        )
    )

    st.sidebar.header("Condutores")
    st.sidebar.caption(
        "Criterios apenas para rastreabilidade. O MVP nao seleciona cabos finais."
    )
    material = st.sidebar.selectbox(
        "Material",
        options=tuple(MaterialCondutor),
        format_func=lambda item: item.value,
    )
    insulation = st.sidebar.selectbox(
        "Isolacao",
        options=tuple(TipoIsolacao),
        format_func=lambda item: item.value,
    )
    method = st.sidebar.selectbox(
        "Metodo de instalacao",
        options=tuple(MetodoInstalacao),
        format_func=lambda item: item.value,
    )
    loaded_conductors = st.sidebar.selectbox(
        "Condutores carregados",
        options=tuple(NumeroCondutoresCarregados),
        format_func=lambda item: item.value,
    )
    installation_type = st.sidebar.selectbox(
        "Tipo de instalacao",
        options=tuple(TipoInstalacao),
        format_func=lambda item: item.value,
    )
    temperature = _decimal_from_number(
        st.sidebar.number_input(
            "Temperatura ambiente (C)",
            min_value=-50.0,
            max_value=100.0,
            value=30.0,
            step=1.0,
        )
    )

    return (
        project_name,
        voltage,
        StreamlitConductorCriteriaInput(
            material=material,
            tipo_isolacao=insulation,
            metodo_instalacao=method,
            numero_condutores_carregados=loaded_conductors,
            tipo_instalacao=installation_type,
            temperatura_ambiente_c=temperature,
        ),
    )


def _render_environment_input(
    environments: list[StreamlitEnvironmentInput],
) -> None:
    st.subheader("Ambientes")
    st.caption(
        "Cadastre cada ambiente com area e perimetro. O perimetro e necessario "
        "para a previsao de TUG no fluxo atual."
    )
    with st.form("environment_form", clear_on_submit=True):
        col_name, col_type = st.columns(2)
        with col_name:
            name = st.text_input(
                "Nome do ambiente",
                value="Sala",
                help="Obrigatorio para identificar resultados por ambiente.",
            )
        with col_type:
            environment_type = st.selectbox(
                "Tipo",
                options=tuple(TipoAmbiente),
                index=tuple(TipoAmbiente).index(TipoAmbiente.SALA),
                format_func=lambda item: item.value,
            )

        col_area, col_perimeter = st.columns(2)
        with col_area:
            area = _decimal_from_number(
                st.number_input(
                    "Area (m2)",
                    min_value=0.1,
                    value=12.0,
                    step=0.5,
                )
            )
        with col_perimeter:
            perimeter = _decimal_from_number(
                st.number_input(
                    "Perimetro (m)",
                    min_value=0.1,
                    value=14.0,
                    step=0.5,
                )
            )

        add_specific_load = st.checkbox("Adicionar TUE/carga especifica")
        loads: tuple[StreamlitLoadInput, ...] = ()
        if add_specific_load:
            loads = (_render_load_fields(),)

        submitted = st.form_submit_button("Adicionar ambiente")
        if submitted:
            candidate = StreamlitEnvironmentInput(
                nome=name,
                tipo=environment_type,
                area_m2=area,
                perimetro_m=perimeter,
                cargas=loads,
            )
            issues = validate_streamlit_environment_input(candidate)
            if issues:
                _show_validation_issues(issues)
                return

            environments.append(candidate)
            st.success("Ambiente adicionado ao projeto.")

    if environments and st.button("Limpar ambientes"):
        environments.clear()
        st.session_state.pop(_RESULT_STATE_KEY, None)
        st.info("Ambientes removidos.")


def _render_load_fields() -> StreamlitLoadInput:
    col_name, col_type = st.columns(2)
    with col_name:
        name = st.text_input(
            "Nome da carga",
            value="Forno eletrico",
            help="Obrigatorio para identificar a TUE ou equipamento especifico.",
        )
    with col_type:
        load_type = st.selectbox(
            "Tipo da carga",
            options=(TipoCarga.TUE, TipoCarga.EQUIPAMENTO_ESPECIFICO),
            format_func=lambda item: item.value,
        )

    col_power, col_quantity, col_voltage = st.columns(3)
    with col_power:
        power = _decimal_from_number(
            st.number_input(
                "Potencia aparente unitaria (VA)",
                min_value=1.0,
                value=2200.0,
                step=100.0,
            )
        )
    with col_quantity:
        quantity = int(
            st.number_input(
                "Quantidade",
                min_value=1,
                value=1,
                step=1,
            )
        )
    with col_voltage:
        inform_voltage = st.checkbox("Informar tensao da carga", value=True)
        voltage = (
            _decimal_from_number(
                st.number_input(
                    "Tensao da carga (V)",
                    min_value=1.0,
                    value=220.0,
                    step=1.0,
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
        st.info("Cadastre ao menos um ambiente para executar o fluxo.")
        return

    rows = []
    for ambiente in environments:
        rows.append(
            {
                "Ambiente": ambiente.nome,
                "Tipo": ambiente.tipo.value,
                "Area (m2)": str(ambiente.area_m2),
                "Perimetro (m)": str(ambiente.perimetro_m),
                "Cargas especificas": len(ambiente.cargas),
            }
        )
    st.dataframe(rows, use_container_width=True, hide_index=True)


def _render_execution(
    project_name: str,
    voltage: Decimal,
    conductor_criteria: StreamlitConductorCriteriaInput,
    environments: list[StreamlitEnvironmentInput],
) -> None:
    disabled = not environments
    if disabled:
        st.info("Adicione ao menos um ambiente para liberar a execucao do fluxo.")

    if st.button("Executar fluxo deterministico", disabled=disabled, type="primary"):
        project_input = StreamlitProjectInput(
            nome=project_name,
            tensao_padrao_v=voltage,
            ambientes=tuple(environments),
            criterios_condutor=conductor_criteria,
        )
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
        except Exception as exc:
            st.error("Nao foi possivel executar o fluxo com os dados informados.")
            with st.expander("Detalhes tecnicos"):
                st.code(str(exc))
            return

        st.session_state[_RESULT_STATE_KEY] = result
        st.success("Fluxo deterministico executado com sucesso.")


def _render_result(result: StreamlitFlowResult | None) -> None:
    if result is None:
        return

    st.subheader("Resultados")
    col_power, col_circuits, col_blocks = st.columns(3)
    col_power.metric(
        "Potencia prevista",
        f"{result.previsao_carga.potencia_total.valor} VA",
    )
    col_circuits.metric("Circuitos sugeridos", len(result.divisao_circuitos.circuitos))
    col_blocks.metric(
        "Condutores bloqueados",
        sum(
            1
            for status in result.status_dimensionamento_condutores
            if status.status.value == "bloqueado"
        ),
    )

    tabs = st.tabs(
        [
            "Previsao",
            "Circuitos",
            "Condutores",
            "Memorial",
            "Materiais",
            "Relatorio",
        ]
    )
    with tabs[0]:
        _render_forecast(result)
    with tabs[1]:
        _render_circuits(result)
    with tabs[2]:
        _render_conductors(result)
    with tabs[3]:
        st.markdown(result.memorial_markdown)
    with tabs[4]:
        st.markdown(result.lista_materiais_markdown)
    with tabs[5]:
        st.markdown(result.relatorio_consolidado_markdown)


def _render_forecast(result: StreamlitFlowResult) -> None:
    rows = [
        {
            "Ambiente": item.ambiente.nome,
            "Iluminacao (VA)": str(item.potencia_iluminacao.valor),
            "TUG (pontos)": item.quantidade_tug,
            "TUG (VA)": str(item.potencia_tug.valor),
            "TUE/equipamentos (VA)": (
                str(item.potencia_cargas_especificas.valor)
                if item.potencia_cargas_especificas is not None
                else "nao declarada"
            ),
            "Total (VA)": str(item.potencia_total.valor),
        }
        for item in result.previsao_carga.ambientes
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)


def _render_circuits(result: StreamlitFlowResult) -> None:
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
                "Tipo": circuito.tipo.value,
                "Ambientes": ", ".join(
                    ambiente.nome for ambiente in circuito.ambientes
                ),
                "Potencia (VA)": str(circuito.potencia_total.valor),
                "Tensao (V)": str(current.tensao.valor),
                "Corrente (A)": str(current.corrente.valor),
            }
        )
    st.dataframe(rows, use_container_width=True, hide_index=True)


def _render_conductors(result: StreamlitFlowResult) -> None:
    rows = [
        {
            "Circuito": status.identificacao_circuito,
            "Status": status.status.value,
            "Motivo": status.motivo,
            "Mensagem": status.mensagem,
        }
        for status in result.status_dimensionamento_condutores
    ]
    st.dataframe(rows, use_container_width=True, hide_index=True)
    st.info(
        "Condutores permanecem bloqueados sem dados oficiais/licenciados "
        "parametrizados. A interface nao seleciona cabos finais, disjuntores "
        "ou queda de tensao."
    )


def _environment_state() -> list[StreamlitEnvironmentInput]:
    if _ENVIRONMENTS_STATE_KEY not in st.session_state:
        st.session_state[_ENVIRONMENTS_STATE_KEY] = []
    return cast(
        list[StreamlitEnvironmentInput], st.session_state[_ENVIRONMENTS_STATE_KEY]
    )


def _decimal_from_number(value: int | float) -> Decimal:
    return Decimal(str(value))


def _show_validation_issues(issues: tuple[StreamlitValidationIssue, ...]) -> None:
    st.error("Revise os dados informados antes de continuar.")
    for issue in issues:
        st.warning(f"{issue.campo}: {issue.mensagem}")
