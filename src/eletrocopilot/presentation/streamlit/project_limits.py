"""Operational collection limits shared by Streamlit state and JSON import."""

MAX_JSON_ENVIRONMENTS = 100
MAX_JSON_LOADS_PER_ENVIRONMENT = 100
MAX_JSON_TOTAL_LOADS = 500
# Up to one dedicated circuit per load plus lighting and two outlet groups.
MAX_CIRCUIT_LENGTHS = MAX_JSON_TOTAL_LOADS + 3

__all__ = [
    "MAX_CIRCUIT_LENGTHS",
    "MAX_JSON_ENVIRONMENTS",
    "MAX_JSON_LOADS_PER_ENVIRONMENT",
    "MAX_JSON_TOTAL_LOADS",
]
