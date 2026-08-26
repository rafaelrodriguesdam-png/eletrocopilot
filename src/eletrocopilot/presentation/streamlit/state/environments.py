"""Environment collection state helpers for Streamlit presentation."""

from __future__ import annotations

from collections.abc import MutableMapping, Sequence
from typing import cast

from eletrocopilot.presentation.streamlit.flow import StreamlitEnvironmentInput

type SessionState = MutableMapping[str, object]


ENVIRONMENTS_STATE_KEY = "eletrocopilot_streamlit_environments"


def initialize_environment_state(session_state: SessionState) -> None:
    """Initialize the environment collection when absent."""

    session_state.setdefault(ENVIRONMENTS_STATE_KEY, [])


def environment_state(
    session_state: SessionState,
) -> list[StreamlitEnvironmentInput]:
    """Return the mutable environment collection used by the UI."""

    if ENVIRONMENTS_STATE_KEY not in session_state:
        session_state[ENVIRONMENTS_STATE_KEY] = []

    return cast(
        list[StreamlitEnvironmentInput],
        session_state[ENVIRONMENTS_STATE_KEY],
    )


def set_environment_state(
    session_state: SessionState,
    environments: Sequence[StreamlitEnvironmentInput],
) -> list[StreamlitEnvironmentInput]:
    """Store a fresh environment collection and return it."""

    stored_environments = list(environments)
    session_state[ENVIRONMENTS_STATE_KEY] = stored_environments
    return stored_environments


def replace_environment_state(
    session_state: SessionState,
    environments: list[StreamlitEnvironmentInput],
    updated_environments: Sequence[StreamlitEnvironmentInput],
) -> None:
    """Replace environments while preserving the current list identity."""

    environments.clear()
    environments.extend(updated_environments)
    session_state[ENVIRONMENTS_STATE_KEY] = environments
