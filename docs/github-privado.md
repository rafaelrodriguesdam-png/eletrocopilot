# GitHub Privado

> **Documento histórico:** este guia registra a preparação e a publicação
> inicial quando o repositório ainda era privado. O estado atual é descrito em
> `baseline-mvp-pos-fase-23j.md`.


## O que e Git

Git e o sistema de controle de versao usado pelo projeto. Ele registra o
historico de alteracoes, permite voltar a pontos anteriores e ajuda varias
pessoas a trabalharem sem sobrescrever o trabalho umas das outras.

Git roda no computador local.

## O que e GitHub privado

GitHub e uma plataforma online para guardar repositorios Git. Um repositorio
privado permite compartilhar o codigo apenas com pessoas autorizadas.

GitHub privado nao transforma o EletroCopilot em site online. Ele apenas guarda
o codigo, a documentacao e o historico de desenvolvimento.

## GitHub privado nao e deploy

Enviar o projeto para um repositorio privado significa fazer backup e preparar
colaboracao.

Isso nao significa que:

- a interface Streamlit ficara publica;
- outras pessoas acessarao `127.0.0.1` no computador delas sem instalar nada;
- o projeto tera login;
- o projeto tera servidor online;
- o projeto estara em producao.

Para usar o MVP, outra pessoa precisa clonar o repositorio e rodar localmente:

```powershell
uv sync --group dev
uv run streamlit run streamlit_app.py
```

Depois ela acessa no proprio computador:

```text
http://127.0.0.1:8501
```

Deploy online e uma fase futura e exige decisao tecnica propria.

## Cuidados antes de subir codigo

Antes de qualquer push para GitHub, confirmar que nao existem arquivos sensiveis
rastreados:

- PDFs da ABNT NBR 5410;
- normas privadas/licenciadas;
- `.env`;
- senhas;
- tokens;
- chaves privadas;
- certificados;
- bancos locais;
- `.venv`;
- `work/`;
- `site/`;
- caches;
- `.agents/`.

O `.gitignore` do projeto ja ignora esses grupos. Mesmo assim, a revisao antes
do commit continua obrigatoria.

## Fluxo recomendado de branches

Para colaboracao futura:

- `main`: marco estavel e revisado.
- `fase-x-nome-curto`: desenvolvimento de uma fase especifica.
- commits pequenos, com objetivo claro.
- pull requests ou revisao manual antes de juntar trabalho no branch estavel.

Exemplos de mensagens de commit:

```text
docs: preparar repositorio para github privado
test: adicionar cobertura de fluxo residencial
feat: adicionar etapa documentada de apresentacao local
```

## Regra para colaboradores

Antes de alterar codigo, a pessoa deve entender:

- o sistema e um MVP academico;
- IA nao calcula engenharia;
- calculos ficam no motor deterministico;
- dados normativos oficiais/licenciados nao devem ser copiados no repositorio;
- PDF, IA, banco, login, deploy, disjuntores e queda de tensao ainda nao existem
  no produto atual.
