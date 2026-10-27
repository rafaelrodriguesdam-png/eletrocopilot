# Especificação — remoção de dependências sem uso atual

## Comportamento atual

O ambiente instala matplotlib, reportlab e sqlalchemy como requisitos diretos,
embora não tenham uso identificado no produto ou na suíte atual.

## Comportamento esperado

O aplicativo deve instalar e passar os mesmos checks sem os três requisitos.
Pacotes transitivos necessários a outros requisitos devem continuar presentes.

## Critérios de aceitação

- [x] R1: remover somente matplotlib, reportlab e sqlalchemy dos requisitos diretos.
- [x] R2: preservar requisitos diretos restantes e todo o grupo dev.
- [x] R3: regenerar uv.lock com uv 0.12.3; versões e fontes de pacotes mantidos
  permanecem iguais. Remover apenas entradas que deixarem de ser alcançáveis;
  diferenças extras exigem investigação antes de continuar.
- [x] R4: uv sync --frozen --group dev --python 3.13 em ambiente novo deve
  concluir; os três módulos devem estar ausentes nesse ambiente.
- [x] R5: importação do entrypoint, Black, Ruff, MyPy, pytest e MkDocs estrito
  devem passar no ambiente novo. Skips dependentes de PowerShell no host local
  devem ser relatados; CI permanece a evidência para esses testes.
- [x] R6: o diff de implementação limita-se a pyproject.toml, uv.lock,
  docs/fase-22c4.md, docs/roadmap.md e mkdocs.yml para navegação do novo documento.
  Nenhum resultado, fingerprint, schema ou snapshot deve mudar.

## Estados e erros

Contrato preparado → aprovado → alteração isolada → instalação limpa → validação.
Se um módulo removido for necessário, parar e revisar o escopo; não mascarar a
falha com dependência transitiva ou instalação residual.

## Compatibilidade e requisitos não funcionais

JSON 1.4, regras elétricas e funcionalidades existentes permanecem iguais.
Nenhuma atualização geral de dependências. Reintroduzir uma biblioteca no futuro
requer um caso de uso concreto e sua própria revisão.
