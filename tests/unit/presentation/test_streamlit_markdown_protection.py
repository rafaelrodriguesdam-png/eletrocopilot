"""Streamlit-facing regression tests for protected Markdown text."""

from __future__ import annotations

from streamlit.testing.v1 import AppTest

from eletrocopilot.infrastructure.reports.formatting import escape_markdown_user_text


def test_streamlit_markdown_receives_autolink_tokens_as_inline_code() -> None:
    markdown = escape_markdown_user_text(
        "https://exemplo.invalid http://exemplo.invalid "
        "www.exemplo.invalid usuario@exemplo.invalid "
        "usuario_nome@exemplo.invalid https://exemplo.invalid/a_b "
        "https://exemplo.invalid?a=1&b=2 https://exemplo.invalid/a`b"
    )
    app = AppTest.from_string(
        "import streamlit as st\n" f"st.markdown({markdown!r})\n",
    ).run(timeout=10)

    delivered = app.markdown[0].value

    assert "`https://exemplo.invalid`" in delivered
    assert "`http://exemplo.invalid`" in delivered
    assert "`www.exemplo.invalid`" in delivered
    assert "`usuario@exemplo.invalid`" in delivered
    assert "`usuario_nome@exemplo.invalid`" in delivered
    assert "`https://exemplo.invalid/a_b`" in delivered
    assert "`https://exemplo.invalid?a=1&b=2`" in delivered
    assert "``https://exemplo.invalid/a`b``" in delivered
    assert r"a\_b" not in delivered
    assert "&amp;b=2" not in delivered
    assert r"https\://exemplo.invalid" not in delivered
    assert r"http\://exemplo.invalid" not in delivered
    assert r"www\.exemplo.invalid" not in delivered
    assert r"usuario\@exemplo.invalid" not in delivered
