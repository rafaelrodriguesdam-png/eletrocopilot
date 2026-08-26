"""Edit-state helpers for the Streamlit presentation."""

from __future__ import annotations

from collections.abc import MutableMapping, Sequence

from eletrocopilot.presentation.streamlit.flow import StreamlitEnvironmentInput

type SessionState = MutableMapping[str, object]
type EditTarget = tuple[str, int, int | None]


EDIT_TARGET_STATE_KEY = "eletrocopilot_streamlit_edit_target"
EDIT_KIND_ENVIRONMENT = "environment"
EDIT_KIND_LOAD = "load"
LEGACY_EDIT_STATE_KEYS = (
    "eletrocopilot_streamlit_environment_edit_index",
    "eletrocopilot_streamlit_load_edit_environment_index",
    "eletrocopilot_streamlit_load_edit_index",
)


def initialize_edit_state(session_state: SessionState) -> None:
    """Initialize current edit state and discard obsolete state keys."""

    for key in LEGACY_EDIT_STATE_KEYS:
        session_state.pop(key, None)
    session_state.setdefault(EDIT_TARGET_STATE_KEY, None)


def current_environment_edit_index(
    session_state: SessionState,
    environments: Sequence[StreamlitEnvironmentInput],
) -> int | None:
    target = current_edit_target(session_state, environments)
    if target is not None and target[0] == EDIT_KIND_ENVIRONMENT:
        return target[1]
    return None


def current_load_edit_target(
    session_state: SessionState,
    environments: Sequence[StreamlitEnvironmentInput],
) -> tuple[int, int] | None:
    target = current_edit_target(session_state, environments)
    if target is None or target[0] != EDIT_KIND_LOAD:
        return None

    environment_index, load_index = target[1], target[2]
    if isinstance(load_index, int):
        return environment_index, load_index
    return None


def current_edit_target(
    session_state: SessionState,
    environments: Sequence[StreamlitEnvironmentInput],
) -> EditTarget | None:
    raw_target = session_state.get(EDIT_TARGET_STATE_KEY)
    if raw_target is None:
        return None

    if (
        not isinstance(raw_target, tuple)
        or len(raw_target) != 3
        or not isinstance(raw_target[0], str)
        or not isinstance(raw_target[1], int)
    ):
        clear_edit_state(session_state)
        return None

    kind, environment_index, load_index = raw_target

    if kind == EDIT_KIND_ENVIRONMENT:
        if load_index is None and 0 <= environment_index < len(environments):
            return kind, environment_index, None
        clear_edit_state(session_state)
        return None

    if kind == EDIT_KIND_LOAD and isinstance(load_index, int):
        if 0 <= environment_index < len(environments) and 0 <= load_index < len(
            environments[environment_index].cargas
        ):
            return kind, environment_index, load_index
        clear_edit_state(session_state)
        return None

    clear_edit_state(session_state)
    return None


def has_active_edit(
    session_state: SessionState,
    environments: Sequence[StreamlitEnvironmentInput],
) -> bool:
    return current_edit_target(session_state, environments) is not None


def set_environment_edit_target(
    session_state: SessionState,
    environment_index: int,
) -> None:
    session_state[EDIT_TARGET_STATE_KEY] = (
        EDIT_KIND_ENVIRONMENT,
        environment_index,
        None,
    )


def set_load_edit_target(
    session_state: SessionState,
    environment_index: int,
    load_index: int,
) -> None:
    session_state[EDIT_TARGET_STATE_KEY] = (
        EDIT_KIND_LOAD,
        environment_index,
        load_index,
    )


def clear_edit_state(session_state: SessionState) -> None:
    session_state[EDIT_TARGET_STATE_KEY] = None
    for key in LEGACY_EDIT_STATE_KEYS:
        session_state.pop(key, None)


def clear_out_of_range_index(
    session_state: SessionState,
    key: str,
    length: int,
) -> None:
    current = session_state.get(key)
    if not isinstance(current, int) or current < 0 or current >= length:
        session_state[key] = 0
