"""Physical-point UI inputs survive blocking, editing and JSON persistence."""

from streamlit_app_test_helpers import (
    ENVIRONMENTS_STATE_KEY,
    click_button,
    export_current_project_json,
    generated_signature,
    label_key,
    metric_value,
    result,
    start_app,
    text_contains,
)

from eletrocopilot.domain.enums import TipoAmbiente
from eletrocopilot.presentation.streamlit.json_local import (
    import_streamlit_project_from_json,
)


def test_total_and_analogy_are_collected_and_persisted() -> None:
    app = start_app()
    app.selectbox(key="environment_type_new").set_value(
        TipoAmbiente.ANALOGO_COZINHA_SERVICO
    )
    app.number_input(key="environment_tug_points_new").set_value(5)
    app.text_area(key="environment_analogy_new").set_value(
        "Uso de preparo no espaço gourmet"
    )
    app = click_button(app, "adicionar ambiente")
    room = app.session_state[ENVIRONMENTS_STATE_KEY][0]
    assert room.quantidade_pontos_tug_prevista == 5
    assert room.justificativa_analogia == "Uso de preparo no espaço gourmet"
    app = click_button(app, "gerar resultados do projeto")
    assert result(app).previsao_carga.ambientes[0].origem_quantidade_tug == "declarada"
    imported = import_streamlit_project_from_json(export_current_project_json(app))
    assert imported.ambientes[0] == room
    app = app.switch_page(
        "src/eletrocopilot/presentation/streamlit/pages/reports.py"
    ).run(timeout=20)
    assert text_contains(app, "uso de preparo no espaço gourmet")
    assert app.exception == []


def test_missing_analogy_is_saved_but_engine_blocks_without_losing_input() -> None:
    app = start_app()
    app.selectbox(key="environment_type_new").set_value(
        TipoAmbiente.ANALOGO_COZINHA_SERVICO
    )
    app = click_button(app, "adicionar ambiente")
    assert text_contains(app, "ambiente análogo sem justificativa")
    app = click_button(app, "gerar resultados do projeto")
    assert any("justificativa" in label_key(str(item.value)) for item in app.error)
    assert len(app.session_state[ENVIRONMENTS_STATE_KEY]) == 1
    assert generated_signature(app) is None
    assert app.exception == []


def test_below_minimum_is_an_actionable_engine_error_and_preserves_declared_total() -> (
    None
):
    app = start_app()
    app.number_input(key="environment_tug_points_new").set_value(1)
    app = click_button(app, "adicionar ambiente")
    app = click_button(app, "gerar resultados do projeto")
    assert any("inferior ao minimo" in label_key(str(item.value)) for item in app.error)
    assert (
        app.session_state[ENVIRONMENTS_STATE_KEY][0].quantidade_pontos_tug_prevista == 1
    )
    assert generated_signature(app) is None
    assert app.exception == []


def test_editing_physical_total_marks_results_stale_and_regenerates() -> None:
    app = start_app()
    app.number_input(key="environment_tug_points_new").set_value(4)
    app = click_button(app, "adicionar ambiente")
    app = click_button(app, "gerar resultados do projeto")
    old_signature = generated_signature(app)
    app = click_button(app, "editar ambiente selecionado")
    assert app.number_input(key="environment_tug_points_edit_0").value == 4
    app.number_input(key="environment_tug_points_edit_0").set_value(5)
    app = click_button(app, "salvar alteracoes")
    assert label_key(metric_value(app, "resultados")) == "desatualizados"
    assert generated_signature(app) == old_signature
    app = click_button(app, "gerar resultados do projeto")
    assert generated_signature(app) != old_signature
    assert result(app).previsao_carga.ambientes[0].quantidade_tug == 5
    assert app.exception == []


def test_imported_legacy_tug_can_be_reviewed_and_explicitly_reconciled() -> None:
    from dataclasses import replace
    from decimal import Decimal

    from streamlit_app_test_helpers import import_uploaded_json, upload_json

    from eletrocopilot.domain.enums import TipoCarga
    from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
    from eletrocopilot.presentation.streamlit.flow import StreamlitLoadInput
    from eletrocopilot.presentation.streamlit.json_local import (
        export_streamlit_project_to_json,
    )

    demo = build_residential_demo_input()
    room = replace(
        demo.ambientes[0],
        quantidade_pontos_tug_prevista=4,
        cargas=(
            StreamlitLoadInput(
                nome="TUG legada", tipo=TipoCarga.TUG, potencia_va=Decimal("100")
            ),
        ),
    )
    payload = export_streamlit_project_to_json(replace(demo, ambientes=(room,)))
    app = import_uploaded_json(upload_json(start_app(), payload))
    app = click_button(app, "gerar resultados do projeto")
    assert any("reconcilie" in label_key(str(item.value)) for item in app.error)
    assert len(app.session_state[ENVIRONMENTS_STATE_KEY][0].cargas) == 1
    app = click_button(app, "editar carga selecionada")
    assert text_contains(app, "unidades de carga, não pontos físicos")
    assert app.exception == []
    app = click_button(app, "cancelar edicao")
    assert len(app.session_state[ENVIRONMENTS_STATE_KEY][0].cargas) == 1
    app = click_button(app, "remover carga selecionada")
    assert app.session_state[ENVIRONMENTS_STATE_KEY][0].cargas == ()
    app = click_button(app, "gerar resultados do projeto")
    assert result(app).previsao_carga.ambientes[0].quantidade_tug == 4
    assert app.exception == []
