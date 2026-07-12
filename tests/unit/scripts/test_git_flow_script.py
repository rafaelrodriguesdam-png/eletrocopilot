"""Tests for the safe PowerShell Git flow helper."""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import tempfile
from collections.abc import Callable, Generator
from pathlib import Path
from typing import Any

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = PROJECT_ROOT / "scripts" / "git-flow.ps1"
TEMP_DIRS: list[Path] = []


@pytest.fixture(autouse=True)
def cleanup_temp_repositories() -> Generator[None]:
    """Remove temporary Git repositories created by each test."""

    yield
    for path in TEMP_DIRS:
        _remove_tree(path)
    TEMP_DIRS.clear()


def test_help_with_missing_action() -> None:
    repo = _make_repo()

    result = _run_script(repo, ())

    assert result.returncode == 1
    assert "Uso:" in result.stdout


def test_rejects_unknown_action() -> None:
    repo = _make_repo()

    result = _run_script(repo, ("desconhecida",))

    assert result.returncode == 1
    assert "Ação desconhecida" in result.stdout


def test_verify_on_main_warns_and_does_not_change_repository() -> None:
    repo = _make_repo()
    before_status = _git(repo, "status", "--porcelain=v1").stdout
    before_head = _git(repo, "rev-parse", "HEAD").stdout

    result = _run_script(repo, ("verificar",))

    assert result.returncode == 0
    assert "Você está na main" in result.stdout
    assert "Nenhuma alteração foi realizada" in result.stdout
    assert _git(repo, "status", "--porcelain=v1").stdout == before_status
    assert _git(repo, "rev-parse", "HEAD").stdout == before_head


def test_verify_on_phase_branch_reports_phase_branch() -> None:
    repo = _make_repo()
    _git(repo, "switch", "-c", "fase-teste")

    result = _run_script(repo, ("verificar",))

    assert result.returncode == 0
    assert "Branch atual: fase-teste" in result.stdout
    assert "branch de fase" in result.stdout


def test_finalize_is_refused_on_main_and_does_not_commit() -> None:
    repo = _make_repo()
    _write(repo / "change.txt", "mudanca\n")
    before_head = _git(repo, "rev-parse", "HEAD").stdout

    result = _run_script(repo, ("finalizar", "-Mensagem", "feat: teste"))

    assert result.returncode == 1
    assert "não pode ser executada na main" in result.stdout
    assert _git(repo, "rev-parse", "HEAD").stdout == before_head


def test_finalize_with_clean_tree_exits_without_error() -> None:
    repo = _make_repo()
    _git(repo, "switch", "-c", "fase-limpa")

    result = _run_script(repo, ("finalizar", "-Mensagem", "feat: nada"))

    assert result.returncode == 0
    assert "Não há alterações para finalizar" in result.stdout


def test_finalize_rejects_blank_message() -> None:
    repo = _make_repo()
    _git(repo, "switch", "-c", "fase-msg")
    _write(repo / "change.txt", "mudanca\n")

    result = _run_script(repo, ("finalizar", "-Mensagem", "   "))

    assert result.returncode == 1
    assert "Mensagem de commit vazia" in result.stdout


def test_finalize_cancel_before_git_add_leaves_files_unstaged() -> None:
    repo = _make_repo()
    _git(repo, "switch", "-c", "fase-cancelar-add")
    _write(repo / "change.txt", "mudanca\n")

    result = _run_script(
        repo,
        ("finalizar", "-Mensagem", "feat: cancelar add"),
        stdin="NAO\n",
        with_fake_uv=True,
    )

    assert result.returncode == 0
    assert "Nenhuma alteração foi adicionada" in result.stdout
    assert "?? change.txt" in _git(repo, "status", "--porcelain=v1").stdout


def test_finalize_cancel_before_commit_keeps_files_staged() -> None:
    repo = _make_repo()
    _git(repo, "switch", "-c", "fase-cancelar-commit")
    _write(repo / "change.txt", "mudanca\n")

    result = _run_script(
        repo,
        ("finalizar", "-Mensagem", "feat: cancelar commit"),
        stdin="CONFIRMAR\nNAO\n",
        with_fake_uv=True,
    )

    assert result.returncode == 0
    assert "arquivos permanecem staged" in result.stdout.lower()
    assert "A  change.txt" in _git(repo, "status", "--porcelain=v1").stdout
    assert "git diff --cached" in result.stdout


