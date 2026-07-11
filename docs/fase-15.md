# Fase 15 - Salvar e carregar projeto em JSON local

## Objetivo

A Fase 15 adicionou exportacao e importacao local em JSON dos dados de entrada
da interface Streamlit. O recurso existe para facilitar continuidade de trabalho,
ensaios e colaboracao local sem introduzir banco de dados.

## Decisoes tecnicas

- A serializacao ficou em `presentation/streamlit/json_local.py`, porque o JSON
  representa o contrato de entrada da interface.
- O arquivo exportado usa `schema_version: "1.0"` para permitir migracoes futuras.
- O JSON salva apenas entradas: projeto, tensao padrao, ambientes, cargas
  especificas/TUE e criterios de condutores para rastreabilidade.
- Resultados calculados, memorial renderizado, lista de materiais renderizada,
  relatorio consolidado, cache e dados de sessao nao sao salvos.
- Campos desconhecidos sao rejeitados. Essa decisao evita que um arquivo local
  pareca aceito quando contem dados fora do contrato versionado.
- A importacao valida o arquivo antes de aplicar dados no `session_state`.

## Estrutura JSON

```json
{
  "schema_version": "1.0",
  "project": {
    "nome": "Projeto residencial",
    "tensao_padrao_v": "127",
    "criterios_condutor": {
      "material": "cobre",
      "tipo_isolacao": "pvc",
      "metodo_instalacao": "eletroduto_embutido",
      "numero_condutores_carregados": "dois",
      "tipo_instalacao": "interna",
      "temperatura_ambiente_c": "30"
    },
    "ambientes": [
      {
        "nome": "Sala",
        "tipo": "sala",
        "area_m2": "12",
        "perimetro_m": "14",
        "cargas": []
      }
    ]
  }
}
```

Valores numericos sao gravados como texto decimal para preservar precisao e
evitar diferencas de ponto flutuante no contrato do arquivo.

## Validacoes implementadas

- JSON precisa ser objeto valido em UTF-8.
- `schema_version` precisa ser reconhecida.
- Nome do projeto e dos ambientes sao obrigatorios.
- Tensao padrao, area, perimetro, potencia, quantidade e tensao de carga
  informada precisam ser validos.
- Tipos de ambiente, carga e criterios de condutor precisam ser reconhecidos.
- Campos ausentes ou desconhecidos geram erro estruturado.

## Limites da fase

O JSON local nao e banco de dados, nao e backup remoto e nao e formato de
conformidade normativa. Ele tambem nao deve armazenar PDFs, normas privadas,
senhas, tokens, tabelas normativas ou dados sensiveis.

Nao foram implementados PDF, IA, banco de dados, login, deploy, disjuntores,
queda de tensao, DR, DPS, eletrodutos, planta eletrica, diagrama unifilar ou
selecao final de cabos.

## Testes

Foram adicionados testes para exportacao, importacao, versao de schema, rejeicao
de JSON malformado, rejeicao de campos invalidos, preservacao do exemplo
residencial, execucao do fluxo apos importacao e operacoes de editar/remover
apos importacao.
