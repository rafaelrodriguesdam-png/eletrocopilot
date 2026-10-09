"""Domain enumerations used by entities and DTOs."""

from enum import StrEnum


class TipoProjeto(StrEnum):
    """Supported project types for the current product scope."""

    RESIDENCIAL = "residencial"


class TipoAmbiente(StrEnum):
    """Functional residential environment categories.

    The enum describes room use. Normative behavior remains in the standards
    policies rather than in the domain taxonomy.
    """

    AREA_SERVICO = "area_servico"
    BANHEIRO = "banheiro"
    COPA = "copa"
    COPA_COZINHA = "copa_cozinha"
    COZINHA = "cozinha"
    COZINHA_AREA_SERVICO = "cozinha_area_servico"
    ANALOGO_COZINHA_SERVICO = "analogo_cozinha_servico"
    DORMITORIO = "dormitorio"
    GARAGEM = "garagem"
    LAVANDERIA = "lavanderia"
    SALA = "sala"
    VARANDA = "varanda"
    OUTRO = "outro"


class TipoCarga(StrEnum):
    """High-level declared load categories.

    Classification is descriptive here. Engineering calculations decide which
    categories they can process.
    """

    ILUMINACAO = "iluminacao"
    TUG = "tug"
    TUE = "tue"
    EQUIPAMENTO_ESPECIFICO = "equipamento_especifico"
    OUTRA = "outra"


class TipoCircuito(StrEnum):
    """Logical circuit categories suggested by the engineering engine."""

    ILUMINACAO = "iluminacao"
    TOMADAS_USO_GERAL = "tomadas_uso_geral"
    USO_ESPECIFICO = "uso_especifico"


class FaseAlimentacao(StrEnum):
    """Stable phase identifiers declared by the project."""

    FASE_1 = "fase_1"
    FASE_2 = "fase_2"
    FASE_3 = "fase_3"


class TipoSistemaAlimentacao(StrEnum):
    """Supply type derived from the number of available phases."""

    MONOFASICO = "monofasico"
    BIFASICO = "bifasico"
    TRIFASICO = "trifasico"


class OrigemDadosAlimentacao(StrEnum):
    """Controlled origin of supply-system input data."""

    DECLARADA_USUARIO = "declarada_usuario"
    EXEMPLO_ACADEMICO = "exemplo_academico"


class MaterialCondutor(StrEnum):
    """Supported conductor material categories for future sizing."""

    COBRE = "cobre"
    ALUMINIO = "aluminio"


class TipoIsolacao(StrEnum):
    """Supported conductor insulation families for future sizing."""

    PVC = "pvc"
    EPR = "epr"
    XLPE = "xlpe"


class MetodoInstalacao(StrEnum):
    """Installation method categories captured before conductor sizing.

    These are internal categories for data collection. Mapping them to specific
    normative table rows belongs to the future conductor-sizing phase.
    """

    ELETRODUTO_EMBUTIDO = "eletroduto_embutido"
    ELETRODUTO_APARENTE = "eletroduto_aparente"
    BANDEJA = "bandeja"
    DIRETAMENTE_ENTERRADO = "diretamente_enterrado"


class NumeroCondutoresCarregados(StrEnum):
    """Number of current-carrying conductors considered by future sizing."""

    DOIS = "dois"
    TRES = "tres"


class TipoInstalacao(StrEnum):
    """Physical installation environment for conductor-routing criteria."""

    INTERNA = "interna"
    EXTERNA = "externa"
    ENTERRADA = "enterrada"
