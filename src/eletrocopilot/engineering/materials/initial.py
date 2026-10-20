"""Initial preliminary material list assembly.

The list organizes already-calculated safe data. It does not perform new
normative calculations and does not produce a final purchase list.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from eletrocopilot.domain.entities import Carga, Projeto
from eletrocopilot.domain.enums import TipoCarga
from eletrocopilot.domain.validation import validate_required_text
from eletrocopilot.engineering.circuits import CircuitDivisionResult
from eletrocopilot.engineering.currents import CircuitCurrentCalculationResult
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import ProjectLoadForecastResult
from eletrocopilot.engineering.memorial.initial import (
    ConductorSizingMemorialStatus,
)

PRELIMINARY_NOTICE = (
    "Lista preliminar baseada apenas nos resultados deterministicos ja "
    "calculados com seguranca. Nao substitui levantamento final, lista de "
    "compra definitiva ou validacao profissional."
)

MATERIAL_LIST_LIMITATIONS = (
    "A NBR 5410 completa nao esta implementada.",
    "Cabos com bitola final dependem de dimensionamento futuro de condutores.",
    "Disjuntores e dispositivos de protecao dependem de fase futura especifica.",
    "DR, DPS e eletrodutos nao sao dimensionados nesta fase.",
    "Quadro de distribuicao nao e dimensionado nesta fase.",
    "A lista nao gera PDF, nao usa IA, nao acessa banco e nao acessa interface.",
)


class MaterialListItemType(StrEnum):
    """Categories supported by the initial material list."""

    PONTO_ILUMINACAO = "ponto_iluminacao"
    PONTO_TUG = "ponto_tug"
    CARGA_ESPECIFICA = "carga_especifica"
    CIRCUITO_SUGERIDO = "circuito_sugerido"


@dataclass(frozen=True, slots=True)
class PreliminaryMaterialItem:
    """Preliminary item that can be listed without final sizing."""

    tipo: MaterialListItemType
    descricao: str
    quantidade: int
    unidade: str
    origem: str
    ambiente: str | None = None
    circuito: str | None = None
    observacao: str | None = None
    material_final: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.tipo, MaterialListItemType):
            msg = "tipo deve ser MaterialListItemType."
            raise EngineeringCalculationError(msg)
        object.__setattr__(
            self,
            "descricao",
            validate_required_text(self.descricao, "descricao"),
        )
        if not isinstance(self.quantidade, int) or self.quantidade <= 0:
            msg = "quantidade deve ser inteiro positivo."
            raise EngineeringCalculationError(msg)
        object.__setattr__(
            self,
            "unidade",
            validate_required_text(self.unidade, "unidade"),
        )
        object.__setattr__(
            self,
            "origem",
            validate_required_text(self.origem, "origem"),
        )
        _validate_optional_text(self.ambiente, "ambiente")
        _validate_optional_text(self.circuito, "circuito")
        _validate_optional_text(self.observacao, "observacao")
        if self.material_final:
            msg = "itens da lista inicial nao podem ser marcados como material final."
            raise EngineeringCalculationError(msg)


@dataclass(frozen=True, slots=True)
class ConductorMaterialBlockObservation:
    """Conductor-related block shown in the preliminary material list."""

    identificacao_circuito: str
    motivo: str
    mensagem: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "identificacao_circuito",
            validate_required_text(
                self.identificacao_circuito,
                "identificacao_circuito",
            ),
        )
        object.__setattr__(
            self,
            "motivo",
            validate_required_text(self.motivo, "motivo"),
        )
        object.__setattr__(
            self,
            "mensagem",
            validate_required_text(self.mensagem, "mensagem"),
        )


@dataclass(frozen=True, slots=True)
class PendingMaterialItem:
    """Item intentionally excluded until a future engineering phase."""

    descricao: str
    motivo: str

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "descricao",
            validate_required_text(self.descricao, "descricao"),
        )
        object.__setattr__(
            self,
            "motivo",
            validate_required_text(self.motivo, "motivo"),
        )


@dataclass(frozen=True, slots=True)
class InitialMaterialList:
    """Structured preliminary material list for the MVP."""

    projeto: Projeto
    aviso_preliminar: str
    itens_preliminares: tuple[PreliminaryMaterialItem, ...]
    observacoes_condutores: tuple[ConductorMaterialBlockObservation, ...]
    itens_pendentes: tuple[PendingMaterialItem, ...]
    limitacoes: tuple[str, ...]


def gerar_lista_materiais_inicial(
    *,
    projeto: Projeto,
    previsao_carga: ProjectLoadForecastResult,
    divisao_circuitos: CircuitDivisionResult,
    correntes_circuitos: CircuitCurrentCalculationResult,
    status_dimensionamento_condutores: Sequence[ConductorSizingMemorialStatus],
) -> InitialMaterialList:
    """Build a preliminary material list from already-calculated results."""

    statuses = _validate_inputs(
        projeto,
        previsao_carga,
        divisao_circuitos,
        correntes_circuitos,
        status_dimensionamento_condutores,
    )

    return InitialMaterialList(
        projeto=projeto,
        aviso_preliminar=PRELIMINARY_NOTICE,
        itens_preliminares=(
            *_build_lighting_items(previsao_carga),
            *_build_tug_items(previsao_carga),
            *_build_specific_load_items(projeto),
            *_build_circuit_items(divisao_circuitos, correntes_circuitos),
        ),
        observacoes_condutores=_build_conductor_observations(statuses),
        itens_pendentes=_build_pending_items(),
        limitacoes=MATERIAL_LIST_LIMITATIONS,
    )


def _validate_inputs(
    projeto: Projeto,
    previsao_carga: ProjectLoadForecastResult,
    divisao_circuitos: CircuitDivisionResult,
    correntes_circuitos: CircuitCurrentCalculationResult,
    status_dimensionamento_condutores: Sequence[ConductorSizingMemorialStatus],
) -> tuple[ConductorSizingMemorialStatus, ...]:
    if not isinstance(projeto, Projeto):
        msg = "projeto deve ser Projeto."
        raise EngineeringCalculationError(msg)
    if not isinstance(previsao_carga, ProjectLoadForecastResult):
        msg = "previsao_carga deve ser ProjectLoadForecastResult."
        raise EngineeringCalculationError(msg)
    if not isinstance(divisao_circuitos, CircuitDivisionResult):
        msg = "divisao_circuitos deve ser CircuitDivisionResult."
        raise EngineeringCalculationError(msg)
    if not isinstance(correntes_circuitos, CircuitCurrentCalculationResult):
        msg = "correntes_circuitos deve ser CircuitCurrentCalculationResult."
        raise EngineeringCalculationError(msg)

    if previsao_carga.projeto.id != projeto.id:
        msg = "previsao_carga pertence a outro projeto."
        raise EngineeringCalculationError(msg)
    if divisao_circuitos.projeto.id != projeto.id:
        msg = "divisao_circuitos pertence a outro projeto."
        raise EngineeringCalculationError(msg)

    circuit_ids = {circuito.identificacao for circuito in divisao_circuitos.circuitos}
    current_ids = {corrente.identificacao for corrente in correntes_circuitos.circuitos}
    if circuit_ids != current_ids:
        msg = "correntes_circuitos nao corresponde aos circuitos sugeridos."
        raise EngineeringCalculationError(msg)

    statuses = _validate_status_sequence(status_dimensionamento_condutores)
    status_ids = {status.identificacao_circuito for status in statuses}
    if status_ids != circuit_ids:
        msg = "status_dimensionamento_condutores nao cobre todos os circuitos."
        raise EngineeringCalculationError(msg)

    return statuses


def _validate_status_sequence(
    values: Sequence[ConductorSizingMemorialStatus],
) -> tuple[ConductorSizingMemorialStatus, ...]:
    if isinstance(values, (str, bytes)):
        msg = "status_dimensionamento_condutores deve ser uma sequencia."
        raise EngineeringCalculationError(msg)

    result: list[ConductorSizingMemorialStatus] = []
    for value in values:
        if not isinstance(value, ConductorSizingMemorialStatus):
            msg = "status_dimensionamento_condutores contem item invalido."
            raise EngineeringCalculationError(msg)
        result.append(value)
    return tuple(result)


def _build_lighting_items(
    previsao_carga: ProjectLoadForecastResult,
) -> tuple[PreliminaryMaterialItem, ...]:
    return tuple(
        PreliminaryMaterialItem(
            tipo=MaterialListItemType.PONTO_ILUMINACAO,
            descricao=f"Ponto logico preliminar de iluminacao - {result.ambiente.nome}",
            quantidade=1,
            unidade="ponto logico",
            origem="previsao_minima_iluminacao",
            ambiente=result.ambiente.nome,
            observacao=(
                "Representa ambiente com previsao minima de iluminacao; nao "
                "define quantidade final de luminarias ou comandos."
            ),
        )
        for result in previsao_carga.ambientes
    )


def _build_tug_items(
    previsao_carga: ProjectLoadForecastResult,
) -> tuple[PreliminaryMaterialItem, ...]:
    return tuple(
        PreliminaryMaterialItem(
            tipo=MaterialListItemType.PONTO_TUG,
            descricao=(
                f"Pontos declarados de TUG - {result.ambiente.nome}"
                if result.origem_quantidade_tug == "declarada"
                else f"Pontos minimos de TUG - {result.ambiente.nome}"
            ),
            quantidade=result.quantidade_tug,
            unidade="ponto",
            origem=(
                "pontos_tug_declarados"
                if result.origem_quantidade_tug == "declarada"
                else "previsao_minima_tug"
            ),
            ambiente=result.ambiente.nome,
            observacao=(
                "Quantidade declarada; posicionamento fisico e "
                "especificacao final dos mecanismos permanecem pendentes."
                if result.origem_quantidade_tug == "declarada"
                else "Quantidade minima prevista; posicionamento fisico e "
                "especificacao final dos mecanismos permanecem pendentes."
            ),
        )
        for result in previsao_carga.ambientes
    )


def _build_specific_load_items(projeto: Projeto) -> tuple[PreliminaryMaterialItem, ...]:
    items: list[PreliminaryMaterialItem] = []
    for ambiente in projeto.ambientes:
        for carga in ambiente.cargas:
            if carga.tipo not in {TipoCarga.TUE, TipoCarga.EQUIPAMENTO_ESPECIFICO}:
                continue
            items.append(_build_specific_load_item(carga, ambiente.nome))
    return tuple(items)


def _build_specific_load_item(
    carga: Carga,
    ambiente_nome: str,
) -> PreliminaryMaterialItem:
    return PreliminaryMaterialItem(
        tipo=MaterialListItemType.CARGA_ESPECIFICA,
        descricao=f"Carga especifica/TUE - {carga.nome}",
        quantidade=carga.quantidade,
        unidade="unidade",
        origem="carga_declarada",
        ambiente=ambiente_nome,
        observacao=(
            "Potencia aparente total declarada: "
            f"{carga.potencia_total_va().valor} VA."
        ),
    )


def _build_circuit_items(
    divisao_circuitos: CircuitDivisionResult,
    correntes_circuitos: CircuitCurrentCalculationResult,
) -> tuple[PreliminaryMaterialItem, ...]:
    current_by_id = {
        corrente.identificacao: corrente for corrente in correntes_circuitos.circuitos
    }
    return tuple(
        PreliminaryMaterialItem(
            tipo=MaterialListItemType.CIRCUITO_SUGERIDO,
            descricao=(
                f"Circuito sugerido {circuito.identificacao} "
                f"({circuito.tipo.value})"
            ),
            quantidade=1,
            unidade="circuito sugerido",
            origem="divisao_logica_circuitos",
            circuito=circuito.identificacao,
            observacao=(
                "Potencia total: "
                f"{circuito.potencia_total.valor} VA; corrente aparente: "
                f"{current_by_id[circuito.identificacao].corrente.valor} A. "
                "Nao define disjuntor, cabo ou eletroduto."
            ),
        )
        for circuito in divisao_circuitos.circuitos
    )


def _build_conductor_observations(
    statuses: tuple[ConductorSizingMemorialStatus, ...],
) -> tuple[ConductorMaterialBlockObservation, ...]:
    return tuple(
        ConductorMaterialBlockObservation(
            identificacao_circuito=status.identificacao_circuito,
            motivo=status.motivo,
            mensagem=status.mensagem,
        )
        for status in statuses
    )


def _build_pending_items() -> tuple[PendingMaterialItem, ...]:
    return (
        PendingMaterialItem(
            descricao="Cabos com bitola final",
            motivo="dependem de dimensionamento final de condutores.",
        ),
        PendingMaterialItem(
            descricao="Disjuntores definitivos",
            motivo="dependem de fase futura de protecao.",
        ),
        PendingMaterialItem(
            descricao="DR e DPS",
            motivo="dependem de criterios ainda nao implementados.",
        ),
        PendingMaterialItem(
            descricao="Eletrodutos",
            motivo="dependem de roteamento, ocupacao e criterios futuros.",
        ),
        PendingMaterialItem(
            descricao="Quadro de distribuicao dimensionado",
            motivo="depende de circuitos, protecoes e reserva tecnica futuros.",
        ),
        PendingMaterialItem(
            descricao="Dispositivos de protecao complementares",
            motivo="dependem de fases futuras de coordenacao e seguranca.",
        ),
    )


def _validate_optional_text(value: str | None, field_name: str) -> None:
    if value is None:
        return
    validate_required_text(value, field_name, max_length=500)
