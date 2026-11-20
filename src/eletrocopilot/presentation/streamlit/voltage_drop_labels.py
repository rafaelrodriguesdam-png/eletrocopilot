"""Shared labels for read-only voltage-drop presentation and CSV export."""

from eletrocopilot.engineering.voltage_drop import VoltageDropStatus

VOLTAGE_DROP_STATE_LABELS = {
    "calculado": "Calculado",
    "pendente_dados": "Pendente de dados",
    "requer_revisao": "Requer revisão",
    "fora_da_aplicabilidade": "Fora da aplicabilidade",
}
VOLTAGE_DROP_COMPARISON_LABELS = {
    VoltageDropStatus.SEM_COMPARACAO: "Sem comparação (limite não declarado)",
    VoltageDropStatus.DENTRO_LIMITE_DECLARADO: "Dentro do limite declarado do trecho",
    VoltageDropStatus.ACIMA_LIMITE_DECLARADO: "Acima do limite declarado do trecho",
    VoltageDropStatus.FORA_APLICABILIDADE: (
        "Fora da aplicabilidade; revisar a estimativa bruta"
    ),
}
VOLTAGE_DROP_REASON_LABELS = {
    "alimentacao_nao_declarada": (
        "Declare o sistema de alimentação e gere os resultados."
    ),
    "ligacao_nao_declarada": "Defina a ligação manual do circuito.",
    "plano_desatualizado": "Revise o plano de ligações.",
    "parametros_nao_declarados": "Informe os parâmetros e confirme as hipóteses.",
    "percurso_nao_declarado": "Informe o percurso em Comprimentos dos circuitos.",
    "percurso_ou_parametros_desatualizados": (
        "Revise percurso e parâmetros: a composição mudou."
    ),
    "ligacao_nao_suportada": "O modelo admite somente 1F+N ou 2F sem neutro.",
    "calculado_do_plano_atual": "Estimativa do trecho conforme o plano atual.",
    "estimativa_fora_aplicabilidade": (
        "Estimativa bruta atinge a tensão nominal; revisar."
    ),
}
