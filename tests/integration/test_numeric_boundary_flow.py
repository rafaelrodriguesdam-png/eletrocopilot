"""End-to-end regression for the operational load quantity ceiling."""

from __future__ import annotations

import math
from datetime import UTC, datetime
from decimal import Decimal

from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.domain.numeric_safety import MAX_LOAD_QUANTITY
from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    StreamlitLoadInput,
    StreamlitProjectInput,
    build_current_by_circuit_chart_data,
    build_load_type_distribution_chart_data,
    build_power_by_circuit_chart_data,
    build_power_by_environment_chart_data,
    build_streamlit_input_signature,
    execute_streamlit_mvp_flow,
    export_circuits_csv,
    export_currents_csv,
    export_load_forecast_csv,
    export_preliminary_materials_csv,
)

MAX_SAFE_INPUT_POWER = Decimal("9.999999999999999999999999999e12")


def test_maximum_load_quantity_completes_every_existing_output() -> None:
    project = StreamlitProjectInput(
        nome="Limite operacional",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("10"),
                perimetro_m=Decimal("12"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Carga de teste",
                        tipo=TipoCarga.TUE,
                        potencia_va=MAX_SAFE_INPUT_POWER,
                        quantidade=MAX_LOAD_QUANTITY,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
        ),
    )

    result = execute_streamlit_mvp_flow(
        project,
        gerado_em=datetime(2026, 7, 21, 12, 0, tzinfo=UTC),
    )
    signature = build_streamlit_input_signature(project)
    csv_payloads = (
        export_load_forecast_csv(result),
        export_circuits_csv(result),
        export_currents_csv(result),
        export_preliminary_materials_csv(result),
    )
    chart_groups = (
        build_power_by_environment_chart_data(result),
        build_load_type_distribution_chart_data(result),
        build_current_by_circuit_chart_data(result),
        build_power_by_circuit_chart_data(result),
    )
    chart_numbers = (
        value
        for group in chart_groups
        for row in group
        for value in row.values()
        if isinstance(value, float)
    )

    assert signature.is_valid
    assert result.previsao_carga.potencia_total.valor.is_finite()
    assert all(
        item.corrente.valor.is_finite() for item in result.correntes_circuitos.circuitos
    )
    assert all(math.isfinite(value) for value in chart_numbers)
    assert all(0 < len(payload) < 5_000 for payload in csv_payloads)
    assert 0 < len(result.memorial_markdown) < 25_000
    assert 0 < len(result.lista_materiais_markdown) < 25_000
    assert 0 < len(result.relatorio_consolidado_markdown) < 25_000
    assert result.previsao_carga.ledger.passos
    assert result.divisao_circuitos.ledger.passos
    assert result.correntes_circuitos.ledger.passos
