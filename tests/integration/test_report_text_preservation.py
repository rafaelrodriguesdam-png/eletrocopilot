"""Regression coverage for literal user text across the report pipeline."""

from dataclasses import replace
from decimal import Decimal

import pytest

from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.infrastructure.reports import (
    renderizar_lista_materiais_markdown,
    renderizar_memorial_markdown,
    renderizar_pacote_relatorios_markdown,
)
from eletrocopilot.infrastructure.reports.formatting import (
    escape_markdown_user_text,
    format_report_sentence,
)
from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    StreamlitLoadInput,
    StreamlitProjectInput,
    execute_streamlit_mvp_flow,
    export_circuits_csv,
    export_preliminary_materials_csv,
)
from eletrocopilot.presentation.streamlit.json_local import (
    export_streamlit_project_to_json,
)


@pytest.mark.parametrize(
    "text",
    (
        "Sala de estar",
        "Nesta fase",
        "automaticamente",
        "Ventilador Logica 2",
        "Sala... estar",
        "esta",
        "calculo",
        "NAO — não — Não",
        "Área de serviço",
        "https://exemplo.invalid/area/instalacao?fase=esta",
        "usuario+area@exemplo.invalid",
        "[esta](https://exemplo.invalid/area) | **calculo**",
        "",
    ),
)
def test_generic_sentence_formatter_preserves_free_text(text: str) -> None:
    assert format_report_sentence(text) == text


@pytest.mark.parametrize(
    "name",
    (
        "Sala de estar",
        "Ventilador Logica 2...",
        "calculo",
        "Circuito sugerido (iluminacao)",
        "Carga específica/TUE - esta",
        "Área São José — nesta fase",
        "[esta](https://x.invalid/area) | calculo",
    ),
)
def test_real_reports_preserve_names_in_ledger_and_specific_loads(name: str) -> None:
    project = StreamlitProjectInput(
        nome=f"Projeto {name}",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome=name,
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
                cargas=(
                    StreamlitLoadInput(
                        nome=name,
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("1200"),
                        quantidade=1,
                        tensao_v=Decimal("127"),
                    ),
                ),
            ),
        ),
    )
    before_json = export_streamlit_project_to_json(project)
    result = execute_streamlit_mvp_flow(project)
    before_results = (
        result.previsao_carga,
        result.divisao_circuitos,
        result.correntes_circuitos,
    )
    escaped = escape_markdown_user_text(name)
    for report in (result.memorial_markdown, result.relatorio_consolidado_markdown):
        assert f"Previsao de carga - {escaped}" in report
        assert f"Potencia total da carga especifica - {escaped}" in report
    # This is the specific-load row, not merely the environment column.
    assert f"| {escaped} | {escaped} |" in result.lista_materiais_markdown
    assert escaped in renderizar_memorial_markdown(result.memorial)
    assert escaped in renderizar_lista_materiais_markdown(result.lista_materiais)
    assert escaped in renderizar_pacote_relatorios_markdown(result.pacote_relatorios)
    project_name = escape_markdown_user_text(project.nome)
    assert f"Nome: {project_name}." in result.memorial_markdown
    assert f"Nome do projeto: {project_name}." in result.relatorio_consolidado_markdown
    assert name in export_preliminary_materials_csv(result).decode("utf-8-sig")
    assert export_streamlit_project_to_json(project) == before_json
    assert (
        result.previsao_carga,
        result.divisao_circuitos,
        result.correntes_circuitos,
    ) == before_results
    assert result.previsao_carga.potencia_total.valor == Decimal("1660")


def test_csv_preserves_mixed_justification_and_observation() -> None:
    project = StreamlitProjectInput(
        nome="Projeto fictício",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala de estar",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
        ),
    )
    result = execute_streamlit_mvp_flow(project)
    text = "Nesta fase: Sala de estar... https://exemplo.invalid/area"
    division = replace(
        result.divisao_circuitos,
        circuitos=tuple(
            replace(c, justificativa_tecnica=text)
            for c in result.divisao_circuitos.circuitos
        ),
    )
    materials = replace(
        result.lista_materiais,
        itens_preliminares=tuple(
            replace(item, observacao=text)
            for item in result.lista_materiais.itens_preliminares
        ),
    )
    assert text in export_circuits_csv(
        replace(result, divisao_circuitos=division)
    ).decode("utf-8-sig")
    assert text in export_preliminary_materials_csv(
        replace(result, lista_materiais=materials)
    ).decode("utf-8-sig")


def test_material_markdown_preserves_unrecognized_observation() -> None:
    project = StreamlitProjectInput(
        nome="Projeto fictício",
        tensao_padrao_v=Decimal("127"),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala de estar",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
        ),
    )
    result = execute_streamlit_mvp_flow(project)
    text = "Nesta fase... cabo ou eletroduto https://exemplo.invalid/area"
    materials = replace(
        result.lista_materiais,
        itens_preliminares=tuple(
            replace(item, observacao=text)
            for item in result.lista_materiais.itens_preliminares
        ),
    )
    rendered = renderizar_lista_materiais_markdown(materials)
    assert escape_markdown_user_text(text) in rendered
