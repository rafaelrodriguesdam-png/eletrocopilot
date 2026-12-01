"""Modern Streamlit navigation shell for EletroCopilot."""

from __future__ import annotations

import streamlit as st

_PAGE_ROOT = "src/eletrocopilot/presentation/streamlit/pages"


def run_navigation() -> None:
    """Register and run the selected EletroCopilot page."""

    selected_page = st.navigation(
        [
            st.Page(
                f"{_PAGE_ROOT}/overview.py",
                title="Visão geral",
                default=True,
            ),
            st.Page(
                f"{_PAGE_ROOT}/project.py",
                title="Projeto",
            ),
            st.Page(
                f"{_PAGE_ROOT}/environments.py",
                title="Ambientes e cargas",
            ),
            st.Page(
                f"{_PAGE_ROOT}/circuits.py",
                title="Circuitos e fases",
            ),
            st.Page(
                f"{_PAGE_ROOT}/results.py",
                title="Resultados",
            ),
            st.Page(
                f"{_PAGE_ROOT}/review.py",
                title="Revisão técnica",
                url_path="review",
            ),
            st.Page(
                f"{_PAGE_ROOT}/reports.py",
                title="Relatórios e exportação",
                url_path="reports",
            ),
            st.Page(
                f"{_PAGE_ROOT}/audit.py",
                title="Avançado / Auditoria",
                url_path="audit",
            ),
        ],
        position="top",
    )
    selected_page.run()
