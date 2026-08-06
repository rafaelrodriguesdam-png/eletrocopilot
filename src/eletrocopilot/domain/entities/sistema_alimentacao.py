"""Structural residential supply-system model."""

from __future__ import annotations

from dataclasses import dataclass

from eletrocopilot.domain.enums import (
    FaseAlimentacao,
    OrigemDadosAlimentacao,
    TipoSistemaAlimentacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.value_objects import TensaoV


@dataclass(frozen=True, slots=True)
class SistemaAlimentacao:
    """Declared supply data without circuit connection or phase selection.

    The model captures only structural information available to the project.
    It does not choose circuit phases, calculate current by connection type,
    balance phases or claim compliance with a utility or technical standard.
    """

    fases_disponiveis: tuple[FaseAlimentacao, ...]
    neutro_disponivel: bool
    tensao_fase_neutro_v: TensaoV | None
    tensao_fase_fase_v: TensaoV | None
    origem_dados: OrigemDadosAlimentacao

    def __post_init__(self) -> None:
        if not isinstance(self.fases_disponiveis, tuple):
            raise DomainValidationError("fases_disponiveis deve ser uma tupla.")
        if not 1 <= len(self.fases_disponiveis) <= 3:
            raise DomainValidationError(
                "sistema de alimentacao deve possuir entre uma e tres fases."
            )
        if any(
            not isinstance(fase, FaseAlimentacao) for fase in self.fases_disponiveis
        ):
            raise DomainValidationError(
                "fases_disponiveis deve conter somente FaseAlimentacao."
            )
        if len(set(self.fases_disponiveis)) != len(self.fases_disponiveis):
            raise DomainValidationError(
                "fases_disponiveis nao pode conter fases duplicadas."
            )
        canonical_phases = tuple(
            sorted(
                self.fases_disponiveis,
                key=lambda phase: phase.value,
            )
        )
        object.__setattr__(
            self,
            "fases_disponiveis",
            canonical_phases,
        )

        if not isinstance(self.neutro_disponivel, bool):
            raise DomainValidationError("neutro_disponivel deve ser booleano.")
        if not isinstance(self.origem_dados, OrigemDadosAlimentacao):
            raise DomainValidationError(
                "origem_dados deve ser uma OrigemDadosAlimentacao."
            )

        self._validate_optional_voltage(
            self.tensao_fase_neutro_v,
            "tensao_fase_neutro_v",
        )
        self._validate_optional_voltage(
            self.tensao_fase_fase_v,
            "tensao_fase_fase_v",
        )

        if self.neutro_disponivel:
            if self.tensao_fase_neutro_v is None:
                raise DomainValidationError(
                    "tensao fase-neutro deve ser informada quando o neutro "
                    "estiver disponivel."
                )
        elif self.tensao_fase_neutro_v is not None:
            raise DomainValidationError(
                "tensao fase-neutro nao pode ser informada sem neutro " "disponivel."
            )

        if len(self.fases_disponiveis) == 1:
            if not self.neutro_disponivel:
                raise DomainValidationError(
                    "alimentacao com uma fase precisa disponibilizar neutro "
                    "neste modelo."
                )
            if self.tensao_fase_fase_v is not None:
                raise DomainValidationError(
                    "tensao fase-fase exige ao menos duas fases disponiveis."
                )
        elif self.tensao_fase_fase_v is None:
            raise DomainValidationError(
                "tensao fase-fase deve ser informada quando houver duas ou "
                "tres fases disponiveis."
            )

    @property
    def tipo_alimentacao(self) -> TipoSistemaAlimentacao:
        """Return the structural supply type derived from phase count."""

        phase_count = len(self.fases_disponiveis)
        if phase_count == 1:
            return TipoSistemaAlimentacao.MONOFASICO
        if phase_count == 2:
            return TipoSistemaAlimentacao.BIFASICO
        return TipoSistemaAlimentacao.TRIFASICO

    @property
    def tensoes_disponiveis(self) -> tuple[TensaoV, ...]:
        """Return declared nominal voltages without choosing a circuit link."""

        return tuple(
            voltage
            for voltage in (
                self.tensao_fase_neutro_v,
                self.tensao_fase_fase_v,
            )
            if voltage is not None
        )

    @staticmethod
    def _validate_optional_voltage(value: object, field_name: str) -> None:
        if value is not None and not isinstance(value, TensaoV):
            raise DomainValidationError(
                f"{field_name} deve ser uma instancia de TensaoV."
            )


__all__ = ["SistemaAlimentacao"]
