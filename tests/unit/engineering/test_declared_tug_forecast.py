"""Declared physical points share one count and power across engineering outputs."""

from decimal import Decimal

import pytest

from eletrocopilot.domain.entities import Ambiente, Carga, Projeto
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, PotenciaVA
from eletrocopilot.engineering.circuits import dividir_circuitos_residenciais
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import calcular_previsao_carga_projeto


def _project(points: int | None, bathrooms: int = 3) -> Projeto:
    return Projeto(
        nome="Casa ficticia",
        ambientes=[
            Ambiente(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=AreaM2(Decimal("8")),
                perimetro_m=PerimetroM(Decimal("7.01")),
                quantidade_pontos_tug_prevista=points,
            ),
            *[
                Ambiente(
                    nome=f"Banheiro {i}",
                    tipo=TipoAmbiente.BANHEIRO,
                    area_m2=AreaM2(Decimal("4")),
                    quantidade_pontos_tug_prevista=1,
                )
                for i in range(bathrooms)
            ],
        ],
    )


@pytest.mark.parametrize(
    ("points", "bathrooms", "total", "power"),
    [(3, 3, 6, "1800"), (4, 3, 7, "1400"), (3, 4, 7, "1300")],
)
@pytest.mark.parametrize(
    "room_type", [TipoAmbiente.COZINHA, TipoAmbiente.COZINHA_AREA_SERVICO]
)
def test_declared_points_drive_threshold_and_circuit_once(
    points: int, bathrooms: int, total: int, power: str, room_type: TipoAmbiente
) -> None:
    project = _project(points, bathrooms)
    project.ambientes[0].tipo = room_type
    result = calcular_previsao_carga_projeto(project)
    kitchen = result.ambientes[0]
    assert kitchen.quantidade_minima_tug == 3
    assert kitchen.quantidade_tug == points
    assert kitchen.potencia_tug == PotenciaVA(Decimal(power))
    assert kitchen.origem_quantidade_tug == "declarada"
    inputs = {v.nome: v.valor for v in kitchen.ledger.passos[2].entradas}
    assert inputs["total de pontos nos ambientes abrangidos"] == Decimal(total)
    assert inputs["total abrangido contem estimativa"] == "nao"
    division = dividir_circuitos_residenciais(project)
    circuit = next(c for c in division.circuitos if c.identificacao == "CIR-TUG-CS-01")
    assert circuit.potencia_total == kitchen.potencia_tug
    assert len(circuit.cargas) == 1
    assert circuit.cargas[0].quantidade == points
    assert circuit.cargas[0].origem == "pontos_declarados"


def test_living_room_points_are_excluded_and_reverting_restores_power() -> None:
    project = _project(4)
    project.adicionar_ambiente(
        Ambiente(
            nome="Sala",
            tipo=TipoAmbiente.SALA,
            area_m2=AreaM2(Decimal("12")),
            perimetro_m=PerimetroM(Decimal("14")),
            quantidade_pontos_tug_prevista=100,
        )
    )
    assert calcular_previsao_carga_projeto(project).ambientes[
        0
    ].potencia_tug.valor == Decimal("1400")
    project.ambientes[0].quantidade_pontos_tug_prevista = 3
    assert calcular_previsao_carga_projeto(project).ambientes[
        0
    ].potencia_tug.valor == Decimal("1800")


def test_estimated_origin_and_group_uncertainty_remain_explicit() -> None:
    result = calcular_previsao_carga_projeto(_project(None))
    assert result.ambientes[0].origem_quantidade_tug == "minima_estimada"
    assert all(x.total_abrangido_contem_estimativa for x in result.ambientes)


def test_below_minimum_blocks_calculation_without_mutating_input() -> None:
    project = _project(2)
    with pytest.raises(EngineeringCalculationError, match="inferior ao minimo"):
        calcular_previsao_carga_projeto(project)
    assert project.ambientes[0].quantidade_pontos_tug_prevista == 2


def test_legacy_tug_requires_reconciliation_only_with_explicit_total() -> None:
    project = _project(4)
    load = Carga(
        nome="Unidades legadas",
        tipo=TipoCarga.TUG,
        potencia_va=PotenciaVA(Decimal("200")),
        quantidade=2,
    )
    project.ambientes[0].adicionar_carga(load)
    with pytest.raises(EngineeringCalculationError, match="reconcilie"):
        dividir_circuitos_residenciais(project)
    assert project.ambientes[0].cargas == [load]
    project.ambientes[0].quantidade_pontos_tug_prevista = None
    result = dividir_circuitos_residenciais(project)
    assert result.previsoes_ambientes[0].origem_quantidade_tug == "minima_estimada"
    assert load in project.ambientes[0].cargas


def test_analogy_requires_justification_and_records_it_in_ledger() -> None:
    project = _project(3)
    room = project.ambientes[0]
    room.tipo = TipoAmbiente.ANALOGO_COZINHA_SERVICO
    for justification in (None, "   "):
        room.justificativa_analogia = justification
        with pytest.raises(EngineeringCalculationError, match="justificativa"):
            calcular_previsao_carga_projeto(project)
    room.justificativa_analogia = "Bancada de preparo no ambiente gourmet"
    result = calcular_previsao_carga_projeto(project)
    inputs = {v.nome: v.valor for v in result.ambientes[0].ledger.passos[2].entradas}
    assert inputs["justificativa de analogia"] == room.justificativa_analogia
