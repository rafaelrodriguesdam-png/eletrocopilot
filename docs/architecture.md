# Arquitetura

O projeto usa uma arquitetura em camadas orientada a casos de uso.

## Responsabilidades

- `presentation`: interface e adaptadores de entrada.
- `application`: orquestracao de fluxos e contratos de dados.
- `domain`: entidades e invariantes independentes de frameworks.
- `engineering`: calculos deterministicos futuros.
- `standards`: politicas normativas versionadas futuras.
- `infrastructure`: adaptadores concretos para banco, IA, PDF e graficos.

## Regra de Separacao

O dominio nao depende de Streamlit, SQLAlchemy, Pydantic, ReportLab ou IA. Essa
separacao permite testar regras essenciais sem carregar frameworks externos.
