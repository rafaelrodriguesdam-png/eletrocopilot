# Revisão da reconciliação 24G

## Estado

Contrato aprovado pelo usuário em 26/10/2026. Base conferida:
`16139c647baab57523c33324cde694a386f55a9a` da main. Branch isolada criada:
`fix/24g-balance-main-reconciliation`. A cópia de trabalho foi conferida
contra os hashes dos 524 blobs da base remota antes da alteração.

Implementação local concluída; não há commit publicado da correção. A PR #49
continua aberta como referência. Nenhuma alteração desta entrega foi integrada
à main ou implantada na beta.

## Alteração e comprovação do defeito

O teste integrado com ligação 2F fixa falhou no código original: o agregador
indicava 32/15/0 A, enquanto o score de referência usava apenas as cargas móveis.
A implementação inclui essa base fixa na referência, na proposta e nos totais.

No caso coberto, o oracle independente e o agregador após aplicação confirmam
os totais propostos de 15/15/17 A. A comparação na interface vem pronta do motor;
a soma é descritiva, não fasorial. O exemplo testa a política implementada,
sem constituir regra normativa nova.

Foram aproveitados os trechos pertinentes da PR #49, com adaptação à main atual.
Os campos opcionais novos foram acrescentados preservando os parâmetros
posicionais existentes. A interface atual de Circuitos e fases e o caminho de
compatibilidade da Visão geral receberam a mesma apresentação técnica.

## Requisito e evidência

| Requisito | Evidência executável |
| --- | --- |
| R1–R2 | `test_sugestao_otimiza_o_plano_completo_com_circuito_fixo_2f`: referência completa e agregador após aplicação |
| R3 | Oracle independente em `test_phase_suggestion.py`, permutação de entradas e limite de 12/13 circuitos |
| R3 e precisão | Rejeição da base fixa inválida e teste com contexto Decimal externo de baixa precisão |
| R4 | Presenter antes/depois e ausência de comparação quando não há referência manual |
| R5 | AppTests parametrizados nas páginas overview/circuits: confirmação, cancelamento, stale, invalidação e regeneração |
| R6 | AppTest com ligação 2F preservada e entradas G7; suíte de JSON, compatibilidade, fingerprints e TUG existente |
| R7 | Diff documental preserva beta, G7, JSON 1.4, fontes pendentes e decisão acadêmica |
| R8 | Resultados locais abaixo e diff completo contra a base verificada |

## Validação local — 26/10/2026

Python 3.13.16, dependências do lockfile instaladas com `uv sync --python 3.13
--frozen --group dev` em ambiente isolado:

- Testes focados: **44 aprovados**.
- Suíte completa: **1.426 aprovados, 24 ignorados**, em 84,72 s.
- Black: 241 arquivos Python aprovados.
- Ruff: aprovado.
- MyPy: aprovado, 240 arquivos verificados.
- Importação do entrypoint Streamlit: aprovada.
- MkDocs estrito: aprovado.
- Não foi realizada execução manual desta implementação em navegador; o fluxo
  de UI foi verificado por AppTest. Os testes manuais da G7 na beta são evidência
  da base, não desta implementação ainda não publicada.

Os 24 casos ignorados dependem do ambiente PowerShell do fluxo Git; a ferramenta
não está disponível neste ambiente Linux. A CI da futura publicação deverá
verificar esses casos em seu ambiente configurado.

## Preservações e limites

Schemas históricos e schema 1.4, lockfile, política normativa v0.13,
fingerprints de entradas, contratos de TUG/analogia, bloqueios de condutores,
fontes pendentes e workflow da CI permanecem iguais à base.

Esta correção não adiciona corrente trifásica, seleção de proteções, cabos,
queda de tensão ou alegação de conformidade integral. A revisão profissional
permanece pendente para eventual uso profissional, sem bloquear o desenvolvimento
acadêmico conforme a decisão já registrada pelo usuário.

## Publicação proposta

Após revisão humana do diff, publicar somente os arquivos desta entrega na
branch isolada e abrir uma PR para revisão/CI. A PR #49 será referenciada como
antecedente; seu fechamento e a integração em main serão decisões posteriores.
