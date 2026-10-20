"""Tests for residential logical circuit division."""

from dataclasses import replace
from decimal import Decimal
from typing import cast

import pytest

from eletrocopilot.domain.entities import Ambiente, Carga, Projeto
from eletrocopilot.domain.enums import TipoAmbiente, TipoCarga, TipoCircuito
from eletrocopilot.domain.value_objects import AreaM2, PerimetroM, PotenciaVA, TensaoV
from eletrocopilot.engineering.circuits import (
    SuggestedCircuit,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.standards.nbr5410.residential import (
    RESIDENTIAL_CIRCUIT_DIVISION_POLICY,
)


def _sala(*, cargas: list[Carga] | None = None) -> Ambiente:
    return Ambiente(
        nome="Sala",
        tipo=TipoAmbiente.SALA,
        area_m2=AreaM2(Decimal("12")),
        perimetro_m=PerimetroM(Decimal("14")),
        cargas=cargas or [],
    )


def _cozinha(*, cargas: list[Carga] | None = None) -> Ambiente:
    return Ambiente(
        nome="Cozinha",
        tipo=TipoAmbiente.COZINHA,
        area_m2=AreaM2(Decimal("8")),
        perimetro_m=PerimetroM(Decimal("7")),
        cargas=cargas or [],
    )


def _lavanderia(*, cargas: list[Carga] | None = None) -> Ambiente:
    return Ambiente(
        nome="Lavanderia",
        tipo=TipoAmbiente.LAVANDERIA,
        area_m2=AreaM2(Decimal("8")),
        perimetro_m=PerimetroM(Decimal("7")),
        cargas=cargas or [],
    )


COOKING_SERVICE_ENVIRONMENT_TYPES = frozenset(
    {
        TipoAmbiente.AREA_SERVICO,
        TipoAmbiente.COPA,
        TipoAmbiente.COPA_COZINHA,
        TipoAmbiente.COZINHA,
        TipoAmbiente.COZINHA_AREA_SERVICO,
        TipoAmbiente.ANALOGO_COZINHA_SERVICO,
        TipoAmbiente.LAVANDERIA,
    }
)


def _circuit_by_type(
    circuitos: tuple[SuggestedCircuit, ...],
    tipo: TipoCircuito,
) -> SuggestedCircuit:
    return next(circuito for circuito in circuitos if circuito.tipo == tipo)


def test_gera_circuito_de_iluminacao() -> None:
    projeto = Projeto(nome="Casa", ambientes=[_sala()])

    result = dividir_circuitos_residenciais(projeto)
    circuito = _circuit_by_type(result.circuitos, TipoCircuito.ILUMINACAO)

    assert circuito.identificacao == "CIR-ILU-01"
    assert circuito.potencia_total == PotenciaVA(Decimal("160"))
    assert [ambiente.nome for ambiente in circuito.ambientes] == ["Sala"]
    assert {carga.tipo for carga in circuito.cargas} == {TipoCarga.ILUMINACAO}


def test_gera_circuito_de_tug() -> None:
    projeto = Projeto(nome="Casa", ambientes=[_sala()])

    result = dividir_circuitos_residenciais(projeto)
    circuito = _circuit_by_type(result.circuitos, TipoCircuito.TOMADAS_USO_GERAL)

    assert circuito.identificacao == "CIR-TUG-GER-01"
    assert circuito.potencia_total == PotenciaVA(Decimal("300"))
    assert circuito.cargas[0].quantidade == 3
    assert {carga.tipo for carga in circuito.cargas} == {TipoCarga.TUG}


def test_gera_circuito_proprio_para_tue() -> None:
    carga = Carga(
        nome="Chuveiro",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("5500")),
        tensao_v=TensaoV(Decimal("220")),
    )
    projeto = Projeto(nome="Casa", ambientes=[_cozinha(cargas=[carga])])

    result = dividir_circuitos_residenciais(projeto)
    circuitos_especificos = [
        circuito
        for circuito in result.circuitos
        if circuito.tipo == TipoCircuito.USO_ESPECIFICO
    ]

    assert len(circuitos_especificos) == 1
    assert circuitos_especificos[0].identificacao == "CIR-ESP-01"
    assert circuitos_especificos[0].potencia_total == PotenciaVA(Decimal("5500"))
    assert circuitos_especificos[0].cargas[0].carga_declarada == carga


def test_multiplos_ambientes_agrupam_iluminacao_e_separam_tug_por_grupo() -> None:
    projeto = Projeto(nome="Casa", ambientes=[_sala(), _cozinha()])

    result = dividir_circuitos_residenciais(projeto)
    iluminacao = _circuit_by_type(result.circuitos, TipoCircuito.ILUMINACAO)
    circuitos_tug = tuple(
        circuito
        for circuito in result.circuitos
        if circuito.tipo == TipoCircuito.TOMADAS_USO_GERAL
    )

    assert iluminacao.potencia_total == PotenciaVA(Decimal("260"))
    assert [ambiente.nome for ambiente in iluminacao.ambientes] == ["Sala", "Cozinha"]
    assert [circuito.identificacao for circuito in circuitos_tug] == [
        "CIR-TUG-GER-01",
        "CIR-TUG-CS-01",
    ]
    assert [circuito.potencia_total for circuito in circuitos_tug] == [
        PotenciaVA(Decimal("300")),
        PotenciaVA(Decimal("1200")),
    ]
    assert [
        [ambiente.nome for ambiente in circuito.ambientes] for circuito in circuitos_tug
    ] == [["Sala"], ["Cozinha"]]
    assert len(result.circuitos) == 3


