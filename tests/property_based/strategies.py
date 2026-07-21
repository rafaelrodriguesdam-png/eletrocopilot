"""Small Hypothesis strategies bounded by the project's numeric safety policy.

The generated ranges are computational test envelopes. They are not electrical
design limits and do not represent requirements from ABNT NBR 5410.
"""

from __future__ import annotations

from decimal import Decimal

from hypothesis import strategies as st
from hypothesis.strategies import SearchStrategy

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.numeric_safety import (
    MAX_LOAD_QUANTITY,
    SAFE_DECIMAL_MAX_ADJUSTED_EXPONENT,
    SAFE_DECIMAL_MAX_SIGNIFICANT_DIGITS,
    SAFE_DECIMAL_MIN_ADJUSTED_EXPONENT,
    validate_positive_safe_decimal,
)
from eletrocopilot.presentation.streamlit import (
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitLoadInput,
    StreamlitProjectInput,
)

type SpecificLoadCase = tuple[Decimal, int, Decimal | None, TipoCarga]
type ProjectParts = tuple[
    Decimal,
    Decimal,
    Decimal,
    list[SpecificLoadCase],
]

_PILOT_SIGNIFICANT_DIGITS = min(
    SAFE_DECIMAL_MAX_SIGNIFICANT_DIGITS,
    SAFE_DECIMAL_MAX_ADJUSTED_EXPONENT,
)
_PILOT_MAX_COEFFICIENT = 10**_PILOT_SIGNIFICANT_DIGITS - 1
_PILOT_MAX_SCALE = abs(SAFE_DECIMAL_MIN_ADJUSTED_EXPONENT)


def positive_safe_decimals() -> SearchStrategy[Decimal]:
    """Generate positive Decimal values inside the shared safety envelope."""

    return st.tuples(
        st.integers(min_value=1, max_value=_PILOT_MAX_COEFFICIENT),
        st.integers(min_value=0, max_value=_PILOT_MAX_SCALE),
    ).map(_scaled_decimal)


def load_quantities() -> SearchStrategy[int]:
    """Generate quantities inside the inclusive operational load interval."""

    return st.integers(min_value=1, max_value=MAX_LOAD_QUANTITY)


def voltage_values() -> SearchStrategy[Decimal]:
    """Generate positive computationally safe voltages without using float."""

    return positive_safe_decimals()


def area_values() -> SearchStrategy[Decimal]:
    """Generate positive computationally safe areas without normative bounds."""

    return positive_safe_decimals()


def perimeter_values() -> SearchStrategy[Decimal]:
    """Generate positive computationally safe perimeters without normative bounds."""

    return positive_safe_decimals()


def power_values() -> SearchStrategy[Decimal]:
    """Generate positive computationally safe apparent powers."""

    return positive_safe_decimals()


def specific_load_cases() -> SearchStrategy[SpecificLoadCase]:
    """Generate data needed to construct one valid specific load."""

    return st.tuples(
        power_values(),
        load_quantities(),
        st.one_of(st.none(), voltage_values()),
        st.sampled_from((TipoCarga.TUE, TipoCarga.EQUIPAMENTO_ESPECIFICO)),
    )


def small_specific_load_lists() -> SearchStrategy[list[SpecificLoadCase]]:
    """Generate non-empty load collections bounded for fast CI execution."""

    return st.lists(specific_load_cases(), min_size=1, max_size=5)


def small_project_inputs(
    *,
    min_loads: int = 0,
    max_loads: int = 3,
) -> SearchStrategy[StreamlitProjectInput]:
    """Generate small valid projects using the real Streamlit input models."""

    parts: SearchStrategy[ProjectParts] = st.tuples(
        voltage_values(),
        area_values(),
        perimeter_values(),
        st.lists(
            specific_load_cases(),
            min_size=min_loads,
            max_size=max_loads,
        ),
    )
    return parts.map(_build_project)


def _scaled_decimal(parts: tuple[int, int]) -> Decimal:
    coefficient, scale = parts
    value = Decimal(coefficient).scaleb(-scale)
    return validate_positive_safe_decimal(value)


def _build_project(parts: ProjectParts) -> StreamlitProjectInput:
    voltage, area, perimeter, load_cases = parts
    loads = tuple(
        StreamlitLoadInput(
            nome=f"Carga especifica {index}",
            tipo=load_type,
            potencia_va=power,
            quantidade=quantity,
            tensao_v=load_voltage,
        )
        for index, (power, quantity, load_voltage, load_type) in enumerate(
            load_cases,
            start=1,
        )
    )
    return StreamlitProjectInput(
        nome="Projeto baseado em propriedades",
        tensao_padrao_v=voltage,
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Cozinha de teste",
                tipo=TipoAmbiente.COZINHA,
                area_m2=area,
                perimetro_m=perimeter,
                cargas=loads,
            ),
        ),
        criterios_condutor=StreamlitConductorCriteriaInput(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            temperatura_ambiente_c=Decimal("30"),
        ),
    )
