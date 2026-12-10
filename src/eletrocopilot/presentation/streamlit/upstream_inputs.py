"""Input-only collection and stable payload for declared upstream drops."""

from __future__ import annotations

from eletrocopilot.domain.numeric_safety import safe_decimal_to_fixed_string
from eletrocopilot.engineering.provenance.canonical import canonical_sha256
from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropDeclaration,
)
from eletrocopilot.presentation.streamlit.project_limits import MAX_CIRCUIT_LENGTHS


def validate_upstream_inputs(
    values: tuple[UpstreamVoltageDropDeclaration, ...],
) -> None:
    if not isinstance(values, tuple) or len(values) > MAX_CIRCUIT_LENGTHS:
        raise ValueError("Coleção de quedas a montante inválida ou acima do limite.")
    if any(not isinstance(item, UpstreamVoltageDropDeclaration) for item in values):
        raise ValueError("Declaração de queda a montante inválida.")
    ids = {item.contexto.identificacao_circuito for item in values}
    if len(ids) != len(values):
        raise ValueError("Informe apenas uma queda a montante por circuito.")


def build_upstream_input_data(
    item: UpstreamVoltageDropDeclaration,
) -> dict[str, object]:
    """Serialize every declared field, without calculated states or confirmation."""
    context = item.contexto
    return {
        "contexto": {
            "identificacao_circuito": context.identificacao_circuito,
            "assinatura_contexto": context.assinatura_contexto,
            "versao_assinatura": context.versao_assinatura,
            "ligacao": {
                "fases_utilizadas": [p.value for p in context.ligacao.fases_utilizadas],
                "neutro_utilizado": context.ligacao.neutro_utilizado,
            },
            "tensao_referencia_v": safe_decimal_to_fixed_string(
                context.tensao_referencia_v
            ),
        },
        "queda_v": safe_decimal_to_fixed_string(item.queda_v),
        "origem_percurso": item.origem_percurso,
        "destino_percurso": item.destino_percurso,
        "tipo_informacao": item.tipo_informacao.value,
        "fonte": item.fonte,
        "revisao_fonte": item.revisao_fonte,
        "data_referencia": item.data_referencia.isoformat(),
        "justificativa_uso": item.justificativa_uso,
    }


def upstream_inputs_signature(
    values: tuple[UpstreamVoltageDropDeclaration, ...],
) -> str:
    """Hash all fields in canonical circuit order; invalid collections stay stale."""
    try:
        validate_upstream_inputs(values)
        return canonical_sha256(
            {
                "version": "1.0",
                "declarations": [
                    build_upstream_input_data(item)
                    for item in sorted(
                        values, key=lambda item: item.contexto.identificacao_circuito
                    )
                ],
            }
        )
    except ValueError:
        return "invalid"