def test_tug_de_cozinha_e_servico_nao_compartilha_circuito_com_areas_gerais() -> None:
    projeto = Projeto(
        nome="Casa",
        ambientes=[
            _sala(),
            _cozinha(),
            _lavanderia(),
        ],
    )

    result = dividir_circuitos_residenciais(projeto)
    circuitos_tug = tuple(
        circuito
        for circuito in result.circuitos
        if circuito.tipo == TipoCircuito.TOMADAS_USO_GERAL
    )

    assert len(circuitos_tug) >= 2
    assert sum(
        (circuito.potencia_total.valor for circuito in circuitos_tug),
        start=Decimal("0"),
    ) == Decimal("2700")

    for circuito in circuitos_tug:
        tipos = {ambiente.tipo for ambiente in circuito.ambientes}
        possui_cozinha_servico = bool(tipos & COOKING_SERVICE_ENVIRONMENT_TYPES)
        possui_outro_grupo = bool(tipos - COOKING_SERVICE_ENVIRONMENT_TYPES)
        assert not (possui_cozinha_servico and possui_outro_grupo), (
            f"{circuito.identificacao} mistura o grupo cozinha/servico "
            f"com outros ambientes: {sorted(tipo.value for tipo in tipos)}"
        )


@pytest.mark.parametrize(
    ("bathroom_count", "expected_kitchen_power"),
    [(3, "1800"), (4, "1300")],
)
def test_circuitos_preservam_limiar_decidido_pelos_banheiros(
    bathroom_count: int, expected_kitchen_power: str
) -> None:
    cozinha = Ambiente(
        nome="Cozinha",
        tipo=TipoAmbiente.COZINHA,
        area_m2=AreaM2(Decimal("8")),
        perimetro_m=PerimetroM(Decimal("7.01")),
    )
    banheiros = [
        Ambiente(
            nome=f"Banheiro {index}",
            tipo=TipoAmbiente.BANHEIRO,
            area_m2=AreaM2(Decimal("4")),
        )
        for index in range(bathroom_count)
    ]

    result = dividir_circuitos_residenciais(
        Projeto(nome="Casa ficticia", ambientes=[cozinha, *banheiros, _sala()])
    )

    kitchen_power = PotenciaVA(Decimal(expected_kitchen_power))
    assert result.previsoes_ambientes[0].potencia_tug == kitchen_power
    tug_circuits = [
        circuit
        for circuit in result.circuitos
        if circuit.tipo == TipoCircuito.TOMADAS_USO_GERAL
    ]
    kitchen_circuits = [
        circuit for circuit in tug_circuits if cozinha in circuit.ambientes
    ]
    assert len(kitchen_circuits) == 1
    assert tuple(kitchen_circuits[0].ambientes) == (cozinha,)
    assert kitchen_circuits[0].potencia_total == kitchen_power
    assert sum(circuit.potencia_total.valor for circuit in tug_circuits) == (
        Decimal(expected_kitchen_power)
        + Decimal("600") * bathroom_count
        + Decimal("300")
    )


def test_circuitos_usam_criterio_alternativo_de_potencia_do_projeto() -> None:
    cozinhas = [
        Ambiente(
            nome=f"Cozinha {index}",
            tipo=TipoAmbiente.COZINHA,
            area_m2=AreaM2(Decimal("12")),
            perimetro_m=PerimetroM(Decimal("7.01")),
        )
        for index in range(3)
    ]
    banheiro = Ambiente(
        nome="Banheiro",
        tipo=TipoAmbiente.BANHEIRO,
        area_m2=AreaM2(Decimal("4")),
    )

    result = dividir_circuitos_residenciais(
        Projeto(nome="Casa", ambientes=[*cozinhas, banheiro])
    )

    assert [forecast.potencia_tug for forecast in result.previsoes_ambientes[:3]] == [
        PotenciaVA(Decimal("1300"))
    ] * 3


