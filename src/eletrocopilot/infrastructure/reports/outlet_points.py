"""Render point-count evidence already resolved by the engineering engine."""

from eletrocopilot.engineering.load_forecast import ProjectLoadForecastResult
from eletrocopilot.infrastructure.reports.formatting import markdown_table


def render_outlet_point_evidence(result: ProjectLoadForecastResult) -> tuple[str, ...]:
    """Present minimum, origin and analogy without recalculating point totals."""
    lines = ["### Origem dos pontos de tomada", ""]
    lines.extend(
        markdown_table(
            (
                "Ambiente",
                "Mínimo estimado",
                "Origem da quantidade usada",
                "Justificativa de analogia",
            ),
            tuple(
                (
                    item.ambiente.nome,
                    str(item.quantidade_minima_tug),
                    (
                        "Declarada"
                        if item.origem_quantidade_tug == "declarada"
                        else "Mínima estimada"
                    ),
                    item.ambiente.justificativa_analogia or "Não informada",
                )
                for item in result.ambientes
            ),
        )
    )
    if any(item.total_abrangido_contem_estimativa for item in result.ambientes):
        lines.extend(
            [
                "O total do grupo abrangido contém quantidades mínimas estimadas; "
                "não corresponde a uma declaração completa dos pontos "
                "físicos previstos.",
                "",
            ]
        )
    lines.extend(
        [
            "A política do MVP adota automaticamente o critério "
            "alternativo de potência "
            "quando o total abrangido excede seis pontos. O cálculo "
            "isolado de um ambiente "
            "não conhece esse total. Unidades de cargas TUG legadas "
            "não são convertidas "
            "em pontos físicos.",
            "",
        ]
    )
    return tuple(lines)
