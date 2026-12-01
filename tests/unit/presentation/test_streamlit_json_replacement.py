"""EC-08: exercise replacement decisions through the real multipage UI."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    CIRCUIT_CONNECTION_PLAN_STATE_KEY,
    CONDUCTOR_TEMPERATURE_STATE_KEY,
    EDIT_TARGET_STATE_KEY,
    ENVIRONMENTS_STATE_KEY,
    PROJECT_NAME_STATE_KEY,
    PROJECT_VOLTAGE_STATE_KEY,
    RESULT_INPUT_SIGNATURE_STATE_KEY,
    RESULT_STATE_KEY,
    SUPPLY_SYSTEM_STATE_KEY,
    generate_results,
)

from eletrocopilot.presentation.streamlit.demo import build_residential_demo_input
from eletrocopilot.presentation.streamlit.json_local import (
    export_streamlit_project_to_json,
)

ROOT = Path(__file__).resolve().parents[3]
CANDIDATE_KEY = "eletrocopilot_streamlit_json_replacement_candidate"
PENDING_KEY = "eletrocopilot_streamlit_pending_project_input_load"
PAGES = ("overview.py", "project.py")


def start(page: str) -> AppTest:
    app = AppTest.from_file(str(ROOT / "streamlit_app.py")).run(timeout=20)
    return app.switch_page(
        f"src/eletrocopilot/presentation/streamlit/pages/{page}"
    ).run(timeout=20)


def click(app: AppTest, label: str) -> AppTest:
    button = next(b for b in app.button if b.label == label)
    return button.click().run(timeout=20)


def upload(app: AppTest, name: str = "novo.json") -> AppTest:
    payload = export_streamlit_project_to_json(build_residential_demo_input()).encode()
    return (
        app.file_uploader[0].upload(name, payload, "application/json").run(timeout=20)
    )


def snapshot(app: AppTest) -> tuple[object, ...]:
    values: list[object] = []
    for key in (
        PROJECT_NAME_STATE_KEY,
        PROJECT_VOLTAGE_STATE_KEY,
        ENVIRONMENTS_STATE_KEY,
        SUPPLY_SYSTEM_STATE_KEY,
        RESULT_STATE_KEY,
        RESULT_INPUT_SIGNATURE_STATE_KEY,
        CIRCUIT_CONNECTION_PLAN_STATE_KEY,
        EDIT_TARGET_STATE_KEY,
    ):
        try:
            value = app.session_state[key]
        except KeyError:
            value = None
        if key == ENVIRONMENTS_STATE_KEY:
            value = tuple(cast(list[object], value))
        values.append(value)
    return tuple(values)


def has_confirm(app: AppTest) -> bool:
    return any(b.label == "Confirmar substituição" for b in app.button)


@pytest.mark.parametrize("page", PAGES)
def test_initial_session_imports_without_confirmation(page: str) -> None:
    app = click(upload(start(page)), "Carregar JSON importado")
    assert app.session_state[ENVIRONMENTS_STATE_KEY]
    assert app.session_state[PENDING_KEY] is None
    assert not has_confirm(app)
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize(
    "work", ("name", "voltage", "criteria", "supply", "environments")
)
def test_partial_work_requires_confirmation_and_cancel_preserves_it(
    page: str, work: str
) -> None:
    app = start(page)
    demo = build_residential_demo_input()
    key, value = {
        "name": (PROJECT_NAME_STATE_KEY, "Trabalho fictício"),
        "voltage": (PROJECT_VOLTAGE_STATE_KEY, 220.0),
        "criteria": (CONDUCTOR_TEMPERATURE_STATE_KEY, 35.0),
        "supply": (SUPPLY_SYSTEM_STATE_KEY, demo.sistema_alimentacao),
        "environments": (ENVIRONMENTS_STATE_KEY, list(demo.ambientes)),
    }[work]
    app.session_state[key] = value
    app.run(timeout=20)
    before = snapshot(app)
    app = click(upload(app), "Carregar JSON importado")
    assert snapshot(app) == before
    assert has_confirm(app)
    assert app.session_state[PENDING_KEY] is None
    app.run(timeout=20)
    assert snapshot(app) == before
    app = click(app, "Cancelar importação")
    assert snapshot(app) == before
    assert not has_confirm(app)
    assert app.file_uploader[0].value is None
    assert any("Importação cancelada" in message.value for message in app.info)
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
def test_confirmation_clears_results_once(page: str) -> None:
    app = click(upload(start(page)), "Carregar JSON importado")
    app = app.switch_page(
        "src/eletrocopilot/presentation/streamlit/pages/overview.py"
    ).run(timeout=20)
    app = generate_results(app)
    app = app.switch_page(f"src/eletrocopilot/presentation/streamlit/pages/{page}").run(
        timeout=20
    )
    before = snapshot(app)
    app = click(upload(app, "outro.json"), "Carregar JSON importado")
    assert snapshot(app) == before
    assert has_confirm(app)
    app = click(app, "Confirmar substituição")
    assert RESULT_STATE_KEY not in app.session_state
    assert app.session_state[RESULT_INPUT_SIGNATURE_STATE_KEY] is None
    assert app.session_state[PENDING_KEY] is None
    app.session_state[PROJECT_NAME_STATE_KEY] = "Após importação"
    app.run(timeout=20)
    assert app.session_state[PROJECT_NAME_STATE_KEY] == "Após importação"
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
def test_backup_round_trip_does_not_authorize(
    page: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from typing import Any

    from eletrocopilot.presentation.streamlit.json_local import (
        import_streamlit_project_bundle_from_json,
    )

    captured: dict[str, Any] = {}
    original = st.download_button

    def capture(label: str, **kwargs: Any) -> Any:
        if label == "Baixar backup do projeto atual":
            captured.update(kwargs)
        return original(label, **kwargs)

    monkeypatch.setattr(st, "download_button", capture)
    app = click(upload(start(page)), "Carregar JSON importado")
    before = snapshot(app)
    app = click(upload(app, "substituto.json"), "Carregar JSON importado")
    assert captured, "backup must be offered before replacement"
    restored = import_streamlit_project_bundle_from_json(captured["data"])
    assert restored.project.ambientes == before[2]
    assert restored.project.nome == before[0]
    assert restored.plano_ligacoes_circuitos == before[6]
    assert captured["on_click"] == "ignore"
    assert has_confirm(app)
    assert snapshot(app) == before
    assert app.session_state[PENDING_KEY] is None
    download = next(
        b for b in app.download_button if b.label == "Baixar backup do projeto atual"
    )
    download.click().run(timeout=20)
    assert snapshot(app) == before
    assert has_confirm(app)
    assert app.session_state[PENDING_KEY] is None
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
def test_backup_failure_is_safe_and_allows_cancel_or_confirm(
    page: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    import eletrocopilot.presentation.streamlit.app as module

    app = click(upload(start(page)), "Carregar JSON importado")
    app = upload(app, "substituto.json")
    before = snapshot(app)

    def fail(*_args: object, **_kwargs: object) -> str:
        raise RuntimeError("SECRET_TOKEN=fictitious /private/path")

    monkeypatch.setattr(module, "export_streamlit_project_to_json", fail)
    app = click(app, "Carregar JSON importado")
    assert snapshot(app) == before
    assert has_confirm(app)
    visible = "\n".join(e.value for e in (*app.error, *app.warning, *app.caption))
    assert "Backup indisponível" in visible
    assert "SECRET_TOKEN" not in visible
    assert "/private/path" not in visible
    app = click(app, "Cancelar importação")
    assert snapshot(app) == before
    app = click(upload(app, "substituto.json"), "Carregar JSON importado")
    app = click(app, "Confirmar substituição")
    assert app.session_state[PENDING_KEY] is None
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("kind", ("environment", "load"))
def test_active_edit_blocks_import_without_discarding_draft(
    page: str, kind: str
) -> None:
    app = click(upload(start(page)), "Carregar JSON importado")
    target = (kind, 0, None) if kind == "environment" else (kind, 2, 0)
    # Pick an environment with a load rather than assuming example ordering.
    if kind == "load":
        index = next(
            i
            for i, env in enumerate(app.session_state[ENVIRONMENTS_STATE_KEY])
            if env.cargas
        )
        target = (kind, index, 0)
    app.session_state[EDIT_TARGET_STATE_KEY] = target
    app.run(timeout=20)
    draft_key = (
        "environment_name_edit_0"
        if kind == "environment"
        else f"edit_specific_load_{target[1]}_0_name_0"
    )
    if page == "overview.py":
        # Retained server-side draft; AppTest does not model client form buffers.
        assert any(w.key == draft_key for w in app.text_input)
        app.session_state[draft_key] = "Rascunho não salvo"
        app.run(timeout=20)
    before = snapshot(app)
    app = click(upload(app, "substituto.json"), "Carregar JSON importado")
    assert snapshot(app) == before
    if page == "overview.py":
        assert app.session_state[draft_key] == "Rascunho não salvo"
    assert not has_confirm(app)
    assert app.session_state[PENDING_KEY] is None
    assert any("Salve ou cancele" in warning.value for warning in app.warning)
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize(
    "transition", ("other_bytes", "same_bytes_new_upload", "remove")
)
def test_upload_change_invalidates_candidate(page: str, transition: str) -> None:
    from dataclasses import replace

    app = start(page)
    app.session_state[PROJECT_NAME_STATE_KEY] = "Preservar"
    app.run(timeout=20)
    app = click(upload(app), "Carregar JSON importado")
    before = snapshot(app)
    stale_button = next(b for b in app.button if b.label == "Confirmar substituição")
    if transition == "remove":
        app.file_uploader[0].clear()
    else:
        project = build_residential_demo_input()
        if transition == "other_bytes":
            project = replace(project, nome="Outro conteúdo")
        app.file_uploader[0].upload(
            "novo.json",
            export_streamlit_project_to_json(project).encode(),
            "application/json",
        )
    # Simultaneous stale click and upload change must not authorize either file.
    stale_button.click().run(timeout=20)
    assert snapshot(app) == before
    assert not has_confirm(app)
    assert app.session_state[PENDING_KEY] is None
    app.run(timeout=20)
    assert snapshot(app) == before
    if transition != "remove":
        app = click(app, "Carregar JSON importado")
        assert has_confirm(app)
        app = click(app, "Confirmar substituição")
        expected = "Outro conteúdo" if transition == "other_bytes" else project.nome
        assert app.session_state[PROJECT_NAME_STATE_KEY] == expected
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("change", ("name", "criteria", "plan", "results", "edit"))
def test_state_change_rejects_stale_confirmation(page: str, change: str) -> None:
    from dataclasses import replace

    from eletrocopilot.presentation.streamlit.flow import execute_streamlit_mvp_flow

    app = click(upload(start(page)), "Carregar JSON importado")
    app = click(upload(app, "replacement.json"), "Carregar JSON importado")
    stale_button = next(b for b in app.button if b.label == "Confirmar substituição")
    demo = build_residential_demo_input()
    if change == "name":
        app.session_state[PROJECT_NAME_STATE_KEY] = "Nome atualizado"
    elif change == "criteria":
        app.session_state[CONDUCTOR_TEMPERATURE_STATE_KEY] = 32.0
    elif change == "plan":
        flow = execute_streamlit_mvp_flow(demo)
        from eletrocopilot.presentation.streamlit.circuit_connections import (
            build_streamlit_circuit_connection_plan,
        )

        assert flow.projeto.sistema_alimentacao is not None
        app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = (
            build_streamlit_circuit_connection_plan(
                divisao=flow.divisao_circuitos,
                sistema=flow.projeto.sistema_alimentacao,
                selecoes=(),
            )
        )
    elif change == "results":
        app.session_state[RESULT_STATE_KEY] = execute_streamlit_mvp_flow(
            replace(demo, nome="Resultado atualizado")
        )
    else:
        app.session_state[EDIT_TARGET_STATE_KEY] = ("environment", 0, None)
    before = snapshot(app)
    stale_button.click().run(timeout=20)
    assert snapshot(app) == before
    assert not has_confirm(app)
    assert app.session_state[PENDING_KEY] is None
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
def test_second_request_gets_new_confirmation_and_demo_invalidates_it(
    page: str,
) -> None:
    app = click(upload(start(page)), "Carregar JSON importado")
    app = click(upload(app, "replacement.json"), "Carregar JSON importado")
    first_key = next(b.key for b in app.button if b.label == "Confirmar substituição")
    app = click(app, "Carregar JSON importado")
    second_key = next(b.key for b in app.button if b.label == "Confirmar substituição")
    assert first_key != second_key
    app = click(app, "Carregar exemplo residencial")
    app = click(app, "Confirmar carregamento")
    assert not has_confirm(app)
    assert CANDIDATE_KEY not in app.session_state
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("invalid", ("schema", "size", "content"))
def test_invalid_upload_clears_candidate_without_mutation(
    page: str, invalid: str
) -> None:
    from eletrocopilot.presentation.streamlit.json_local import MAX_JSON_UPLOAD_BYTES

    app = click(upload(start(page)), "Carregar JSON importado")
    app = click(upload(app, "replacement.json"), "Carregar JSON importado")
    before = snapshot(app)
    payload = {
        "schema": b'{"schema_version":"9000"}',
        "content": b"not json",
        "size": b"x" * (MAX_JSON_UPLOAD_BYTES + 1),
    }[invalid]
    app.file_uploader[0].upload("invalid.json", payload, "application/json").run(
        timeout=20
    )
    app = click(app, "Carregar JSON importado")
    assert snapshot(app) == before
    assert not has_confirm(app)
    assert CANDIDATE_KEY not in app.session_state
    assert app.session_state[PENDING_KEY] is None
    assert app.warning
    assert app.exception == []


def project_and_plan() -> tuple[object, object]:
    """Use real deterministic outputs to construct a supported partial plan."""
    from eletrocopilot.domain.entities import LigacaoCircuito
    from eletrocopilot.domain.enums import FaseAlimentacao
    from eletrocopilot.presentation.streamlit.circuit_connections import (
        StreamlitCircuitConnectionSelection,
        build_streamlit_circuit_connection_plan,
    )
    from eletrocopilot.presentation.streamlit.flow import execute_streamlit_mvp_flow

    project = build_residential_demo_input()
    flow = execute_streamlit_mvp_flow(project)
    assert flow.projeto.sistema_alimentacao is not None
    plan = build_streamlit_circuit_connection_plan(
        divisao=flow.divisao_circuitos,
        sistema=flow.projeto.sistema_alimentacao,
        selecoes=(
            StreamlitCircuitConnectionSelection(
                identificacao_circuito=flow.divisao_circuitos.circuitos[
                    0
                ].identificacao,
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_1,),
                    neutro_utilizado=True,
                ),
            ),
        ),
    )
    return project, plan


@pytest.mark.parametrize("page", PAGES)
def test_confirm_restores_imported_plan_and_backup_preserves_old_plan(
    page: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    from dataclasses import replace
    from typing import Any

    from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
    from eletrocopilot.presentation.streamlit.flow import StreamlitProjectInput
    from eletrocopilot.presentation.streamlit.json_local import (
        import_streamlit_project_bundle_from_json,
    )

    raw_project, raw_plan = project_and_plan()
    project = cast(StreamlitProjectInput, raw_project)
    plan = cast(PlanoLigacoesCircuitos, raw_plan)
    app = click(upload(start(page)), "Carregar JSON importado")
    app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = plan
    app.run(timeout=20)
    replacement = replace(project, nome="Nome do JSON substituto")
    app.file_uploader[0].upload(
        "com-plano.json",
        export_streamlit_project_to_json(
            replacement, plano_ligacoes_circuitos=plan
        ).encode(),
        "application/json",
    ).run(timeout=20)
    captured: dict[str, Any] = {}
    original = st.download_button

    def capture(label: str, **kwargs: Any) -> Any:
        if label == "Baixar backup do projeto atual":
            captured.update(kwargs)
        return original(label, **kwargs)

    monkeypatch.setattr(st, "download_button", capture)
    before = snapshot(app)
    app = click(app, "Carregar JSON importado")
    restored = import_streamlit_project_bundle_from_json(captured["data"])
    assert restored.project == project
    assert restored.plano_ligacoes_circuitos == plan
    assert snapshot(app) == before
    app = click(app, "Confirmar substituição")
    assert app.session_state[PROJECT_NAME_STATE_KEY] == replacement.nome
    assert app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] == plan
    assert app.session_state[RESULT_INPUT_SIGNATURE_STATE_KEY] is None
    assert app.exception == []


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("isolated", ("plan", "result", "signature"))
def test_zero_environments_with_technical_state_requires_confirmation(
    page: str, isolated: str
) -> None:
    from eletrocopilot.presentation.streamlit.flow import (
        build_streamlit_input_signature,
        execute_streamlit_mvp_flow,
    )

    app = start(page)
    demo = build_residential_demo_input()
    if isolated == "plan":
        _, plan = project_and_plan()
        app.session_state[CIRCUIT_CONNECTION_PLAN_STATE_KEY] = plan
    elif isolated == "result":
        app.session_state[RESULT_STATE_KEY] = execute_streamlit_mvp_flow(demo)
    else:
        app.session_state[RESULT_INPUT_SIGNATURE_STATE_KEY] = (
            build_streamlit_input_signature(demo)
        )
    app.run(timeout=20)
    before = snapshot(app)
    app = click(upload(app), "Carregar JSON importado")
    assert snapshot(app) == before
    assert has_confirm(app)
    app = click(app, "Cancelar importação")
    assert snapshot(app) == before
    assert app.exception == []