def test_finalize_preserves_commit_message() -> None:
    repo = _make_repo()
    _git(repo, "switch", "-c", "fase-commit")
    _write(repo / "change.txt", "mudanca\n")

    result = _run_script(
        repo,
        ("finalizar", "-Mensagem", "feat: mensagem preservada"),
        stdin="CONFIRMAR\nCONFIRMAR\n",
        with_fake_uv=True,
    )

    assert result.returncode == 0
    assert _git(repo, "log", "-1", "--pretty=%s").stdout.strip() == (
        "feat: mensagem preservada"
    )
    assert _git(repo, "branch", "--show-current").stdout.strip() == "fase-commit"


def test_integrate_refuses_dirty_tree() -> None:
    repo = _make_repo()
    _git(repo, "switch", "-c", "fase-suja")
    _write(repo / "change.txt", "mudanca\n")

    result = _run_script(repo, ("integrar",))

    assert result.returncode == 1
    assert "árvore não está limpa" in result.stdout.lower()


def test_integrate_refuses_branch_without_own_commit() -> None:
    repo, _origin = _make_repo_with_origin()
    _git(repo, "switch", "-c", "fase-sem-commit")

    result = _run_script(repo, ("integrar",))

    assert result.returncode == 1
    assert "não possui commit próprio" in result.stdout


def test_integrate_cancel_before_checkout_keeps_phase_branch() -> None:
    repo, _origin = _make_repo_with_origin()
    _make_phase_commit(repo, "fase-cancelar-checkout")

    result = _run_script(repo, ("integrar",), stdin="NAO\n")

    assert result.returncode == 0
    assert "cancelada antes de trocar de branch" in result.stdout.lower()
    assert _git(repo, "branch", "--show-current").stdout.strip() == (
        "fase-cancelar-checkout"
    )


def test_integrate_fast_forward_and_cancel_push_leaves_main_clean() -> None:
    repo, _origin = _make_repo_with_origin()
    _make_phase_commit(repo, "fase-ff")
    phase_head = _git(repo, "rev-parse", "HEAD").stdout.strip()

    result = _run_script(repo, ("integrar",), stdin="CONFIRMAR\nNAO\n")

    assert result.returncode == 0
    assert "Push cancelado" in result.stdout
    assert "git push origin main" in result.stdout
    assert _git(repo, "branch", "--show-current").stdout.strip() == "main"
    assert _git(repo, "rev-parse", "main").stdout.strip() == phase_head
    assert _git(repo, "status", "--porcelain=v1").stdout == ""


def test_integrate_does_not_delete_phase_branch() -> None:
    repo, _origin = _make_repo_with_origin()
    _make_phase_commit(repo, "fase-preservada")

    result = _run_script(repo, ("integrar",), stdin="CONFIRMAR\nNAO\n")

    assert result.returncode == 0
    branches = _git(repo, "branch", "--format=%(refname:short)").stdout.splitlines()
    assert "fase-preservada" in branches


def test_integrate_success_can_push_to_temporary_origin() -> None:
    repo, origin = _make_repo_with_origin()
    _make_phase_commit(repo, "fase-push-local")
    phase_head = _git(repo, "rev-parse", "HEAD").stdout.strip()

    result = _run_script(repo, ("integrar",), stdin="CONFIRMAR\nCONFIRMAR\n")

    assert result.returncode == 0
    assert "main local enviada" in result.stdout
    origin_main = _git(origin, "rev-parse", "main").stdout.strip()
    assert origin_main == phase_head


def test_git_failure_interrupts_script() -> None:
    repo = _make_temp_dir()

    result = _run_script(repo, ("verificar",))

    assert result.returncode == 1
    assert "repositório" in result.stdout.lower()


