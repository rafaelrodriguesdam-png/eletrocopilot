"""Stable version identity for the deterministic engineering engine."""

from eletrocopilot import __version__
from eletrocopilot.engineering.provenance.models import EngineProvenance

ENGINE_ID = "eletrocopilot"
ENGINE_BUILD = "engineering-core-1"

CURRENT_ENGINE_PROVENANCE = EngineProvenance(
    engine_id=ENGINE_ID,
    engine_version=__version__,
    engine_build=ENGINE_BUILD,
)

__all__ = [
    "CURRENT_ENGINE_PROVENANCE",
    "ENGINE_BUILD",
    "ENGINE_ID",
]
