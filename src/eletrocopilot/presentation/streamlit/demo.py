"""Residential demonstration data for the Streamlit MVP."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    OrigemDadosAlimentacao,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitLoadInput,
    StreamlitProjectInput,
    StreamlitSupplySystemInput,
)

RESIDENTIAL_DEMO_TITLE = "Exemplo residencial acadêmico"
RESIDENTIAL_DEMO_DESCRIPTION = (
    "Exemplo local para demonstrar o fluxo do MVP. Os valores de cargas são "
    "declarados como dados de entrada e não representam nova regra normativa."
)


@dataclass(frozen=True, slots=True)
class StreamlitDemoScenario:
    """Complete demonstration scenario for the Streamlit interface."""

    titulo: str
    descricao: str
    projeto: StreamlitProjectInput


def build_residential_demo_scenario() -> StreamlitDemoScenario:
    """Build a deterministic residential demo scenario for presentations."""

    return StreamlitDemoScenario(
        titulo=RESIDENTIAL_DEMO_TITLE,
        descricao=RESIDENTIAL_DEMO_DESCRIPTION,
        projeto=build_residential_demo_input(),
    )


def build_residential_demo_input() -> StreamlitProjectInput:
    """Build valid Streamlit input using only the existing MVP flow."""

    return StreamlitProjectInput(
        nome="Demonstração residencial EletroCopilot",
        tensao_padrao_v=Decimal("127"),
        sistema_alimentacao=StreamlitSupplySystemInput(
            fases_disponiveis=(
                FaseAlimentacao.FASE_1,
                FaseAlimentacao.FASE_2,
            ),
            neutro_disponivel=True,
            tensao_fase_neutro_v=Decimal("127"),
            tensao_fase_fase_v=Decimal("220"),
            origem_dados=OrigemDadosAlimentacao.EXEMPLO_ACADEMICO,
        ),
        criterios_condutor=StreamlitConductorCriteriaInput(
            material=MaterialCondutor.COBRE,
            tipo_isolacao=TipoIsolacao.PVC,
            metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
            numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
            tipo_instalacao=TipoInstalacao.INTERNA,
            temperatura_ambiente_c=Decimal("30"),
        ),
        ambientes=(
            StreamlitEnvironmentInput(
                nome="Sala de estar",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("14"),
                perimetro_m=Decimal("16"),
            ),
            StreamlitEnvironmentInput(
                nome="Quarto",
                tipo=TipoAmbiente.DORMITORIO,
                area_m2=Decimal("10.5"),
                perimetro_m=Decimal("13"),
            ),
            StreamlitEnvironmentInput(
                nome="Cozinha",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Forno elétrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("2200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
            StreamlitEnvironmentInput(
                nome="Banheiro",
                tipo=TipoAmbiente.BANHEIRO,
                area_m2=Decimal("4"),
                perimetro_m=Decimal("8"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Chuveiro elétrico",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("5500"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ),
            ),
            StreamlitEnvironmentInput(
                nome="Lavanderia",
                tipo=TipoAmbiente.LAVANDERIA,
                area_m2=Decimal("5"),
                perimetro_m=Decimal("9"),
                cargas=(
                    StreamlitLoadInput(
                        nome="Máquina de lavar",
                        tipo=TipoCarga.EQUIPAMENTO_ESPECIFICO,
                        potencia_va=Decimal("1200"),
                        quantidade=1,
                        tensao_v=Decimal("127"),
                    ),
                ),
            ),
        ),
    )
