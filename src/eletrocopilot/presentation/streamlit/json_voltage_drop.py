"""Validated JSON codec for explicit voltage-drop settings, without results."""

from __future__ import annotations

from dataclasses import asdict
from decimal import Decimal
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    StringConstraints,
    model_validator,
)

from eletrocopilot.domain.enums import MaterialCondutor
from eletrocopilot.domain.numeric_safety import (
    coerce_safe_decimal,
    safe_decimal_to_fixed_string,
)
from eletrocopilot.domain.value_objects import BitolaCondutorMM2
from eletrocopilot.engineering.voltage_drop import (
    DeclaredVoltageDropLimit,
    VoltageDropCableParameters,
    VoltageDropHypothesis,
)
from eletrocopilot.presentation.streamlit.json_connections import (
    JsonCircuitIdentifier,
    JsonSha256,
)
from eletrocopilot.presentation.streamlit.voltage_drop_inputs import (
    StreamlitVoltageDropParametersInput,
)

JsonSafeDecimal = Annotated[Decimal, BeforeValidator(coerce_safe_decimal)]
JsonText = Annotated[
    str, StringConstraints(min_length=1, max_length=120, pattern=r"\S")
]
_CONFIG = ConfigDict(extra="forbid", frozen=True)


class JsonVoltageDropCableModel(BaseModel):
    model_config = _CONFIG

    resistencia_ohm_km: JsonSafeDecimal
    reatancia_ohm_km: JsonSafeDecimal
    material: MaterialCondutor
    secao_mm2: JsonSafeDecimal
    identificacao_cabo: JsonText
    temperatura_condutor_c: JsonSafeDecimal
    frequencia_hz: JsonSafeDecimal
    disposicao: JsonText
    fonte: JsonText
    revisao_fonte: JsonText
    justificativa_reatancia_zero: JsonText | None = None

    def to_parameters(self) -> VoltageDropCableParameters:
        return VoltageDropCableParameters(
            resistencia_ohm_km=self.resistencia_ohm_km,
            reatancia_ohm_km=self.reatancia_ohm_km,
            material=self.material,
            secao=BitolaCondutorMM2(self.secao_mm2),
            identificacao_cabo=self.identificacao_cabo,
            temperatura_condutor_c=self.temperatura_condutor_c,
            frequencia_hz=self.frequencia_hz,
            disposicao=self.disposicao,
            fonte=self.fonte,
            revisao_fonte=self.revisao_fonte,
            justificativa_reatancia_zero=self.justificativa_reatancia_zero,
        )

    @model_validator(mode="after")
    def validate_parameters(self) -> Self:
        self.to_parameters()
        return self


class JsonVoltageDropLimitModel(BaseModel):
    model_config = _CONFIG

    percentual: JsonSafeDecimal
    referencia: JsonText
    justificativa_trecho: JsonText

    def to_limit(self) -> DeclaredVoltageDropLimit:
        return DeclaredVoltageDropLimit(
            self.percentual, self.referencia, self.justificativa_trecho
        )

    @model_validator(mode="after")
    def validate_limit(self) -> Self:
        self.to_limit()
        return self


class JsonVoltageDropParametersModel(BaseModel):
    model_config = _CONFIG

    identificacao_circuito: JsonCircuitIdentifier
    assinatura_composicao: JsonSha256
    parametros: JsonVoltageDropCableModel
    cos_phi: JsonSafeDecimal
    hipotese: VoltageDropHypothesis
    justificativa_modelo: JsonText
    limite: JsonVoltageDropLimitModel | None = None

    def to_input(self) -> StreamlitVoltageDropParametersInput:
        return StreamlitVoltageDropParametersInput(
            self.identificacao_circuito,
            self.assinatura_composicao,
            self.parametros.to_parameters(),
            self.cos_phi,
            self.hipotese,
            self.justificativa_modelo,
            self.limite.to_limit() if self.limite is not None else None,
        )

    @model_validator(mode="after")
    def validate_input(self) -> Self:
        self.to_input()
        return self


def build_voltage_drop_parameters_json_data(
    item: StreamlitVoltageDropParametersInput,
) -> dict[str, object]:
    cable = asdict(item.parametros)
    cable["secao_mm2"] = item.parametros.secao.valor
    del cable["secao"]
    data: dict[str, object] = {
        "identificacao_circuito": item.identificacao_circuito,
        "assinatura_composicao": item.assinatura_composicao,
        "parametros": cable,
        "cos_phi": item.cos_phi,
        "hipotese": item.hipotese.value,
        "justificativa_modelo": item.justificativa_modelo,
        "limite": asdict(item.limite) if item.limite is not None else None,
    }
    return {key: _json_value(value) for key, value in data.items()}


def _json_value(value: object) -> object:
    if isinstance(value, Decimal):
        return safe_decimal_to_fixed_string(value)
    if isinstance(value, dict):
        return {key: _json_value(item) for key, item in value.items()}
    return value
