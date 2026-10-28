"""Regression tests for user text protection in Markdown reports."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

import pytest

from eletrocopilot.application.dto import AmbienteDTO, CargaDTO, ProjetoDTO
from eletrocopilot.application.use_cases import CriarProjetoResidencial
from eletrocopilot.domain.entities import CriteriosInstalacaoCondutor, Projeto
from eletrocopilot.domain.enums import (
    MaterialCondutor,
    MetodoInstalacao,
    NumeroCondutoresCarregados,
    TipoAmbiente,
    TipoCarga,
    TipoInstalacao,
    TipoIsolacao,
)
from eletrocopilot.engineering.circuits import dividir_circuitos_residenciais
from eletrocopilot.engineering.conductors import (
    dimensionar_condutor_preliminar,
    preparar_dimensionamento_condutor,
)
from eletrocopilot.engineering.currents import calcular_correntes_divisao_circuitos
from eletrocopilot.engineering.exceptions import EngineeringCalculationError
from eletrocopilot.engineering.load_forecast import calcular_previsao_carga_projeto
from eletrocopilot.engineering.materials import (
    ConductorMaterialBlockObservation,
    InitialMaterialList,
    MaterialListItemType,
    PendingMaterialItem,
    PreliminaryMaterialItem,
    gerar_lista_materiais_inicial,
)
from eletrocopilot.engineering.memorial.initial import (
    gerar_memorial_calculo_inicial,
    registrar_bloqueio_dimensionamento_condutor,
)
from eletrocopilot.engineering.reports import gerar_pacote_relatorios_inicial
from eletrocopilot.infrastructure.reports import (
    renderizar_lista_materiais_markdown,
    renderizar_memorial_markdown,
    renderizar_pacote_relatorios_markdown,
)


@dataclass(frozen=True, slots=True)
class MarkdownProtectionScenario:
    """Rendered reports for a project with controlled Markdown-like user input."""

    projeto: Projeto
    memorial_markdown: str
    lista_materiais_markdown: str
    relatorio_consolidado_markdown: str


def test_markdown_reports_escape_user_text_and_preserve_internal_structure() -> None:
    scenario = _build_markdown_protection_scenario()
    rendered_reports = (
        scenario.memorial_markdown,
        scenario.lista_materiais_markdown,
        scenario.relatorio_consolidado_markdown,
    )

    for markdown in rendered_reports:
        assert "[clique](https://exemplo.invalid)" not in markdown
        assert "![imagem](" not in markdown
        assert "\n# Aquecedor" not in markdown
        assert "\n- item" not in markdown
        assert r"https\://exemplo.invalid" not in markdown
        assert r"http\://exemplo.invalid" not in markdown
        assert r"www\.exemplo.invalid" not in markdown
        assert r"usuario\@exemplo.invalid" not in markdown
        assert "`https://exemplo.invalid`" in markdown
        assert r"\!\[imagem\](`https://exemplo.invalid/imagem.png`)" in markdown
        assert "`http://exemplo.invalid`" in markdown
        assert "`www.exemplo.invalid`" in markdown
        assert "`usuario@exemplo.invalid`" in markdown
        assert "`http://exemplo.invalid/a*b`" in markdown
        assert "`usuario_nome@exemplo.invalid`" in markdown
        assert "`https://exemplo.invalid/path#parte`" in markdown
        assert "`https://exemplo.invalid/path~item`" in markdown
        assert "`https://exemplo.invalid?a=1&b=2`" in markdown
        assert "``https://exemplo.invalid/a`b``" in markdown
        assert r"a\*b" not in markdown
        assert r"path\#parte" not in markdown
        assert r"path\~item" not in markdown
        assert "&amp;b=2" not in markdown
        assert r"\# Aquecedor - item `http://exemplo.invalid`" in markdown
        assert "\n<br>" not in markdown

    assert "# Memorial descritivo e de cálculo preliminar" in scenario.memorial_markdown
    assert "## Apêndice B - Calculation Ledger" in scenario.memorial_markdown
    assert "# Levantamento preliminar de pontos, cargas e circuitos" in (
        scenario.lista_materiais_markdown
    )
    assert "# Relatório preliminar do projeto elétrico" in (
        scenario.relatorio_consolidado_markdown
    )
    assert "## 11. Apêndice de rastreabilidade" in (
        scenario.relatorio_consolidado_markdown
    )
    assert (
        r"Passo: Potencia total da carga especifica - \# Aquecedor - item "
        r"`http://exemplo.invalid` `usuario@exemplo.invalid`"
        in scenario.memorial_markdown
    )
    assert (
        r"#### Previsao de carga - \!\[imagem\]"
        "(`https://exemplo.invalid/imagem.png`)"
        in scenario.relatorio_consolidado_markdown
    )


def test_markdown_reports_keep_table_columns_when_user_text_contains_pipe() -> None:
    scenario = _build_markdown_protection_scenario()

    memorial_environment_row = _find_line(
        scenario.memorial_markdown,
        r"Amb \| col \|",
    )
    consolidated_environment_row = _find_line(
        scenario.relatorio_consolidado_markdown,
        r"Amb \| col \|",
    )
    material_environment_row = _find_line(
        scenario.lista_materiais_markdown,
        r"Amb \| col \|",
    )

    assert _count_unescaped_pipes(memorial_environment_row) == 5
    assert _count_unescaped_pipes(consolidated_environment_row) == 9
    assert _count_unescaped_pipes(material_environment_row) == 6


def test_markdown_reports_keep_autolink_text_readable_after_neutralization() -> None:
    scenario = _build_markdown_protection_scenario()
    visible = _visible_markdown_literal(
        "\n".join(
            (
                scenario.memorial_markdown,
                scenario.lista_materiais_markdown,
                scenario.relatorio_consolidado_markdown,
            )
        )
    )

    assert "https://exemplo.invalid" in visible
    assert "http://exemplo.invalid" in visible
    assert "www.exemplo.invalid" in visible
    assert "usuario@exemplo.invalid" in visible
    assert "http://exemplo.invalid/a*b" in visible
    assert "usuario_nome@exemplo.invalid" in visible
    assert "https://exemplo.invalid/path#parte" in visible
    assert "https://exemplo.invalid/path~item" in visible
    assert "https://exemplo.invalid?a=1&b=2" in visible
    assert "https://exemplo.invalid/a`b" in visible
    assert "![imagem](https://exemplo.invalid/imagem.png)" in visible


def test_material_report_escapes_user_observation_without_breaking_table() -> None:
    scenario = _build_markdown_protection_scenario()
    lista = InitialMaterialList(
        projeto=scenario.projeto,
        aviso_preliminar="Lista preliminar controlada para teste.",
        itens_preliminares=(
            PreliminaryMaterialItem(
                tipo=MaterialListItemType.PONTO_TUG,
                descricao="Ponto preliminar com observacao controlada",
                quantidade=1,
                unidade="ponto",
                origem="teste",
                ambiente="Sala segura",
                observacao="Observação | nova coluna |\n# titulo",
            ),
        ),
        observacoes_condutores=(
            ConductorMaterialBlockObservation(
                identificacao_circuito="CIR-TST-01",
                motivo="teste",
                mensagem="Mensagem controlada.",
            ),
        ),
        itens_pendentes=(
            PendingMaterialItem(
                descricao="Item pendente controlado",
                motivo="Motivo controlado.",
            ),
        ),
        limitacoes=("Limitação controlada.",),
    )

    markdown = renderizar_lista_materiais_markdown(lista)
    observation_row = _find_line(markdown, r"Observação \| nova coluna \|")

    assert r"Observação \| nova coluna \| \# titulo" in observation_row
    assert _count_unescaped_pipes(observation_row) == 6


def test_markdown_reports_do_not_double_escape_user_text_in_real_flow() -> None:
    scenario = _build_markdown_protection_scenario()

    assert "`https://exemplo.invalid`" in scenario.memorial_markdown
    assert r"\\\[clique" not in scenario.memorial_markdown
    assert r"\\\!\[imagem" not in scenario.memorial_markdown
    assert r"\\\# Aquecedor" not in scenario.memorial_markdown
    assert r"https\://exemplo.invalid" not in scenario.memorial_markdown
    assert r"\\\:" not in scenario.memorial_markdown
    assert r"\\\@" not in scenario.memorial_markdown


def _build_markdown_protection_scenario() -> MarkdownProtectionScenario:
    dto = ProjetoDTO(
        nome="https://exemplo.invalid",
        tensao_padrao_v=Decimal("127"),
        ambientes=[
            AmbienteDTO(
                nome="![imagem](https://exemplo.invalid/imagem.png)",
                tipo=TipoAmbiente.SALA,
                area_m2=Decimal("12"),
                perimetro_m=Decimal("14"),
                cargas=[
                    CargaDTO(
                        nome="# Aquecedor\n- item",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("1200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    )
                ],
            ),
            AmbienteDTO(
                nome="Amb | col |",
                tipo=TipoAmbiente.COZINHA,
                area_m2=Decimal("9"),
                perimetro_m=Decimal("12"),
                cargas=[
                    CargaDTO(
                        nome="# Aquecedor\n- item http://exemplo.invalid "
                        "usuario@exemplo.invalid",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("1800"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                    CargaDTO(
                        nome="P http://exemplo.invalid/a*b "
                        "usuario_nome@exemplo.invalid",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("1200"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                    CargaDTO(
                        nome="P https://exemplo.invalid/path#parte",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("900"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                    CargaDTO(
                        nome="P https://exemplo.invalid/path~item",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("800"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                    CargaDTO(
                        nome="P https://exemplo.invalid?a=1&b=2",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("700"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                    CargaDTO(
                        nome="P https://exemplo.invalid/a`b",
                        tipo=TipoCarga.TUE,
                        potencia_va=Decimal("600"),
                        quantidade=1,
                        tensao_v=Decimal("220"),
                    ),
                ],
            ),
            AmbienteDTO(
                nome="www.exemplo.invalid",
                tipo=TipoAmbiente.DORMITORIO,
                area_m2=Decimal("10"),
                perimetro_m=Decimal("12"),
            ),
        ],
    )
    projeto = CriarProjetoResidencial().executar(dto)
    previsao = calcular_previsao_carga_projeto(projeto)
    divisao = dividir_circuitos_residenciais(projeto)
    correntes = calcular_correntes_divisao_circuitos(divisao)
    criterios = CriteriosInstalacaoCondutor(
        material=MaterialCondutor.COBRE,
        tipo_isolacao=TipoIsolacao.PVC,
        metodo_instalacao=MetodoInstalacao.ELETRODUTO_EMBUTIDO,
        numero_condutores_carregados=NumeroCondutoresCarregados.DOIS,
        tipo_instalacao=TipoInstalacao.INTERNA,
        temperatura_ambiente_c=Decimal("30"),
    )
    preparacoes = tuple(
        preparar_dimensionamento_condutor(corrente, criterios)
        for corrente in correntes.circuitos
    )
    statuses = []
    for preparacao in preparacoes:
        with pytest.raises(EngineeringCalculationError) as exc_info:
            dimensionar_condutor_preliminar(preparacao)
        statuses.append(
            registrar_bloqueio_dimensionamento_condutor(
                preparacao,
                exc_info.value,
            )
        )

    memorial = gerar_memorial_calculo_inicial(
        projeto=projeto,
        previsao_carga=previsao,
        divisao_circuitos=divisao,
        correntes_circuitos=correntes,
        preparacoes_condutores=preparacoes,
        status_dimensionamento_condutores=tuple(statuses),
    )
    lista_materiais = gerar_lista_materiais_inicial(
        projeto=projeto,
        previsao_carga=previsao,
        divisao_circuitos=divisao,
        correntes_circuitos=correntes,
        status_dimensionamento_condutores=tuple(statuses),
    )
    pacote = gerar_pacote_relatorios_inicial(
        memorial_calculo=memorial,
        lista_materiais=lista_materiais,
        gerado_em=datetime(2026, 7, 14, 10, 0, tzinfo=UTC),
    )

    return MarkdownProtectionScenario(
        projeto=projeto,
        memorial_markdown=renderizar_memorial_markdown(memorial),
        lista_materiais_markdown=renderizar_lista_materiais_markdown(lista_materiais),
        relatorio_consolidado_markdown=renderizar_pacote_relatorios_markdown(pacote),
    )


def _find_line(markdown: str, fragment: str) -> str:
    for line in markdown.splitlines():
        if fragment in line:
            return line
    raise AssertionError(f"Linha com fragmento não encontrada: {fragment}")


def _count_unescaped_pipes(value: str) -> int:
    count = 0
    escaped = False
    for character in value:
        if character == "\\" and not escaped:
            escaped = True
            continue
        if character == "|" and not escaped:
            count += 1
        escaped = False
    return count


def _visible_markdown_literal(value: str) -> str:
    replacements = (
        ("&lt;", "<"),
        ("&gt;", ">"),
        ("&amp;", "&"),
        (r"\\", "\\"),
        (r"\[", "["),
        (r"\]", "]"),
        (r"\!", "!"),
        (r"\#", "#"),
        (r"\|", "|"),
        (r"\:", ":"),
        (r"\.", "."),
        (r"\@", "@"),
    )
    text = _render_code_spans(value)
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def _render_code_spans(value: str) -> str:
    result: list[str] = []
    index = 0
    while index < len(value):
        if value[index] != "`" or _is_escaped_markdown_character(value, index):
            result.append(value[index])
            index += 1
            continue

        delimiter_length = _count_backtick_run(value, index)
        delimiter = "`" * delimiter_length
        closing = _find_unescaped_code_span_delimiter(
            value,
            delimiter,
            index + delimiter_length,
        )
        if closing == -1:
            result.append(value[index])
            index += 1
            continue

        content = value[index + delimiter_length : closing]
        if content.startswith(" ") and content.endswith(" ") and "`" in content[1:-1]:
            content = content[1:-1]
        result.append(content)
        index = closing + delimiter_length
    return "".join(result)


def _count_backtick_run(value: str, start: int) -> int:
    end = start
    while end < len(value) and value[end] == "`":
        end += 1
    return end - start


def _find_unescaped_code_span_delimiter(value: str, delimiter: str, start: int) -> int:
    position = value.find(delimiter, start)
    while position != -1 and _is_escaped_markdown_character(value, position):
        position = value.find(delimiter, position + 1)
    return position


def _is_escaped_markdown_character(value: str, index: int) -> bool:
    slash_count = 0
    position = index - 1
    while position >= 0 and value[position] == "\\":
        slash_count += 1
        position -= 1
    return slash_count % 2 == 1
