# AppTest coverage for the visible residential supply-system interface.

from __future__ import annotations

from decimal import Decimal

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    PROJECT_VOLTAGE_STATE_KEY,
    add_environment,
    button_disabled,
    click_button,
    demo_confirmation_pending,
    generate_results,
    label_key,
    metric_value,
    set_checkbox,
    set_number_input,
    start_app,
    supply_system,
    text_contains,
)

from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
)


def _save_biphasic_supply(
    app: AppTest,
    *,
    phase_phase_voltage: float = 220.0,
) -> AppTest:
    app = set_checkbox(app, "f1", True)
    app = set_checkbox(app, "f2", True)
    app = set_checkbox(app, "neutro disponivel", True)
    app = set_number_input(app, "tensao fase-neutro (v)", 127.0)
    app = set_number_input(
        app,
        "tensao fase-fase (v)",
        phase_phase_voltage,
    )
    return click_button(app, "salvar")


def test_supply_starts_undeclared_without_inferred_values() -> None:
    app = start_app()

    assert supply_system(app) is None
    assert metric_value(app, "alimentacao") == "Não declarada"
    assert text_contains(app, "nenhuma fase ou tensao foi presumida")
    assert app.exception == []


def test_manual_supply_save_is_visible_and_has_user_origin() -> None:
    app = start_app()
    app = _save_biphasic_supply(app)

    supply = supply_system(app)
    assert supply is not None
    assert supply.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert supply.neutro_disponivel is True
    assert supply.tensao_fase_neutro_v == Decimal("127.0")
    assert supply.tensao_fase_fase_v == Decimal("220.0")
    assert supply.origem_dados == OrigemDadosAlimentacao.DECLARADA_USUARIO

    assert metric_value(app, "fases disponiveis") == "F1 · F2"
    assert metric_value(app, "neutro") == "Disponível"
    assert metric_value(app, "tensao f-n") == "127 V"
    assert metric_value(app, "tensao f-f") == "220 V"
    assert metric_value(app, "origem") == "Informado pelo usuário"
    assert app.exception == []


def test_supply_editor_changes_remain_draft_until_save() -> None:
    app = start_app()
    app = _save_biphasic_supply(app)

    committed = supply_system(app)
    assert committed is not None

    app = set_checkbox(app, "f2", False)

    assert supply_system(app) == committed
    assert (
        metric_value(
            app,
            "fases disponiveis",
        )
        == "F1 \u00b7 F2"
    )
    assert app.exception == []


def test_supply_save_resynchronizes_editor_after_rerun() -> None:
    app = start_app()
    app = _save_biphasic_supply(app)

    assert button_disabled(app, "remover") is False

    app = set_checkbox(app, "f2", False)
    app = click_button(app, "salvar")

    supply = supply_system(app)
    assert supply is not None
    assert supply.fases_disponiveis == (FaseAlimentacao.FASE_1,)
    assert supply.tensao_fase_fase_v is None

    phase_phase_input = next(
        item
        for item in app.number_input
        if label_key(item.label) == "tensao fase-fase (v)"
    )

    assert phase_phase_input.value == 0.0
    assert (
        bool(
            getattr(
                phase_phase_input,
                "disabled",
                False,
            )
        )
        is True
    )

    assert (
        metric_value(
            app,
            "tensao f-f",
        )
        == "\u2014"
    )

    assert app.exception == []


def test_supply_save_rejects_default_voltage_outside_declared_system() -> None:
    app = start_app()
    app = set_number_input(app, "tensao padrao (v)", 380.0)
    app = _save_biphasic_supply(app)

    assert supply_system(app) is None
    assert metric_value(app, "alimentacao") == "Não declarada"
    assert text_contains(app, "tensoes disponiveis")
    assert app.exception == []


