# Contrato — entrada de queda a montante

Status: contrato aprovado pelo usuário para publicação; implementação futura,
sem nova função na beta nesta entrega documental.
Base: `main` em `f121e9b4f393a0bcab6b46be3c83171c71098203`, após o PR #91.

## Problema e próxima entrega

O modelo atual recebe o percurso do quadro até a carga equivalente. A ausência
de informação sobre o percurso anterior ao quadro não significa queda zero.
O [contrato de queda por trecho](contrato-queda-tensao.md) mantém a queda
acumulada fora do cálculo atual.

A próxima entrega proposta é permitir **registrar uma queda a montante
informada**, vinculada explicitamente ao circuito e à base de tensão utilizada.
Exemplo: o usuário possui uma estimativa externa identificada para o percurso
antes do quadro e quer guardar essa informação junto ao projeto, sem redigitá-la
na futura avaliação acumulada.

Esta primeira entrega é de entradas, validação, persistência e consulta. Não
soma quedas, não calcula alimentadores e não compara a instalação completa com
limites. Uma etapa posterior precisa aprovar um contrato próprio de cálculo
acumulado, incluindo hipóteses, compatibilidade das bases e casos de referência.

## Escopo da entrada

Uma declaração opcional por circuito atual. Não há queda a montante padrão,
fonte padrão ou replicação automática para outros circuitos. O usuário pode
registrar zero explicitamente com origem e justificativa; campo vazio continua
sendo ausência, inclusive após exportar e importar.

| Campo proposto | Regra |
| --- | --- |
| Circuito | Selecionado entre os circuitos gerados; não presumir circuito por posição no formulário |
| Queda a montante (V) | Decimal finito não negativo; unidade fixa em volts, sem conversão automática de porcentagem |
| Tensão de referência (V) | Decimal positivo copiado da tensão resolvida da ligação atual e apresentado para conferência; não usar a tensão histórica do circuito |
| Ligação de referência | Fases e uso de neutro da ligação manual atual, preservados no registro |
| Origem do percurso | Texto obrigatório que identifica o início do percurso externo informado |
| Destino do percurso | Texto obrigatório que identifica o quadro de origem do trecho atual |
| Tipo da informação | Escolha explícita: medição, cálculo externo ou estimativa informada; sem padrão |
| Fonte e revisão | Textos obrigatórios que identificam documento, medição ou registro; não inventar fonte ou revisão |
| Data de referência | Data fornecida pelo usuário, validada como data de calendário; não inserir data atual silenciosamente |
| Justificativa de uso | Texto obrigatório sobre o percurso e a base informados; não equivale a aprovação técnica |
| Contexto revisado | Confirmação explícita ao salvar uma declaração nova ou revisar uma associação desatualizada |

Os nomes são propostos, sujeitos à implementação em fase aprovada. Números devem
reutilizar as validações de Decimal e os limites computacionais existentes;
limites de tamanho de texto/coleção devem reutilizar os do projeto. Não criar
um limite elétrico ou normativo para substituir limites computacionais.

Um valor bruto não negativo maior ou igual à tensão de referência não pode ser
apresentado como entrada pronta para o cálculo futuro: preservar o dado para
consulta com **Requer revisão**, sem truncar, substituir por zero ou concluir
uma tensão final. Esta é uma sinalização de coerência, não um cálculo acumulado.

A validade sintática não comprova a qualidade da medição, cálculo externo ou
estimativa. Fonte e justificativa são proveniência declarada, sem certificação.

## Vínculo e atualidade

Uma ligação manual atual e suportada pelo modelo de trecho é pré-requisito
para salvar um novo vínculo. Circuitos sem ligação ou com plano desatualizado
não recebem base de tensão automaticamente. A primeira entrega acompanha
somente 1F+N e 2F sem neutro, conforme o modelo já implementado.

Cada declaração deve armazenar uma assinatura de contexto versionada que
abranja composição do circuito, sistema de alimentação declarado, fases,
neutro e tensão resolvida. Derivar a assinatura dos dados atuais; não confiar
somente no identificador `CIR-ILU-01` nem reaproveitar a assinatura de composição
como prova de que a ligação e a tensão permanecem iguais.

A assinatura de contexto não inclui a própria assinatura, evitando dependência
circular. A assinatura determinística das entradas do projeto deve incluir
todos os campos da nova coleção, inclusive proveniência e revisão. Alterações
nessa coleção seguem o bloqueio de atualidade já adotado para entradas salvas;
não reutilizar resultados residenciais antigos enquanto estiverem desatualizados.

| Evento | Comportamento esperado |
| --- | --- |
| Nova declaração com contexto atual | Entrada atual, marcada como não utilizada pelo cálculo existente |
| Alterar composição, alimentação, fases, neutro ou tensão | Requer revisão e nova confirmação; sem migração silenciosa para o novo contexto |
| Remover o circuito | Registro órfão preservado como entrada até remoção explícita; não aplicado a outro circuito |
| Remover a declaração | Volta a Não informado; não assumir queda zero |
| Trocar circuito no editor | Nenhum rascunho ou confirmação copiado para outro circuito |
| Entrada inválida ou confirmação ausente | Mensagem segura e nenhuma alteração nos dados salvos |

