"""Integration tests for the current residential engineering flow."""

from decimal import Decimal

import pytest

from eletrocopilot.application.dto import AmbienteDTO, CargaDTO, ProjetoDTO
from eletrocopilot.application.use_cases import CriarProjetoResidencial
from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor
from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoCircuito,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.engineering.circuits import dividir_circuitos_residenciais
from eletrocopilot.engineering.conductors import (
    dimensionar_condutor_preliminar,
    preparar_dimensionamento_condutor,
)
from eletrocopilot.engineering.currents import calcular_correntes_divisao_circuitos
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import calcular_previsao_carga_projeto


def test_fluxo_residencial_completo_ate_politica_padrao_bloqueada() -> None:
    dto = ProjetoDTO(
        nome="Residencia Integrada",
        tensao_padrao_v=Decimal("127"),
        ambientes=[
            AmbienteDTO(
                nome="Sala",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
            ),
            AmbienteDTO(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=[
                    CargaDTO(
                        nome="Forno eletrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                    CargaDTO(
                        nome="Filtro",
                        tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
                        potencia_va=Decimal("300"),
                        quantidade=1,
                        tensao_v=Decimal("127"),
                    ),
                ],
            ),
        ],
    )

    projeto = CriarProjetoResidencial().executar(dto)

    previsao = calcular_previsao_carga_projeto(projeto)
    assert len(previsao.ambientes) == 2
    assert all(item.potencia_iluminacao.valor > 0 for item in previsao.ambientes)
    assert all(item.quantidade_tug > 0 for item in previsao.ambientes)
    assert all(item.potencia_tug.valor > 0 for item in previsao.ambientes)
    assert previsao.ambientes[1].potencia_cargas_especificas is not None
    assert previsao.ledger.passos

    divisao = dividir_circuitos_residenciais(projeto)
    circuit_types = {circuito.tipo for circuito in divisao.circuitos}
    assert circuit_types == {
        TipoCircuito.ILUMINACAO,
        TipoCircuito.TOMADAS_USO_GERAL,
        TipoCircuito.USO_ESPECIFICO,
    }
    assert len(divisao.circuitos) == 5
    assert divisao.ledger.passos

    correntes = calcular_correntes_divisao_circuitos(divisao)
    assert len(correntes.circuitos) == len(divisao.circuitos)
    assert all(result.corrente.valor > 0 for result in correntes.circuitos)
    assert all(result.ledger.passos for result in correntes.circuitos)

    criterios = CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
    )
    preparacoes = tuple(
        preparar_dimensionamento_condutor(corrente, criterios)
        for corrente in correntes.circuitos
    )
    assert all(item.secao_condutor_selecionada_mm2 is None for item in preparacoes)
    assert all(item.ledger.passos for item in preparacoes)

    with pytest.raises(EngineeringCalculationError, match="nao possui tabela"):
        dimensionar_condutor_preliminar(preparacoes[0])
