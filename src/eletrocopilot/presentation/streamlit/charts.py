"""Chart data helpers for the Streamlit MVP interface."""

from __future__ import annotations

from decimal import Decimal
from typing import Protocol

from eletrocopilot.presentation.streamlit.flow import StreamlitFlowResult

type ChartScalar = str | float
type ChartRow = dict[str, ChartScalar]


class DecimalQuantity(Protocol):
    """Protocol for value objects that expose a Decimal value."""

    @property
    def valor(self) -> Decimal:
        """Return the wrapped Decimal value."""
        ...


def build_power_by_environment_chart_data(
    result: StreamlitFlowResult,
) -> list[ChartRow]:
    """Return total apparent power per environment for visual display."""

    return [
        {
            "Ambiente": item.ambiente.nome,
            "Potência total (VA)": _chart_number(item.potencia_total),
        }
        for item in result.previsao_carga.ambientes
    ]


def build_load_type_distribution_chart_data(
    result: StreamlitFlowResult,
) -> list[ChartRow]:
    """Return already-calculated apparent power grouped by load type."""

    lighting = sum(
        (
            _decimal_value(item.potencia_iluminacao)
            for item in result.previsao_carga.ambientes
        ),
        Decimal("0"),
    )
    outlets = sum(
        (_decimal_value(item.potencia_tug) for item in result.previsao_carga.ambientes),
        Decimal("0"),
    )
    specific_loads = sum(
        (
            _decimal_value(item.potencia_cargas_especificas)
            for item in result.previsao_carga.ambientes
            if item.potencia_cargas_especificas is not None
        ),
        Decimal("0"),
    )

    rows: list[ChartRow] = [
        {"Tipo de carga": "Iluminação", "Potência (VA)": float(lighting)},
        {"Tipo de carga": "TUG", "Potência (VA)": float(outlets)},
        {"Tipo de carga": "TUE/equipamentos", "Potência (VA)": float(specific_loads)},
    ]
    return [
        row
        for row in rows
        if isinstance(row["Potência (VA)"], float) and row["Potência (VA)"] > 0
    ]


def build_current_by_circuit_chart_data(
    result: StreamlitFlowResult,
) -> list[ChartRow]:
    """Return already-calculated current per suggested circuit."""

    return [
        {
            "Circuito": current.identificacao,
            "Corrente (A)": _chart_number(current.corrente),
        }
        for current in result.correntes_circuitos.circuitos
    ]


def build_power_by_circuit_chart_data(
    result: StreamlitFlowResult,
) -> list[ChartRow]:
    """Return total apparent power per suggested circuit for visual display."""

    return [
        {
            "Circuito": circuit.identificacao,
            "Potência total (VA)": _chart_number(circuit.potencia_total),
        }
        for circuit in result.divisao_circuitos.circuitos
    ]


def _chart_number(quantity: DecimalQuantity) -> float:
    return float(quantity.valor)


def _decimal_value(quantity: DecimalQuantity) -> Decimal:
    return quantity.valor
