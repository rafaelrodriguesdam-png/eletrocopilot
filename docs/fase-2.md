# Fase 2

## Objetivo

Implementar o primeiro motor deterministico de previsao de carga residencial,
limitado a iluminacao e tomadas de uso geral.

## Modulos

- `standards/nbr5410/residential.py`: parametros versionados das politicas do
  MVP residencial.
- `engineering/lighting/residential.py`: potencia minima de iluminacao.
- `engineering/outlets/residential.py`: quantidade minima de TUG e potencia
  minima de TUG.
- `engineering/load_forecast/environment.py`: previsao de carga por ambiente.

## Regras Implementadas

- Potencia minima de iluminacao por area do ambiente.
- Quantidade minima de tomadas de uso geral por tipo de ambiente, area e
  perimetro.
- Potencia minima atribuida as tomadas de uso geral.
- Soma das parcelas de iluminacao e TUG para previsao minima do ambiente.

## Rastreabilidade

Cada calculo adiciona um `CalculationStep` ao `CalculationLedger` contendo:

- entradas usadas;
- formula simbolica;
- referencia normativa interna;
- resultado;
- justificativa tecnica.

## Hipoteses do MVP

- O posicionamento fisico das tomadas nao e calculado nesta fase.
- Varandas recebem uma tomada minima; excecoes construtivas nao sao modeladas.
- Copa, copa-cozinha e lavanderia possuem classificacoes funcionais explicitas.
- `OUTRO` usa a regra geral e requer confirmacao do projetista.
- O adicional de iluminacao e contado por blocos inteiros da area parametrizada.

## Fora do Escopo

Esta fase nao implementa divisao de circuitos, cabos, disjuntores, queda de
tensao, IA, banco de dados, Streamlit ou PDF.
