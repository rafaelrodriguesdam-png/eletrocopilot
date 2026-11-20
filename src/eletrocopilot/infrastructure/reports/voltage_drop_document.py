"""Immutable, already formatted report input; independent of the UI and engine."""

from __future__ import annotations

from dataclasses import dataclass

VOLTAGE_DROP_PDF_FILE_NAME = "memorial-queda-tensao-trechos.pdf"
VOLTAGE_DROP_PDF_NOTICE = (
    "Estimativa acadêmica somente do trecho quadro-carga equivalente. "
    "Não representa queda acumulada da instalação, conformidade com a NBR 5410 "
    "ou seleção final de cabo."
)


@dataclass(frozen=True, slots=True)
class VoltageDropReportSection:
    title: str
    fields: tuple[tuple[str, str], ...]


@dataclass(frozen=True, slots=True)
class VoltageDropReportCircuit:
    identifier: str
    summary: tuple[tuple[str, str], ...]
    effective_inputs: tuple[tuple[str, str], ...] = ()
    steps: tuple[VoltageDropReportSection, ...] = ()


@dataclass(frozen=True, slots=True)
class VoltageDropDocument:
    project_name: str
    circuits: tuple[VoltageDropReportCircuit, ...]
    orphan_identifiers: tuple[str, ...] = ()
