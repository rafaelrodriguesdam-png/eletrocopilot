"""Form helpers stage inputs until submission on supported Streamlit releases."""

from decimal import Decimal

from streamlit_app_test_helpers import (
    click_button,
    environment_names,
    environments,
    set_number_input,
    set_text_input,
    start_app,
)


def test_environment_fields_are_committed_together_only_on_submission() -> None:
    app = start_app()
    app = set_text_input(app, "nome do ambiente", "Sala fictícia de compatibilidade")
    app = set_number_input(app, "area (m2)", 15.5)
    app = set_number_input(app, "perimetro (m)", 16.0)

    assert environment_names(app) == ()

    app = click_button(app, "adicionar ambiente")

    assert environment_names(app) == ("Sala fictícia de compatibilidade",)
    assert environments(app)[0].area_m2 == Decimal("15.5")
    assert environments(app)[0].perimetro_m == Decimal("16.0")
    assert app.exception == []
