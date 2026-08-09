# Fase 24B-2 — Plano determinístico de ligações de circuitos

## Objetivo

Associar `LigacaoCircuito` aos circuitos produzidos pela divisão residencial
de forma determinística e detectar quando essas associações deixaram de
pertencer à divisão ou à topologia de alimentação atuais.

A fase não escolhe fases automaticamente e não altera o cálculo de corrente.

## Contexto

A Fase 24B-1 introduziu o contrato estrutural `LigacaoCircuito`, contendo:

- fases utilizadas;
- indicação de uso do neutro;
- validação estrutural contra `SistemaAlimentacao`.

Esse contrato, isoladamente, não registra a qual circuito sugerido a
ligação pertence.

A Fase 24B-2 introduz essa associação sem transformar os identificadores
`CIR-*` em identidades permanentes independentes da divisão que os originou.

## Problema protegido

Os circuitos específicos usam identificadores sequenciais como:

- `CIR-ESP-01`;
- `CIR-ESP-02`;
- `CIR-ESP-03`.

Uma mudança na composição ou ordem significativa das cargas pode fazer
um mesmo identificador passar a representar outro circuito.

Por isso, armazenar apenas:

`CIR-ESP-01 -> F1 + F2`

não é suficiente.

A associação precisa estar vinculada à identidade da divisão em que
foi criada.

## AssociacaoLigacaoCircuito

`AssociacaoLigacaoCircuito` representa uma associação explícita entre:

- `identificacao_circuito`;
- `LigacaoCircuito`.

O identificador precisa ser texto não vazio.

A ligação precisa ser uma instância válida de `LigacaoCircuito`.

A associação não calcula tensão, corrente, proteção ou
balanceamento.

## PlanoLigacoesCircuitos

`PlanoLigacoesCircuitos` é imutável e registra:

- `assinatura_divisao`;
- `assinatura_alimentacao`;
- uma tupla de associações.

As associações são ordenadas deterministicamente por identificação.

Um circuito não pode receber duas ligações no mesmo plano.

O plano pode ser parcial, permitindo que somente parte dos circuitos tenha
ligação declarada nesta etapa.

Um plano completamente vazio é rejeitado.

## Assinatura da divisão

A assinatura da divisão possui responsabilidade limitada:

> identificar se os `CIR-*` continuam representando os mesmos circuitos e os
> mesmos membros estruturais.

Ela considera:

- identificação do circuito;
- tipo do circuito;
- cargas ou membros associados;
- nome e tipo da carga;
- ambiente;
- origem estrutural.

Ela deliberadamente não considera:

- potência;
- quantidade;
- tensão;
- Calculation Ledger;
- metadados transitórios;
- UUIDs internos das entidades.

Isso evita invalidar escolhas manuais de fase por mudanças que pertencem ao
frescor dos cálculos e não à identidade da associação.

Os circuitos e seus membros são canonicalizados antes do hash para evitar
diferenças causadas somente por ordem incidental de coleções.

## Assinatura da alimentação

A assinatura de alimentação usada pelo plano representa somente a topologia
relevante para `LigacaoCircuito`:

- fases disponíveis;
- disponibilidade de neutro.

Ela não inclui:

- tensão fase-neutro;
- tensão fase-fase;
- origem dos dados.

Assim, por exemplo, alterar uma tensão nominal de 220 V para 230 V não
apaga automaticamente a escolha manual de usar `F1 + F2`.

Por outro lado, retirar uma fase disponível ou alterar a disponibilidade de
neutro modifica a topologia e torna o plano incompatível.

## Criacao do plano

`criar_plano_ligacoes_circuitos()` verifica:

- tipo da divisão;
- tipo do sistema de alimentação;
- unicidade dos identificadores da divisão;
- existência dos circuitos referenciados;
- compatibilidade de cada ligação com o sistema;
- duplicidade das associações.

A função nunca escolhe uma fase em nome do usuário.

## Deteccao de obsolescencia

`plano_ligacoes_esta_atualizado()` compara o plano com:

- a divisão de circuitos atual;
- a topologia de alimentação atual.

O plano permanece atual somente quando as duas assinaturas continuam iguais.

Nesta fase, essa informação ainda não altera automaticamente o estado da
interface.

Essa integração pertence à Fase 24B-3.

## Relacao com os fingerprints existentes

As assinaturas da 24B-2 não substituem o fingerprint residencial do motor.

O fingerprint residencial continua responsável pelo estado técnico
reproduzível dos cálculos.

A assinatura de entrada da apresentação também continua sendo
responsabilidade do Streamlit.

A 24B-2 usa assinaturas menores porque precisa responder apenas se uma
associação circuito-ligação continua pertencendo à mesma estrutura.

## Fora de escopo

A Fase 24B-2 não implementa:

- seleção automática de fases;
- balanceamento;
- interface Streamlit para editar ligações;
- persistência JSON;
- alteração de schema público;
- tensão resolvida pela ligação;
- corrente conforme a ligação;
- polos de disjuntor;
- dimensionamento de proteções;
- queda de tensão;
- dimensionamento final de condutores;
- novas regras normativas.

## Arquivos principais

- `src/eletrocopilot/engineering/circuits/connections.py`;
- `src/eletrocopilot/engineering/circuits/__init__.py`;
- `tests/unit/engineering/test_circuit_connections.py`.

## Testes

A cobertura verifica:

- determinismo das assinaturas;
- independência do Ledger;
- independência de ordem incidental;
- mudança quando a identidade real da divisão muda;
- preservação diante de mudanças de tensão que não alteram topologia;
- mudança quando a topologia de alimentação muda;
- planos parciais;
- ordenação das associações;
- associações duplicadas;
- circuito inexistente;
- ligação incompatível;
- detecção de plano obsoleto;
- imutabilidade.

## Proxima etapa

A Fase 24B-3 deve integrar o plano ao estado reproduzível e ao mecanismo de
frescor do produto.

A corrente conforme o tipo de ligação continua reservada para a Fase 24C.
