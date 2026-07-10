"""Report rendering adapters."""

from eletrocopilot.infrastructure.reports.markdown import (
    renderizar_memorial_markdown,
)
from eletrocopilot.infrastructure.reports.materials_markdown import (
    renderizar_lista_materiais_markdown,
)

__all__ = [
    "renderizar_lista_materiais_markdown",
    "renderizar_memorial_markdown",
]
