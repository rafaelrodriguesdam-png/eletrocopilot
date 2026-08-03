"""Immutable models for deterministic normative review findings."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum, StrEnum
from typing import Protocol

_FINDING_ID_PATTERN = re.compile(r"^FND-[A-Z0-9]+(?:-[A-Z0-9]+)*$")
_CAPABILITY_ID_PATTERN = re.compile(r"^CAP-[A-Z0-9]+(?:-[A-Z0-9]+)*$")
_SOURCE_ID_PATTERN = re.compile(r"^SRC-[A-Z0-9]+(?:-[A-Z0-9]+)*$")
_EVIDENCE_ID_PATTERN = re.compile(r"^EVD-[A-Z0-9]+(?:-[A-Z0-9]+)*$")
_ASSUMPTION_ID_PATTERN = re.compile(r"^ASM-[A-Z0-9]+(?:-[A-Z0-9]+)*$")
_DEPENDENCY_ID_PATTERN = re.compile(r"^DEP-[A-Z0-9]+(?:-[A-Z0-9]+)*$")
_SHA256_DIGEST_PATTERN = re.compile(r"^[0-9a-f]{64}$")


class NormativeFindingValidationError(ValueError):
    """Raised when normative review data violates its contract."""


class NormativeFindingStatus(StrEnum):
    """Technical state of one implemented verification."""

    ATENDIDO = "atendido"
    NAO_ATENDIDO = "nao_atendido"
    PENDENTE = "pendente"
    BLOQUEADO = "bloqueado"
    NAO_APLICAVEL = "nao_aplicavel"


class NormativeFindingSeverity(StrEnum):
    """Potential impact if the finding requires action."""

    INFORMATIVA = "informativa"
    BAIXA = "baixa"
    MEDIA = "media"
    ALTA = "alta"
    BLOQUEADORA = "bloqueadora"


class FindingReviewStatus(StrEnum):
    """Human-review lifecycle without normative certification claims."""

    PENDENTE_REVISAO_HUMANA = "pending_human_review"
    EM_REVISAO = "in_review"
    REVISADO_HUMANAMENTE = "human_reviewed"


class NormativeFindingTargetType(StrEnum):
    """Supported target categories for a normative finding."""

    PROJETO = "projeto"
    AMBIENTE = "ambiente"
    CIRCUITO = "circuito"
    CARGA = "carga"
    RULESET = "ruleset"
    RELATORIO = "relatorio"
    SISTEMA = "sistema"


class NormativeSourceStatus(StrEnum):
    """Review state of a controlled normative source reference."""

    ADOTADA = "adotada"
    PENDENTE_REVISAO = "pendente_revisao"
    HISTORICA = "historica"
    FUTURA = "futura"
    FORA_ESCOPO = "fora_escopo"


class NormativeEvidenceKind(StrEnum):
    """Origin category of evidence attached to a finding."""

    ENTRADA = "entrada"
    RESULTADO_MOTOR = "resultado_motor"
    LEDGER = "ledger"
    BLOQUEIO = "bloqueio"
    RULESET = "ruleset"
    FINGERPRINT = "fingerprint"
    RELATORIO = "relatorio"


class BlockingDependencyKind(StrEnum):
    """Dependency categories that can block one verification."""

    DADO = "dado"
    FONTE = "fonte"
    CAPACIDADE = "capacidade"
    PARAMETRIZACAO = "parametrizacao"
    REVISAO_HUMANA = "revisao_humana"


@dataclass(frozen=True, slots=True)
class NormativeFindingTarget:
    """Stable target reference without retaining mutable domain entities."""

    tipo: NormativeFindingTargetType
    identificacao: str
    rotulo: str | None = None

    def __post_init__(self) -> None:
        _require_enum(self.tipo, NormativeFindingTargetType, "tipo do alvo")
        _validate_text(self.identificacao, "identificacao do alvo", max_length=160)
        if self.rotulo is not None:
            _validate_text(self.rotulo, "rotulo do alvo", max_length=160)


@dataclass(frozen=True, slots=True)
class NormativeSourceReference:
    """Controlled source metadata without reproducing licensed normative text."""

    identificacao: str
    titulo: str
    edicao: str
    referencia_controlada: str
    status: NormativeSourceStatus

    def __post_init__(self) -> None:
        _validate_identifier(
            self.identificacao,
            _SOURCE_ID_PATTERN,
            "identificacao da fonte",
        )
        _validate_text(self.titulo, "titulo da fonte", max_length=240)
        _validate_text(self.edicao, "edicao da fonte", max_length=120)
        _validate_text(
            self.referencia_controlada,
            "referencia controlada",
            max_length=240,
        )
        _require_enum(self.status, NormativeSourceStatus, "status da fonte")


@dataclass(frozen=True, slots=True)
class NormativeEvidence:
    """Traceable evidence reference produced outside the review model."""

    identificacao: str
    tipo: NormativeEvidenceKind
    descricao: str
    referencia: str
    sha256_digest: str | None = None

    def __post_init__(self) -> None:
        _validate_identifier(
            self.identificacao,
            _EVIDENCE_ID_PATTERN,
            "identificacao da evidencia",
        )
        _require_enum(self.tipo, NormativeEvidenceKind, "tipo da evidencia")
        _validate_text(self.descricao, "descricao da evidencia", max_length=500)
        _validate_text(self.referencia, "referencia da evidencia", max_length=240)
        if self.sha256_digest is not None and not _SHA256_DIGEST_PATTERN.fullmatch(
            self.sha256_digest
        ):
            raise NormativeFindingValidationError(
                "sha256_digest deve conter 64 caracteres hexadecimais minusculos."
            )


@dataclass(frozen=True, slots=True)
class NormativeAssumption:
    """Explicit assumption that limits the interpretation of one finding."""

    identificacao: str
    descricao: str

    def __post_init__(self) -> None:
        _validate_identifier(
            self.identificacao,
            _ASSUMPTION_ID_PATTERN,
            "identificacao da hipotese",
        )
        _validate_text(self.descricao, "descricao da hipotese", max_length=500)


@dataclass(frozen=True, slots=True)
class BlockingDependency:
    """Missing input, source or capability that prevents a verification."""

    identificacao: str
    tipo: BlockingDependencyKind
    descricao: str

    def __post_init__(self) -> None:
        _validate_identifier(
            self.identificacao,
            _DEPENDENCY_ID_PATTERN,
            "identificacao da dependencia",
        )
        _require_enum(self.tipo, BlockingDependencyKind, "tipo da dependencia")
        _validate_text(self.descricao, "descricao da dependencia", max_length=500)


@dataclass(frozen=True, slots=True)
class NormativeFinding:
    """Immutable and deterministically ordered normative review finding.

    ``ATENDIDO`` means only that the implemented verification passed inside its
    declared scope. It is not a certificate or a claim of complete normative
    conformity.
    """

    identificacao: str
    capacidade_id: str
    titulo: str
    descricao: str
    status: NormativeFindingStatus
    severidade: NormativeFindingSeverity
    estado_revisao: FindingReviewStatus
    alvo: NormativeFindingTarget
    fontes: tuple[NormativeSourceReference, ...]
    evidencias: tuple[NormativeEvidence, ...]
    hipoteses: tuple[NormativeAssumption, ...] = ()
    dependencias_bloqueantes: tuple[BlockingDependency, ...] = ()

    def __post_init__(self) -> None:
        _validate_identifier(
            self.identificacao,
            _FINDING_ID_PATTERN,
            "identificacao do achado",
        )
        _validate_identifier(
            self.capacidade_id,
            _CAPABILITY_ID_PATTERN,
            "identificacao da capacidade",
        )
        _validate_text(self.titulo, "titulo do achado", max_length=240)
        _validate_text(self.descricao, "descricao do achado", max_length=1000)
        _require_enum(self.status, NormativeFindingStatus, "status do achado")
        _require_enum(
            self.severidade,
            NormativeFindingSeverity,
            "severidade do achado",
        )
        _require_enum(
            self.estado_revisao,
            FindingReviewStatus,
            "estado de revisao",
        )
        if not isinstance(self.alvo, NormativeFindingTarget):
            raise NormativeFindingValidationError(
                "alvo deve ser uma instancia de NormativeFindingTarget."
            )

        fontes = _validate_collection(
            self.fontes,
            NormativeSourceReference,
            "fontes",
            required=True,
        )
        evidencias = _validate_collection(
            self.evidencias,
            NormativeEvidence,
            "evidencias",
            required=True,
        )
        hipoteses = _validate_collection(
            self.hipoteses,
            NormativeAssumption,
            "hipoteses",
        )
        dependencias = _validate_collection(
            self.dependencias_bloqueantes,
            BlockingDependency,
            "dependencias bloqueantes",
        )

        if self.status == NormativeFindingStatus.BLOQUEADO and not dependencias:
            raise NormativeFindingValidationError(
                "achado bloqueado deve possuir dependencia bloqueante."
            )
        if self.status != NormativeFindingStatus.BLOQUEADO and dependencias:
            raise NormativeFindingValidationError(
                "somente achado bloqueado pode possuir dependencia bloqueante."
            )

        object.__setattr__(self, "fontes", fontes)
        object.__setattr__(self, "evidencias", evidencias)
        object.__setattr__(self, "hipoteses", hipoteses)
        object.__setattr__(self, "dependencias_bloqueantes", dependencias)


class _HasIdentification(Protocol):
    @property
    def identificacao(self) -> str:
        # Stable identifier exposed as a read-only protocol attribute.
        ...


def _require_enum[EnumT: Enum](
    value: object,
    enum_type: type[EnumT],
    field_name: str,
) -> EnumT:
    if not isinstance(value, enum_type):
        raise NormativeFindingValidationError(
            f"{field_name} deve ser uma instancia de {enum_type.__name__}."
        )
    return value


def _validate_text(value: object, field_name: str, *, max_length: int) -> str:
    if not isinstance(value, str):
        raise NormativeFindingValidationError(f"{field_name} deve ser texto.")
    if not value:
        raise NormativeFindingValidationError(f"{field_name} nao pode ser vazio.")
    if value != value.strip():
        raise NormativeFindingValidationError(
            f"{field_name} nao pode conter espacos externos."
        )
    if len(value) > max_length:
        raise NormativeFindingValidationError(
            f"{field_name} deve ter no maximo {max_length} caracteres."
        )
    return value


def _validate_identifier(
    value: object,
    pattern: re.Pattern[str],
    field_name: str,
) -> str:
    text = _validate_text(value, field_name, max_length=160)
    if not pattern.fullmatch(text):
        raise NormativeFindingValidationError(f"{field_name} possui formato invalido.")
    return text


def _validate_collection[ItemT: _HasIdentification](
    value: object,
    expected_type: type[ItemT],
    field_name: str,
    *,
    required: bool = False,
) -> tuple[ItemT, ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise NormativeFindingValidationError(f"{field_name} deve ser uma sequencia.")

    items: list[ItemT] = []
    seen: set[str] = set()
    for item in value:
        if not isinstance(item, expected_type):
            raise NormativeFindingValidationError(
                f"{field_name} contem item de tipo invalido."
            )
        if item.identificacao in seen:
            raise NormativeFindingValidationError(
                f"{field_name} contem identificacoes duplicadas."
            )
        seen.add(item.identificacao)
        items.append(item)

    if required and not items:
        raise NormativeFindingValidationError(
            f"{field_name} deve possuir ao menos um item."
        )

    return tuple(sorted(items, key=lambda item: item.identificacao))
