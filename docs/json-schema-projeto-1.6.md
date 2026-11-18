# JSON Schema do projeto 1.6

O arquivo público `schemas/eletrocopilot-project-1.6.schema.json` descreve os
campos de entrada em Draft 2020-12. A versão 1.6 acrescenta somente a persistência
dos parâmetros declarados para a queda de tensão. O importador continua aceitando
1.0 a 1.5, com migrações direcionadas, validação de origem e validação do destino.
Arquivos anteriores não recebem valores elétricos presumidos.

## Coleções independentes

| Campo na raiz | Conteúdo | Ausência |
| --- | --- | --- |
| `project` | Dados gerais, alimentação, ambientes e cargas | Inválida |
| `plano_ligacoes_circuitos` | Ligações explícitas e vínculos estruturais | Plano não definido |
| `comprimentos_circuitos` | Percurso de ida em metros e composição revisada | Percursos não declarados |
| `parametros_queda_tensao` | Configuração por circuito, sem comprimento e sem resultados | Parâmetros não declarados |

A coleção nova aceita até 503 registros e exige identificadores distintos.
Omiti-la ou informar uma lista vazia é válido. Informar `null`, um objeto ou
registros incompletos é inválido. Parâmetros podem ser persistidos sem comprimento
ou plano. Isso preserva entradas e não libera o cálculo.

## Conteúdo de cada configuração

| Campo | Contrato |
| --- | --- |
| `identificacao_circuito` | Texto não vazio de até 120 caracteres |
| `assinatura_composicao` | SHA-256 em 64 caracteres hexadecimais minúsculos |
| `parametros` | Dados completos do cabo e da fonte abaixo |
| `cos_phi` | Fator de deslocamento maior que zero e até um |
| `hipotese` | `dois_condutores_iguais_carga_senoidal_concentrada` |
| `justificativa_modelo` | Texto obrigatório sobre a aplicação da hipótese |
| `limite` | Objeto opcional com `percentual`, `referencia` e `justificativa_trecho`, ou `null` |

O objeto `parametros` contém `resistencia_ohm_km`, `reatancia_ohm_km`, `material`,
`secao_mm2`, `identificacao_cabo`, `temperatura_condutor_c`, `frequencia_hz`,
`disposicao`, `fonte`, `revisao_fonte` e `justificativa_reatancia_zero` opcional.
R e X são valores por condutor em Ω/km, e a seção está em mm². A frequência é
positiva em Hz e a temperatura está em °C, acima do zero absoluto. Material
aceita as categorias existentes de cobre e alumínio, sem selecionar cabos.

Resistência e seção são positivas. Reatância é não negativa, e zero exige uma
justificativa não vazia. Nenhum parâmetro é inferido por material ou seção.
O limite, quando declarado, deve ser maior que zero e menor que 100%, com fonte
e justificativa do trecho. Não existe valor normativo padrão.

## Números e validação

O exportador grava grandezas como texto decimal fixo, sem passagem por `float`.
O importador também aceita números JSON, preservando seus tokens decimais.
Booleanos, valores não finitos e valores fora da faixa operacional são rejeitados.
Textos obrigatórios são limitados a 120 caracteres.

O schema público verifica estrutura, tipos, campos extras e parte das faixas.
Restrições numéricas para entradas textuais e condições entre campos também são
verificadas pela fronteira Pydantic e pelos tipos validados do núcleo. Por isso,
validar apenas com JSON Schema não substitui a validação do importador.
Os limites de 1 MiB, profundidade 20, chaves únicas e demais coleções continuam.
A exportação também confere o tamanho em bytes UTF-8 antes de disponibilizar o
arquivo, rejeitando excesso com erro controlado. Não há truncamento de entradas.

A assinatura declarada é preservada, sem gerar resultados nem presumir que os
dados correspondem à divisão atual. A integração futura deve exigir revisão de
assinaturas antigas e tratar circuitos órfãos explicitamente. Consulte o
[contrato de queda de tensão](contrato-queda-tensao.md) para hipóteses, unidades,
estados e a ligação ao avaliador.

## Compatibilidade e sessão

A migração 1.5 para 1.6 copia o documento e altera a versão. O schema e a fronteira
históricos de 1.5 continuam rejeitando campos de 1.6. Resultados derivados não são
salvos nem aceitos como substitutos das entradas.

A importação aplica os parâmetros junto com o projeto, após a confirmação quando
necessária. Cancelar preserva a sessão. O backup da substituição inclui os dados
atuais. Confirmar um projeto sem parâmetros limpa os anteriores. A exportação
normal inclui os parâmetros guardados na sessão mesmo antes de existir um
formulário para editá-los.
