"""Conductor parameter structures for traceable NBR 5410 policies.

This module defines containers for official/licensed data that may be
parametrized in future phases. It intentionally does not embed normative table
values.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from typing import Protocol

from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoCircuito,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.validation import (
    validate_enum,
    validate_optional_text,
    validate_positive_int,
    validate_required_text,
)
from eletrocopilot.domain.value_objects import BitolaCondutorMM2, CorrenteA


class _HasDataSource(Protocol):
    @property
    def fonte_dados(self) -> str:
        """Return the source label for the parametrized record."""
        ...

    @property
    def dados_profissionais(self) -> bool:
        """Return whether the record is suitable for professional use."""
        ...


class ConductorParameterDataKind(StrEnum):
    """Traceability class for a conductor parameter set."""

    DEMONSTRATIVO = "demonstrativo"
    OFICIAL_LICENCIADO = "oficial_licenciado"


@dataclass(frozen=True, slots=True)
class ConductorParameterSetMetadata:
    """Audit metadata for a conductor parameter set."""

    tipo: ConductorParameterDataKind
    fonte: str
    edicao_normativa: str
    data_parametrizacao: date
    responsavel_parametrizacao: str
    observacoes: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "tipo",
            validate_enum(self.tipo, ConductorParameterDataKind, "tipo"),
        )
        object.__setattr__(
            self,
            "fonte",
            validate_required_text(self.fonte, "fonte"),
        )
        object.__setattr__(
            self,
            "edicao_normativa",
            validate_required_text(self.edicao_normativa, "edicao_normativa"),
        )
        if not isinstance(self.data_parametrizacao, date):
            msg = "data_parametrizacao deve ser uma data."
            raise DomainValidationError(msg)
        object.__setattr__(
            self,
            "responsavel_parametrizacao",
            validate_required_text(
                self.responsavel_parametrizacao,
                "responsavel_parametrizacao",
            ),
        )
        object.__setattr__(
            self,
            "observacoes",
            validate_optional_text(self.observacoes, "observacoes"),
        )


@dataclass(frozen=True, slots=True)
class SupportedConductorCriterion:
    """Criterion tuple that a conductor parameter set claims to cover."""

    tipo_circuito: TipoCircuito
    material: MaterialCondutor
    tipo_isolacao: TipoIsolacao
    metodo_instalacao: MetodoInstalacao
    numero_condutores_carregados: NumeroCondutoresCarregados
    tipo_instalacao: TipoInstalacao

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "tipo_circuito",
            validate_enum(self.tipo_circuito, TipoCircuito, "tipo_circuito"),
        )
        object.__setattr__(
            self,
            "material",
            validate_enum(self.material, MaterialCondutor, "material"),
        )
        object.__setattr__(
            self,
            "tipo_isolacao",
            validate_enum(self.tipo_isolacao, TipoIsolacao, "tipo_isolacao"),
        )
        object.__setattr__(
            self,
            "metodo_instalacao",
            validate_enum(
                self.metodo_instalacao,
                MetodoInstalacao,
                "metodo_instalacao",
            ),
        )
        object.__setattr__(
            self,
            "numero_condutores_carregados",
            validate_enum(
                self.numero_condutores_carregados,
                NumeroCondutoresCarregados,
                "numero_condutores_carregados",
            ),
        )
        object.__setattr__(
            self,
            "tipo_instalacao",
            validate_enum(self.tipo_instalacao, TipoInstalacao, "tipo_instalacao"),
        )


@dataclass(frozen=True, slots=True)
class ConductorAmpacityRow:
    """Parameterized conductor ampacity row for future official table data."""

    material: MaterialCondutor
    tipo_isolacao: TipoIsolacao
    metodo_instalacao: MetodoInstalacao
    numero_condutores_carregados: NumeroCondutoresCarregados
    tipo_instalacao: TipoInstalacao
    secao: BitolaCondutorMM2
    capacidade_corrente: CorrenteA
    fonte_dados: str
    dados_profissionais: bool

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "material",
            validate_enum(self.material, MaterialCondutor, "material"),
        )
        object.__setattr__(
            self,
            "tipo_isolacao",
            validate_enum(self.tipo_isolacao, TipoIsolacao, "tipo_isolacao"),
        )
        object.__setattr__(
            self,
            "metodo_instalacao",
            validate_enum(
                self.metodo_instalacao,
                MetodoInstalacao,
                "metodo_instalacao",
            ),
        )
        object.__setattr__(
            self,
            "numero_condutores_carregados",
            validate_enum(
                self.numero_condutores_carregados,
                NumeroCondutoresCarregados,
                "numero_condutores_carregados",
            ),
        )
        object.__setattr__(
            self,
            "tipo_instalacao",
            validate_enum(self.tipo_instalacao, TipoInstalacao, "tipo_instalacao"),
        )
        _validate_instance(self.secao, BitolaCondutorMM2, "secao")
        _validate_instance(
            self.capacidade_corrente,
            CorrenteA,
            "capacidade_corrente",
        )
        if self.capacidade_corrente.valor <= 0:
            msg = "capacidade_corrente deve ser maior que zero."
            raise DomainValidationError(msg)
        _normalize_data_source(self)


@dataclass(frozen=True, slots=True)
class MinimumConductorSectionRule:
    """Minimum conductor section rule declared by circuit type and material."""

    tipo_circuito: TipoCircuito
    material: MaterialCondutor
    secao_minima: BitolaCondutorMM2
    fonte_dados: str
    dados_profissionais: bool

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "tipo_circuito",
            validate_enum(self.tipo_circuito, TipoCircuito, "tipo_circuito"),
        )
        object.__setattr__(
            self,
            "material",
            validate_enum(self.material, MaterialCondutor, "material"),
        )
        _validate_instance(self.secao_minima, BitolaCondutorMM2, "secao_minima")
        _normalize_data_source(self)


@dataclass(frozen=True, slots=True)
class TemperatureCorrectionFactor:
    """Temperature correction factor prepared for future conductor sizing."""

    tipo_isolacao: TipoIsolacao
    temperatura_ambiente_c: Decimal
    fator: Decimal
    fonte_dados: str
    dados_profissionais: bool

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "tipo_isolacao",
            validate_enum(self.tipo_isolacao, TipoIsolacao, "tipo_isolacao"),
        )
        object.__setattr__(
            self,
            "temperatura_ambiente_c",
            _coerce_decimal(self.temperatura_ambiente_c, "temperatura_ambiente_c"),
        )
        object.__setattr__(
            self,
            "fator",
            _validate_positive_decimal(self.fator, "fator"),
        )
        _normalize_data_source(self)


@dataclass(frozen=True, slots=True)
class GroupingCorrectionFactor:
    """Grouping correction factor prepared for future conductor sizing."""

    numero_circuitos_agrupados: int
    fator: Decimal
    fonte_dados: str
    dados_profissionais: bool

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "numero_circuitos_agrupados",
            validate_positive_int(
                self.numero_circuitos_agrupados,
                "numero_circuitos_agrupados",
            ),
        )
        object.__setattr__(
            self,
            "fator",
            _validate_positive_decimal(self.fator, "fator"),
        )
        _normalize_data_source(self)


@dataclass(frozen=True, slots=True)
class InstallationMethodMapping:
    """Mapping between an internal installation method and a source table key."""

    metodo_instalacao: MetodoInstalacao
    tipo_instalacao: TipoInstalacao
    codigo_metodo_referencia: str
    fonte_dados: str
    dados_profissionais: bool

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "metodo_instalacao",
            validate_enum(
                self.metodo_instalacao,
                MetodoInstalacao,
                "metodo_instalacao",
            ),
        )
        object.__setattr__(
            self,
            "tipo_instalacao",
            validate_enum(self.tipo_instalacao, TipoInstalacao, "tipo_instalacao"),
        )
        object.__setattr__(
            self,
            "codigo_metodo_referencia",
            validate_required_text(
                self.codigo_metodo_referencia,
                "codigo_metodo_referencia",
            ),
        )
        _normalize_data_source(self)


@dataclass(frozen=True, slots=True)
class ConductorSizingParameterSet:
    """Grouped conductor data needed before professional cable selection."""

    metadata: ConductorParameterSetMetadata | None = None
    criterios_suportados: tuple[SupportedConductorCriterion, ...] = ()
    secoes_normalizadas: tuple[BitolaCondutorMM2, ...] = ()
    tabela_capacidade: tuple[ConductorAmpacityRow, ...] = ()
    secoes_minimas: tuple[MinimumConductorSectionRule, ...] = ()
    fatores_temperatura: tuple[TemperatureCorrectionFactor, ...] = ()
    fatores_agrupamento: tuple[GroupingCorrectionFactor, ...] = ()
    mapeamentos_metodo_instalacao: tuple[InstallationMethodMapping, ...] = ()

    def __post_init__(self) -> None:
        if self.metadata is not None and not isinstance(
            self.metadata,
            ConductorParameterSetMetadata,
        ):
            msg = "metadata deve ser uma instancia de " "ConductorParameterSetMetadata."
            raise DomainValidationError(msg)
        object.__setattr__(
            self,
            "criterios_suportados",
            _validate_items(
                self.criterios_suportados,
                SupportedConductorCriterion,
                "criterios_suportados",
            ),
        )
        object.__setattr__(
            self,
            "secoes_normalizadas",
            _validate_items(
                self.secoes_normalizadas,
                BitolaCondutorMM2,
                "secoes_normalizadas",
            ),
        )
        object.__setattr__(
            self,
            "tabela_capacidade",
            _validate_items(
                self.tabela_capacidade,
                ConductorAmpacityRow,
                "tabela_capacidade",
            ),
        )
        object.__setattr__(
            self,
            "secoes_minimas",
            _validate_items(
                self.secoes_minimas,
                MinimumConductorSectionRule,
                "secoes_minimas",
            ),
        )
        object.__setattr__(
            self,
            "fatores_temperatura",
            _validate_items(
                self.fatores_temperatura,
                TemperatureCorrectionFactor,
                "fatores_temperatura",
            ),
        )
        object.__setattr__(
            self,
            "fatores_agrupamento",
            _validate_items(
                self.fatores_agrupamento,
                GroupingCorrectionFactor,
                "fatores_agrupamento",
            ),
        )
        object.__setattr__(
            self,
            "mapeamentos_metodo_instalacao",
            _validate_items(
                self.mapeamentos_metodo_instalacao,
                InstallationMethodMapping,
                "mapeamentos_metodo_instalacao",
            ),
        )
        self._validate_section_catalog()
        self._validate_duplicate_keys()
        self._validate_metadata_presence()
        self._validate_supported_criteria_coverage()

    def missing_required_parameter_groups(self) -> tuple[str, ...]:
        """Return missing groups required for professional conductor sizing."""

        missing: list[str] = []
        if self.metadata is None:
            missing.append("metadados")
        if not self.criterios_suportados:
            missing.append("criterios suportados")
        if not self.secoes_normalizadas:
            missing.append("secoes normalizadas")
        if not self.tabela_capacidade:
            missing.append("tabela de capacidade de conducao")
        if not self.secoes_minimas:
            missing.append("secoes minimas")
        if not self.fatores_temperatura:
            missing.append("fatores de temperatura")
        if not self.fatores_agrupamento:
            missing.append("fatores de agrupamento")
        if not self.mapeamentos_metodo_instalacao:
            missing.append("mapeamentos de metodo de instalacao")
        return tuple(missing)

    def has_complete_structure(self) -> bool:
        """Return whether every required parameter group is present."""

        return not self.missing_required_parameter_groups()

    def has_only_professional_data(self) -> bool:
        """Return whether all parametrized records are marked professional."""

        records = self._all_records_with_data_source()
        return bool(records) and all(record.dados_profissionais for record in records)

    def is_demonstrative(self) -> bool:
        """Return whether the parameter set is explicitly demonstrative."""

        return (
            self.metadata is not None
            and self.metadata.tipo == ConductorParameterDataKind.DEMONSTRATIVO
        )

    def is_official_licensed(self) -> bool:
        """Return whether the parameter set declares official/licensed data."""

        return (
            self.metadata is not None
            and self.metadata.tipo == ConductorParameterDataKind.OFICIAL_LICENCIADO
        )

    def allows_professional_use(self) -> bool:
        """Return whether the set is complete and suitable for professional use."""

        return (
            self.is_official_licensed()
            and self.has_complete_structure()
            and self.has_only_professional_data()
        )

    def _validate_section_catalog(self) -> None:
        _ensure_unique(
            (section.valor for section in self.secoes_normalizadas),
            "secoes_normalizadas contem secoes duplicadas.",
        )
        catalog_values = {section.valor for section in self.secoes_normalizadas}
        if not catalog_values:
            return

        for row in self.tabela_capacidade:
            if row.secao.valor not in catalog_values:
                msg = "tabela_capacidade contem secao fora do catalogo normalizado."
                raise DomainValidationError(msg)

        for rule in self.secoes_minimas:
            if rule.secao_minima.valor not in catalog_values:
                msg = "secoes_minimas contem secao fora do catalogo normalizado."
                raise DomainValidationError(msg)

    def _validate_duplicate_keys(self) -> None:
        _ensure_unique(
            (
                (
                    row.material,
                    row.tipo_isolacao,
                    row.metodo_instalacao,
                    row.numero_condutores_carregados,
                    row.tipo_instalacao,
                    row.secao.valor,
                )
                for row in self.tabela_capacidade
            ),
            "tabela_capacidade contem linhas duplicadas.",
        )
        _ensure_unique(
            ((rule.tipo_circuito, rule.material) for rule in self.secoes_minimas),
            "secoes_minimas contem regras duplicadas.",
        )
        _ensure_unique(
            (
                (factor.tipo_isolacao, factor.temperatura_ambiente_c)
                for factor in self.fatores_temperatura
            ),
            "fatores_temperatura contem fatores duplicados.",
        )
        _ensure_unique(
            (factor.numero_circuitos_agrupados for factor in self.fatores_agrupamento),
            "fatores_agrupamento contem fatores duplicados.",
        )
        _ensure_unique(
            (
                (mapping.metodo_instalacao, mapping.tipo_instalacao)
                for mapping in self.mapeamentos_metodo_instalacao
            ),
            "mapeamentos_metodo_instalacao contem mapeamentos duplicados.",
        )
        _ensure_unique(
            (
                (
                    criterion.tipo_circuito,
                    criterion.material,
                    criterion.tipo_isolacao,
                    criterion.metodo_instalacao,
                    criterion.numero_condutores_carregados,
                    criterion.tipo_instalacao,
                )
                for criterion in self.criterios_suportados
            ),
            "criterios_suportados contem criterios duplicados.",
        )

    def _validate_metadata_presence(self) -> None:
        if self.metadata is not None or not self._has_any_parameter_data():
            return

        msg = "conjunto de parametros de condutores exige metadados."
        raise DomainValidationError(msg)

    def _validate_supported_criteria_coverage(self) -> None:
        if not self.criterios_suportados:
            return

        for criterion in self.criterios_suportados:
            if not self._has_ampacity_for(criterion):
                msg = "tabela_capacidade incompleta para os criterios " "suportados."
                raise DomainValidationError(msg)

            if not self._has_minimum_section_for(criterion):
                msg = "secoes_minimas incompleta para os criterios suportados."
                raise DomainValidationError(msg)

            if not self._has_temperature_factor_for(criterion):
                msg = "fatores_temperatura incompleto para os criterios " "suportados."
                raise DomainValidationError(msg)

            if not self._has_method_mapping_for(criterion):
                msg = (
                    "mapeamentos_metodo_instalacao incompleto para os "
                    "criterios suportados."
                )
                raise DomainValidationError(msg)

    def _all_records_with_data_source(self) -> tuple[_HasDataSource, ...]:
        return (
            *self.tabela_capacidade,
            *self.secoes_minimas,
            *self.fatores_temperatura,
            *self.fatores_agrupamento,
            *self.mapeamentos_metodo_instalacao,
        )

    def _has_any_parameter_data(self) -> bool:
        return any(
            (
                self.criterios_suportados,
                self.secoes_normalizadas,
                self.tabela_capacidade,
                self.secoes_minimas,
                self.fatores_temperatura,
                self.fatores_agrupamento,
                self.mapeamentos_metodo_instalacao,
            )
        )

    def _has_ampacity_for(self, criterion: SupportedConductorCriterion) -> bool:
        return any(
            row.material == criterion.material
            and row.tipo_isolacao == criterion.tipo_isolacao
            and row.metodo_instalacao == criterion.metodo_instalacao
            and row.numero_condutores_carregados
            == criterion.numero_condutores_carregados
            and row.tipo_instalacao == criterion.tipo_instalacao
            for row in self.tabela_capacidade
        )

    def _has_minimum_section_for(
        self,
        criterion: SupportedConductorCriterion,
    ) -> bool:
        return any(
            rule.tipo_circuito == criterion.tipo_circuito
            and rule.material == criterion.material
            for rule in self.secoes_minimas
        )

    def _has_temperature_factor_for(
        self,
        criterion: SupportedConductorCriterion,
    ) -> bool:
        return any(
            factor.tipo_isolacao == criterion.tipo_isolacao
            for factor in self.fatores_temperatura
        )

    def _has_method_mapping_for(self, criterion: SupportedConductorCriterion) -> bool:
        return any(
            mapping.metodo_instalacao == criterion.metodo_instalacao
            and mapping.tipo_instalacao == criterion.tipo_instalacao
            for mapping in self.mapeamentos_metodo_instalacao
        )


def carregar_parametros_condutores(
    *,
    metadata: ConductorParameterSetMetadata,
    criterios_suportados: Sequence[SupportedConductorCriterion],
    secoes_normalizadas: Sequence[BitolaCondutorMM2],
    tabela_capacidade: Sequence[ConductorAmpacityRow],
    secoes_minimas: Sequence[MinimumConductorSectionRule],
    fatores_temperatura: Sequence[TemperatureCorrectionFactor],
    fatores_agrupamento: Sequence[GroupingCorrectionFactor],
    mapeamentos_metodo_instalacao: Sequence[InstallationMethodMapping],
) -> ConductorSizingParameterSet:
    """Load and validate a conductor parameter set from structured records."""

    return ConductorSizingParameterSet(
        metadata=metadata,
        criterios_suportados=tuple(criterios_suportados),
        secoes_normalizadas=tuple(secoes_normalizadas),
        tabela_capacidade=tuple(tabela_capacidade),
        secoes_minimas=tuple(secoes_minimas),
        fatores_temperatura=tuple(fatores_temperatura),
        fatores_agrupamento=tuple(fatores_agrupamento),
        mapeamentos_metodo_instalacao=tuple(mapeamentos_metodo_instalacao),
    )


def _validate_instance(
    value: object, expected_type: type[object], field_name: str
) -> None:
    if not isinstance(value, expected_type):
        msg = f"{field_name} deve ser uma instancia de {expected_type.__name__}."
        raise DomainValidationError(msg)


def _validate_items[T](
    value: object,
    expected_type: type[T],
    field_name: str,
) -> tuple[T, ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        msg = f"{field_name} deve ser uma sequencia."
        raise DomainValidationError(msg)

    items: list[T] = []
    for item in value:
        if not isinstance(item, expected_type):
            msg = f"{field_name} contem item invalido."
            raise DomainValidationError(msg)
        items.append(item)

    return tuple(items)


def _normalize_data_source(record: _HasDataSource) -> None:
    object.__setattr__(
        record,
        "fonte_dados",
        validate_required_text(record.fonte_dados, "fonte_dados"),
    )
    if not isinstance(record.dados_profissionais, bool):
        msg = "dados_profissionais deve ser booleano."
        raise DomainValidationError(msg)


def _validate_positive_decimal(value: object, field_name: str) -> Decimal:
    decimal_value = _coerce_decimal(value, field_name)
    if decimal_value <= 0:
        msg = f"{field_name} deve ser maior que zero."
        raise DomainValidationError(msg)
    return decimal_value


def _coerce_decimal(value: object, field_name: str) -> Decimal:
    if isinstance(value, bool):
        msg = f"{field_name} deve ser numerico."
        raise DomainValidationError(msg)

    try:
        decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        msg = f"{field_name} deve ser numerico."
        raise DomainValidationError(msg) from exc

    if not decimal_value.is_finite():
        msg = f"{field_name} deve ser finito."
        raise DomainValidationError(msg)

    return decimal_value


def _ensure_unique(values: Iterable[object], error_message: str) -> None:
    seen: set[object] = set()
    for value in values:
        if value in seen:
            raise DomainValidationError(error_message)
        seen.add(value)


EMPTY_CONDUCTOR_SIZING_PARAMETER_SET = ConductorSizingParameterSet()
