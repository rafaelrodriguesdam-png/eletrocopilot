"""Installation criteria for future conductor sizing."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from decimal import Decimal

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.numeric_safety import (
    MAX_AMBIENT_TEMPERATURE_C,
    MIN_AMBIENT_TEMPERATURE_C,
    DecimalSafetyError,
    DecimalSafetyReason,
    validate_safe_decimal_range,
)
from eletrocopilot.domain.validation import (
    validate_enum,
    validate_instance,
    validate_optional_text,
    validate_positive_int,
    validate_required_text,
)
from eletrocopilot.domain.value_objects import ComprimentoM


@dataclass(frozen=True, slots=True, kw_only=True)
class CriteriosInstalacaoCondutor:
    """Input criteria required before future conductor section sizing.

    This model captures the physical installation context. It intentionally
    does not select conductor section, ampacity, correction factors, protection
    devices, or voltage-drop limits.
    """

    material: MaterialCondutor
    tipo_isolacao: TipoIsolacao
    metodo_instalacao: MetodoInstalacao
    numero_condutores_carregados: NumeroCondutoresCarregados
    tipo_instalacao: TipoInstalacao
    temperatura_ambiente_c: Decimal
    agrupamento_circuitos: int = 1
    comprimento_m: ComprimentoM | None = None
    criterios_normativos_aplicaveis: tuple[str, ...] = ()
    observacoes: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "material",
            validate_enum(self.material, MaterialCondutor, "material do condutor"),
        )
        object.__setattr__(
            self,
            "tipo_isolacao",
            validate_enum(self.tipo_isolacao, TipoIsolacao, "tipo de isolacao"),
        )
        object.__setattr__(
            self,
            "metodo_instalacao",
            validate_enum(
                self.metodo_instalacao,
                MetodoInstalacao,
                "metodo de instalacao",
            ),
        )
        object.__setattr__(
            self,
            "numero_condutores_carregados",
            validate_enum(
                self.numero_condutores_carregados,
                NumeroCondutoresCarregados,
                "numero de condutores carregados",
            ),
        )
        object.__setattr__(
            self,
            "tipo_instalacao",
            validate_enum(self.tipo_instalacao, TipoInstalacao, "tipo de instalacao"),
        )
        object.__setattr__(
            self,
            "temperatura_ambiente_c",
            _validate_temperature(self.temperatura_ambiente_c),
        )
        object.__setattr__(
            self,
            "agrupamento_circuitos",
            validate_positive_int(
                self.agrupamento_circuitos,
                "agrupamento de circuitos",
            ),
        )

        if self.comprimento_m is not None:
            object.__setattr__(
                self,
                "comprimento_m",
                validate_instance(
                    self.comprimento_m,
                    ComprimentoM,
                    "comprimento do circuito",
                ),
            )

        object.__setattr__(
            self,
            "criterios_normativos_aplicaveis",
            _validate_text_tuple(
                self.criterios_normativos_aplicaveis,
                "criterios normativos aplicaveis",
            ),
        )
        object.__setattr__(
            self,
            "observacoes",
            validate_optional_text(self.observacoes, "observacoes"),
        )


def _validate_temperature(value: object) -> Decimal:
    try:
        return validate_safe_decimal_range(
            value,
            minimum=MIN_AMBIENT_TEMPERATURE_C,
            maximum=MAX_AMBIENT_TEMPERATURE_C,
        )
    except DecimalSafetyError as exc:
        if exc.reason == DecimalSafetyReason.INVALID_NUMBER:
            msg = "temperatura ambiente deve ser numerica."
        elif exc.reason == DecimalSafetyReason.NON_FINITE:
            msg = "temperatura ambiente deve ser finita."
        elif exc.reason == DecimalSafetyReason.UNSAFE_COMPUTATIONAL_RANGE:
            msg = "temperatura ambiente deve estar na faixa computacional segura."
        else:
            msg = (
                "temperatura ambiente deve estar entre "
                f"{MIN_AMBIENT_TEMPERATURE_C:f} e "
                f"{MAX_AMBIENT_TEMPERATURE_C:f} graus Celsius."
            )
        raise DomainValidationError(msg) from exc


def _validate_text_tuple(values: Iterable[object], field_name: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)):
        msg = f"{field_name} deve ser uma sequencia de textos."
        raise DomainValidationError(msg)

    return tuple(validate_required_text(value, field_name) for value in values)
