# Revisão antes de publicar — EC-03

## O que muda
Ao salvar ou renomear um ambiente, área e perímetro não alterados conservam os valores decimais originais. Uma alteração numérica efetiva continua sendo aplicada. O editor informa, quando necessário, que preservará a precisão original das medidas não alteradas.

Caso reproduzido antes da correção: perímetro 7.0000000000000001 era salvo como 7.0, alterando a estimativa mínima de 3 para 2 tomadas. A regressão usa um JSON válido importado pela interface, e não apenas uma chamada isolada ao conversor.

## Escopo do diff
Um arquivo de produção: `src/eletrocopilot/presentation/streamlit/app.py`. Um arquivo novo de testes e esta documentação OpenSpec. Não altera motor, fórmulas, dependências, schemas ou formatos de persistência. Os demais editores numéricos ficam fora deste escopo.

## Base e publicação proposta
- Base conferida: main `adc4942609d6f62d083d3bc8e0aadb2101be7871`.
- Branch proposta, ainda não criada: `fix/preserve-environment-decimal-precision`.
- Nenhuma alteração remota foi realizada nesta fase.

## Verificação
| Critério | Evidência |
|---|---|
| P1/P2: preservação no fluxo real | 12 casos nas páginas overview/environments: importar JSON, salvar ou renomear, exportar/importar novamente e regenerar; limites acima e abaixo de 7 m; cargas preservadas |
| P3: editar e cancelar | 4 casos alterando somente uma medida e 2 cancelamentos; a outra medida e os dados existentes permanecem intactos |
| P4: interface | Dois caminhos cobertos; aviso condicional de precisão verificado |
| P5: compatibilidade | 37 testes focados; 18 regressões novas; suíte completa: 1.459 aprovados, 24 ignorados; Black, Ruff, MyPy, MkDocs strict e whitespace aprovados |

O teste com os valores decimais falhou sobre a fonte original e passou após a correção. A tipagem foi ajustada apenas no preparo das expectativas dos testes, mantendo as mesmas asserções e cenários.

## Limite conhecido
Os controles numéricos continuam usando uma aproximação em ponto flutuante. Repetir a mesma aproximação exibida é tratado como ausência de alteração. A mudança protege os dados já existentes; não cria edição textual de precisão arbitrária. O JSON validado continua permitindo fornecer valores exatos. Nenhum arredondamento novo é aplicado a dados importados.

## Próximas verificações
CI remoto e teste no navegador após publicação ainda pendentes. O roteiro manual está em tasks.md. Revisão humana deste diff precede o commit, conforme AGENTS.md; integração e atualização da beta exigem autorização separada.
