"""Operational collection limits shared by Streamlit state and JSON import."""

MAX_JSON_ENVIRONMENTS = 100
MAX_JSON_LOADS_PER_ENVIRONMENT = 100
MAX_JSON_TOTAL_LOADS = 500

__all__ = [
    "MAX_JSON_ENVIRONMENTS",
    "MAX_JSON_LOADS_PER_ENVIRONMENT",
    "MAX_JSON_TOTAL_LOADS",
]
