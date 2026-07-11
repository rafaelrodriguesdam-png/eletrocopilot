"""Local JSON import/export contract for the Streamlit MVP."""

from __future__ import annotations

import json
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from typing import NoReturn, cast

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


def export_streamlit_project_to_json(project: StreamlitProjectInput) -> str:
    """Serialize valid Streamlit input data to a local JSON document."""

    ensure_valid_streamlit_project_input(project)
    return json.dumps(
        build_streamlit_project_json_data(project),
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
    root = _require_mapping(data, "json")
    _reject_unknown_fields(root, {"schema_version", "project"}, "json")

    schema_version = _required_text(root, "schema_version", "json.schema_version")
    if schema_version != STREAMLIT_PROJECT_JSON_SCHEMA_VERSION:
        _raise_issue(
            "json.schema_version",
            "Versao do arquivo JSON nao reconhecida.",
        )

    project_data = _require_mapping(
        _required(root, "project", "json.project"),
        "json.project",
    )
    project = _parse_project(project_data)
    ensure_valid_streamlit_project_input(project)
    return project


def _parse_project(data: Mapping[str, object]) -> StreamlitProjectInput:
    _reject_unknown_fields(
        data,
        {"nome", "tensao_padrao_v", "criterios_condutor", "ambientes"},
        "json.project",
    )
    ambientes_data = _require_list(
        _required(data, "ambientes", "json.project.ambientes"),
        "json.project.ambientes",
    )
    return StreamlitProjectInput(
        nome=_required_text(data, "nome", "projeto.nome"),
        tensao_padrao_v=_required_decimal(
            data,
            "tensao_padrao_v",
            "projeto.tensao_padrao_v",
        ),
        criterios_condutor=_parse_conductor_criteria(
            _require_mapping(
                _required(
                    data,
                    "criterios_condutor",
                    "json.project.criterios_condutor",
                ),
                "json.project.criterios_condutor",
            )
        ),
        ambientes=tuple(
            _parse_environment(
                _require_mapping(item, f"ambientes[{index}]"),
                index,
            )
            for index, item in enumerate(ambientes_data)
        ),
    )


def _parse_conductor_criteria(
    data: Mapping[str, object],
) -> StreamlitConductorCriteriaInput:
    _reject_unknown_fields(
        data,
        {
            "material",
            "tipo_isolacao",
            "metodo_instalacao",
            "numero_condutores_carregados",
            "tipo_instalacao",
            "temperatura_ambiente_c",
        },
        "json.project.criterios_condutor",
    )
    return StreamlitConductorCriteriaInput(
        material=_required_enum(
            data, "material", MaterialCondutor, "condutor.material"
        ),
        tipo_isolacao=_required_enum(
            data,
            "tipo_isolacao",
            TipoIsolacao,
            "condutor.tipo_isolacao",
        ),
        metodo_instalacao=_required_enum(
            data,
            "metodo_instalacao",
            MetodoInstalacao,
            "condutor.metodo_instalacao",
        ),
        numero_condutores_carregados=_required_enum(
            data,
            "numero_condutores_carregados",
            NumeroCondutoresCarregados,
            "condutor.numero_condutores_carregados",
        ),
        tipo_instalacao=_required_enum(
            data,
            "tipo_instalacao",
            TipoInstalacao,
            "condutor.tipo_instalacao",
        ),
        temperatura_ambiente_c=_required_decimal(
            data,
            "temperatura_ambiente_c",
            "condutor.temperatura_ambiente_c",
        ),
    )


def _parse_environment(
    data: Mapping[str, object],
    index: int,
) -> StreamlitEnvironmentInput:
    _reject_unknown_fields(
        data,
        {"nome", "tipo", "area_m2", "perimetro_m", "cargas"},
        f"ambientes[{index}]",
    )
    loads_data = _require_list(
        _required(data, "cargas", f"ambientes[{index}].cargas"),
        f"ambientes[{index}].cargas",
    )
    return StreamlitEnvironmentInput(
        nome=_required_text(data, "nome", f"ambientes[{index}].nome"),
        tipo=_required_enum(
            data,
            "tipo",
            TipoAmbiente,
            f"ambientes[{index}].tipo",
        ),
        area_m2=_required_decimal(data, "area_m2", f"ambientes[{index}].area_m2"),
        perimetro_m=_required_decimal(
            data,
            "perimetro_m",
            f"ambientes[{index}].perimetro_m",
        ),
        cargas=tuple(
            _parse_load(
                _require_mapping(load_item, f"ambientes[{index}].cargas[{load_index}]"),
                index,
                load_index,
            )
            for load_index, load_item in enumerate(loads_data)
        ),
    )


def _parse_load(
    data: Mapping[str, object],
    environment_index: int,
    load_index: int,
) -> StreamlitLoadInput:
    field_prefix = f"ambientes[{environment_index}].cargas[{load_index}]"
    _reject_unknown_fields(
        data,
        {"nome", "tipo", "potencia_va", "quantidade", "tensao_v"},
        field_prefix,
    )
    return StreamlitLoadInput(
        nome=_required_text(data, "nome", f"{field_prefix}.nome"),
        tipo=_required_enum(data, "tipo", TipoCarga, f"{field_prefix}.tipo"),
        potencia_va=_required_decimal(
            data,
            "potencia_va",
            f"{field_prefix}.potencia_va",
        ),
        quantidade=_required_int(data, "quantidade", f"{field_prefix}.quantidade"),
        tensao_v=_optional_decimal(data.get("tensao_v"), f"{field_prefix}.tensao_v"),
    )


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


def _required(
    data: Mapping[str, object],
    key: str,
    field: str,
) -> object:
    if key not in data:
        _raise_issue(field, "Campo obrigatorio ausente no arquivo JSON.")
    return data[key]


def _required_text(
    data: Mapping[str, object],
    key: str,
    field: str,
) -> str:
    value = _required(data, key, field)
    if not isinstance(value, str):
        _raise_issue(field, "Informe texto valido no arquivo JSON.")
    return value


def _required_decimal(
    data: Mapping[str, object],
    key: str,
    field: str,
) -> Decimal:
    return _parse_decimal(_required(data, key, field), field)


def _optional_decimal(value: object, field: str) -> Decimal | None:
    if value is None:
        return None
    return _parse_decimal(value, field)


def _required_int(
    data: Mapping[str, object],
    key: str,
    field: str,
) -> int:
    value = _required(data, key, field)
    if isinstance(value, bool) or not isinstance(value, int):
        _raise_issue(field, "Informe numero inteiro valido no arquivo JSON.")
    return value


def _required_enum[EnumT: StrEnum](
    data: Mapping[str, object],
    key: str,
    enum_type: type[EnumT],
    field: str,
) -> EnumT:
    value = _required_text(data, key, field)
    try:
        return enum_type(value)
    except ValueError:
        _raise_issue(field, "Valor nao reconhecido no arquivo JSON.")


def _parse_decimal(value: object, field: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, int | float | str):
        _raise_issue(field, "Informe numero valido no arquivo JSON.")
    try:
        decimal = Decimal(str(value))
    except InvalidOperation:
        _raise_issue(field, "Informe numero valido no arquivo JSON.")

    if not decimal.is_finite():
        _raise_issue(field, "Informe numero finito no arquivo JSON.")
    return decimal


def _require_mapping(value: object, field: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        _raise_issue(field, "Estrutura JSON precisa ser um objeto.")
    return cast(Mapping[str, object], value)


def _require_list(value: object, field: str) -> list[object]:
    if not isinstance(value, list):
        _raise_issue(field, "Estrutura JSON precisa ser uma lista.")
    return value


def _reject_unknown_fields(
    data: Mapping[str, object],
    allowed_fields: set[str],
    field: str,
) -> None:
    unknown_fields = sorted(set(data) - allowed_fields)
    if unknown_fields:
        unknown = ", ".join(unknown_fields)
        _raise_issue(field, f"Campo desconhecido no arquivo JSON: {unknown}.")


def _decimal_to_json(value: Decimal) -> str:
    return format(value, "f")


def _raise_issue(field: str, message: str) -> NoReturn:
    raise StreamlitInputValidationError((StreamlitValidationIssue(field, message),))
