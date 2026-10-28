# Revisão antes da publicação — EC-02

## Resultado
Atualização compatível das dependências auditadas, em alteração separada da correção EC-01. Instalação frozen e verificação de dependências passaram. Não há alterações em código de produção, engenharia ou schemas.

## Base e publicação proposta
- Base: main `34dd8ff2f6a7ad9707e1e42ac625dc8b5cac1999`.
- Branch proposta, ainda não criada: `fix/audited-dependencies`.
- Nenhum commit, push, PR ou deploy realizado.

## Manifestos
| Pacote | Antes | Depois |
|---|---|---|
| Streamlit | 1.59.0 | 1.66.1 |
| Pillow | 12.3.0 | 13.0.0 |
| AnyIO | 4.14.1 | 4.15.1 |
| certifi | 2026.6.17 | 2026.10.23 |
| urllib3 | 2.7.0 | 2.8.0 |
| Black (desenvolvimento) | 26.3.1 | 26.10.1 |
| MkDocs Material (desenvolvimento) | 9.7.6 | 9.8.0 |
| GitPython | 3.1.50 | removido da cadeia |

Também saem: blinker, cachetools, gitdb, httptools, smmap, tenacity e toml. Nenhum pacote novo foi acrescentado ao lock. pyproject.toml eleva o mínimo do Streamlit para 1.66.1 e mantém Black fixado. uv.lock registra a resolução completa; nenhuma instalação incompatível foi forçada.

## Compatibilidade dos testes
O AppTest passou a enviar campos de formulário somente no envio do formulário. Três arquivos de auxiliares de testes foram adaptados para acumular esses valores; widgets externos continuam executando imediatamente. Nenhuma asserção antiga foi retirada ou reduzida. Um novo teste verifica nome, área e perímetro enviados juntos. Referência oficial: https://docs.streamlit.io/develop/quick-reference/release-notes/2026, versão 1.65.0.

## Evidências e rastreabilidade
| Requisito | Evidência |
|---|---|
| D1/D2 — dependências compatíveis | uv lock; instalação frozen Python 3.13; uv pip check: 70 pacotes instalados compatíveis |
| D3 — comportamento e qualidade | 1.427 testes aprovados e 24 ignorados; 22 focados aprovados; Black (242 arquivos), Ruff, MyPy (241 arquivos) e MkDocs strict passaram |
| D4 — alertas conhecidos | pip-audit: runtime 38 pacotes e desenvolvimento completo 69 pacotes; zero alertas conhecidos em ambos |
| D5 — combinação com EC-01 | 1.441 testes aprovados, 24 ignorados; nenhuma mudança de produção neste diff |

O scanner usa versões fixadas exportadas do lock. A opção --no-deps evita resolver novamente essas versões durante a consulta; a consistência da instalação foi conferida pelo uv. Zero alertas conhecidos não prova ausência de vulnerabilidades.

## Limites e publicação
CI remoto e QA no navegador da beta estão pendentes após publicação. Conferir cadastro, edição/cancelamento, importação/exportação, gráficos, relatórios, navegação e plano de ligações. As demais ocorrências da auditoria continuam abertas.

## Gate
Implementação autorizada pelo usuário em 28/10/2026. Revisão humana do diff pendente antes de branch/commit/publicação. Integração e deploy permanecem separados.
