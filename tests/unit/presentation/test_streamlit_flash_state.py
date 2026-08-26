"""Focused tests for extracted Streamlit flash-message state."""

from __future__ import annotations

from eletrocopilot.presentation.streamlit.state.flash import (
    FLASH_MESSAGE_STATE_KEY,
    pop_flash_message,
    set_flash_message,
)


def test_set_and_pop_flash_message_round_trip() -> None:
    state: dict[str, object] = {}

    set_flash_message(state, "success", "Projeto salvo")

    assert state[FLASH_MESSAGE_STATE_KEY] == (
        "success",
        "Projeto salvo",
    )

    assert pop_flash_message(state) == (
        "success",
        "Projeto salvo",
    )

    assert FLASH_MESSAGE_STATE_KEY not in state


def test_pop_flash_message_returns_none_when_absent() -> None:
    state: dict[str, object] = {}

    assert pop_flash_message(state) is None


def test_new_flash_message_replaces_previous_message() -> None:
    state: dict[str, object] = {}

    set_flash_message(state, "warning", "Primeira")
    set_flash_message(state, "error", "Segunda")

    assert pop_flash_message(state) == (
        "error",
        "Segunda",
    )
