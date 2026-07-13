"""Regression checks for AI-assisted development governance files."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_agents_file_exists_and_preserves_core_rules() -> None:
    agents_path = PROJECT_ROOT / "AGENTS.md"
    content = _read(agents_path)
    compact_content = _compact(content)

    assert agents_path.is_file()
    assert len(content.splitlines()) < 250
    for expected in (
        "AI must not perform engineering calculations",
        "domain nao importa Streamlit",
        "presentation nao implementa regra eletrica",
        "charts nao recalcula resultados",
        "CSV nao recalcula resultados",
        "JSON persiste somente dados de entrada",
        "novos campos que afetem resultados entram na assinatura deterministica",
        "todo novo campo relevante recebe teste de invalidacao",
        "Do not claim complete NBR 5410 compliance",
    ):
        assert expected in content

    assert (
        "must not run any Git command that changes the working tree, "
        "index/staging, history, references, branches, tags or remotes"
        in compact_content
    )
    for prohibited in (
        "`git add` or any staging action",
        "commit",
        "merge",
        "rebase",
        "checkout or switch",
        "restore",
        "reset",
        "clean",
        "stash",
        "branch creation or removal",
        "tag creation or removal",
        "remote changes",
        "push",
        "deploy",
        "`scripts/git-flow.ps1 finalizar`",
        "`scripts/git-flow.ps1 integrar`",
    ):
        assert prohibited in content


def test_claude_adapter_references_agents_without_duplicating_rules() -> None:
    content = _read(PROJECT_ROOT / "CLAUDE.md")

    assert "@AGENTS.md" in content
    assert "Use `AGENTS.md` as the main source" in content
    assert len(content.splitlines()) < 20


def test_openspec_templates_and_pilot_change_exist() -> None:
    for relative_path in (
        "openspec/README.md",
        "openspec/project.md",
        "openspec/templates/proposal.md",
        "openspec/templates/specification.md",
        "openspec/templates/design.md",
        "openspec/templates/tasks.md",
        "openspec/changes/README.md",
        "openspec/changes/appsec-beta-readonly/proposal.md",
        "openspec/changes/appsec-beta-readonly/specification.md",
        "openspec/changes/appsec-beta-readonly/design.md",
        "openspec/changes/appsec-beta-readonly/tasks.md",
    ):
        assert (PROJECT_ROOT / relative_path).is_file(), relative_path


def test_appsec_pilot_is_read_only_and_blocks_remote_attack() -> None:
    pilot_text = "\n".join(
        _read(path)
        for path in sorted(
            (PROJECT_ROOT / "openspec" / "changes" / "appsec-beta-readonly").glob(
                "*.md"
            )
        )
    )

    for expected in (
        "read-only",
        "No remote attack",
        "No automatic correction",
        "CSV Formula Injection",
        "Markdown injection",
        "unsafe_allow_html",
        "session isolation",
    ):
        assert expected in pilot_text


def test_agent_loops_have_required_governance_sections() -> None:
    for relative_path in (
        ".agent/loops/implementation.md",
        ".agent/loops/review.md",
        ".agent/loops/security-audit.md",
        ".agent/loops/beta-feedback.md",
    ):
        content = _read(PROJECT_ROOT / relative_path)
        for expected in (
            "## Trigger",
            "## Objective",
            "## Stop Rule",
            "## Final States",
            "## Required Output",
        ):
            assert expected in content, relative_path


def test_implementation_review_and_security_loops_block_git_write() -> None:
    for relative_path in (
        ".agent/loops/implementation.md",
        ".agent/loops/review.md",
        ".agent/loops/security-audit.md",
    ):
        content = _read(PROJECT_ROOT / relative_path)
        compact_content = _compact(content)
        assert "Git write" in content or "git add" in content
        for expected in (
            "commit",
            "merge",
            "rebase",
            "checkout",
            "switch",
            "restore",
            "reset",
            "clean",
            "stash",
            "push",
            "deploy",
        ):
            assert expected in compact_content, relative_path


def test_security_loop_is_read_only_and_does_not_modify_project_files() -> None:
    content = _read(PROJECT_ROOT / ".agent" / "loops" / "security-audit.md")

    for expected in (
        "Read-only means the loop may inspect and report",
        "Produce only the audit report",
        "Do not change production code",
        "Do not create or modify existing tests before human approval",
        "Do not change configuration",
        "Do not change dependencies",
        "Do not change CI",
        "Do not change infrastructure",
        "Do not run Git write actions",
        "Do not automatically correct findings",
        "Propose tests in the report",
        "Do not create or modify tests before human approval",
    ):
        assert expected in content


def test_beta_feedback_loop_stops_at_specification_handoff() -> None:
    content = _read(PROJECT_ROOT / ".agent" / "loops" / "beta-feedback.md")

    assert "Correct in a branch" not in content
    assert "Review before any publication" not in content
    assert "This loop does not implement corrections" in content
    assert "Deliver the approved specification to the implementation loop" in content
    assert "## Impact Classification" in content
    assert "## Final States" in content
    assert content.index("## Impact Classification") < content.index("## Final States")
    for impact in ("BLOQUEADOR", "ALTO", "MEDIO", "BAIXO", "SUGESTAO"):
        assert impact in content
    for final_state in (
        "CONFIRMADO PARA ESPECIFICACAO",
        "NAO REPRODUZIDO",
        "FORA DO ESCOPO",
        "PRECISA DE DECISAO HUMANA",
    ):
        assert final_state in content


def test_documents_state_previous_phases_were_not_migrated() -> None:
    expected = "As fases anteriores à Fase 21 não foram migradas"
    for relative_path in (
        "openspec/README.md",
        "docs/governanca-agentes.md",
        "docs/fase-21.md",
    ):
        assert expected in _read(PROJECT_ROOT / relative_path)


def test_governance_docs_are_registered_in_mkdocs() -> None:
    mkdocs = _read(PROJECT_ROOT / "mkdocs.yml")

    for expected in (
        "fase-21.md",
        "governanca-agentes.md",
        "portao-aprovacao-ia.md",
    ):
        assert expected in mkdocs


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _compact(content: str) -> str:
    return " ".join(content.split())