def test_demo_loads_visible_academic_supply_system() -> None:
    app = start_app()
    app = click_button(app, "carregar exemplo residencial")

    supply = supply_system(app)
    assert supply is not None
    assert supply.fases_disponiveis == (
        FaseAlimentacao.FASE_1,
        FaseAlimentacao.FASE_2,
    )
    assert supply.origem_dados == OrigemDadosAlimentacao.EXEMPLO_ACADEMICO

    assert metric_value(app, "fases disponiveis") == "F1 · F2"
    assert metric_value(app, "tensao f-n") == "127 V"
    assert metric_value(app, "tensao f-f") == "220 V"
    assert metric_value(app, "origem") == "Exemplo acadêmico"
    assert app.exception == []


def test_saved_supply_change_and_removal_mark_generated_results_stale() -> None:
    app = start_app()
    app = add_environment(app, "Sala")
    app = _save_biphasic_supply(app)
    app = generate_results(app)

    assert label_key(metric_value(app, "resultados")) == "atualizados"

    app = set_number_input(app, "tensao fase-fase (v)", 230.0)
    app = click_button(app, "salvar")

    supply = supply_system(app)
    assert supply is not None
    assert supply.tensao_fase_fase_v == Decimal("230.0")
    assert label_key(metric_value(app, "resultados")) == "desatualizados"

    app = generate_results(app)
    assert label_key(metric_value(app, "resultados")) == "atualizados"

    app = click_button(app, "remover")

    assert supply_system(app) is None
    assert metric_value(app, "alimentacao") == "Não declarada"
    assert label_key(metric_value(app, "resultados")) == "desatualizados"
    assert app.exception == []


def test_demo_requires_confirmation_before_replacing_supply_only_project() -> None:
    app = start_app()
    app = _save_biphasic_supply(app)

    app = click_button(app, "carregar exemplo residencial")

    assert demo_confirmation_pending(app)
    assert supply_system(app) is not None
    assert text_contains(app, "confirme para substituir")
    assert app.exception == []


def test_saved_supply_limits_default_voltage_and_selection_stales_results() -> None:
    app = click_button(start_app(), "carregar exemplo residencial")
    app = generate_results(app)

    voltage = next(
        item for item in app.selectbox if label_key(item.label) == "tensao padrao (v)"
    )
    assert voltage.options == ["127 V", "220 V"]
    assert not any(
        label_key(item.label) == "tensao padrao (v)" for item in app.number_input
    )

    app = voltage.select(Decimal("220")).run()
    assert app.session_state[PROJECT_VOLTAGE_STATE_KEY] == Decimal("220")
    assert label_key(metric_value(app, "resultados")) == "desatualizados"
    app = generate_results(app)
    assert label_key(metric_value(app, "resultados")) == "atualizados"
    assert app.exception == []


def test_supply_voltage_replacement_is_explicit_and_saved_with_supply() -> None:
    app = _save_biphasic_supply(start_app())
    original = supply_system(app)
    app = set_number_input(app, "tensao fase-neutro (v)", 110.0)
    app = set_number_input(app, "tensao fase-fase (v)", 230.0)

    app = click_button(app, "salvar")
    assert supply_system(app) == original
    assert app.session_state[PROJECT_VOLTAGE_STATE_KEY] == Decimal("127")

    replacement = next(
        item
        for item in app.selectbox
        if label_key(item.label) == "tensao padrao para esta alimentacao (v)"
    )
    assert replacement.value is None
    assert replacement.options == ["110 V", "230 V"]
    app = replacement.select(Decimal("230")).run()
    assert supply_system(app) == original
    assert app.session_state[PROJECT_VOLTAGE_STATE_KEY] == Decimal("127")

    app = click_button(app, "salvar")
    updated = supply_system(app)
    assert updated is not None
    assert updated.tensao_fase_neutro_v == Decimal("110")
    assert updated.tensao_fase_fase_v == Decimal("230")
    assert app.session_state[PROJECT_VOLTAGE_STATE_KEY] == Decimal("230")

    app = click_button(app, "remover")
    free_voltage = next(
        item
        for item in app.number_input
        if label_key(item.label) == "tensao padrao (v)"
    )
    assert free_voltage.value == 230.0
    assert app.exception == []