A assinatura não é assinatura digital nem garantia de autenticidade de um JSON
importado. O importador valida estrutura e o adaptador confronta o contexto
persistido com o contexto atual antes de apresentar a associação como atual.
Dados desatualizados não são silenciosamente confirmados pelo importador.

## Arquitetura e persistência propostas

- Representar a declaração imutável com validação em componentes independentes
  de Streamlit. A apresentação não implementa cálculos elétricos.
- O registro de entrada e seu avaliador de atualidade não chamam o calculador
  de queda por trecho para completar campos ou produzir novos resultados.
- Introduzir a coleção opcional de entradas em uma versão própria do JSON,
  proposta como 1.7. Isso não significa que o schema 1.7 já existe.
- Importar versões 1.0 a 1.6 sem a coleção como coleção vazia; preservar seus
  dados existentes e não inventar montante, data, fonte ou ligação.
- JSON continua somente com entradas: uma estimativa externa declarada é um
  dado fornecido pelo usuário, identificado como tal. Não persistir resultados
  internos, estados derivados de revisão ou uma queda acumulada calculada.
- O cadastro não altera hipóteses, parâmetros, limites ou fórmulas do cálculo
  de trecho. Não usar o registro para mudar sua tensão de alimentação.
- CSVs, PDF de trecho e memorial geral mantêm seus contratos. Incluir a nova
  declaração nesses relatórios exige decisão própria; não misturar dado externo
  com entrada efetiva do cálculo que ainda não o utiliza.

A implementação deve manter o domínio sem dependências de interface e usar
adaptadores para DTOs, JSON e sessão, conforme as instruções de arquitetura e governança do projeto.
Nenhuma fonte externa é consultada automaticamente para preencher a declaração.

## Interface e revisão

Propor uma seção separada **Queda a montante informada**, identificada como
preparação para uma etapa futura. Exibir **Não usada no cálculo de trecho**
mesmo quando os campos estejam completos e com contexto atual.

A consulta deve distinguir **Não informado**, **Entrada atual**, **Requer
revisão** e **Circuito ausente**, sem classificações de conformidade normativa.
Esses estados descrevem a associação da entrada, não a segurança da instalação.

Usar campos empilhados e textos completos com quebra, compatíveis com a melhoria
de leitura do PR #90. Preservar a precisão declarada, permitir consulta integral
e usar rótulos amigáveis. A fonte é texto literal, sem HTML ativo ou navegação
externa automática. A rodada precisa conferir foco, salvar/remover, troca de
circuito e leitura no Chrome do celular.

## Critérios de aceite da implementação futura

| Caso | Evidência exigida |
| --- | --- |
| M01 — ausência e zero | Round-trip distingue coleção vazia de zero explicitamente informado com fonte e justificativa |
| M02 — números inválidos | Negativo, NaN, infinito e números fora dos limites computacionais rejeitados; dados anteriores preservados |
| M03 — unidade e base | Somente volts; tensão e ligação correspondem ao plano atual, sem base histórica ou padrão |
| M04 — coerência | Valor bruto que atinge a tensão de referência fica em revisão, preservado integralmente, sem tensão final inferida |
| M05 — proveniência | Campos obrigatórios vazios, data inválida e confirmação ausente impedem salvar; nenhuma informação inventada |
| M06 — atualidade | Mudanças de composição, alimentação, ligação e tensão invalidam separadamente o vínculo; confirmação antiga não migra |
| M07 — identidade | Circuitos distintos, duplicatas e registros órfãos não recebem associações automáticas |
| M08 — assinatura | Todo campo persistido novo participa da assinatura; nenhuma dependência circular ou assinatura importada tomada como autenticação |
| M09 — compatibilidade | JSON 1.0–1.6 continua importável; schema novo estrito e round-trip completo sem resultados derivados |
| M10 — integridade | Caso sem montante e caso com montante mantêm o mesmo cálculo de trecho; nenhuma rotina de acumulação é chamada |
| M11 — relatórios | CSVs e documentos atuais mantêm os mesmos valores e entradas efetivas; não incluem dado externo como calculado |
| M12 — uso real | AppTest e QA remoto cobrem salvar, remover, erro, importação, troca de circuito, teclado e consulta no celular |

Usar somente dados fictícios. Não anexar capturas pessoais nem documentos
normativos licenciados. Testes aprovados são evidência de implementação, não
validação profissional da informação externa ou da instalação.

## Sequência e limite desta proposta

1. Revisar e aprovar este contrato e sua escolha de entrada em volts.
2. Implementar tipos, associação e validação em uma fase pequena.
3. Integrar JSON e assinaturas, com regressões de importação e atualidade.
4. Integrar o formulário e executar QA, sem mudar o cálculo atual.
5. Especificar e aprovar separadamente o cálculo acumulado e suas exportações.

Ficam fora desta proposta soma de quedas, rede de vários quadros, cálculo de
alimentador, trifásico, conversão entre bases de tensão, harmônicos, seleção
final de seção, proteções e critérios normativos de queda da instalação.
As pendências de leitura em aplicativos externos e acessibilidade do painel
atual continuam no [registro de QA](qa-queda-tensao.md), sem serem encerradas
por este planejamento.
