"""Consolidated report package assembly.

The package only composes existing deterministic outputs. It does not execute
new engineering calculations and does not render or generate PDF files.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from eletrocopilot.domain.entities import Projeto
from eletrocopilot.domain.validation import validate_required_text
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.materials import InitialMaterialList
from eletrocopilot.engineering.memorial.initial import (
    InitialCalculationMemorial,
    NormativeBaseSummary,
)
from eletrocopilot.standards.nbr5410.references import StandardReference
from eletrocopilot.standards.nbr5410.version import POLICY_VERSION

REPORT_PACKAGE_NOTICE = (
    "Pacote consolidado preliminar composto por memorial de calculo inicial e "
    "lista de materiais inicial. Nao substitui validacao profissional e nao "
    "representa relatorio executivo definitivo."
)

REPORT_PACKAGE_SCOPE_LIMITATIONS = (
    "PDF nao foi implementado.",
    "IA nao executa calculos de engenharia.",
    "Banco de dados e interface nao sao acessados por este pacote.",
    "Disjuntores e queda de tensao nao foram implementados.",
    (
        "DR, DPS, eletrodutos, diagrama unifilar e planta eletrica "
        "nao foram implementados."
    ),
    "Selecao final de cabos permanece pendente.",
)


@dataclass(frozen=True, slots=True)
class ReportBlockStatus:
    """Blocked or pending status included in the consolidated report package."""

    identificacao: str
    tipo: str
    status: str
    motivo: str
    mensagem: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "identificacao",
            validate_required_text(self.identificacao, "identificacao"),
        )
        object.__setattr__(self, "tipo", validate_required_text(self.tipo, "tipo"))
        object.__setattr__(
            self,
            "status",
            validate_required_text(self.status, "status"),
        )
        object.__setattr__(
            self,
            "motivo",
            validate_required_text(self.motivo, "motivo"),
        )
        object.__setattr__(
            self,
            "mensagem",
            validate_required_text(self.mensagem, "mensagem", max_length=500),
        )


@dataclass(frozen=True, slots=True)
class InitialReportPackage:
    """Structured preliminary package with memorial and material list."""

    projeto: Projeto
    memorial_calculo: InitialCalculationMemorial
    lista_materiais: InitialMaterialList
    norma_base: NormativeBaseSummary
    versao_politica_interna: str
    avisos_responsabilidade: tuple[str, ...]
    limitacoes_mvp: tuple[str, ...]
    referencias_internas: tuple[StandardReference, ...]
    status_bloqueios: tuple[ReportBlockStatus, ...]
    gerado_em: datetime | None


def gerar_pacote_relatorios_inicial(
    *,
    memorial_calculo: InitialCalculationMemorial,
    lista_materiais: InitialMaterialList,
    gerado_em: datetime | None = None,
) -> InitialReportPackage:
    """Create a consolidated report package from existing structured outputs."""

    _validate_inputs(memorial_calculo, lista_materiais, gerado_em)

    return InitialReportPackage(
        projeto=memorial_calculo.projeto,
        memorial_calculo=memorial_calculo,
        lista_materiais=lista_materiais,
        norma_base=memorial_calculo.norma_base,
        versao_politica_interna=POLICY_VERSION,
        avisos_responsabilidade=_build_notices(memorial_calculo, lista_materiais),
        limitacoes_mvp=_merge_texts(
            (
                *memorial_calculo.limitacoes_mvp,
                *lista_materiais.limitacoes,
                *REPORT_PACKAGE_SCOPE_LIMITATIONS,
            )
        ),
        referencias_internas=memorial_calculo.referencias_internas,
        status_bloqueios=_build_block_statuses(memorial_calculo),
        gerado_em=gerado_em,
    )


def _validate_inputs(
    memorial_calculo: InitialCalculationMemorial,
    lista_materiais: InitialMaterialList,
    gerado_em: datetime | None,
) -> None:
    if not isinstance(memorial_calculo, InitialCalculationMemorial):
        msg = "memorial_calculo deve ser InitialCalculationMemorial."
        raise EngineeringCalculationError(msg)
    if not isinstance(lista_materiais, InitialMaterialList):
        msg = "lista_materiais deve ser InitialMaterialList."
        raise EngineeringCalculationError(msg)
    if gerado_em is not None and not isinstance(gerado_em, datetime):
        msg = "gerado_em deve ser datetime ou None."
        raise EngineeringCalculationError(msg)
    if lista_materiais.projeto.id != memorial_calculo.projeto.id:
        msg = "lista_materiais pertence a outro projeto."
        raise EngineeringCalculationError(msg)

    memorial_block_ids = {
        status.identificacao_circuito
        for status in memorial_calculo.status_dimensionamento_condutores
    }
    material_block_ids = {
        observacao.identificacao_circuito
        for observacao in lista_materiais.observacoes_condutores
    }
    if memorial_block_ids != material_block_ids:
        msg = "bloqueios da lista de materiais nao correspondem ao memorial."
        raise EngineeringCalculationError(msg)


def _build_notices(
    memorial_calculo: InitialCalculationMemorial,
    lista_materiais: InitialMaterialList,
) -> tuple[str, ...]:
    return _merge_texts(
        (
            REPORT_PACKAGE_NOTICE,
            memorial_calculo.aviso_copiloto,
            memorial_calculo.aviso_dados_protegidos,
            lista_materiais.aviso_preliminar,
            "A NBR 5410 completa nao esta implementada.",
            "Condutores seguem bloqueados sem dados oficiais/licenciados.",
            (
                "Disjuntores, queda de tensao, PDF, IA, banco e interface "
                "nao foram implementados."
            ),
        )
    )


def _build_block_statuses(
    memorial_calculo: InitialCalculationMemorial,
) -> tuple[ReportBlockStatus, ...]:
    return tuple(
        ReportBlockStatus(
            identificacao=status.identificacao_circuito,
            tipo="condutor",
            status=status.status.value,
            motivo=status.motivo,
            mensagem=status.mensagem,
        )
        for status in memorial_calculo.status_dimensionamento_condutores
    )


def _merge_texts(values: tuple[str, ...]) -> tuple[str, ...]:
    result: list[str] = []
    for value in values:
        cleaned = validate_required_text(value, "texto", max_length=500)
        if cleaned not in result:
            result.append(cleaned)
    return tuple(result)
