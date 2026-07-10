"""Normative reference metadata for traceability.

This module stores compact references and does not reproduce standard text.
"""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.validation import (
    validate_optional_text,
    validate_required_text,
)
from eletrocopilot.standards.nbr5410.version import POLICY_VERSION, STANDARD_EDITION


@dataclass(frozen=True, slots=True)
class StandardReference:
    """Compact reference to a standard item or internal policy."""

    codigo: str
    fonte: str
    titulo: str
    versao: str
    edicao_fonte: str | None = None
    nota: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "codigo", validate_required_text(self.codigo, "codigo")
        )
        object.__setattr__(self, "fonte", validate_required_text(self.fonte, "fonte"))
        object.__setattr__(
            self, "titulo", validate_required_text(self.titulo, "titulo")
        )
        object.__setattr__(
            self, "versao", validate_required_text(self.versao, "versao")
        )
        object.__setattr__(
            self,
            "edicao_fonte",
            validate_optional_text(self.edicao_fonte, "edicao da fonte"),
        )
        object.__setattr__(self, "nota", validate_optional_text(self.nota, "nota"))


NBR5410_SOURCE = "ABNT NBR 5410"
INTERNAL_POLICY_SOURCE = "EletroCopilot"

LIGHTING_MINIMUM_POWER = StandardReference(
    codigo="NBR5410-9.5.2.1.2",
    fonte=NBR5410_SOURCE,
    titulo="Previsao minima de carga de iluminacao em locais de habitacao",
    versao=POLICY_VERSION,
    edicao_fonte=STANDARD_EDITION,
)

TUG_MINIMUM_QUANTITY = StandardReference(
    codigo="NBR5410-9.5.2.2.1",
    fonte=NBR5410_SOURCE,
    titulo="Quantidade minima de pontos de tomada de uso geral",
    versao=POLICY_VERSION,
    edicao_fonte=STANDARD_EDITION,
)

TUG_MINIMUM_POWER = StandardReference(
    codigo="NBR5410-9.5.2.2.2",
    fonte=NBR5410_SOURCE,
    titulo="Potencia minima atribuida a tomadas de uso geral",
    versao=POLICY_VERSION,
    edicao_fonte=STANDARD_EDITION,
)

SPECIFIC_LOAD_TOTAL = StandardReference(
    codigo="ECOP-SPECIFIC-LOAD-TOTAL",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Agregacao de potencia aparente de cargas especificas declaradas",
    versao=POLICY_VERSION,
    nota=(
        "Regra interna de soma de dados declarados pelo projetista; nao "
        "representa dimensionamento normativo."
    ),
)

LOAD_FORECAST_AGGREGATION = StandardReference(
    codigo="ECOP-LOAD-FORECAST-AGGREGATION",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Agregacao das parcelas da previsao de carga do ambiente",
    versao=POLICY_VERSION,
    nota="Regra interna de composicao; nao representa requisito normativo.",
)

PROJECT_LOAD_FORECAST_AGGREGATION = StandardReference(
    codigo="ECOP-PROJECT-LOAD-FORECAST-AGGREGATION",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Agregacao das previsoes de carga dos ambientes do projeto",
    versao=POLICY_VERSION,
    nota="Regra interna de composicao; nao representa divisao de circuitos.",
)

CIRCUIT_DIVISION_LOGICAL_GROUPING = StandardReference(
    codigo="ECOP-CIRCUIT-DIVISION-LOGICAL-GROUPING",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Agrupamento logico inicial de circuitos residenciais",
    versao=POLICY_VERSION,
    nota=(
        "Regra interna de organizacao logica; nao dimensiona condutores, "
        "protecao ou queda de tensao."
    ),
)

CIRCUIT_APPARENT_CURRENT = StandardReference(
    codigo="ECOP-CIRCUIT-APPARENT-CURRENT",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Calculo deterministico de corrente aparente por circuito",
    versao=POLICY_VERSION,
    nota=(
        "Regra interna baseada em potencia aparente e tensao nominal; nao "
        "seleciona protecao ou condutor."
    ),
)

CONDUCTOR_SIZING_PREPARATION = StandardReference(
    codigo="ECOP-CONDUCTOR-SIZING-PREPARATION",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Preparacao de criterios de instalacao para dimensionamento futuro",
    versao=POLICY_VERSION,
    nota=(
        "Regra interna de coleta e rastreabilidade de dados; nao seleciona "
        "secao de condutor."
    ),
)

CONDUCTOR_PRELIMINARY_SIZING = StandardReference(
    codigo="ECOP-CONDUCTOR-PRELIMINARY-SIZING",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Selecao preliminar parametrizada de secao de condutor",
    versao=POLICY_VERSION,
    nota=(
        "Regra interna dependente de tabela parametrizada; nao verifica queda "
        "de tensao, protecao, curto-circuito, DR, DPS ou eletrodutos."
    ),
)

CONDUCTOR_PARAMETERIZATION_GOVERNANCE = StandardReference(
    codigo="ECOP-CONDUCTOR-PARAMETERIZATION-GOVERNANCE",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Governanca de parametrizacao oficial para condutores",
    versao=POLICY_VERSION,
    nota=(
        "Regra interna de estrutura e rastreabilidade para dados "
        "oficiais/licenciados; nao embute valores normativos."
    ),
)

NORMATIVE_SOURCE_REGISTRATION = StandardReference(
    codigo="ECOP-NORMATIVE-SOURCE-REGISTRATION",
    fonte=INTERNAL_POLICY_SOURCE,
    titulo="Registro da fonte normativa de referencia do MVP",
    versao=POLICY_VERSION,
    nota=(
        "Fonte tecnica adotada: ABNT NBR 5410:2004 Versao Corrigida:2008; "
        "nao representa implementacao completa da norma."
    ),
)

NORMATIVE_REFERENCES: tuple[StandardReference, ...] = (
    LIGHTING_MINIMUM_POWER,
    TUG_MINIMUM_QUANTITY,
    TUG_MINIMUM_POWER,
)

INTERNAL_REFERENCES: tuple[StandardReference, ...] = (
    SPECIFIC_LOAD_TOTAL,
    LOAD_FORECAST_AGGREGATION,
    PROJECT_LOAD_FORECAST_AGGREGATION,
    CIRCUIT_DIVISION_LOGICAL_GROUPING,
    CIRCUIT_APPARENT_CURRENT,
    CONDUCTOR_SIZING_PREPARATION,
    CONDUCTOR_PRELIMINARY_SIZING,
    CONDUCTOR_PARAMETERIZATION_GOVERNANCE,
    NORMATIVE_SOURCE_REGISTRATION,
)

REFERENCES: tuple[StandardReference, ...] = (
    *NORMATIVE_REFERENCES,
    *INTERNAL_REFERENCES,
)
