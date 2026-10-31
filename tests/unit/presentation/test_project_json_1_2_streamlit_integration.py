"AppTest coverage for current JSON circuit-plan persistence."

from __future__ import annotations

import json
from typing import cast

from streamlit.testing.v1 import AppTest
from streamlit_app_test_helpers import (
    circuit_connection_plan,
    click_button,
    generate_results,
    label_key,
    metric_value,
    result,
    set_selectbox,
    start_app,
)

from eletrocopilot.domain.entities import LigacaoCircuito
from eletrocopilot.domain.enums import FaseAlimentacao
from eletrocopilot.engineering.circuits import (
    AssociacaoLigacaoCircuito,
    PlanoLigacoesCircuitos,
    criar_plano_ligacoes_circuitos,
)
from eletrocopilot.presentation.streamlit.demo import (
    build_residential_demo_input,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitProjectInput,
    execute_streamlit_mvp_flow,
)
from eletrocopilot.presentation.streamlit.json_local import (
    build_streamlit_project_json_data,
    export_streamlit_project_to_json,
)

PLAN_STATE_KEY = "eletrocopilot_streamlit_circuit_connection_plan"


def _project_and_plan() -> tuple[StreamlitProjectInput, PlanoLigacoesCircuitos]:
    project = build_residential_demo_input()
    flow_result = execute_streamlit_mvp_flow(project)

    supply = flow_result.projeto.sistema_alimentacao
    assert supply is not None

    circuit_id = flow_result.divisao_circuitos.circuitos[0].identificacao

    plan = criar_plano_ligacoes_circuitos(
        divisao=flow_result.divisao_circuitos,
        sistema=supply,
        associacoes=(
            AssociacaoLigacaoCircuito(
                identificacao_circuito=circuit_id,
                ligacao=LigacaoCircuito(
                    fases_utilizadas=(FaseAlimentacao.FASE_1,),
                    neutro_utilizado=True,
                ),
            ),
        ),
    )

    return project, plan


def _upload_json(
    app: AppTest,
    payload: bytes,
) -> AppTest:
    app.file_uploader[0].upload(
        "eletrocopilot-projeto-1.3.json",
        payload,
        "application/json",
    ).run(timeout=20)

    return click_button(
        app,
        "carregar json importado",
    )


def _generated_demo_with_manual_plan() -> AppTest:
    app = start_app()
    app = click_button(
        app,
        "carregar exemplo residencial",
    )
    app = generate_results(app)

    first_circuit_id = result(app).divisao_circuitos.circuitos[0].identificacao

    app = set_selectbox(
        app,
        label_key(f"Ligação de {first_circuit_id}"),
        1,
    )

    return click_button(
        app,
        "salvar plano de ligacoes",
    )


def test_json_1_3_import_restores_persisted_plan_in_session() -> None:
    project, plan = _project_and_plan()

    payload = export_streamlit_project_to_json(
        project,
        plano_ligacoes_circuitos=plan,
    ).encode("utf-8")

    app = _upload_json(
        start_app(),
        payload,
    )

    stored = cast(
        PlanoLigacoesCircuitos | None,
        app.session_state[PLAN_STATE_KEY],
    )

    assert stored == plan
    assert circuit_connection_plan(app) == plan
    assert app.exception == []


def test_imported_plan_is_revalidated_after_generating_results() -> None:
    project, plan = _project_and_plan()

    payload = export_streamlit_project_to_json(
        project,
        plano_ligacoes_circuitos=plan,
    ).encode("utf-8")

    app = _upload_json(
        start_app(),
        payload,
    )
    app = generate_results(app)

    assert circuit_connection_plan(app) == plan
    assert (
        metric_value(
            app,
            "plano de ligacoes",
        )
        == "Atualizado"
    )
    assert app.exception == []


def test_imported_stale_plan_is_marked_stale_after_generation() -> None:
    project, current_plan = _project_and_plan()

    stale_plan = PlanoLigacoesCircuitos(
        assinatura_divisao="0" * 64,
        assinatura_alimentacao=current_plan.assinatura_alimentacao,
        associacoes=current_plan.associacoes,
    )

    payload = export_streamlit_project_to_json(
        project,
        plano_ligacoes_circuitos=stale_plan,
    ).encode("utf-8")

    app = _upload_json(
        start_app(),
        payload,
    )

    assert circuit_connection_plan(app) == stale_plan

    app = generate_results(app)

    assert circuit_connection_plan(app) == stale_plan
    assert (
        metric_value(
            app,
            "plano de ligacoes",
        )
        == "Desatualizado"
    )
    assert app.exception == []


def test_import_without_plan_clears_previous_session_plan() -> None:
    app = _generated_demo_with_manual_plan()

    assert circuit_connection_plan(app) is not None

    project = build_residential_demo_input()
    data = build_streamlit_project_json_data(project)

    data.pop(
        "plano_ligacoes_circuitos",
        None,
    )
    data["schema_version"] = "1.1"
    for room in cast(
        list[dict[str, object]], cast(dict[str, object], data["project"])["ambientes"]
    ):
        room.pop("quantidade_pontos_tug_prevista")
        room.pop("justificativa_analogia")

    app = _upload_json(
        app,
        json.dumps(data).encode("utf-8"),
    )

    assert circuit_connection_plan(app) is not None
    app = click_button(app, "confirmar substituicao")

    assert circuit_connection_plan(app) is None
    assert app.exception == []
