"""Testable orchestration used by the Streamlit MVP."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from eletrocopilot.application.dto import AmbienteDTO, CargaDTO, ProjetoDTO
from eletrocopilot.application.use_cases import CriarProjetoResidencial
from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor, Projeto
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
from eletrocopilot.engineering.circuits import (
    CircuitDivisionResult,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.conductors import (
    ConductorSizingPreparationResult,
    dimensionar_condutor_preliminar,
    preparar_dimensionamento_condutor,
)
from eletrocopilot.engineering.currents import (
    CircuitCurrentCalculationResult,
    calcular_correntes_divisao_circuitos,
)
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import (
    ProjectLoadForecastResult,
    calcular_previsao_carga_projeto,
)
from eletrocopilot.engineering.materials import (
    InitialMaterialList,
    gerar_lista_materiais_inicial,
)
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatus,
    ConductorSizingMemorialStatusType,
    InitialCalculationMemorial,
    gerar_memorial_calculo_inicial,
    registrar_bloqueio_dimensionamento_condutor,
)
from eletrocopilot.engineering.reports import (
    InitialReportPackage,
    gerar_pacote_relatorios_inicial,
)
from eletrocopilot.infrastructure.reports import (
    renderizar_lista_materiais_markdown,
    renderizar_memorial_markdown,
    renderizar_pacote_relatorios_markdown,
)

_FRIENDLY_LABELS: dict[StrEnum, str] = {
    TipoAmbiente.AREA_SERVICO: "Área de serviço",
    TipoAmbiente.BANHEIRO: "Banheiro",
    TipoAmbiente.COPA: "Copa",
    TipoAmbiente.COPA_COZINHA: "Copa/cozinha",
    TipoAmbiente.COZINHA: "Cozinha",
    TipoAmbiente.DORMITORIO: "Dormitório",
    TipoAmbiente.GARAGEM: "Garagem",
    TipoAmbiente.LAVANDERIA: "Lavanderia",
    TipoAmbiente.SALA: "Sala",
    TipoAmbiente.VARANDA: "Varanda",
    TipoAmbiente.OUTRO: "Outro",
    TipoCarga.ILUMINACAO: "Iluminação",
    TipoCarga.TUG: "TUG",
    TipoCarga.TUE: "TUE",
    TipoCarga.EQUIPAMENTO_ESPECIFICO: "Equipamento específico",
    TipoCarga.OUTRA: "Outra",
    TipoCircuito.ILUMINACAO: "Iluminação",
    TipoCircuito.TOMADAS_USO_GERAL: "Tomadas de uso geral",
    TipoCircuito.USO_ESPECIFICO: "Uso específico",
    MaterialCondutor.COBRE: "Cobre",
    MaterialCondutor.ALUMINIO: "Alumínio",
    TipoIsolacao.PVC: "PVC",
    TipoIsolacao.EPR: "EPR",
    TipoIsolacao.XLPE: "XLPE",
    MetodoInstalacao.ELETRODUTO_EMBUTIDO: "Eletroduto embutido",
    MetodoInstalacao.ELETRODUTO_APARENTE: "Eletroduto aparente",
    MetodoInstalacao.BANDEJA: "Bandeja",
    MetodoInstalacao.DIRETAMENTE_ENTERRADO: "Diretamente enterrado",
    NumeroCondutoresCarregados.DOIS: "2 condutores carregados",
    NumeroCondutoresCarregados.TRES: "3 condutores carregados",
    TipoInstalacao.INTERNA: "Interna",
    TipoInstalacao.EXTERNA: "Externa",
    TipoInstalacao.ENTERRADA: "Enterrada",
    ConductorSizingMemorialStatusType.BLOQUEADO: "Pendente",
    ConductorSizingMemorialStatusType.PREPARADO: "Preparado",
    ConductorSizingMemorialStatusType.DIMENSIONADO_PRELIMINAR: (
        "Dimensionado preliminar"
    ),
}

_ISSUE_FIELD_LABELS = {
    "projeto.nome": "Nome do projeto",
    "projeto.tensao_padrao_v": "Tensão padrão",
    "projeto.ambientes": "Ambientes",
    "ambiente.nome": "Nome do ambiente",
    "ambiente.area_m2": "Área",
    "ambiente.perimetro_m": "Perímetro",
    "carga.nome": "Nome da carga",
    "carga.potencia_va": "Potência da carga",
    "carga.quantidade": "Quantidade",
    "carga.tensao_v": "Tensão da carga",
}

_REASON_LABELS = {
    "ausencia_dados_oficiais_licenciados": "Ausência de dados oficiais/licenciados",
    "resultado_preliminar_nao_final": "Resultado preliminar, não final",
}


@dataclass(frozen=True, slots=True)
class StreamlitValidationIssue:
    """Structured input validation issue for the Streamlit MVP."""

    campo: str
    mensagem: str


class StreamlitInputValidationError(ValueError):
    """Raised when Streamlit MVP input is invalid."""

    def __init__(self, issues: Sequence[StreamlitValidationIssue]) -> None:
        self.issues = tuple(issues)
        message = "; ".join(f"{issue.campo}: {issue.mensagem}" for issue in self.issues)
        super().__init__(message)


@dataclass(frozen=True, slots=True)
class StreamlitLoadInput:
    """Load data collected by the Streamlit MVP."""

    nome: str
    tipo: TipoCarga
    potencia_va: Decimal
    quantidade: int = 1
    tensao_v: Decimal | None = None


@dataclass(frozen=True, slots=True)
class StreamlitEnvironmentInput:
    """Environment data collected by the Streamlit MVP."""

    nome: str
    tipo: TipoAmbiente
    area_m2: Decimal
    perimetro_m: Decimal
    cargas: tuple[StreamlitLoadInput, ...] = ()


@dataclass(frozen=True, slots=True)
class StreamlitConductorCriteriaInput:
    """Conductor criteria collected only for traceability and blocking status."""

    material: MaterialCondutor = MaterialCondutor.COBRE
    tipo_isolacao: TipoIsolacao = TipoIsolacao.PVC
    metodo_instalacao: MetodoInstalacao = MetodoInstalacao.ELETRODUTO_EMBUTIDO
    numero_condutores_carregados: NumeroCondutoresCarregados = (
        NumeroCondutoresCarregados.DOIS
    )
    tipo_instalacao: TipoInstalacao = TipoInstalacao.INTERNA
    temperatura_ambiente_c: Decimal = Decimal("30")


@dataclass(frozen=True, slots=True)
class StreamlitProjectInput:
    """Project data collected by the Streamlit MVP."""

    nome: str
    tensao_padrao_v: Decimal
    ambientes: tuple[StreamlitEnvironmentInput, ...]
    criterios_condutor: StreamlitConductorCriteriaInput = field(
        default_factory=StreamlitConductorCriteriaInput
    )


@dataclass(frozen=True, slots=True)
class StreamlitFlowResult:
    """Complete deterministic flow result shown by the Streamlit MVP."""

    projeto: Projeto
    previsao_carga: ProjectLoadForecastResult
    divisao_circuitos: CircuitDivisionResult
    correntes_circuitos: CircuitCurrentCalculationResult
    preparacoes_condutores: tuple[ConductorSizingPreparationResult, ...]
    status_dimensionamento_condutores: tuple[ConductorSizingMemorialStatus, ...]
    memorial: InitialCalculationMemorial
    lista_materiais: InitialMaterialList
    pacote_relatorios: InitialReportPackage
    memorial_markdown: str
    lista_materiais_markdown: str
    relatorio_consolidado_markdown: str


def build_project_dto(data: StreamlitProjectInput) -> ProjetoDTO:
    """Convert presentation input into the application DTO boundary."""

    ensure_valid_streamlit_project_input(data)

    return ProjetoDTO(
        nome=data.nome,
        tensao_padrao_v=data.tensao_padrao_v,
        ambientes=[
            AmbienteDTO(
                nome=ambiente.nome,
                tipo=ambiente.tipo,
                area_m2=ambiente.area_m2,
                perimetro_m=ambiente.perimetro_m,
                cargas=[
                    CargaDTO(
                        nome=carga.nome,
                        tipo=carga.tipo,
                        potencia_va=carga.potencia_va,
                        quantidade=carga.quantidade,
                        tensao_v=carga.tensao_v,
                    )
                    for carga in ambiente.cargas
                ],
            )
            for ambiente in data.ambientes
        ],
    )


def validate_streamlit_project_input(
    data: StreamlitProjectInput,
) -> tuple[StreamlitValidationIssue, ...]:
    """Return structured validation issues for project input."""

    issues: list[StreamlitValidationIssue] = []
    if not _has_text(data.nome):
        issues.append(_issue("projeto.nome", "Informe o nome do projeto."))
    if not _is_positive_decimal(data.tensao_padrao_v):
        issues.append(
            _issue(
                "projeto.tensao_padrao_v",
                "Informe uma tensão padrão maior que zero.",
            )
        )
    if not data.ambientes:
        issues.append(_issue("projeto.ambientes", "Cadastre ao menos um ambiente."))

    for index, ambiente in enumerate(data.ambientes):
        issues.extend(
            validate_streamlit_environment_input(
                ambiente,
                field_prefix=f"ambientes[{index}]",
            )
        )

    return tuple(issues)


def validate_streamlit_environment_input(
    data: StreamlitEnvironmentInput,
    *,
    field_prefix: str = "ambiente",
) -> tuple[StreamlitValidationIssue, ...]:
    """Return structured validation issues for one environment input."""

    issues: list[StreamlitValidationIssue] = []
    if not _has_text(data.nome):
        issues.append(_issue(f"{field_prefix}.nome", "Informe o nome do ambiente."))
    if not _is_positive_decimal(data.area_m2):
        issues.append(_issue(f"{field_prefix}.area_m2", "Informe área maior que zero."))
    if not _is_positive_decimal(data.perimetro_m):
        issues.append(
            _issue(
                f"{field_prefix}.perimetro_m",
                "Informe perímetro maior que zero para previsão de TUG.",
            )
        )

    for index, carga in enumerate(data.cargas):
        issues.extend(
            validate_streamlit_load_input(
                carga,
                field_prefix=f"{field_prefix}.cargas[{index}]",
            )
        )
    return tuple(issues)


def validate_streamlit_load_input(
    data: StreamlitLoadInput,
    *,
    field_prefix: str = "carga",
) -> tuple[StreamlitValidationIssue, ...]:
    """Return structured validation issues for one declared load input."""

    issues: list[StreamlitValidationIssue] = []
    if not _has_text(data.nome):
        issues.append(_issue(f"{field_prefix}.nome", "Informe o nome da carga."))
    if not _is_positive_decimal(data.potencia_va):
        issues.append(
            _issue(f"{field_prefix}.potencia_va", "Informe potência maior que zero.")
        )
    if not isinstance(data.quantidade, int) or data.quantidade <= 0:
        issues.append(
            _issue(f"{field_prefix}.quantidade", "Informe quantidade maior que zero.")
        )
    if data.tensao_v is not None and not _is_positive_decimal(data.tensao_v):
        issues.append(
            _issue(
                f"{field_prefix}.tensao_v",
                "Informe tensão da carga maior que zero ou deixe sem valor.",
            )
        )
    return tuple(issues)


def format_streamlit_label(item: StrEnum) -> str:
    """Return a readable label for enum values displayed in the interface."""

    return _FRIENDLY_LABELS.get(item, _humanize_enum_value(item.value))


def format_streamlit_issue(issue: StreamlitValidationIssue) -> str:
    """Return a readable validation message for the Streamlit interface."""

    field_label = _ISSUE_FIELD_LABELS.get(
        _normalize_issue_field(issue.campo),
        "Campo",
    )
    return f"{field_label}: {issue.mensagem}"


def format_streamlit_reason(reason: str) -> str:
    """Return a readable label for technical reason identifiers."""

    return _REASON_LABELS.get(reason, _humanize_enum_value(reason))


def ensure_valid_streamlit_project_input(data: StreamlitProjectInput) -> None:
    """Raise a structured error when project input is invalid."""

    issues = validate_streamlit_project_input(data)
    if issues:
        raise StreamlitInputValidationError(issues)


def build_conductor_criteria(
    data: StreamlitConductorCriteriaInput,
) -> CriteriosInstalacaoCondutor:
    """Build conductor installation criteria without selecting cable section."""

    return CriteriosInstalacaoCondutor(
        material=data.material,
        tipo_isolacao=data.tipo_isolacao,
        metodo_instalacao=data.metodo_instalacao,
        numero_condutores_carregados=data.numero_condutores_carregados,
        tipo_instalacao=data.tipo_instalacao,
        temperatura_ambiente_c=data.temperatura_ambiente_c,
    )


def execute_streamlit_mvp_flow(
    data: StreamlitProjectInput,
    *,
    gerado_em: datetime | None = None,
) -> StreamlitFlowResult:
    """Execute the already-existing deterministic MVP flow for presentation."""

    ensure_valid_streamlit_project_input(data)

    dto = build_project_dto(data)
    projeto = CriarProjetoResidencial().executar(dto)
    previsao_carga = calcular_previsao_carga_projeto(projeto)
    divisao_circuitos = dividir_circuitos_residenciais(projeto)
    correntes_circuitos = calcular_correntes_divisao_circuitos(divisao_circuitos)
    criterios = build_conductor_criteria(data.criterios_condutor)
    preparacoes = tuple(
        preparar_dimensionamento_condutor(corrente, criterios)
        for corrente in correntes_circuitos.circuitos
    )
    statuses = _build_conductor_statuses(preparacoes)
    memorial = gerar_memorial_calculo_inicial(
        projeto=projeto,
        previsao_carga=previsao_carga,
        divisao_circuitos=divisao_circuitos,
        correntes_circuitos=correntes_circuitos,
        preparacoes_condutores=preparacoes,
        status_dimensionamento_condutores=statuses,
    )
    lista_materiais = gerar_lista_materiais_inicial(
        projeto=projeto,
        previsao_carga=previsao_carga,
        divisao_circuitos=divisao_circuitos,
        correntes_circuitos=correntes_circuitos,
        status_dimensionamento_condutores=statuses,
    )
    pacote = gerar_pacote_relatorios_inicial(
        memorial_calculo=memorial,
        lista_materiais=lista_materiais,
        gerado_em=gerado_em,
    )

    return StreamlitFlowResult(
        projeto=projeto,
        previsao_carga=previsao_carga,
        divisao_circuitos=divisao_circuitos,
        correntes_circuitos=correntes_circuitos,
        preparacoes_condutores=preparacoes,
        status_dimensionamento_condutores=statuses,
        memorial=memorial,
        lista_materiais=lista_materiais,
        pacote_relatorios=pacote,
        memorial_markdown=renderizar_memorial_markdown(memorial),
        lista_materiais_markdown=renderizar_lista_materiais_markdown(
            lista_materiais,
        ),
        relatorio_consolidado_markdown=renderizar_pacote_relatorios_markdown(pacote),
    )


def _build_conductor_statuses(
    preparacoes: Sequence[ConductorSizingPreparationResult],
) -> tuple[ConductorSizingMemorialStatus, ...]:
    statuses: list[ConductorSizingMemorialStatus] = []
    for preparacao in preparacoes:
        try:
            dimensionar_condutor_preliminar(preparacao)
        except EngineeringCalculationError as exc:
            statuses.append(
                registrar_bloqueio_dimensionamento_condutor(preparacao, exc)
            )
            continue

        statuses.append(
            ConductorSizingMemorialStatus(
                identificacao_circuito=preparacao.corrente_circuito.identificacao,
                status=ConductorSizingMemorialStatusType.DIMENSIONADO_PRELIMINAR,
                mensagem=(
                    "Dimensionamento preliminar; selecao final de cabos fora do MVP."
                ),
                motivo="resultado_preliminar_nao_final",
                ledger=preparacao.ledger,
            )
        )
    return tuple(statuses)


def _issue(campo: str, mensagem: str) -> StreamlitValidationIssue:
    return StreamlitValidationIssue(campo=campo, mensagem=mensagem)


def _has_text(value: str) -> bool:
    return bool(value.strip())


def _is_positive_decimal(value: Decimal) -> bool:
    return value.is_finite() and value > Decimal("0")


def _humanize_enum_value(value: str) -> str:
    text = value.replace("_", " ")
    return f"{text[:1].upper()}{text[1:]}"


def _normalize_issue_field(campo: str) -> str:
    if not campo.startswith("ambientes["):
        return campo

    if "]." not in campo:
        return "projeto.ambientes"

    tail = campo.split("].", maxsplit=1)[1]
    if tail.startswith("cargas[") and "]." in tail:
        return f"carga.{tail.split('].', maxsplit=1)[1]}"
    return f"ambiente.{tail}"
