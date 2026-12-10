"""Testable orchestration used by the Streamlit MVP."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from hashlib import sha256

from eletrocopilot.application.dto import (
    AmbienteDTO,
    CargaDTO,
    ProjetoDTO,
    SistemaAlimentacaoDTO,
)
from eletrocopilot.application.use_cases import CriarProjetoResidencial
from eletrocopilot.application.use_cases.revisar_projeto_residencial import (
    RevisarProjetoResidencial,
)
from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor, Projeto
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
from eletrocopilot.domain.numeric_safety import (
    MAX_AMBIENT_TEMPERATURE_C,
    MAX_LOAD_QUANTITY,
    MIN_AMBIENT_TEMPERATURE_C,
    DecimalSafetyError,
    DecimalSafetyReason,
    LoadQuantitySafetyError,
    LoadQuantitySafetyReason,
    coerce_safe_decimal,
    safe_decimal_to_fixed_string,
    validate_load_quantity,
    validate_positive_safe_decimal,
    validate_safe_decimal_range,
)
from eletrocopilot.domain.value_objects import ComprimentoM
from eletrocopilot.engineering.balancing import (
    ResidentialPhaseMetricsReproducibleResult,
    calcular_metricas_desequilibrio_fases_reproduziveis,
)
from eletrocopilot.engineering.circuits import (
    CircuitDivisionResult,
    PlanoLigacoesCircuitos,
    dividir_circuitos_residenciais,
)
from eletrocopilot.engineering.conductors import (
    ConductorSizingPreparationResult,
    dimensionar_condutor_preliminar,
    preparar_dimensionamento_condutor,
)
from eletrocopilot.engineering.currents import (
    CircuitCurrentCalculationResult,
    ResidentialConnectionPlanCurrentReproducibleResult,
    calcular_correntes_divisao_circuitos,
    calcular_correntes_plano_ligacoes_reproduziveis,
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
from eletrocopilot.engineering.provenance.residential import (
    create_residential_project_fingerprint,
)
from eletrocopilot.engineering.reports import (
    InitialReportPackage,
    gerar_pacote_relatorios_inicial,
)
from eletrocopilot.engineering.review import (
    PRIMARY_NORMATIVE_SOURCE_ID,
    NormativeSourceReference,
    NormativeSourceStatus,
)
from eletrocopilot.engineering.review.governance import (
    avaliar_gate_governanca_residencial,
)
from eletrocopilot.engineering.review.technical_state import (
    ResidentialPost24CTechnicalState,
    construir_estado_tecnico_residencial_pos_24c,
)
from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropDeclaration,
)
from eletrocopilot.infrastructure.reports import (
    renderizar_lista_materiais_markdown,
    renderizar_memorial_markdown,
    renderizar_pacote_relatorios_markdown,
)
from eletrocopilot.infrastructure.reports.formatting import (
    format_area_m2,
    format_current_a,
    format_friendly_label,
    format_length_m,
    format_power_va,
    format_reason_label,
    format_voltage_v,
)
from eletrocopilot.presentation.streamlit.governance_presenter import (
    StreamlitGovernanceGateView,
    build_streamlit_governance_gate_view,
)
from eletrocopilot.presentation.streamlit.project_limits import (
    MAX_JSON_ENVIRONMENTS,
    MAX_JSON_LOADS_PER_ENVIRONMENT,
    MAX_JSON_TOTAL_LOADS,
)
from eletrocopilot.presentation.streamlit.review_presenter import (
    StreamlitReviewView,
    build_streamlit_review_view,
)
from eletrocopilot.presentation.streamlit.upstream_inputs import (
    upstream_inputs_signature,
    validate_upstream_inputs,
)
from eletrocopilot.presentation.streamlit.voltage_drop_inputs import (
    StreamlitVoltageDropParametersInput,
)
from eletrocopilot.standards.nbr5410.ruleset_manifest import (
    RESIDENTIAL_RULESET_MANIFEST,
)

_PROJECT_SCHEMA_VERSION = "1.0"

_ISSUE_FIELD_LABELS = {
    "projeto.nome": "Nome do projeto",
    "projeto.tensao_padrao_v": "Tensão padrão",
    "projeto.sistema_alimentacao": "Sistema de alimentação",
    "projeto.sistema_alimentacao.fases_disponiveis": "Fases disponíveis",
    "projeto.sistema_alimentacao.neutro_disponivel": "Neutro disponível",
    "projeto.sistema_alimentacao.tensao_fase_neutro_v": "Tensão fase-neutro",
    "projeto.sistema_alimentacao.tensao_fase_fase_v": "Tensão fase-fase",
    "projeto.sistema_alimentacao.origem_dados": "Origem da alimentação",
    "projeto.ambientes": "Ambientes",
    "ambiente.indice": "Ambiente",
    "ambiente.nome": "Nome do ambiente",
    "ambiente.area_m2": "Área",
    "ambiente.perimetro_m": "Perímetro",
    "carga.indice": "Carga",
    "carga.nome": "Nome da carga",
    "carga.potencia_va": "Potência da carga",
    "carga.quantidade": "Quantidade",
    "carga.tensao_v": "Tensão da carga",
    "json": "Arquivo JSON",
    "json.arquivo": "Arquivo JSON",
    "json.project": "Projeto no JSON",
    "json.project.criterios_condutor": "Critérios de condutores no JSON",
    "json.schema_version": "Versão do JSON",
    "condutor.material": "Material do condutor",
    "condutor.tipo_isolacao": "Isolação do condutor",
    "condutor.metodo_instalacao": "Método de instalação",
    "condutor.numero_condutores_carregados": "Condutores carregados",
    "condutor.tipo_instalacao": "Tipo de instalação",
    "condutor.temperatura_ambiente_c": "Temperatura ambiente",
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
    quantidade_pontos_tug_prevista: int | None = None
    justificativa_analogia: str | None = None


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
class StreamlitSupplySystemInput:
    """Structural supply-system data collected by presentation adapters."""

    fases_disponiveis: tuple[FaseAlimentacao, ...]
    neutro_disponivel: bool
    tensao_fase_neutro_v: Decimal | None
    tensao_fase_fase_v: Decimal | None
    origem_dados: OrigemDadosAlimentacao


@dataclass(frozen=True, slots=True)
class StreamlitCircuitLengthInput:
    """Declared route length and identity of the circuit reviewed by the user."""

    identificacao_circuito: str
    assinatura_composicao: str
    comprimento_m: ComprimentoM


@dataclass(frozen=True, slots=True)
class StreamlitProjectInput:
    """Project data collected by the Streamlit MVP."""

    nome: str
    tensao_padrao_v: Decimal
    ambientes: tuple[StreamlitEnvironmentInput, ...]
    sistema_alimentacao: StreamlitSupplySystemInput | None = None
    criterios_condutor: StreamlitConductorCriteriaInput = field(
        default_factory=StreamlitConductorCriteriaInput
    )
    comprimentos_circuitos: tuple[StreamlitCircuitLengthInput, ...] = ()
    parametros_queda_tensao: tuple[StreamlitVoltageDropParametersInput, ...] = ()
    quedas_montante: tuple[UpstreamVoltageDropDeclaration, ...] = ()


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
    revisao: StreamlitReviewView
    governance_gate: StreamlitGovernanceGateView
    memorial_markdown: str
    lista_materiais_markdown: str
    relatorio_consolidado_markdown: str


@dataclass(frozen=True, slots=True)
class StreamlitLoadInputSignature:
    """Deterministic signature of one specific load input."""

    nome: str
    tipo: str
    potencia_va: str
    quantidade: int
    tensao_v: str | None


@dataclass(frozen=True, slots=True)
class StreamlitEnvironmentInputSignature:
    """Deterministic signature of one environment input."""

    nome: str
    tipo: str
    area_m2: str
    perimetro_m: str
    cargas: tuple[StreamlitLoadInputSignature, ...]
    quantidade_pontos_tug_prevista: int | None
    justificativa_analogia: str | None


@dataclass(frozen=True, slots=True)
class StreamlitConductorCriteriaInputSignature:
    """Deterministic signature of conductor traceability criteria."""

    material: str
    tipo_isolacao: str
    metodo_instalacao: str
    numero_condutores_carregados: str
    tipo_instalacao: str
    temperatura_ambiente_c: str


@dataclass(frozen=True, slots=True)
class StreamlitSupplySystemInputSignature:
    """Deterministic signature of structural supply-system input."""

    fases_disponiveis: tuple[str, ...]
    neutro_disponivel: bool
    tensao_fase_neutro_v: str | None
    tensao_fase_fase_v: str | None
    origem_dados: str


@dataclass(frozen=True, slots=True)
class StreamlitProjectInputSignature:
    """Deterministic, immutable signature of all Streamlit input data."""

    nome: str
    is_valid: bool
    tensao_padrao_v: str
    sistema_alimentacao: StreamlitSupplySystemInputSignature | None
    criterios_condutor: StreamlitConductorCriteriaInputSignature
    ambientes: tuple[StreamlitEnvironmentInputSignature, ...]
    quedas_montante_digest: str = ""


class StreamlitResultState(StrEnum):
    """Freshness state of the result currently held by the interface."""

    NAO_GERADOS = "Não gerados"
    ATUALIZADOS = "Atualizados"
    DESATUALIZADOS = "Desatualizados"


@dataclass(frozen=True, slots=True)
class StreamlitProjectSummary:
    """Compact project state shown near the top of the Streamlit page."""

    quantidade_ambientes: int
    quantidade_cargas_especificas: int
    estado_resultados: StreamlitResultState
    proximo_passo: str


def build_project_dto(data: StreamlitProjectInput) -> ProjetoDTO:
    """Convert presentation input into the application DTO boundary."""

    ensure_valid_streamlit_project_input(data)

    return ProjetoDTO(
        nome=data.nome,
        tensao_padrao_v=data.tensao_padrao_v,
        sistema_alimentacao=(
            SistemaAlimentacaoDTO(
                fases_disponiveis=data.sistema_alimentacao.fases_disponiveis,
                neutro_disponivel=data.sistema_alimentacao.neutro_disponivel,
                tensao_fase_neutro_v=data.sistema_alimentacao.tensao_fase_neutro_v,
                tensao_fase_fase_v=data.sistema_alimentacao.tensao_fase_fase_v,
                origem_dados=data.sistema_alimentacao.origem_dados,
            )
            if data.sistema_alimentacao is not None
            else None
        ),
        ambientes=[
            AmbienteDTO(
                nome=ambiente.nome,
                tipo=ambiente.tipo,
                area_m2=ambiente.area_m2,
                perimetro_m=ambiente.perimetro_m,
                quantidade_pontos_tug_prevista=ambiente.quantidade_pontos_tug_prevista,
                justificativa_analogia=ambiente.justificativa_analogia,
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


def add_streamlit_environment(
    environments: Sequence[StreamlitEnvironmentInput],
    environment: StreamlitEnvironmentInput,
) -> tuple[StreamlitEnvironmentInput, ...]:
    """Return environments with a validated environment appended."""

    issues = validate_streamlit_environment_input(environment)
    if issues:
        raise StreamlitInputValidationError(issues)
    updated = (*environments, environment)
    _ensure_environment_collection_limits(updated)
    return updated


def add_streamlit_load(
    environments: Sequence[StreamlitEnvironmentInput],
    environment_index: int,
    load: StreamlitLoadInput,
) -> tuple[StreamlitEnvironmentInput, ...]:
    """Return environments with a validated load appended to one environment."""

    environment = _get_environment(environments, environment_index)
    issues = validate_streamlit_load_input(load)
    if issues:
        raise StreamlitInputValidationError(issues)

    updated_environment = _copy_environment_with_loads(
        environment,
        (*environment.cargas, load),
    )
    updated = replace_streamlit_environment(
        environments,
        environment_index,
        updated_environment,
    )
    return updated


def replace_streamlit_environment(
    environments: Sequence[StreamlitEnvironmentInput],
    index: int,
    environment: StreamlitEnvironmentInput,
) -> tuple[StreamlitEnvironmentInput, ...]:
    """Return environments with one validated environment replaced."""

    _ensure_valid_index(
        index,
        len(environments),
        field="ambiente.indice",
        message="Selecione um ambiente válido.",
    )
    issues = validate_streamlit_environment_input(environment)
    if issues:
        raise StreamlitInputValidationError(issues)

    updated = list(environments)
    updated[index] = environment
    result = tuple(updated)
    _ensure_environment_collection_limits(result)
    return result


def remove_streamlit_environment(
    environments: Sequence[StreamlitEnvironmentInput],
    index: int,
) -> tuple[StreamlitEnvironmentInput, ...]:
    """Return environments without the selected environment and its loads."""

    _ensure_valid_index(
        index,
        len(environments),
        field="ambiente.indice",
        message="Selecione um ambiente válido para remover.",
    )
    updated = list(environments)
    del updated[index]
    return tuple(updated)


def replace_streamlit_load(
    environments: Sequence[StreamlitEnvironmentInput],
    environment_index: int,
    load_index: int,
    load: StreamlitLoadInput,
) -> tuple[StreamlitEnvironmentInput, ...]:
    """Return environments with one validated specific load replaced."""

    environment = _get_environment(environments, environment_index)
    _ensure_valid_index(
        load_index,
        len(environment.cargas),
        field="carga.indice",
        message="Selecione uma carga específica válida.",
    )
    issues = validate_streamlit_load_input(load)
    if issues:
        raise StreamlitInputValidationError(issues)

    loads = list(environment.cargas)
    loads[load_index] = load
    updated_environment = _copy_environment_with_loads(environment, tuple(loads))
    return replace_streamlit_environment(
        environments,
        environment_index,
        updated_environment,
    )


def remove_streamlit_load(
    environments: Sequence[StreamlitEnvironmentInput],
    environment_index: int,
    load_index: int,
) -> tuple[StreamlitEnvironmentInput, ...]:
    """Return environments without one selected specific load."""

    environment = _get_environment(environments, environment_index)
    _ensure_valid_index(
        load_index,
        len(environment.cargas),
        field="carga.indice",
        message="Selecione uma carga específica válida para remover.",
    )
    loads = list(environment.cargas)
    del loads[load_index]
    updated_environment = _copy_environment_with_loads(environment, tuple(loads))
    return replace_streamlit_environment(
        environments,
        environment_index,
        updated_environment,
    )


def validate_streamlit_project_input(
    data: StreamlitProjectInput,
) -> tuple[StreamlitValidationIssue, ...]:
    """Return structured validation issues for project input."""

    issues: list[StreamlitValidationIssue] = []
    issues.extend(_environment_collection_limit_issues(data.ambientes))
    try:
        validate_upstream_inputs(data.quedas_montante)
    except ValueError as exc:
        issues.append(_issue("projeto.quedas_montante", str(exc)))
    if not _has_text(data.nome):
        issues.append(_issue("projeto.nome", "Informe o nome do projeto."))
    voltage_issue = _positive_decimal_issue(
        data.tensao_padrao_v,
        field="projeto.tensao_padrao_v",
        positive_message="Informe uma tensão padrão maior que zero.",
    )
    if voltage_issue is not None:
        issues.append(voltage_issue)
    if data.sistema_alimentacao is not None:
        supply_issues = validate_streamlit_supply_system_input(data.sistema_alimentacao)
        issues.extend(supply_issues)

        if voltage_issue is None and not supply_issues:
            available_voltages = tuple(
                voltage
                for voltage in (
                    data.sistema_alimentacao.tensao_fase_neutro_v,
                    data.sistema_alimentacao.tensao_fase_fase_v,
                )
                if voltage is not None
            )
            if data.tensao_padrao_v not in available_voltages:
                issues.append(
                    _issue(
                        "projeto.tensao_padrao_v",
                        "A tensão padrão deve estar entre as tensões "
                        "disponíveis no sistema de alimentação.",
                    )
                )

    temperature_issue = _temperature_issue(
        data.criterios_condutor.temperatura_ambiente_c,
        field="condutor.temperatura_ambiente_c",
    )
    if temperature_issue is not None:
        issues.append(temperature_issue)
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


def _environment_collection_limit_issues(
    environments: Sequence[StreamlitEnvironmentInput],
) -> tuple[StreamlitValidationIssue, ...]:
    """Return operational issues for collection sizes held in session state."""

    issues: list[StreamlitValidationIssue] = []
    if len(environments) > MAX_JSON_ENVIRONMENTS:
        issues.append(
            _issue(
                "projeto.ambientes",
                f"O projeto permite no maximo {MAX_JSON_ENVIRONMENTS} ambientes.",
            )
        )

    total_loads = 0
    for index, environment in enumerate(environments):
        load_count = len(environment.cargas)
        total_loads += load_count
        if load_count > MAX_JSON_LOADS_PER_ENVIRONMENT:
            issues.append(
                _issue(
                    f"ambientes[{index}].cargas",
                    "Um ambiente permite no maximo "
                    f"{MAX_JSON_LOADS_PER_ENVIRONMENT} cargas especificas/TUEs.",
                )
            )

    if total_loads > MAX_JSON_TOTAL_LOADS:
        issues.append(
            _issue(
                "projeto.cargas",
                "O projeto permite no maximo "
                f"{MAX_JSON_TOTAL_LOADS} cargas especificas/TUEs.",
            )
        )
    return tuple(issues)


def _ensure_environment_collection_limits(
    environments: Sequence[StreamlitEnvironmentInput],
) -> None:
    issues = _environment_collection_limit_issues(environments)
    if issues:
        raise StreamlitInputValidationError(issues)


def validate_streamlit_supply_system_input(
    data: StreamlitSupplySystemInput,
    *,
    field_prefix: str = "projeto.sistema_alimentacao",
) -> tuple[StreamlitValidationIssue, ...]:
    """Return structural validation issues for supply-system input."""

    issues: list[StreamlitValidationIssue] = []
    phases = data.fases_disponiveis

    if not isinstance(phases, tuple) or not 1 <= len(phases) <= 3:
        issues.append(
            _issue(
                f"{field_prefix}.fases_disponiveis",
                "Informe entre uma e três fases disponíveis.",
            )
        )
    elif any(not isinstance(phase, FaseAlimentacao) for phase in phases):
        issues.append(
            _issue(
                f"{field_prefix}.fases_disponiveis",
                "Use somente identificadores de fase reconhecidos.",
            )
        )
    elif len(set(phases)) != len(phases):
        issues.append(
            _issue(
                f"{field_prefix}.fases_disponiveis",
                "Não repita fases disponíveis.",
            )
        )

    if not isinstance(data.neutro_disponivel, bool):
        issues.append(
            _issue(
                f"{field_prefix}.neutro_disponivel",
                "Informe a disponibilidade de neutro.",
            )
        )

    if not isinstance(data.origem_dados, OrigemDadosAlimentacao):
        issues.append(
            _issue(
                f"{field_prefix}.origem_dados",
                "Informe uma origem de dados reconhecida.",
            )
        )

    for field_name, value, message in (
        (
            "tensao_fase_neutro_v",
            data.tensao_fase_neutro_v,
            "Informe tensão fase-neutro maior que zero.",
        ),
        (
            "tensao_fase_fase_v",
            data.tensao_fase_fase_v,
            "Informe tensão fase-fase maior que zero.",
        ),
    ):
        if value is None:
            continue
        issue = _positive_decimal_issue(
            value,
            field=f"{field_prefix}.{field_name}",
            positive_message=message,
        )
        if issue is not None:
            issues.append(issue)

    if data.neutro_disponivel is True and data.tensao_fase_neutro_v is None:
        issues.append(
            _issue(
                f"{field_prefix}.tensao_fase_neutro_v",
                "Informe a tensão fase-neutro quando houver neutro.",
            )
        )
    elif data.neutro_disponivel is False and data.tensao_fase_neutro_v is not None:
        issues.append(
            _issue(
                f"{field_prefix}.tensao_fase_neutro_v",
                "Não informe tensão fase-neutro sem neutro disponível.",
            )
        )

    if isinstance(phases, tuple) and len(phases) == 1:
        if data.neutro_disponivel is False:
            issues.append(
                _issue(
                    f"{field_prefix}.neutro_disponivel",
                    "Alimentação com uma fase precisa disponibilizar neutro.",
                )
            )
        if data.tensao_fase_fase_v is not None:
            issues.append(
                _issue(
                    f"{field_prefix}.tensao_fase_fase_v",
                    "Tensão fase-fase exige ao menos duas fases.",
                )
            )
    elif isinstance(phases, tuple) and len(phases) in {2, 3}:
        if data.tensao_fase_fase_v is None:
            issues.append(
                _issue(
                    f"{field_prefix}.tensao_fase_fase_v",
                    "Informe a tensão fase-fase para duas ou três fases.",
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
    area_issue = _positive_decimal_issue(
        data.area_m2,
        field=f"{field_prefix}.area_m2",
        positive_message="Informe área maior que zero.",
    )
    if area_issue is not None:
        issues.append(area_issue)
    perimeter_issue = _positive_decimal_issue(
        data.perimetro_m,
        field=f"{field_prefix}.perimetro_m",
        positive_message="Informe perímetro maior que zero para previsão de TUG.",
    )
    if perimeter_issue is not None:
        issues.append(perimeter_issue)

    if data.quantidade_pontos_tug_prevista is not None:
        try:
            validate_load_quantity(data.quantidade_pontos_tug_prevista)
        except LoadQuantitySafetyError:
            issues.append(
                _issue(
                    f"{field_prefix}.quantidade_pontos_tug_prevista",
                    "Informe total de pontos TUG como inteiro positivo "
                    "dentro do limite operacional.",
                )
            )
    if data.justificativa_analogia is not None and (
        not isinstance(data.justificativa_analogia, str)
        or len(data.justificativa_analogia) > 500
    ):
        issues.append(
            _issue(
                f"{field_prefix}.justificativa_analogia",
                "A justificativa de analogia deve ser texto com ate 500 caracteres.",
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
    power_issue = _positive_decimal_issue(
        data.potencia_va,
        field=f"{field_prefix}.potencia_va",
        positive_message="Informe potência maior que zero.",
    )
    if power_issue is not None:
        issues.append(power_issue)
    try:
        validate_load_quantity(data.quantidade)
    except LoadQuantitySafetyError as exc:
        message = (
            f"Informe quantidade entre 1 e {MAX_LOAD_QUANTITY}."
            if exc.reason == LoadQuantitySafetyReason.ABOVE_MAXIMUM
            else "Informe quantidade maior que zero."
        )
        issues.append(_issue(f"{field_prefix}.quantidade", message))
    if data.tensao_v is not None:
        load_voltage_issue = _positive_decimal_issue(
            data.tensao_v,
            field=f"{field_prefix}.tensao_v",
            positive_message=(
                "Informe tensão da carga maior que zero ou deixe sem valor."
            ),
        )
        if load_voltage_issue is not None:
            issues.append(load_voltage_issue)
    return tuple(issues)


def format_streamlit_label(item: StrEnum) -> str:
    """Return a readable label for enum values displayed in the interface."""

    return format_friendly_label(item)


def format_streamlit_issue(issue: StreamlitValidationIssue) -> str:
    """Return a readable validation message for the Streamlit interface."""

    field_label = _ISSUE_FIELD_LABELS.get(
        _normalize_issue_field(issue.campo),
        "Campo",
    )
    return f"{field_label}: {issue.mensagem}"


def format_streamlit_reason(reason: str) -> str:
    """Return a readable label for technical reason identifiers."""

    return format_reason_label(reason)


def format_streamlit_power_va(quantity: object) -> str:
    """Format apparent power for Streamlit tables."""

    return format_power_va(quantity)


def format_streamlit_voltage_v(quantity: object) -> str:
    """Format voltage for Streamlit tables."""

    return format_voltage_v(quantity)


def format_streamlit_current_a(quantity: object) -> str:
    """Format current for Streamlit tables."""

    return format_current_a(quantity)


def format_streamlit_area_m2(quantity: object) -> str:
    """Format area for Streamlit tables."""

    return format_area_m2(quantity)


def format_streamlit_length_m(quantity: object) -> str:
    """Format length for Streamlit tables."""

    return format_length_m(quantity)


def summarize_streamlit_loads(loads: Sequence[StreamlitLoadInput]) -> str:
    """Summarize declared specific loads for one environment."""

    if not loads:
        return "Nenhuma"

    count = len(loads)
    count_label = "1 carga específica" if count == 1 else f"{count} cargas específicas"
    names = ", ".join(load.nome for load in loads[:3])
    if count > 3:
        names = f"{names}, ..."
    return f"{count_label}: {names}"


def build_streamlit_input_signature(
    data: StreamlitProjectInput,
) -> StreamlitProjectInputSignature:
    """Build a deterministic signature for the current presentation input.

    The signature preserves the order currently used by the interface for
    environments and loads. It contains only user input and traceability
    criteria used by the flow. Declared lengths are stored for later use and
    do not affect this flow. Upstream declarations are included to invalidate
    displayed results when saved inputs change. The signature does not include reports, JSON
    state, toasts, timestamps or transient edit state.
    """

    criteria = data.criterios_condutor
    return StreamlitProjectInputSignature(
        nome=data.nome,
        is_valid=not validate_streamlit_project_input(data),
        quedas_montante_digest=upstream_inputs_signature(data.quedas_montante),
        tensao_padrao_v=_decimal_signature(data.tensao_padrao_v),
        sistema_alimentacao=(
            _build_supply_system_signature(data.sistema_alimentacao)
            if data.sistema_alimentacao is not None
            else None
        ),
        criterios_condutor=StreamlitConductorCriteriaInputSignature(
            material=criteria.material.value,
            tipo_isolacao=criteria.tipo_isolacao.value,
            metodo_instalacao=criteria.metodo_instalacao.value,
            numero_condutores_carregados=criteria.numero_condutores_carregados.value,
            tipo_instalacao=criteria.tipo_instalacao.value,
            temperatura_ambiente_c=_decimal_signature(criteria.temperatura_ambiente_c),
        ),
        ambientes=tuple(
            StreamlitEnvironmentInputSignature(
                nome=environment.nome,
                tipo=environment.tipo.value,
                area_m2=_decimal_signature(environment.area_m2),
                perimetro_m=_decimal_signature(environment.perimetro_m),
                quantidade_pontos_tug_prevista=environment.quantidade_pontos_tug_prevista,
                justificativa_analogia=(
                    environment.justificativa_analogia.strip() or None
                    if environment.justificativa_analogia is not None
                    else None
                ),
                cargas=tuple(
                    StreamlitLoadInputSignature(
                        nome=load.nome,
                        tipo=load.tipo.value,
                        potencia_va=_decimal_signature(load.potencia_va),
                        quantidade=load.quantidade,
                        tensao_v=(
                            _decimal_signature(load.tensao_v)
                            if load.tensao_v is not None
                            else None
                        ),
                    )
                    for load in environment.cargas
                ),
            )
            for environment in data.ambientes
        ),
    )


def _build_supply_system_signature(
    data: StreamlitSupplySystemInput,
) -> StreamlitSupplySystemInputSignature:
    phase_values = tuple(
        sorted(
            (
                phase.value
                if isinstance(phase, FaseAlimentacao)
                else f"invalid:{type(phase).__name__}:{phase!r}"
            )
            for phase in data.fases_disponiveis
        )
    )
    origin_value = (
        data.origem_dados.value
        if isinstance(data.origem_dados, OrigemDadosAlimentacao)
        else f"invalid:{type(data.origem_dados).__name__}:{data.origem_dados!r}"
    )
    return StreamlitSupplySystemInputSignature(
        fases_disponiveis=phase_values,
        neutro_disponivel=data.neutro_disponivel,
        tensao_fase_neutro_v=(
            _decimal_signature(data.tensao_fase_neutro_v)
            if data.tensao_fase_neutro_v is not None
            else None
        ),
        tensao_fase_fase_v=(
            _decimal_signature(data.tensao_fase_fase_v)
            if data.tensao_fase_fase_v is not None
            else None
        ),
        origem_dados=origin_value,
    )


def count_streamlit_specific_loads(
    environments: Sequence[StreamlitEnvironmentInput],
) -> int:
    """Count specific loads/TUEs from the real environment list."""

    return sum(len(environment.cargas) for environment in environments)


def determine_streamlit_result_state(
    *,
    result: StreamlitFlowResult | None,
    current_signature: StreamlitProjectInputSignature,
    generated_signature: StreamlitProjectInputSignature | None,
) -> StreamlitResultState:
    """Determine whether displayed results are missing, current or stale."""

    if result is None or generated_signature is None:
        return StreamlitResultState.NAO_GERADOS
    if not current_signature.is_valid:
        return StreamlitResultState.DESATUALIZADOS
    if current_signature == generated_signature:
        return StreamlitResultState.ATUALIZADOS
    return StreamlitResultState.DESATUALIZADOS


def can_display_streamlit_outputs(state: StreamlitResultState) -> bool:
    """Return whether derived outputs can be shown as current."""

    return state == StreamlitResultState.ATUALIZADOS


def recommend_streamlit_next_step(
    *,
    quantidade_ambientes: int,
    estado_resultados: StreamlitResultState,
) -> str:
    """Return a short next-step recommendation for the project summary."""

    if quantidade_ambientes == 0:
        return "Comece cadastrando o primeiro ambiente."
    if estado_resultados == StreamlitResultState.NAO_GERADOS:
        return "Revise os ambientes e cargas e gere os resultados."
    if estado_resultados == StreamlitResultState.ATUALIZADOS:
        return "Os resultados correspondem aos dados atuais do projeto."
    return "Os dados foram alterados. Gere os resultados novamente."


def build_streamlit_project_summary(
    *,
    data: StreamlitProjectInput,
    result: StreamlitFlowResult | None,
    generated_signature: StreamlitProjectInputSignature | None,
) -> StreamlitProjectSummary:
    """Build the compact project summary from current input and result state."""

    current_signature = build_streamlit_input_signature(data)
    result_state = determine_streamlit_result_state(
        result=result,
        current_signature=current_signature,
        generated_signature=generated_signature,
    )
    environment_count = len(data.ambientes)
    return StreamlitProjectSummary(
        quantidade_ambientes=environment_count,
        quantidade_cargas_especificas=count_streamlit_specific_loads(data.ambientes),
        estado_resultados=result_state,
        proximo_passo=recommend_streamlit_next_step(
            quantidade_ambientes=environment_count,
            estado_resultados=result_state,
        ),
    )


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
    revisao, governance_gate = _build_streamlit_review(projeto, pacote)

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
        revisao=revisao,
        governance_gate=governance_gate,
        memorial_markdown=renderizar_memorial_markdown(memorial),
        lista_materiais_markdown=renderizar_lista_materiais_markdown(
            lista_materiais,
        ),
        relatorio_consolidado_markdown=renderizar_pacote_relatorios_markdown(pacote),
    )


def calculate_streamlit_connection_plan_currents(
    result: StreamlitFlowResult,
    plan: PlanoLigacoesCircuitos,
) -> ResidentialConnectionPlanCurrentReproducibleResult:
    """Calculate reproducible currents for the explicit plan shown by Streamlit.

    The historical `correntes_circuitos` stored in `StreamlitFlowResult`
    remains untouched. This helper builds the same residential project
    fingerprint used by the Streamlit flow and delegates all electrical
    calculation and reproducibility rules to the engineering layer.
    """

    fingerprint = create_residential_project_fingerprint(
        result.projeto,
        project_schema_version=_PROJECT_SCHEMA_VERSION,
    )
    return calcular_correntes_plano_ligacoes_reproduziveis(
        result.divisao_circuitos,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )


def calculate_streamlit_manual_phase_balance(
    result: StreamlitFlowResult,
    plan: PlanoLigacoesCircuitos,
) -> ResidentialPhaseMetricsReproducibleResult:
    """Calculate reproducible descriptive phase metrics for the manual plan."""

    if not isinstance(result, StreamlitFlowResult):
        raise TypeError("result deve ser StreamlitFlowResult.")
    if not isinstance(plan, PlanoLigacoesCircuitos):
        raise TypeError("plan deve ser PlanoLigacoesCircuitos.")

    fingerprint = create_residential_project_fingerprint(
        result.projeto,
        project_schema_version=_PROJECT_SCHEMA_VERSION,
    )
    return calcular_metricas_desequilibrio_fases_reproduziveis(
        result.divisao_circuitos,
        plano=plan,
        calculation_fingerprint=fingerprint,
    )


def build_streamlit_post_24c_technical_state(
    result: StreamlitFlowResult,
    *,
    plano: PlanoLigacoesCircuitos | None,
    resultado_correntes: (
        ResidentialConnectionPlanCurrentReproducibleResult | None
    ) = None,
) -> ResidentialPost24CTechnicalState:
    """Adapt current Streamlit results into the post-24C technical read model."""

    if not isinstance(result, StreamlitFlowResult):
        raise TypeError("result deve ser StreamlitFlowResult.")
    fingerprint = create_residential_project_fingerprint(
        result.projeto,
        project_schema_version=_PROJECT_SCHEMA_VERSION,
    )
    return construir_estado_tecnico_residencial_pos_24c(
        result.divisao_circuitos,
        calculation_fingerprint=fingerprint,
        plano=plano,
        resultado_correntes=resultado_correntes,
    )


def _build_streamlit_review(
    projeto: Projeto,
    pacote: InitialReportPackage,
) -> tuple[StreamlitReviewView, StreamlitGovernanceGateView]:
    fingerprint = create_residential_project_fingerprint(
        projeto,
        project_schema_version=_PROJECT_SCHEMA_VERSION,
    )
    review = RevisarProjetoResidencial().executar(
        pacote=pacote,
        fingerprint=fingerprint,
        ruleset=RESIDENTIAL_RULESET_MANIFEST,
        fontes=(
            NormativeSourceReference(
                identificacao=PRIMARY_NORMATIVE_SOURCE_ID,
                titulo="ABNT NBR 5410",
                edicao="2004, versão corrigida 2008",
                referencia_controlada="metadados internos controlados do MVP",
                status=NormativeSourceStatus.ADOTADA,
            ),
        ),
    )
    gate = avaliar_gate_governanca_residencial(review)
    return (
        build_streamlit_review_view(review),
        build_streamlit_governance_gate_view(gate),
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


def _get_environment(
    environments: Sequence[StreamlitEnvironmentInput],
    index: int,
) -> StreamlitEnvironmentInput:
    _ensure_valid_index(
        index,
        len(environments),
        field="ambiente.indice",
        message="Selecione um ambiente válido.",
    )
    return environments[index]


def _copy_environment_with_loads(
    environment: StreamlitEnvironmentInput,
    loads: tuple[StreamlitLoadInput, ...],
) -> StreamlitEnvironmentInput:
    return StreamlitEnvironmentInput(
        nome=environment.nome,
        tipo=environment.tipo,
        area_m2=environment.area_m2,
        perimetro_m=environment.perimetro_m,
        cargas=loads,
        quantidade_pontos_tug_prevista=environment.quantidade_pontos_tug_prevista,
        justificativa_analogia=environment.justificativa_analogia,
    )


def _ensure_valid_index(
    index: int,
    length: int,
    *,
    field: str,
    message: str,
) -> None:
    if not isinstance(index, int) or index < 0 or index >= length:
        raise StreamlitInputValidationError((_issue(field, message),))


def _has_text(value: str) -> bool:
    return bool(value.strip())


def _positive_decimal_issue(
    value: object,
    *,
    field: str,
    positive_message: str,
) -> StreamlitValidationIssue | None:
    try:
        validate_positive_safe_decimal(value)
    except DecimalSafetyError as exc:
        if exc.reason == DecimalSafetyReason.INVALID_NUMBER:
            message = "Informe um número válido."
        elif exc.reason == DecimalSafetyReason.NON_FINITE:
            message = "Informe um número finito."
        elif exc.reason == DecimalSafetyReason.UNSAFE_COMPUTATIONAL_RANGE:
            message = "Informe um valor dentro da faixa computacional segura."
        else:
            message = positive_message
        return _issue(field, message)
    return None


def _temperature_issue(
    value: object,
    *,
    field: str,
) -> StreamlitValidationIssue | None:
    try:
        validate_safe_decimal_range(
            value,
            minimum=MIN_AMBIENT_TEMPERATURE_C,
            maximum=MAX_AMBIENT_TEMPERATURE_C,
        )
    except DecimalSafetyError as exc:
        if exc.reason == DecimalSafetyReason.INVALID_NUMBER:
            message = "Informe uma temperatura numérica."
        elif exc.reason == DecimalSafetyReason.NON_FINITE:
            message = "Informe uma temperatura finita."
        elif exc.reason == DecimalSafetyReason.UNSAFE_COMPUTATIONAL_RANGE:
            message = "Informe uma temperatura na faixa computacional segura."
        else:
            message = (
                "Informe temperatura entre "
                f"{MIN_AMBIENT_TEMPERATURE_C:f} e "
                f"{MAX_AMBIENT_TEMPERATURE_C:f} graus Celsius."
            )
        return _issue(field, message)
    return None


def _decimal_signature(value: Decimal) -> str:
    try:
        decimal_value = coerce_safe_decimal(value)
    except DecimalSafetyError:
        return _unsafe_decimal_signature(value)
    return safe_decimal_to_fixed_string(decimal_value.normalize())


def _unsafe_decimal_signature(value: Decimal) -> str:
    """Return a bounded digest marker without fixed-format expansion."""

    decimal_tuple = value.as_tuple()
    digest = sha256()
    digest.update(b"decimal-signature-v1\0")
    digest.update(b"1" if decimal_tuple.sign else b"0")
    digest.update(b"\0")
    digest.update(str(decimal_tuple.exponent).encode("ascii"))
    digest.update(b"\0")
    chunk_size = 4096
    for start in range(0, len(decimal_tuple.digits), chunk_size):
        digest.update(bytes(decimal_tuple.digits[start : start + chunk_size]))
    return f"unsafe:sha256:{digest.hexdigest()}"


def _normalize_issue_field(campo: str) -> str:
    if not campo.startswith("ambientes["):
        return campo

    if "]." not in campo:
        return "projeto.ambientes"

    tail = campo.split("].", maxsplit=1)[1]
    if tail.startswith("cargas[") and "]." in tail:
        return f"carga.{tail.split('].', maxsplit=1)[1]}"
    return f"ambiente.{tail}"
