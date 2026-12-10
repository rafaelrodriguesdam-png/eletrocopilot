"""Strict JSON boundary for external upstream voltage-drop declarations."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    StrictBool,
    StringConstraints,
    model_validator,
)

from eletrocopilot.engineering.voltage_drop.upstream import (
    UpstreamVoltageDropContext,
    UpstreamVoltageDropDeclaration,
    UpstreamVoltageDropSource,
)
from eletrocopilot.presentation.streamlit.json_connections import (
    JsonCircuitConnectionModel,
    JsonCircuitIdentifier,
    JsonSha256,
)
from eletrocopilot.presentation.streamlit.json_voltage_drop import (
    JsonSafeDecimal,
    JsonText,
)

_CONFIG = ConfigDict(extra="forbid", frozen=True)
JsonCalendarDate = Annotated[str, StringConstraints(pattern=r"^\d{4}-\d{2}-\d{2}$")]


class JsonUpstreamConnectionModel(JsonCircuitConnectionModel):
    neutro_utilizado: StrictBool


class JsonUpstreamContextModel(BaseModel):
    model_config = _CONFIG

    identificacao_circuito: JsonCircuitIdentifier
    assinatura_contexto: JsonSha256
    versao_assinatura: Literal["1.0"]
    ligacao: JsonUpstreamConnectionModel
    tensao_referencia_v: JsonSafeDecimal

    def to_context(self) -> UpstreamVoltageDropContext:
        return UpstreamVoltageDropContext(
            self.identificacao_circuito,
            self.assinatura_contexto,
            self.ligacao.to_domain(),
            self.tensao_referencia_v,
            self.versao_assinatura,
        )


class JsonUpstreamVoltageDropModel(BaseModel):
    model_config = _CONFIG

    contexto: JsonUpstreamContextModel
    queda_v: JsonSafeDecimal
    origem_percurso: JsonText
    destino_percurso: JsonText
    tipo_informacao: UpstreamVoltageDropSource
    fonte: JsonText
    revisao_fonte: JsonText
    data_referencia: JsonCalendarDate
    justificativa_uso: JsonText

    def to_input(self) -> UpstreamVoltageDropDeclaration:
        return UpstreamVoltageDropDeclaration(
            self.contexto.to_context(),
            self.queda_v,
            self.origem_percurso,
            self.destino_percurso,
            self.tipo_informacao,
            self.fonte,
            self.revisao_fonte,
            date.fromisoformat(self.data_referencia),
            self.justificativa_uso,
        )

    @model_validator(mode="after")
    def validate_input(self) -> Self:
        self.to_input()
        return self
