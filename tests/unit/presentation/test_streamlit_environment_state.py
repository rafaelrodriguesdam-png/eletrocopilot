"""Focused tests for extracted Streamlit environment state."""

from __future__ import annotations

from decimal import Decimal

from eletrocopilot.domain.enums import TipoAmbiente
from eletrocopilot.presentation.streamlit.flow import StreamlitEnvironmentInput
from eletrocopilot.presentation.streamlit.state.environments import (
    ENVIRONMENTS_STATE_KEY,
    environment_state,
    initialize_environment_state,
    replace_environment_state,
    set_environment_state,
)


def _environment(name: str) -> StreamlitEnvironmentInput:
    return StreamlitEnvironmentInput(
        nome=name,
        tipo=TipoAmbiente.SALA,
        area_m2=Decimal("12"),
        perimetro_m=Decimal("14"),
    )


def test_initialize_environment_state_creates_empty_collection() -> None:
    state: dict[str, object] = {}

    initialize_environment_state(state)

    assert state[ENVIRONMENTS_STATE_KEY] == []


def test_initialize_environment_state_preserves_existing_collection() -> None:
    existing = [_environment("Sala")]
    state: dict[str, object] = {
        ENVIRONMENTS_STATE_KEY: existing,
    }

    initialize_environment_state(state)

    assert state[ENVIRONMENTS_STATE_KEY] is existing


def test_environment_state_initializes_when_missing() -> None:
    state: dict[str, object] = {}

    environments = environment_state(state)

    assert environments == []
    assert state[ENVIRONMENTS_STATE_KEY] is environments


def test_replace_environment_state_preserves_list_identity() -> None:
    environments = [_environment("Sala")]
    state: dict[str, object] = {
        ENVIRONMENTS_STATE_KEY: environments,
    }
    updated = (
        _environment("Quarto"),
        _environment("Cozinha"),
    )

    replace_environment_state(
        state,
        environments,
        updated,
    )

    assert state[ENVIRONMENTS_STATE_KEY] is environments
    assert tuple(item.nome for item in environments) == (
        "Quarto",
        "Cozinha",
    )


def test_set_environment_state_stores_fresh_collection() -> None:
    original = [
        _environment("Sala"),
        _environment("Quarto"),
    ]
    state: dict[str, object] = {}

    stored = set_environment_state(state, original)

    assert stored == original
    assert state[ENVIRONMENTS_STATE_KEY] is stored
    assert stored is not original
