"""Safe presentation policy for unexpected errors.

This module centralizes user-facing messages for unexpected failures. It keeps
specific validation errors outside this policy and prevents raw exception
details from reaching the interface.
"""

from __future__ import annotations

import logging
from enum import StrEnum

LOGGER = logging.getLogger(__name__)


class PresentationOperation(StrEnum):
    """Stable identifiers for user-triggered presentation operations."""

    GENERATE_RESULTS = "generate_results"
    SUGGEST_PHASE_BALANCE = "suggest_phase_balance"
    IMPORT_PROJECT_JSON = "import_project_json"
    EXPORT_PROJECT_JSON = "export_project_json"
    EXPORT_CSV = "export_csv"
    EXPORT_MEMORIAL_PDF = "export_memorial_pdf"
    EXPORT_VOLTAGE_DROP_PDF = "export_voltage_drop_pdf"
    EXPORT_MARKDOWN = "export_markdown"
    RENDER_MEMORIAL = "render_memorial"
    RENDER_MATERIALS = "render_materials"
    RENDER_CONSOLIDATED_REPORT = "render_consolidated_report"
    RENDER_REVIEW = "render_review"


_SAFE_UNEXPECTED_ERROR_MESSAGES: dict[PresentationOperation, str] = {
    PresentationOperation.GENERATE_RESULTS: (
        "Não foi possível gerar os resultados por um erro inesperado. "
        "Os dados cadastrados foram preservados. Tente novamente."
    ),
    PresentationOperation.SUGGEST_PHASE_BALANCE: (
        "Não foi possível exibir a sugestão de balanceamento por um erro "
        "inesperado. As correntes calculadas e o editor manual continuam disponíveis."
    ),
    PresentationOperation.IMPORT_PROJECT_JSON: (
        "Não foi possível importar o arquivo JSON por um erro inesperado. "
        "O projeto atual foi preservado."
    ),
    PresentationOperation.EXPORT_PROJECT_JSON: (
        "Não foi possível preparar o arquivo JSON para download por um erro "
        "inesperado. Nenhum arquivo foi gerado."
    ),
    PresentationOperation.EXPORT_CSV: (
        "Não foi possível preparar as tabelas CSV por um erro inesperado. "
        "Nenhum arquivo CSV foi gerado."
    ),
    PresentationOperation.EXPORT_MARKDOWN: (
        "Não foi possível preparar a saída Markdown por um erro inesperado."
    ),
    PresentationOperation.EXPORT_VOLTAGE_DROP_PDF: (
        "Não foi possível preparar o PDF de queda de tensão. "
        "Os dados salvos e a tabela continuam disponíveis."
    ),
    PresentationOperation.EXPORT_MEMORIAL_PDF: (
        "Não foi possível preparar o PDF do memorial. "
        "O memorial na tela continua disponível."
    ),
    PresentationOperation.RENDER_MEMORIAL: (
        "Não foi possível exibir o memorial por um erro inesperado. "
        "Os dados do projeto foram preservados."
    ),
    PresentationOperation.RENDER_MATERIALS: (
        "Não foi possível exibir a lista de materiais por um erro inesperado. "
        "Os dados do projeto foram preservados."
    ),
    PresentationOperation.RENDER_CONSOLIDATED_REPORT: (
        "Não foi possível exibir o relatório consolidado por um erro inesperado. "
        "Os dados do projeto foram preservados."
    ),
    PresentationOperation.RENDER_REVIEW: (
        "Não foi possível exibir a revisão do projeto por um erro inesperado. "
        "Os resultados calculados foram preservados."
    ),
}

_FALLBACK_SAFE_UNEXPECTED_ERROR_MESSAGE = (
    "Não foi possível concluir esta ação por um erro inesperado. "
    "Os dados atuais foram preservados. Tente novamente."
)


def safe_unexpected_error_message(operation: PresentationOperation) -> str:
    """Return a safe user-facing message for an unexpected operation failure."""

    return _SAFE_UNEXPECTED_ERROR_MESSAGES.get(
        operation,
        _FALLBACK_SAFE_UNEXPECTED_ERROR_MESSAGE,
    )


def log_unexpected_presentation_error(
    operation: PresentationOperation,
    exc: Exception,
    *,
    logger: logging.Logger = LOGGER,
) -> None:
    """Log an unexpected presentation error with sensitive details suppressed."""

    # The exception object is intentionally not logged. Its type, message,
    # traceback and paths can contain user input, tokens or local details.
    _ = exc
    logger.error(
        "Unexpected presentation error. operation=%s details_suppressed=true",
        operation.value,
    )
