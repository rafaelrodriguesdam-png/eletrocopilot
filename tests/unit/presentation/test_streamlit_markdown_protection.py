"""Streamlit-facing regression tests for protected Markdown text."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from eletrocopilot.infrastructure.reports.formatting import escape_markdown_user_text


def test_streamlit_markdown_receives_text_without_residual_autolink_tokens() -> None:
    markdown = escape_markdown_user_text(
        "https://exemplo.invalid http://exemplo.invalid "
        "www.exemplo.invalid usuario@exemplo.invalid"
    )
    app = AppTest.from_string(
        "import streamlit as st\n" f"st.markdown({markdown!r})\n",
    ).run(timeout=10)

    delivered = app.markdown[0].value

    assert r"https\://exemplo.invalid" in delivered
    assert r"http\://exemplo.invalid" in delivered
    assert r"www\.exemplo.invalid" in delivered
    assert r"usuario\@exemplo.invalid" in delivered
    assert "https://exemplo.invalid" not in delivered
    assert "http://exemplo.invalid" not in delivered
    assert "www.exemplo.invalid" not in delivered
    assert "usuario@exemplo.invalid" not in delivered
