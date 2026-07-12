"""Local JSON import/export contract for the Streamlit MVP."""

from __future__ import annotations

import json
from decimal import Decimal, InvalidOperation
from typing import Annotated, Literal, NoReturn

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict
from pydantic import ValidationError as PydanticValidationError
from pydantic_core import ErrorDetails

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.presentation.streamlit.flow import (
    StreamlitConductorCriteriaInput,
    StreamlitEnvironmentInput,
    StreamlitInputValidationError,
    StreamlitLoadInput,
    StreamlitProjectInput,
    StreamlitValidationIssue,
    ensure_valid_streamlit_project_input,
)

STREAMLIT_PROJECT_JSON_SCHEMA_VERSION = "1.0"
STREAMLIT_PROJECT_JSON_FILE_NAME = "eletrocopilot-projeto.json"
STREAMLIT_PROJECT_JSON_MIME_TYPE = "application/json"

_JSON_MODEL_CONFIG = ConfigDict(extra="forbid", frozen=True)


def _parse_decimal_value(value: object) -> Decimal:
    if isinstance(value, Decimal):
        decimal = value
    elif isinstance(value, bool) or not isinstance(value, int | float | str):
        raise ValueError("Informe numero valido no arquivo JSON.")
    else:
        try:
            decimal = Decimal(str(value))
        except InvalidOperation as exc:
            raise ValueError("Informe numero valido no arquivo JSON.") from exc

    if not decimal.is_finite():
        raise ValueError("Informe numero finito no arquivo JSON.")
    return decimal


def _validate_positive_decimal(value: Decimal) -> Decimal:
    if value <= Decimal("0"):
        raise ValueError("Informe numero maior que zero no arquivo JSON.")
    return value


def _parse_int_value(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("Informe numero inteiro valido no arquivo JSON.")
    return value


def _validate_positive_int(value: int) -> int:
    if value <= 0:
        raise ValueError("Informe quantidade maior que zero no arquivo JSON.")
    return value


def _validate_required_text(value: str) -> str:
    if not value.strip():
        raise ValueError("Informe texto obrigatorio no arquivo JSON.")
    return value


JsonDecimal = Annotated[Decimal, BeforeValidator(_parse_decimal_value)]
JsonPositiveDecimal = Annotated[
    Decimal,
    BeforeValidator(_parse_decimal_value),
    AfterValidator(_validate_positive_decimal),
]
JsonPositiveInt = Annotated[
    int,
    BeforeValidator(_parse_int_value),
    AfterValidator(_validate_positive_int),
]
JsonRequiredText = Annotated[str, AfterValidator(_validate_required_text)]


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
    cargas: list[JsonCargaModel]

    def to_streamlit_input(self) -> StreamlitEnvironmentInput:
        """Convert validated JSON environment input to Streamlit input."""

        return StreamlitEnvironmentInput(
            nome=self.nome,
            tipo=self.tipo,
            area_m2=self.area_m2,
            perimetro_m=self.perimetro_m,
            cargas=tuple(load.to_streamlit_input() for load in self.cargas),
        )


class JsonConductorCriteriaModel(BaseModel):
    """Pydantic contract for conductor criteria stored only for traceability."""

    model_config = _JSON_MODEL_CONFIG

    material: MaterialCondutor
    tipo_isolacao: TipoIsolacao
    metodo_instalacao: MetodoInstalacao
    numero_condutores_carregados: NumeroCondutoresCarregados
    tipo_instalacao: TipoInstalacao
    temperatura_ambiente_c: JsonDecimal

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
    ambientes: list[JsonAmbienteModel]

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


def export_streamlit_project_to_json(project: StreamlitProjectInput) -> str:
    """Serialize valid Streamlit input data to a local JSON document."""

    ensure_valid_streamlit_project_input(project)
    data = build_streamlit_project_json_data(project)
    _validate_json_data_with_pydantic(data)
    return json.dumps(
        data,
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
    )


def build_streamlit_project_json_data(
    project: StreamlitProjectInput,
) -> dict[str, object]:
    """Build the versioned JSON-compatible data for Streamlit input only."""

    return {
        "schema_version": STREAMLIT_PROJECT_JSON_SCHEMA_VERSION,
        "project": {
            "nome": project.nome,
            "tensao_padrao_v": _decimal_to_json(project.tensao_padrao_v),
            "criterios_condutor": _conductor_criteria_to_json(
                project.criterios_condutor
            ),
            "ambientes": [_environment_to_json(item) for item in project.ambientes],
        },
    }


def import_streamlit_project_from_json(payload: str | bytes) -> StreamlitProjectInput:
    """Parse, validate and rebuild Streamlit input data from local JSON."""

    data = _loads_json_payload(payload)
    json_file = _validate_json_data_with_pydantic(data)
    project = json_file.to_streamlit_input()
    ensure_valid_streamlit_project_input(project)
    return project


def _validate_json_data_with_pydantic(data: object) -> JsonProjectFileModel:
    try:
        return JsonProjectFileModel.model_validate(data)
    except PydanticValidationError as exc:
        raise StreamlitInputValidationError(_pydantic_errors_to_issues(exc)) from exc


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
    try:
        text = payload.decode("utf-8") if isinstance(payload, bytes) else payload
    except UnicodeDecodeError:
        _raise_issue("json.arquivo", "Arquivo JSON precisa estar em UTF-8.")

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        _raise_issue("json.arquivo", "Arquivo JSON malformado.")


def _pydantic_errors_to_issues(
    exc: PydanticValidationError,
) -> tuple[StreamlitValidationIssue, ...]:
    return tuple(_pydantic_error_to_issue(error) for error in exc.errors())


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


def _value_error_message(error: ErrorDetails) -> str:
    ctx = error.get("ctx")
    if isinstance(ctx, dict) and "error" in ctx:
        return str(ctx["error"])

    message = str(error.get("msg", "Valor invalido no arquivo JSON."))
    return message.removeprefix("Value error, ")


def _decimal_to_json(value: Decimal) -> str:
    return format(value, "f")


def _raise_issue(field: str, message: str) -> NoReturn:
    raise StreamlitInputValidationError((StreamlitValidationIssue(field, message),))
