"""Editing imported environment measurements must not silently round them."""

from dataclasses import replace
from decimal import Decimal

import pytest
from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    click_button,
    environments,
    export_current_project_json,
    generate_results,
    import_uploaded_json,
    result,
    set_number_input,
    set_text_input,
    start_app,
    text_contains,
    upload_json,
)

from eletrocopilot.presentation.streamlit import (
    StreamlitEnvironmentInput,
    build_residential_demo_input,
    export_streamlit_project_to_json,
    import_streamlit_project_from_json,
)


def _imported_kitchen(
    page: str, perimeter: str
) -> tuple[AppTest, StreamlitEnvironmentInput]:
    demo = build_residential_demo_input()
    kitchen = replace(
        demo.ambientes[2],
        area_m2=Decimal("9.0000000000000001"),
        perimetro_m=Decimal(perimeter),
    )
    project = replace(demo, ambientes=(kitchen,))
    app = start_app()
    app = upload_json(app, export_streamlit_project_to_json(project))
    app = import_uploaded_json(app)
    app = generate_results(app)
    app = app.switch_page(
        f"src/eletrocopilot/presentation/streamlit/pages/{page}.py"
    ).run(timeout=20)
    return app, kitchen


@pytest.mark.parametrize("page", ["overview", "environments"])
@pytest.mark.parametrize("rename", [False, True])
@pytest.mark.parametrize(
    ("perimeter", "expected_points"),
    [("7.0000000000000001", 3), ("6.9999999999999999", 2), ("7.01", 3)],
)
def test_saving_imported_measurements_preserves_precision_and_forecast(
    page: str, rename: bool, perimeter: str, expected_points: int
) -> None:
    app, original = _imported_kitchen(page, perimeter)
    before = result(app).previsao_carga.ambientes[0]
    assert before.quantidade_tug == expected_points

    app = click_button(app, "editar ambiente selecionado")
    precision_notice = text_contains(
        app, "medidas nao alteradas preservam a precisao original"
    )
    if rename:
        app = set_text_input(app, "nome do ambiente", "Cozinha renomeada")
    app = click_button(app, "salvar alteracoes")

    expected = replace(original, nome="Cozinha renomeada") if rename else original
    assert tuple(environments(app)) == (expected,)
    assert precision_notice
    exported = export_current_project_json(app)
    assert str(original.area_m2) in exported
    assert str(original.perimetro_m) in exported
    assert import_streamlit_project_from_json(exported).ambientes == (expected,)

    app = app.switch_page(
        "src/eletrocopilot/presentation/streamlit/pages/results.py"
    ).run(timeout=20)
    app = generate_results(app)
    after = result(app).previsao_carga.ambientes[0]
    assert after.quantidade_tug == before.quantidade_tug
    assert after.potencia_iluminacao == before.potencia_iluminacao
    assert app.exception == []


@pytest.mark.parametrize("page", ["overview", "environments"])
@pytest.mark.parametrize("field", ["area", "perimeter"])
def test_actual_measurement_change_preserves_the_other_measurement(
    page: str, field: str
) -> None:
    app, original = _imported_kitchen(page, "7.0000000000000001")
    app = click_button(app, "editar ambiente selecionado")
    app = set_number_input(
        app,
        "area (m2)" if field == "area" else "perimetro (m)",
        12.5 if field == "area" else 10.51,
    )
    app = click_button(app, "salvar alteracoes")

    expected = (
        replace(original, area_m2=Decimal("12.5"))
        if field == "area"
        else replace(original, perimetro_m=Decimal("10.51"))
    )
    assert tuple(environments(app)) == (expected,)
    assert import_streamlit_project_from_json(
        export_current_project_json(app)
    ).ambientes == (expected,)
    app = app.switch_page(
        "src/eletrocopilot/presentation/streamlit/pages/results.py"
    ).run(timeout=20)
    app = generate_results(app)
    assert result(app).previsao_carga.ambientes[0].quantidade_tug == (
        3 if field == "area" else 4
    )
    assert app.exception == []


@pytest.mark.parametrize("page", ["overview", "environments"])
def test_cancelling_measurement_edit_preserves_inputs_and_results(page: str) -> None:
    app, original = _imported_kitchen(page, "7.0000000000000001")
    before_json = export_current_project_json(app)
    before_result = result(app)
    app = click_button(app, "editar ambiente selecionado")
    app = set_number_input(app, "perimetro (m)", 20.0)
    app = click_button(app, "cancelar edicao")

    assert tuple(environments(app)) == (original,)
    assert export_current_project_json(app) == before_json
    assert result(app) == before_result
    assert app.exception == []
