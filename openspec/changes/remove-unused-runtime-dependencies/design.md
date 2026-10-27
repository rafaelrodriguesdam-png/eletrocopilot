# Desenho

## Arquivos e fluxo

Alterar três linhas em pyproject.toml; usar uv 0.12.3 para regenerar o lock.
Comparar o grafo antigo/novo e as versões dos pacotes preservados antes de sync.
Instalar em ambiente temporário novo e rodar os checks obrigatórios.
Registrar resultado em docs/fase-22c4.md, docs/roadmap.md e mkdocs.yml.

## Arquitetura e dados

Não há mudanças nas camadas do produto ou em dados persistidos. A alteração é
restrita à instalação e documentação. Não apagar manualmente pacotes do lock.

## Alternativas

Manter dependências antecipadas aumenta o conjunto instalado sem função atual.
Criar extras para PDF/banco não se justifica sem uma implementação consumidora.

## Riscos e reversão

A análise estática não prova ausência absoluta de uso. Instalação nova e testes
reduzem essa incerteza. Preservar entradas compartilhadas no grafo resolvido.
Uma reversão futura deve restaurar pyproject.toml e uv.lock juntos, em nova
mudança revisada; não reescrever histórico nem usar force push.
