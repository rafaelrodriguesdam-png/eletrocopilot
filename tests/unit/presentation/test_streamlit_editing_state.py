"""Focused tests for extracted Streamlit edit-state helpers."""

from __future__ import annotations

from decimal import Decimal

from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitEnvironmentInput,
    StreamlitLoadInput,
)
from eletrocopilot.presentation.streamlit.state.editing import (
    EDIT_TARGET_STATE_KEY,
    LEGACY_EDIT_STATE_KEYS,
    clear_edit_state,
    clear_out_of_range_index,
    current_edit_target,
    current_environment_edit_index,
    current_load_edit_target,
    has_active_edit,
    initialize_edit_state,
    set_environment_edit_target,
    set_load_edit_target,
)


def _environment() -> StreamlitEnvironmentInput:
    return StreamlitEnvironmentInput(
        nome="Sala",
        tipo=TipoAmbiente.SALA,
        area_m2=Decimal("12"),
        perimetro_m=Decimal("14"),
        cargas=(
            StreamlitLoadInput(
                nome="Carga",
                tipo=TipoCarga.TUE,
                potencia_va=Decimal("1000"),
            ),
        ),
    )


def test_initialize_edit_state_removes_legacy_keys() -> None:
    state: dict[str, object] = {
        LEGACY_EDIT_STATE_KEYS[0]: 1,
        LEGACY_EDIT_STATE_KEYS[1]: 2,
        LEGACY_EDIT_STATE_KEYS[2]: 3,
    }

    initialize_edit_state(state)

    assert state[EDIT_TARGET_STATE_KEY] is None
    assert all(key not in state for key in LEGACY_EDIT_STATE_KEYS)


def test_environment_edit_target_round_trip() -> None:
    state: dict[str, object] = {}
    environments = (_environment(),)

    set_environment_edit_target(state, 0)

    assert current_edit_target(state, environments) == ("environment", 0, None)
    assert current_environment_edit_index(state, environments) == 0
    assert current_load_edit_target(state, environments) is None
    assert has_active_edit(state, environments)


def test_load_edit_target_round_trip() -> None:
    state: dict[str, object] = {}
    environments = (_environment(),)

    set_load_edit_target(state, 0, 0)

    assert current_edit_target(state, environments) == ("load", 0, 0)
    assert current_environment_edit_index(state, environments) is None
    assert current_load_edit_target(state, environments) == (0, 0)
    assert has_active_edit(state, environments)


def test_invalid_edit_target_is_cleared() -> None:
    state: dict[str, object] = {
        EDIT_TARGET_STATE_KEY: ("environment", 99, None),
    }

    assert current_edit_target(state, (_environment(),)) is None
    assert state[EDIT_TARGET_STATE_KEY] is None


def test_clear_edit_state_removes_legacy_keys() -> None:
    state: dict[str, object] = {
        EDIT_TARGET_STATE_KEY: ("environment", 0, None),
        LEGACY_EDIT_STATE_KEYS[0]: 1,
    }

    clear_edit_state(state)

    assert state[EDIT_TARGET_STATE_KEY] is None
    assert LEGACY_EDIT_STATE_KEYS[0] not in state


def test_clear_out_of_range_index_preserves_valid_index_and_resets_invalid() -> None:
    valid_state: dict[str, object] = {"index": 1}

    clear_out_of_range_index(valid_state, "index", 3)

    assert valid_state.get("index") == 1

    invalid_state: dict[str, object] = {"index": 4}

    clear_out_of_range_index(invalid_state, "index", 3)

    assert invalid_state.get("index") == 0