@pytest.mark.parametrize(
    "environment_type",
    [TipoAmbiente.COZINHA_AREA_SERVICO, TipoAmbiente.ANALOGO_COZINHA_SERVICO],
)
def test_novos_tipos_tug_ficam_no_circuito_cozinha_servico(
    environment_type: TipoAmbiente,
) -> None:
    general_environment = _sala()
    analogous_environment = Ambiente(
        nome="Ambiente classificado manualmente",
        justificativa_analogia="Uso de preparo de alimentos",
        tipo=environment_type,
        area_m2=AreaM2(Decimal("8")),
        perimetro_m=PerimetroM(Decimal("7")),
    )
    result = dividir_circuitos_residenciais(
        Projeto(nome="Casa", ambientes=[general_environment, analogous_environment])
    )
    tug_circuits = {
        circuit.identificacao: circuit
        for circuit in result.circuitos
        if circuit.tipo == TipoCircuito.TOMADAS_USO_GERAL
    }

    assert set(tug_circuits) == {"CIR-TUG-GER-01", "CIR-TUG-CS-01"}
    assert tug_circuits["CIR-TUG-GER-01"].ambientes == (general_environment,)
    assert tug_circuits["CIR-TUG-CS-01"].ambientes == (analogous_environment,)


def test_multiplas_cargas_especificas_geram_circuitos_proprios() -> None:
    ar_condicionado = Carga(
        nome="Ar condicionado",
        tipo=TipoCarga.TUE,
        potencia_va=PotenciaVA(Decimal("1200")),
        quantidade=2,
    )
    forno = Carga(
        nome="Forno",
        tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
        potencia_va=PotenciaVA(Decimal("2500")),
    )
    projeto = Projeto(
        nome="Casa",
        ambientes=[
            _sala(cargas=[ar_condicionado]),
            _cozinha(cargas=[forno]),
        ],
    )

    result = dividir_circuitos_residenciais(projeto)
    circuitos_especificos = [
        circuito
        for circuito in result.circuitos
        if circuito.tipo == TipoCircuito.USO_ESPECIFICO
    ]

    assert [circuito.identificacao for circuito in circuitos_especificos] == [
        "CIR-ESP-01",
        "CIR-ESP-02",
    ]
    assert [circuito.potencia_total for circuito in circuitos_especificos] == [
        PotenciaVA(Decimal("2400")),
        PotenciaVA(Decimal("2500")),
    ]


def test_cargas_declaradas_de_iluminacao_e_tug_entram_no_tipo_correto() -> None:
    luz_decorativa = Carga(
        nome="Luz decorativa",
        tipo=TipoCarga.ILUMINACAO,
        potencia_va=PotenciaVA(Decimal("50")),
    )
    tug_extra = Carga(
        nome="Tomada bancada",
        tipo=TipoCarga.TUG,
        potencia_va=PotenciaVA(Decimal("600")),
    )
    projeto = Projeto(
        nome="Casa",
        ambientes=[_sala(cargas=[luz_decorativa, tug_extra])],
    )

    result = dividir_circuitos_residenciais(projeto)
    iluminacao = _circuit_by_type(result.circuitos, TipoCircuito.ILUMINACAO)
    tug = _circuit_by_type(result.circuitos, TipoCircuito.TOMADAS_USO_GERAL)

    assert iluminacao.potencia_total == PotenciaVA(Decimal("210"))
    assert tug.potencia_total == PotenciaVA(Decimal("900"))
    assert iluminacao.cargas[-1].carga_declarada == luz_decorativa
    assert tug.cargas[-1].carga_declarada == tug_extra


def test_ledger_registra_circuitos_e_resumo() -> None:
    projeto = Projeto(nome="Casa", ambientes=[_sala(), _cozinha()])

    result = dividir_circuitos_residenciais(projeto)

    assert len(result.ledger.passos) == len(result.circuitos) + 1
    for circuito in result.circuitos:
        assert len(circuito.ledger.passos) == 1
        step = circuito.ledger.passos[0]
        assert step.entradas
        assert step.formula is not None
        assert step.regras_aplicadas
        assert step.resultado is not None
        assert step.justificativa_tecnica

    assert result.ledger.passos[-1].resultado is not None
    assert result.ledger.passos[-1].resultado.valor == Decimal("1760")


def test_rejeita_projeto_invalido() -> None:
    with pytest.raises(EngineeringCalculationError, match="projeto"):
        dividir_circuitos_residenciais(cast(Projeto, object()))


def test_rejeita_projeto_sem_ambientes() -> None:
    projeto = Projeto(nome="Casa vazia")

    with pytest.raises(EngineeringCalculationError, match="ao menos um ambiente"):
        dividir_circuitos_residenciais(projeto)


def test_rejeita_tipo_de_carga_sem_politica() -> None:
    carga = Carga(
        nome="Carga pendente",
        tipo=TipoCarga.OUTRA,
        potencia_va=PotenciaVA(Decimal("100")),
    )
    projeto = Projeto(nome="Casa", ambientes=[_sala(cargas=[carga])])

    with pytest.raises(EngineeringCalculationError, match="sem politica"):
        dividir_circuitos_residenciais(projeto)


def test_rejeita_politica_sem_segregacao_de_tug_cozinha_servico() -> None:
    projeto = Projeto(nome="Casa", ambientes=[_sala()])
    policy = replace(
        RESIDENTIAL_CIRCUIT_DIVISION_POLICY,
        separate_cooking_service_tug=False,
    )

    with pytest.raises(EngineeringCalculationError, match="politica"):
        dividir_circuitos_residenciais(projeto, policy=policy)
