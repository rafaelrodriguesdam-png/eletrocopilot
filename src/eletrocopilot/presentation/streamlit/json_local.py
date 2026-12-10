"""Local JSON import/export contract for the Streamlit MVP."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from decimal import Decimal
from typing import Annotated, Literal, NoReturn, Self, cast

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)
from pydantic import ValidationError as PydanticValidationError
from pydantic_core import ErrorDetails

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
from eletrocopilot.engineering.circuits import PlanoLigacoesCircuitos
from eletrocopilot.presentation.streamlit import project_limits as _project_limits
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitCircuitLengthInput,
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitInputValidationError,
    StreamlitLoadInput,
    StreamlitProjectInput,
    StreamlitSupplySystemInput,
    StreamlitValidationIssue,
    ensure_valid_streamlit_project_input,
)
from eletrocopilot.presentation.streamlit.json_compatibility import (
    CURRENT_PROJECT_JSON_SCHEMA_VERSION,
    JsonCompatibilityError,
    JsonCompatibilityReason,
    JsonDocument,
    detect_project_json_schema_version,
    migrate_project_json_document,
)
from eletrocopilot.presentation.streamlit.json_connections import (
    CircuitConnectionPlanJsonError,
    JsonCircuitConnectionPlanModel,
    JsonCircuitIdentifier,
    JsonSha256,
    build_circuit_connection_plan_json_data,
    parse_circuit_connection_plan_json_data,
)
from eletrocopilot.presentation.streamlit.json_upstream_voltage_drop import (
    JsonUpstreamVoltageDropModel,
)
from eletrocopilot.presentation.streamlit.json_voltage_drop import (
    JsonVoltageDropParametersModel,
    build_voltage_drop_parameters_json_data,
)
from eletrocopilot.presentation.streamlit.upstream_inputs import (
    build_upstream_input_data,
)

STREAMLIT_PROJECT_JSON_SCHEMA_VERSION = CURRENT_PROJECT_JSON_SCHEMA_VERSION
STREAMLIT_PROJECT_JSON_FILE_NAME = "eletrocopilot-projeto.json"
STREAMLIT_PROJECT_JSON_MIME_TYPE = "application/json"
MAX_JSON_UPLOAD_BYTES = 1_048_576
MAX_JSON_ENVIRONMENTS = _project_limits.MAX_JSON_ENVIRONMENTS
MAX_JSON_LOADS_PER_ENVIRONMENT = _project_limits.MAX_JSON_LOADS_PER_ENVIRONMENT
MAX_JSON_TOTAL_LOADS = _project_limits.MAX_JSON_TOTAL_LOADS
MAX_JSON_TEXT_LENGTH = 120
MAX_JSON_NESTING_DEPTH = 20
MAX_JSON_REPORTED_ISSUES = 20

_JSON_MODEL_CONFIG = ConfigDict(extra="forbid", frozen=True)


class _DuplicateJsonKeyError(ValueError):
    """Raised when an object in an imported JSON document repeats a key."""


def _reject_duplicate_json_keys(
    pairs: list[tuple[str, object]],
) -> dict[str, object]:
    """Build one JSON object while rejecting ambiguous repeated keys."""

    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateJsonKeyError(key)
        result[key] = value
    return result


def _parse_decimal_value(value: object) -> Decimal:
    try:
        return coerce_safe_decimal(value)
    except DecimalSafetyError as exc:
        if exc.reason == DecimalSafetyReason.INVALID_NUMBER:
            message = "Informe numero valido no arquivo JSON."
        elif exc.reason == DecimalSafetyReason.NON_FINITE:
            message = "Informe numero finito no arquivo JSON."
        else:
            message = "Informe numero dentro da faixa computacional segura."
        raise ValueError(message) from exc


def _validate_positive_decimal(value: Decimal) -> Decimal:
    try:
        return validate_positive_safe_decimal(value)
    except DecimalSafetyError as exc:
        raise ValueError("Informe numero maior que zero no arquivo JSON.") from exc


def _validate_temperature_decimal(value: Decimal) -> Decimal:
    try:
        return validate_safe_decimal_range(
            value,
            minimum=MIN_AMBIENT_TEMPERATURE_C,
            maximum=MAX_AMBIENT_TEMPERATURE_C,
        )
    except DecimalSafetyError as exc:
        message = (
            "Informe temperatura entre "
            f"{MIN_AMBIENT_TEMPERATURE_C:f} e "
            f"{MAX_AMBIENT_TEMPERATURE_C:f} graus Celsius no arquivo JSON."
        )
        raise ValueError(message) from exc


def _parse_int_value(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("Informe numero inteiro valido no arquivo JSON.")
    return value


def _validate_load_quantity(value: int) -> int:
    try:
        return validate_load_quantity(value)
    except LoadQuantitySafetyError as exc:
        if exc.reason == LoadQuantitySafetyReason.ABOVE_MAXIMUM:
            message = (
                "Informe quantidade de no maximo "
                f"{MAX_LOAD_QUANTITY} no arquivo JSON."
            )
        else:
            message = "Informe quantidade maior que zero no arquivo JSON."
        raise ValueError(message) from exc


def _validate_required_text(value: str) -> str:
    if not value.strip():
        raise ValueError("Informe texto obrigatorio no arquivo JSON.")
    return value


JsonPositiveDecimal = Annotated[
    Decimal,
    BeforeValidator(_parse_decimal_value),
    AfterValidator(_validate_positive_decimal),
]
JsonTemperatureDecimal = Annotated[
    Decimal,
    BeforeValidator(_parse_decimal_value),
    AfterValidator(_validate_temperature_decimal),
]
JsonPositiveInt = Annotated[
    int,
    BeforeValidator(_parse_int_value),
    AfterValidator(_validate_load_quantity),
]
JsonRequiredText = Annotated[
    str,
    StringConstraints(max_length=MAX_JSON_TEXT_LENGTH),
    AfterValidator(_validate_required_text),
]


class JsonCargaModel(BaseModel):
    """Pydantic contract for one specific load in the local JSON file."""

    model_config = _JSON_MODEL_CONFIG

    nome: JsonRequiredText
    tipo: TipoCarga
    potencia_va: JsonPositiveDecimal
    quantidade: JsonPositiveInt
    tensao_v: JsonPositiveDecimal | None = None

    def to_streamlit_input(self) -> StreamlitLoadInput:
        """Convert validated JSON load input to the internal Streamlit input."""

        return StreamlitLoadInput(
            nome=self.nome,
            tipo=self.tipo,
            potencia_va=self.potencia_va,
            quantidade=self.quantidade,
            tensao_v=self.tensao_v,
        )


class JsonAmbienteModel(BaseModel):
    """Pydantic contract for one environment in the local JSON file."""

    model_config = _JSON_MODEL_CONFIG

    nome: JsonRequiredText
    tipo: TipoAmbiente
    area_m2: JsonPositiveDecimal
    perimetro_m: JsonPositiveDecimal
    cargas: Annotated[
        list[JsonCargaModel],
        Field(max_length=MAX_JSON_LOADS_PER_ENVIRONMENT),
    ]

    def to_streamlit_input(self) -> StreamlitEnvironmentInput:
        """Convert validated JSON environment input to Streamlit input."""

        return StreamlitEnvironmentInput(
            nome=self.nome,
            tipo=self.tipo,
            area_m2=self.area_m2,
            perimetro_m=self.perimetro_m,
            cargas=tuple(load.to_streamlit_input() for load in self.cargas),
        )


class JsonAmbienteModelV14(JsonAmbienteModel):
    """Physical point totals and analogy evidence added only in JSON 1.4."""

    quantidade_pontos_tug_prevista: JsonPositiveInt | None = None
    justificativa_analogia: (
        Annotated[
            str, StringConstraints(strict=True, strip_whitespace=True, max_length=500)
        ]
        | None
    ) = None

    def to_streamlit_input(self) -> StreamlitEnvironmentInput:
        return StreamlitEnvironmentInput(
            nome=self.nome,
            tipo=self.tipo,
            area_m2=self.area_m2,
            perimetro_m=self.perimetro_m,
            cargas=tuple(load.to_streamlit_input() for load in self.cargas),
            quantidade_pontos_tug_prevista=self.quantidade_pontos_tug_prevista,
            justificativa_analogia=self.justificativa_analogia or None,
        )


class JsonConductorCriteriaModel(BaseModel):
    """Pydantic contract for conductor criteria stored only for traceability."""

    model_config = _JSON_MODEL_CONFIG

    material: MaterialCondutor
    tipo_isolacao: TipoIsolacao
    metodo_instalacao: MetodoInstalacao
    numero_condutores_carregados: NumeroCondutoresCarregados
    tipo_instalacao: TipoInstalacao
    temperatura_ambiente_c: JsonTemperatureDecimal

    def to_streamlit_input(self) -> StreamlitConductorCriteriaInput:
        """Convert validated JSON conductor criteria to Streamlit input."""

        return StreamlitConductorCriteriaInput(
            material=self.material,
            tipo_isolacao=self.tipo_isolacao,
            metodo_instalacao=self.metodo_instalacao,
            numero_condutores_carregados=self.numero_condutores_carregados,
            tipo_instalacao=self.tipo_instalacao,
            temperatura_ambiente_c=self.temperatura_ambiente_c,
        )


class JsonProjectModel(BaseModel):
    """Pydantic contract for project input stored in the local JSON file."""

    model_config = _JSON_MODEL_CONFIG

    nome: JsonRequiredText
    tensao_padrao_v: JsonPositiveDecimal
    criterios_condutor: JsonConductorCriteriaModel
    ambientes: Annotated[
        list[JsonAmbienteModel],
        Field(max_length=MAX_JSON_ENVIRONMENTS),
    ]

    @model_validator(mode="after")
    def validate_total_specific_loads(self) -> Self:
        """Limit persisted specific loads to protect beta import processing."""

        total_loads = sum(len(environment.cargas) for environment in self.ambientes)
        if total_loads > MAX_JSON_TOTAL_LOADS:
            raise ValueError(
                "O projeto excede o limite de "
                f"{MAX_JSON_TOTAL_LOADS} cargas especificas/TUEs permitido "
                "para esta beta."
            )
        return self

    def to_streamlit_input(self) -> StreamlitProjectInput:
        """Convert validated JSON project input to Streamlit input."""

        return StreamlitProjectInput(
            nome=self.nome,
            tensao_padrao_v=self.tensao_padrao_v,
            criterios_condutor=self.criterios_condutor.to_streamlit_input(),
            ambientes=tuple(
                environment.to_streamlit_input() for environment in self.ambientes
            ),
        )


class JsonProjectFileModel(BaseModel):
    """Pydantic contract for the versioned local JSON project file."""

    model_config = _JSON_MODEL_CONFIG

    schema_version: Literal["1.0"]
    project: JsonProjectModel

    def to_streamlit_input(self) -> StreamlitProjectInput:
        """Convert validated JSON file input to Streamlit input."""

        return self.project.to_streamlit_input()


class JsonSupplySystemModel(BaseModel):
    """Pydantic contract for supply-system input introduced by JSON 1.1."""

    model_config = _JSON_MODEL_CONFIG

    fases_disponiveis: Annotated[
        tuple[FaseAlimentacao, ...],
        Field(min_length=1, max_length=3),
    ]
    neutro_disponivel: bool
    tensao_fase_neutro_v: JsonPositiveDecimal | None = None
    tensao_fase_fase_v: JsonPositiveDecimal | None = None
    origem_dados: OrigemDadosAlimentacao

    @model_validator(mode="after")
    def validate_supply_coherence(self) -> Self:
        """Protect the structural invariants used by the internal input."""

        phases = self.fases_disponiveis
        if len(set(phases)) != len(phases):
            raise ValueError("fases_disponiveis nao pode conter fases duplicadas.")

        phase_count = len(phases)
        if self.neutro_disponivel:
            if self.tensao_fase_neutro_v is None:
                raise ValueError(
                    "tensao fase-neutro deve ser informada quando o neutro "
                    "estiver disponivel."
                )
        elif self.tensao_fase_neutro_v is not None:
            raise ValueError(
                "tensao fase-neutro nao pode ser informada sem neutro disponivel."
            )

        if phase_count == 1:
            if not self.neutro_disponivel:
                raise ValueError(
                    "alimentacao com uma fase precisa disponibilizar neutro."
                )
            if self.tensao_fase_fase_v is not None:
                raise ValueError(
                    "tensao fase-fase exige ao menos duas fases disponiveis."
                )
        elif self.tensao_fase_fase_v is None:
            raise ValueError(
                "tensao fase-fase deve ser informada quando houver duas ou "
                "tres fases disponiveis."
            )

        return self

    def to_streamlit_input(self) -> StreamlitSupplySystemInput:
        """Convert validated JSON supply data to the internal Streamlit input."""

        return StreamlitSupplySystemInput(
            fases_disponiveis=tuple(
                sorted(self.fases_disponiveis, key=lambda phase: phase.value)
            ),
            neutro_disponivel=self.neutro_disponivel,
            tensao_fase_neutro_v=self.tensao_fase_neutro_v,
            tensao_fase_fase_v=self.tensao_fase_fase_v,
            origem_dados=self.origem_dados,
        )


class JsonProjectModelV11(JsonProjectModel):
    """Pydantic project contract for local JSON version 1.1."""

    sistema_alimentacao: JsonSupplySystemModel | None = None

    def to_streamlit_input(self) -> StreamlitProjectInput:
        """Convert JSON 1.1 project input to the internal Streamlit input."""

        base = super().to_streamlit_input()
        return StreamlitProjectInput(
            nome=base.nome,
            tensao_padrao_v=base.tensao_padrao_v,
            ambientes=base.ambientes,
            sistema_alimentacao=(
                self.sistema_alimentacao.to_streamlit_input()
                if self.sistema_alimentacao is not None
                else None
            ),
            criterios_condutor=base.criterios_condutor,
        )


class JsonProjectFileModelV11(BaseModel):
    """Pydantic contract for historical local JSON project file 1.1."""

    model_config = _JSON_MODEL_CONFIG

    schema_version: Literal["1.1"]
    project: JsonProjectModelV11

    def to_streamlit_input(self) -> StreamlitProjectInput:
        """Convert validated JSON 1.1 file input to Streamlit input."""

        return self.project.to_streamlit_input()


class _JsonProjectFileModelV12Plus(BaseModel):
    """Shared Pydantic contract fields for JSON project files 1.2 and 1.3."""

    model_config = _JSON_MODEL_CONFIG

    schema_version: Literal["1.2", "1.3", "1.4", "1.5", "1.6", "1.7"]
    project: JsonProjectModelV11
    plano_ligacoes_circuitos: JsonCircuitConnectionPlanModel | None = None

    @field_validator("plano_ligacoes_circuitos", mode="before")
    @classmethod
    def reject_explicit_null_connection_plan(
        cls,
        value: object,
    ) -> object:
        """Require omission, rather than null, when no plan is persisted."""

        if value is None:
            raise ValueError("Omita plano_ligacoes_circuitos quando nao houver plano.")
        return value

    def to_streamlit_input(self) -> StreamlitProjectInput:
        """Convert validated JSON 1.2 or 1.3 project data to input."""

        return self.project.to_streamlit_input()


class JsonProjectModelV14(JsonProjectModelV11):
    """Versioned environment fields, preserving historical schema contracts."""

    ambientes: Annotated[  # type: ignore[assignment]
        list[JsonAmbienteModelV14], Field(max_length=MAX_JSON_ENVIRONMENTS)
    ]


class JsonProjectFileModelV14(_JsonProjectFileModelV12Plus):
    """Historical local project file contract, JSON 1.4."""

    schema_version: Literal["1.4"]
    project: JsonProjectModelV14


class JsonCircuitLengthModel(BaseModel):
    """One circuit length associated with the composition reviewed by the user."""

    model_config = _JSON_MODEL_CONFIG

    identificacao_circuito: JsonCircuitIdentifier
    assinatura_composicao: JsonSha256
    comprimento_m: JsonPositiveDecimal


class _JsonProjectFileModelWithLengths(_JsonProjectFileModelV12Plus):
    """Versioned project file supporting optional circuit lengths."""

    schema_version: Literal["1.5", "1.6", "1.7"]
    project: JsonProjectModelV14
    comprimentos_circuitos: Annotated[
        list[JsonCircuitLengthModel],
        Field(max_length=_project_limits.MAX_CIRCUIT_LENGTHS),
    ] = Field(default_factory=list)

    @field_validator("comprimentos_circuitos")
    @classmethod
    def validate_distinct_circuits(
        cls, lengths: list[JsonCircuitLengthModel]
    ) -> list[JsonCircuitLengthModel]:
        if len({item.identificacao_circuito for item in lengths}) != len(lengths):
            raise ValueError("Informe apenas um comprimento por circuito.")
        return lengths

    def to_streamlit_input(self) -> StreamlitProjectInput:
        return replace(
            self.project.to_streamlit_input(),
            comprimentos_circuitos=tuple(
                StreamlitCircuitLengthInput(
                    item.identificacao_circuito,
                    item.assinatura_composicao,
                    ComprimentoM(item.comprimento_m),
                )
                for item in self.comprimentos_circuitos
            ),
        )


class JsonProjectFileModelV15(_JsonProjectFileModelWithLengths):
    """Historical JSON 1.5 contract, without voltage-drop settings."""

    schema_version: Literal["1.5"]


class _JsonProjectFileModelWithVoltageDrop(_JsonProjectFileModelWithLengths):
    """Shared contract with optional explicit voltage-drop settings."""

    schema_version: Literal["1.6", "1.7"]
    parametros_queda_tensao: Annotated[
        list[JsonVoltageDropParametersModel],
        Field(max_length=_project_limits.MAX_CIRCUIT_LENGTHS),
    ] = Field(default_factory=list)

    @field_validator("parametros_queda_tensao")
    @classmethod
    def validate_distinct_voltage_drop_circuits(
        cls, settings: list[JsonVoltageDropParametersModel]
    ) -> list[JsonVoltageDropParametersModel]:
        if len({item.identificacao_circuito for item in settings}) != len(settings):
            raise ValueError("Informe apenas um conjunto de parametros por circuito.")
        return settings

    def to_streamlit_input(self) -> StreamlitProjectInput:
        return replace(
            super().to_streamlit_input(),
            parametros_queda_tensao=tuple(
                item.to_input() for item in self.parametros_queda_tensao
            ),
        )


class JsonProjectFileModelV16(_JsonProjectFileModelWithVoltageDrop):
    """Historical JSON 1.6 contract."""

    schema_version: Literal["1.6"]


class JsonProjectFileModelV17(_JsonProjectFileModelWithVoltageDrop):
    """Input-only JSON 1.7 contract for external upstream declarations."""

    schema_version: Literal["1.7"]
    quedas_montante: Annotated[
        list[JsonUpstreamVoltageDropModel],
        Field(max_length=_project_limits.MAX_CIRCUIT_LENGTHS),
    ] = Field(default_factory=list)

    @field_validator("quedas_montante")
    @classmethod
    def validate_distinct_upstream_circuits(
        cls, values: list[JsonUpstreamVoltageDropModel]
    ) -> list[JsonUpstreamVoltageDropModel]:
        if len({item.contexto.identificacao_circuito for item in values}) != len(
            values
        ):
            raise ValueError("Informe apenas uma queda a montante por circuito.")
        return values

    def to_streamlit_input(self) -> StreamlitProjectInput:
        return replace(
            super().to_streamlit_input(),
            quedas_montante=tuple(item.to_input() for item in self.quedas_montante),
        )


class JsonProjectFileModelV12(_JsonProjectFileModelV12Plus):
    """Pydantic contract for historical local JSON project file 1.2."""

    schema_version: Literal["1.2"]


class JsonProjectFileModelV13(_JsonProjectFileModelV12Plus):
    """Pydantic contract for current local JSON project file 1.3."""

    schema_version: Literal["1.3"]


type JsonProjectFileContract = (
    JsonProjectFileModel
    | JsonProjectFileModelV11
    | JsonProjectFileModelV12
    | JsonProjectFileModelV13
    | JsonProjectFileModelV14
    | JsonProjectFileModelV15
    | JsonProjectFileModelV16
    | JsonProjectFileModelV17
)


@dataclass(frozen=True, slots=True)
class StreamlitProjectJsonImportResult:
    """Validated project input and optional persisted connection plan."""

    project: StreamlitProjectInput
    plano_ligacoes_circuitos: PlanoLigacoesCircuitos | None


def export_streamlit_project_to_json(
    project: StreamlitProjectInput,
    *,
    plano_ligacoes_circuitos: PlanoLigacoesCircuitos | None = None,
) -> str:
    """Serialize project input and an optional structural connection plan."""

    ensure_valid_streamlit_project_input(project)
    data = build_streamlit_project_json_data(
        project,
        plano_ligacoes_circuitos=plano_ligacoes_circuitos,
    )
    _validate_json_data_with_pydantic(
        data,
        schema_version=STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    )
    payload = json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)
    validate_json_uploaded_file_size(len(payload.encode("utf-8")))
    return payload


def build_streamlit_project_json_data(
    project: StreamlitProjectInput,
    *,
    plano_ligacoes_circuitos: PlanoLigacoesCircuitos | None = None,
) -> dict[str, object]:
    """Build current JSON-compatible project data and optional plan."""

    project_data: dict[str, object] = {
        "nome": project.nome,
        "tensao_padrao_v": _decimal_to_json(project.tensao_padrao_v),
        "criterios_condutor": _conductor_criteria_to_json(project.criterios_condutor),
        "ambientes": [_environment_to_json(item) for item in project.ambientes],
    }
    if project.sistema_alimentacao is not None:
        project_data["sistema_alimentacao"] = _supply_system_to_json(
            project.sistema_alimentacao
        )

    data: dict[str, object] = {
        "schema_version": STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
        "project": project_data,
    }

    if project.quedas_montante:
        data["quedas_montante"] = [
            build_upstream_input_data(item) for item in project.quedas_montante
        ]

    if project.parametros_queda_tensao:
        data["parametros_queda_tensao"] = [
            build_voltage_drop_parameters_json_data(item)
            for item in project.parametros_queda_tensao
        ]

    if project.comprimentos_circuitos:
        data["comprimentos_circuitos"] = [
            {
                "identificacao_circuito": item.identificacao_circuito,
                "assinatura_composicao": item.assinatura_composicao,
                "comprimento_m": _decimal_to_json(item.comprimento_m.valor),
            }
            for item in project.comprimentos_circuitos
        ]

    if plano_ligacoes_circuitos is not None:
        data["plano_ligacoes_circuitos"] = build_circuit_connection_plan_json_data(
            plano_ligacoes_circuitos
        )

    return data


def import_streamlit_project_bundle_from_json(
    payload: str | bytes,
) -> StreamlitProjectJsonImportResult:
    """Parse project input and an optional persisted connection plan."""

    data = _loads_json_payload(payload)
    compatible_data = _prepare_json_data_for_validation(data)
    json_file = _validate_json_data_with_pydantic(
        compatible_data,
        schema_version=STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
    )

    project = json_file.to_streamlit_input()
    ensure_valid_streamlit_project_input(project)

    plan: PlanoLigacoesCircuitos | None = None

    if (
        isinstance(
            json_file,
            (
                JsonProjectFileModelV12,
                JsonProjectFileModelV13,
                JsonProjectFileModelV14,
                JsonProjectFileModelV15,
                JsonProjectFileModelV16,
                JsonProjectFileModelV17,
            ),
        )
        and json_file.plano_ligacoes_circuitos is not None
    ):
        try:
            plan = parse_circuit_connection_plan_json_data(
                json_file.plano_ligacoes_circuitos.model_dump(mode="json")
            )
        except CircuitConnectionPlanJsonError:
            _raise_issue(
                "json.plano_ligacoes_circuitos",
                "Plano de ligacoes persistido invalido.",
            )

    return StreamlitProjectJsonImportResult(
        project=project,
        plano_ligacoes_circuitos=plan,
    )


def import_streamlit_project_from_json(
    payload: str | bytes,
) -> StreamlitProjectInput:
    """Preserve the project-only import API for presentation callers."""

    return import_streamlit_project_bundle_from_json(payload).project


def validate_json_uploaded_file_size(size_bytes: int | None) -> None:
    """Reject oversized uploads before reading the Streamlit UploadedFile body."""

    if size_bytes is None:
        return
    if size_bytes > MAX_JSON_UPLOAD_BYTES:
        _raise_file_size_issue()


def validate_json_payload_size(payload: bytes) -> None:
    """Reject oversized JSON payload bytes before decoding or parsing."""

    if len(payload) > MAX_JSON_UPLOAD_BYTES:
        _raise_file_size_issue()


def calculate_json_depth(value: object) -> int:
    """Calculate object depth after JSON parsing without inspecting string text."""

    max_depth = 0
    stack: list[tuple[object, int]] = [(value, 0)]
    while stack:
        current_value, current_depth = stack.pop()
        if isinstance(current_value, dict):
            next_depth = current_depth + 1
            max_depth = max(max_depth, next_depth)
            stack.extend((item, next_depth) for item in current_value.values())
        elif isinstance(current_value, list):
            next_depth = current_depth + 1
            max_depth = max(max_depth, next_depth)
            stack.extend((item, next_depth) for item in current_value)
    return max_depth


def validate_json_depth(data: object) -> None:
    """Reject JSON structures that exceed the beta nesting depth limit."""

    try:
        depth = calculate_json_depth(data)
    except RecursionError:
        _raise_recursion_issue()

    if depth > MAX_JSON_NESTING_DEPTH:
        _raise_issue(
            "json.arquivo",
            "Estrutura JSON excede o limite de profundidade "
            f"{MAX_JSON_NESTING_DEPTH} permitido para esta beta.",
        )


def _validate_json_data_with_pydantic(
    data: object,
    *,
    schema_version: str,
) -> JsonProjectFileContract:
    try:
        if schema_version == "1.0":
            _reject_v13_environment_types(data)
            return JsonProjectFileModel.model_validate(data)
        if schema_version == "1.1":
            _reject_v13_environment_types(data)
            return JsonProjectFileModelV11.model_validate(data)
        if schema_version == "1.2":
            _reject_v13_environment_types(data)
            return JsonProjectFileModelV12.model_validate(data)
        if schema_version == "1.3":
            return JsonProjectFileModelV13.model_validate(data)
        if schema_version == "1.4":
            return JsonProjectFileModelV14.model_validate(data)
        if schema_version == "1.5":
            return JsonProjectFileModelV15.model_validate(data)
        if schema_version == "1.6":
            return JsonProjectFileModelV16.model_validate(data)
        if schema_version == "1.7":
            return JsonProjectFileModelV17.model_validate(data)
    except PydanticValidationError as exc:
        raise StreamlitInputValidationError(_pydantic_errors_to_issues(exc)) from exc

    _raise_issue("json.schema_version", "Versao do arquivo JSON nao reconhecida.")


def _reject_v13_environment_types(data: object) -> None:
    """Keep newly added environment values out of historical JSON contracts."""

    if not isinstance(data, dict):
        return
    project = data.get("project")
    if not isinstance(project, dict):
        return
    environments = project.get("ambientes")
    if not isinstance(environments, list):
        return
    future_types = {
        TipoAmbiente.COZINHA_AREA_SERVICO.value,
        TipoAmbiente.ANALOGO_COZINHA_SERVICO.value,
    }
    if any(
        isinstance(environment, dict)
        and isinstance(environment.get("tipo"), str)
        and environment.get("tipo") in future_types
        for environment in environments
    ):
        _raise_issue(
            "json.project.ambientes.tipo",
            "Esta classificacao de ambiente exige o contrato JSON 1.3.",
        )


def _prepare_json_data_for_validation(data: object) -> JsonDocument:
    """Validate the declared source contract before any directed migration."""

    if not isinstance(data, dict):
        _raise_issue("json", "Estrutura JSON precisa ser um objeto.")

    document = cast(JsonDocument, data)
    try:
        source_version = detect_project_json_schema_version(document)
    except JsonCompatibilityError as exc:
        _raise_json_compatibility_issue(exc)

    _validate_json_data_with_pydantic(document, schema_version=source_version)

    try:
        return migrate_project_json_document(document)
    except JsonCompatibilityError as exc:
        _raise_json_compatibility_issue(exc)


def _raise_json_compatibility_issue(exc: JsonCompatibilityError) -> NoReturn:
    if exc.reason == JsonCompatibilityReason.ROOT_NOT_OBJECT:
        _raise_issue("json", "Estrutura JSON precisa ser um objeto.")

    if exc.reason == JsonCompatibilityReason.MISSING_SCHEMA_VERSION:
        _raise_issue(
            "json.schema_version",
            "Campo obrigatorio ausente no arquivo JSON.",
        )

    if exc.reason in {
        JsonCompatibilityReason.INVALID_SCHEMA_VERSION_TYPE,
        JsonCompatibilityReason.UNSUPPORTED_SCHEMA_VERSION,
    }:
        _raise_issue(
            "json.schema_version",
            "Versao do arquivo JSON nao reconhecida.",
        )

    _raise_issue(
        "json.schema_version",
        "O arquivo JSON nao pode ser convertido para a versao atual.",
    )


def _supply_system_to_json(
    supply: StreamlitSupplySystemInput,
) -> dict[str, object]:
    return {
        "fases_disponiveis": [
            phase.value
            for phase in sorted(
                supply.fases_disponiveis,
                key=lambda phase: phase.value,
            )
        ],
        "neutro_disponivel": supply.neutro_disponivel,
        "tensao_fase_neutro_v": (
            _decimal_to_json(supply.tensao_fase_neutro_v)
            if supply.tensao_fase_neutro_v is not None
            else None
        ),
        "tensao_fase_fase_v": (
            _decimal_to_json(supply.tensao_fase_fase_v)
            if supply.tensao_fase_fase_v is not None
            else None
        ),
        "origem_dados": supply.origem_dados.value,
    }


def _conductor_criteria_to_json(
    criteria: StreamlitConductorCriteriaInput,
) -> dict[str, str]:
    return {
        "material": criteria.material.value,
        "tipo_isolacao": criteria.tipo_isolacao.value,
        "metodo_instalacao": criteria.metodo_instalacao.value,
        "numero_condutores_carregados": criteria.numero_condutores_carregados.value,
        "tipo_instalacao": criteria.tipo_instalacao.value,
        "temperatura_ambiente_c": _decimal_to_json(criteria.temperatura_ambiente_c),
    }


def _environment_to_json(environment: StreamlitEnvironmentInput) -> dict[str, object]:
    return {
        "nome": environment.nome,
        "tipo": environment.tipo.value,
        "area_m2": _decimal_to_json(environment.area_m2),
        "perimetro_m": _decimal_to_json(environment.perimetro_m),
        "quantidade_pontos_tug_prevista": environment.quantidade_pontos_tug_prevista,
        "justificativa_analogia": (
            environment.justificativa_analogia.strip() or None
            if environment.justificativa_analogia is not None
            else None
        ),
        "cargas": [_load_to_json(load) for load in environment.cargas],
    }


def _load_to_json(load: StreamlitLoadInput) -> dict[str, object]:
    return {
        "nome": load.nome,
        "tipo": load.tipo.value,
        "potencia_va": _decimal_to_json(load.potencia_va),
        "quantidade": load.quantidade,
        "tensao_v": _decimal_to_json(load.tensao_v) if load.tensao_v else None,
    }


def _loads_json_payload(payload: str | bytes) -> object:
    payload_bytes = _payload_to_bytes(payload)
    validate_json_payload_size(payload_bytes)

    try:
        text = payload_bytes.decode("utf-8")
    except UnicodeDecodeError:
        _raise_issue("json.arquivo", "Arquivo JSON precisa estar em UTF-8.")

    try:
        data = json.loads(
            text,
            parse_float=Decimal,
            object_pairs_hook=_reject_duplicate_json_keys,
        )
    except json.JSONDecodeError:
        _raise_issue("json.arquivo", "Arquivo JSON malformado.")
    except _DuplicateJsonKeyError:
        _raise_issue("json.arquivo", "Arquivo JSON contem chaves duplicadas.")
    except RecursionError:
        _raise_recursion_issue()
    except ValueError:
        _raise_parser_value_issue()

    validate_json_depth(data)
    return data


def _payload_to_bytes(payload: str | bytes) -> bytes:
    if isinstance(payload, bytes):
        return payload
    return payload.encode("utf-8")


def _pydantic_errors_to_issues(
    exc: PydanticValidationError,
) -> tuple[StreamlitValidationIssue, ...]:
    errors = exc.errors()
    issues = tuple(
        _pydantic_error_to_issue(error) for error in errors[:MAX_JSON_REPORTED_ISSUES]
    )
    if len(errors) <= MAX_JSON_REPORTED_ISSUES:
        return issues
    return (
        *issues,
        StreamlitValidationIssue(
            "json",
            "O arquivo contem outros erros de validacao que nao foram exibidos. "
            "Corrija os itens apresentados e tente novamente.",
        ),
    )


def _pydantic_error_to_issue(error: ErrorDetails) -> StreamlitValidationIssue:
    loc = tuple(error.get("loc", ()))
    if error.get("type") == "extra_forbidden":
        field = _field_from_loc(loc[:-1])
    else:
        field = _field_from_loc(loc)
    return StreamlitValidationIssue(field, _message_from_pydantic_error(error))


def _field_from_loc(loc: tuple[object, ...]) -> str:
    if not loc:
        return "json"
    if loc[0] == "schema_version":
        return "json.schema_version"
    if loc[0] == "plano_ligacoes_circuitos":
        return "json.plano_ligacoes_circuitos"
    if loc[0] == "quedas_montante":
        return "json.quedas_montante"
    if loc[0] == "parametros_queda_tensao":
        return "json.parametros_queda_tensao"
    if loc[0] == "comprimentos_circuitos":
        return "json.comprimentos_circuitos"
    if loc[0] != "project":
        return "json"
    if len(loc) == 1:
        return "json.project"

    head = loc[1]
    if head == "nome":
        return "projeto.nome"
    if head == "tensao_padrao_v":
        return "projeto.tensao_padrao_v"
    if head == "criterios_condutor":
        return _conductor_field_from_loc(loc[2:])
    if head == "ambientes":
        return _environment_field_from_loc(loc[2:])
    return "json.project"


def _conductor_field_from_loc(loc: tuple[object, ...]) -> str:
    if not loc:
        return "json.project.criterios_condutor"
    return f"condutor.{loc[0]}"


def _environment_field_from_loc(loc: tuple[object, ...]) -> str:
    if not loc:
        return "projeto.ambientes"
    environment_index = loc[0]
    if len(loc) == 1:
        return f"ambientes[{environment_index}]"

    head = loc[1]
    if head == "cargas":
        return _load_field_from_loc(environment_index, loc[2:])
    return f"ambientes[{environment_index}].{head}"


def _load_field_from_loc(
    environment_index: object,
    loc: tuple[object, ...],
) -> str:
    if not loc:
        return f"ambientes[{environment_index}].cargas"
    load_index = loc[0]
    if len(loc) == 1:
        return f"ambientes[{environment_index}].cargas[{load_index}]"
    return f"ambientes[{environment_index}].cargas[{load_index}].{loc[1]}"


def _message_from_pydantic_error(error: ErrorDetails) -> str:
    error_type = str(error.get("type", ""))
    loc = tuple(error.get("loc", ()))
    if error_type == "extra_forbidden":
        return _unknown_field_message(loc)
    if error_type == "missing":
        return "Campo obrigatorio ausente no arquivo JSON."
    if error_type == "literal_error" and loc == ("schema_version",):
        return "Versao do arquivo JSON nao reconhecida."
    if error_type in {"model_type", "dict_type"}:
        return "Estrutura JSON precisa ser um objeto."
    if error_type == "list_type":
        return "Estrutura JSON precisa ser uma lista."
    if error_type in {"string_too_long", "too_long"}:
        return _limit_message_from_pydantic_error(error)
    if error_type == "enum":
        return "Valor nao reconhecido no arquivo JSON."
    if error_type == "string_type":
        return "Informe texto valido no arquivo JSON."
    if error_type == "int_type":
        return "Informe numero inteiro valido no arquivo JSON."
    if error_type == "value_error":
        return _value_error_message(error)

    return "Valor invalido no arquivo JSON."


def _unknown_field_message(loc: tuple[object, ...]) -> str:
    unknown = loc[-1] if loc else "campo"
    return f"Campo desconhecido no arquivo JSON: {unknown}."


def _limit_message_from_pydantic_error(error: ErrorDetails) -> str:
    loc = tuple(error.get("loc", ()))
    if loc == ("project", "ambientes"):
        return (
            "O projeto excede o limite de "
            f"{MAX_JSON_ENVIRONMENTS} ambientes permitido para esta beta."
        )
    if _is_environment_loads_loc(loc):
        return (
            "Um ambiente excede o limite de "
            f"{MAX_JSON_LOADS_PER_ENVIRONMENT} cargas especificas/TUEs "
            "permitido para esta beta."
        )
    if error.get("type") == "string_too_long":
        return (
            "Texto excede o limite de "
            f"{MAX_JSON_TEXT_LENGTH} caracteres permitido para esta beta."
        )
    return "Estrutura JSON excede limite permitido para esta beta."


def _is_environment_loads_loc(loc: tuple[object, ...]) -> bool:
    return (
        len(loc) == 4
        and loc[0] == "project"
        and loc[1] == "ambientes"
        and loc[3] == "cargas"
    )


def _value_error_message(error: ErrorDetails) -> str:
    ctx = error.get("ctx")
    if isinstance(ctx, dict) and "error" in ctx:
        return str(ctx["error"])

    message = str(error.get("msg", "Valor invalido no arquivo JSON."))
    return message.removeprefix("Value error, ")


def _decimal_to_json(value: Decimal) -> str:
    return safe_decimal_to_fixed_string(value)


def _raise_issue(field: str, message: str) -> NoReturn:
    raise StreamlitInputValidationError((StreamlitValidationIssue(field, message),))


def _raise_file_size_issue() -> NoReturn:
    _raise_issue(
        "json.arquivo",
        "O arquivo JSON excede o limite de 1 MiB permitido para esta beta.",
    )


def _raise_recursion_issue() -> NoReturn:
    _raise_issue("json.arquivo", "Estrutura JSON excessivamente recursiva.")


def _raise_parser_value_issue() -> NoReturn:
    _raise_issue(
        "json.arquivo",
        "O arquivo JSON contem valor numerico excessivamente grande ou invalido.",
    )
