"""Version and scope metadata for ABNT NBR 5410 MVP policies."""

from datetime import date

REFERENCE = "ABNT NBR 5410"
STANDARD_EDITION = "ABNT NBR 5410:2004 Versao Corrigida:2008"
STANDARD_PUBLICATION_DATE = date(2004, 9, 30)
STANDARD_CORRECTION_DATE = date(2008, 3, 17)
STANDARD_SOURCE_NAME = "ABNT Catalogo"
STANDARD_SOURCE_URL = "https://www.abntcatalogo.com.br/norma.aspx?ID=10146"
STANDARD_METADATA_CHECKED_AT = date(2026, 7, 9)

POLICY_VERSION = "EletroCopilot NBR5410 residencial MVP v0.8"
LOAD_FORECAST_IMPLEMENTED = True
FULL_STANDARD_IMPLEMENTED = False

IMPLEMENTED_CAPABILITIES: frozenset[str] = frozenset(
    {
        "corrente_aparente_circuito",
        "divisao_logica_circuitos",
        "governanca_carga_dados_condutores",
        "potencia_minima_iluminacao",
        "potencia_total_cargas_especificas",
        "preparacao_dimensionamento_condutores",
        "parametrizacao_condutores_estruturada",
        "selecao_preliminar_condutores_parametrizada",
        "previsao_carga_ambiente",
        "previsao_carga_projeto",
        "quantidade_minima_tug",
        "potencia_minima_tug",
    }
)