def test_script_does_not_contain_prohibited_operations() -> None:
    source = SCRIPT.read_text(encoding="utf-8").lower()
    forbidden_fragments = (
        "invoke-expression",
        "git reset",
        "git restore",
        "git clean",
        "push --force",
        "push -f",
        "--no-verify",
        " rebase",
        " stash",
    )

    assert all(fragment not in source for fragment in forbidden_fragments)


def test_script_uses_explicit_confirmations() -> None:
    source = SCRIPT.read_text(encoding="utf-8")

    assert "CONFIRMAR" in source
    assert "git add --all" in source
    assert "A main local será enviada para origin/main" in source


def _run_script(
    cwd: Path,
    args: tuple[str, ...],
    *,
    stdin: str = "",
    with_fake_uv: bool = False,
) -> subprocess.CompletedProcess[str]:
    powershell = _powershell_executable()
    env = os.environ.copy()
    if with_fake_uv:
        fake_bin = _make_temp_dir() / "fake-bin"
        _create_fake_uv(fake_bin)
        env["PATH"] = f"{fake_bin}{os.pathsep}{env['PATH']}"

    command = [
        powershell,
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(SCRIPT),
        *args,
    ]
    return subprocess.run(
        command,
        cwd=cwd,
        env=env,
        input=stdin,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )


def _powershell_executable() -> str:
    executable = shutil.which("pwsh") or shutil.which("powershell")
    if executable is None:
        pytest.skip("PowerShell is required to test scripts/git-flow.ps1")
    return executable


def _git_executable() -> str:
    windows_git = Path(r"C:\Program Files\Git\cmd\git.exe")
    if windows_git.exists():
        return str(windows_git)
    executable = shutil.which("git")
    if executable is None:
        pytest.skip("Git is required to test scripts/git-flow.ps1")
    return executable


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [_git_executable(), *args],
        cwd=cwd,
        text=True,
        capture_output=True,
        check=True,
    )


def _make_temp_dir() -> Path:
    path = Path(tempfile.mkdtemp(prefix="eletrocopilot-git-flow-"))
    TEMP_DIRS.append(path)
    return path


def _make_repo() -> Path:
    repo = _make_temp_dir()
    _git(repo, "init")
    _git(repo, "config", "user.email", "teste@example.com")
    _git(repo, "config", "user.name", "Teste EletroCopilot")
    _write(repo / "README.md", "# Teste\n")
    _git(repo, "add", "README.md")
    _git(repo, "commit", "-m", "chore: initial")
    _git(repo, "branch", "-M", "main")
    return repo


def _make_repo_with_origin() -> tuple[Path, Path]:
    repo = _make_repo()
    origin = _make_temp_dir() / "origin.git"
    _git(origin.parent, "init", "--bare", origin.name)
    _git(repo, "remote", "add", "origin", str(origin))
    _git(repo, "push", "-u", "origin", "main")
    return repo, origin


def _make_phase_commit(repo: Path, branch: str) -> None:
    _git(repo, "switch", "-c", branch)
    _write(repo / "fase.txt", f"{branch}\n")
    _git(repo, "add", "fase.txt")
    _git(repo, "commit", "-m", f"feat: {branch}")


def _create_fake_uv(fake_bin: Path) -> None:
    fake_bin.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        _write(
            fake_bin / "uv.cmd",
            "@echo off\r\n" "echo uv %*\r\n" "exit /b 0\r\n",
        )
        return

    fake_uv = fake_bin / "uv"
    _write(fake_uv, '#!/bin/sh\necho uv "$@"\nexit 0\n')
    fake_uv.chmod(fake_uv.stat().st_mode | stat.S_IXUSR)


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _remove_tree(path: Path) -> None:
    if not path.exists():
        return

    def make_writable_and_retry(
        function: Callable[[str], object],
        failed_path: str,
        _exc_info: tuple[type[BaseException], BaseException, Any],
    ) -> None:
        failed = Path(failed_path)
        failed.chmod(failed.stat().st_mode | stat.S_IWRITE)
        function(failed_path)

    shutil.rmtree(path, onerror=make_writable_and_retry)
