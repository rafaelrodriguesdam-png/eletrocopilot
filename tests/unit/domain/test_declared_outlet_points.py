"""Structural boundaries for declared outlet points and analogy evidence."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from eletrocopilot.application.dto import AmbienteDTO, ProjetoDTO
from eletrocopilot.application.use_cases import CriarProjetoResidencial
from eletrocopilot.domain.entities import Ambiente
from eletrocopilot.domain.exceptions import DomainValidationError
from eletrocopilot.domain.numeric_safety import MAX_LOAD_QUANTITY
from eletrocopilot.domain.value_objects import AreaM2


@pytest.mark.parametrize("value", [True, False, 0, -1, 1.5, "4", MAX_LOAD_QUANTITY + 1])
def test_domain_rejects_invalid_point_count(value: object) -> None:
    with pytest.raises(DomainValidationError, match="pontos TUG"):
        Ambiente(
            nome="Sala",
            area_m2=AreaM2(Decimal("12")),
            quantidade_pontos_tug_prevista=value,  # type: ignore[arg-type]
        )


@pytest.mark.parametrize("value", [True, False, 0, -1, 1.5, "4", MAX_LOAD_QUANTITY + 1])
def test_dto_rejects_invalid_point_count(value: object) -> None:
    with pytest.raises(ValidationError):
        AmbienteDTO.model_validate(
            {"nome": "Sala", "area_m2": "12", "quantidade_pontos_tug_prevista": value}
        )


def test_declared_fields_survive_use_case_and_normalize_justification() -> None:
    dto = ProjetoDTO(
        nome="Casa",
        ambientes=[
            AmbienteDTO(
                nome="Sala",
                area_m2=Decimal("12"),
                quantidade_pontos_tug_prevista=MAX_LOAD_QUANTITY,
                justificativa_analogia="  Uso funcional declarado  ",
            )
        ],
    )
    ambiente = CriarProjetoResidencial().executar(dto).ambientes[0]
    assert ambiente.quantidade_pontos_tug_prevista == MAX_LOAD_QUANTITY
    assert ambiente.justificativa_analogia == "Uso funcional declarado"


def test_empty_justification_is_preserved_as_missing_for_engine_review() -> None:
    ambiente = Ambiente(
        nome="Local", area_m2=AreaM2(Decimal("8")), justificativa_analogia="   "
    )
    assert ambiente.justificativa_analogia is None


@pytest.mark.parametrize("value", [123, "x" * 501])
def test_domain_rejects_invalid_justification(value: object) -> None:
    with pytest.raises(DomainValidationError):
        Ambiente(
            nome="Local",
            area_m2=AreaM2(Decimal("8")),
            justificativa_analogia=value,  # type: ignore[arg-type]
        )
