"""Flash-message state helpers for the Streamlit presentation."""

from __future__ import annotations

from collections.abc import MutableMapping
from typing import cast

type SessionState = MutableMapping[str, object]
type FlashMessage = tuple[str, str]


FLASH_MESSAGE_STATE_KEY = "eletrocopilot_streamlit_flash_message"


def set_flash_message(
    session_state: SessionState,
    kind: str,
    message: str,
) -> None:
    """Store one flash message for the next render cycle."""

    session_state[FLASH_MESSAGE_STATE_KEY] = (kind, message)


def pop_flash_message(
    session_state: SessionState,
) -> FlashMessage | None:
    """Consume the current flash message, if present."""

    return cast(
        FlashMessage | None,
        session_state.pop(FLASH_MESSAGE_STATE_KEY, None),
    )
