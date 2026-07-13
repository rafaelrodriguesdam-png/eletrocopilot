# Fase 0

## Objetivo

Criar uma base profissional para o EletroCopilot sem implementar calculos
eletricos, IA, banco de dados, interface ou PDF.

## Diretorios

- `src/eletrocopilot/presentation`: entrada de usuarios e adaptadores de UI.
- `src/eletrocopilot/application`: casos de uso, DTOs e portas.
- `src/eletrocopilot/domain`: entidades e invariantes livres de frameworks.
- `src/eletrocopilot/engineering`: motor deterministico futuro.
- `src/eletrocopilot/standards`: regras normativas versionadas futuras.
- `src/eletrocopilot/infrastructure`: adaptadores concretos futuros.
- `tests/unit`: testes unitarios de dominio e aplicacao.
- `tests/integration`: testes de integracao futuros.
- `tests/golden`: testes de saida estavel futuros.
- `docs`: documentacao tecnica.
- `assets`: recursos visuais e estaticos.
- `scripts`: automacoes de desenvolvimento.

## Arquivos Raiz

- `pyproject.toml`: metadados, dependencias, build e qualidade.
- `README.md`: visao geral, estado atual, arquitetura e comandos.
- `.gitignore`: exclusoes de Python, ferramentas, banco local e scratch.
- `.editorconfig`: convencoes de editor.
- `LICENSE`: licenca MIT.
- `requirements.txt`: removido na Fase 20; dependencias oficiais ficam em
  `pyproject.toml` e `uv.lock`.
- `mkdocs.yml`: configuracao da documentacao.
- `streamlit_app.py`: placeholder do futuro entrypoint Streamlit.

## Arquivos de Codigo

- `src/eletrocopilot/__init__.py`: versao do pacote.
- `src/eletrocopilot/py.typed`: marcador de pacote tipado.
- `domain/enums.py`: enumeracoes estruturais.
- `domain/exceptions.py`: excecao de validacao de dominio.
- `domain/validation.py`: validadores estruturais compartilhados.
- `domain/entities/projeto.py`: entidade agregadora do projeto.
- `domain/entities/ambiente.py`: entidade de ambiente residencial.
- `domain/entities/carga.py`: entidade de carga declarada.
- `domain/entities/circuito.py`: entidade de agrupamento de cargas.
- `domain/entities/quadro_distribuicao.py`: entidade de quadro de distribuicao.
- `application/dto/base.py`: base Pydantic para DTOs.
- `application/dto/projeto_dto.py`: contrato de entrada de projeto.
- `application/dto/ambiente_dto.py`: contrato de entrada de ambiente.
- `application/dto/carga_dto.py`: contrato de entrada de carga.
- `application/use_cases/criar_projeto_residencial.py`: primeiro caso de uso.

Todos os arquivos `__init__.py` restantes existem para tornar os diretorios
pacotes importaveis e documentar fronteiras de responsabilidade.

## Arquivos de Teste

- `tests/unit/domain/test_carga.py`: criacao e validacoes de cargas.
- `tests/unit/domain/test_ambiente.py`: ambientes, cargas e duplicidade.
- `tests/unit/domain/test_circuito_quadro.py`: circuitos e quadros.
- `tests/unit/domain/test_projeto.py`: projeto, ambientes e quadro.
- `tests/unit/application/test_dtos.py`: validacoes Pydantic.
- `tests/unit/application/test_criar_projeto_residencial.py`: fluxo DTO para dominio.

## Resultado

A Fase 0 entrega uma base onde proximas fases podem adicionar regras normativas
e calculos sem contaminar o dominio com frameworks ou decisoes de IA.
