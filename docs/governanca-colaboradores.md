# Governanca de Colaboradores

## Objetivo

Este documento define criterios para convidar pessoas ao GitHub privado do
EletroCopilot.

A regra principal e simples: acesso ao GitHub deve ser dado apenas a quem
precisa colaborar com codigo, testes, documentacao tecnica ou organizacao do
repositorio. Pessoas que precisam apenas ver a demonstracao nao precisam acessar
o codigo.

## GitHub privado nao e sistema online

GitHub privado e repositorio de codigo. Ele nao e o site do EletroCopilot e nao
executa a interface automaticamente.

A interface ainda roda localmente:

```powershell
uv run streamlit run streamlit_app.py
```

E o acesso continua local:

```text
http://127.0.0.1:8501
```

Deploy online e fase futura e separada.

## Quando adicionar alguem ao GitHub privado

Faz sentido adicionar uma pessoa quando ela precisa:

- alterar codigo;
- revisar codigo;
- revisar documentacao tecnica dentro do repositorio;
- rodar testes;
- abrir issues tecnicas;
- participar de Pull Requests;
- acompanhar historico de desenvolvimento.

Nao faz sentido adicionar alguem apenas para:

- assistir a apresentacao;
- ver a interface funcionando;
- dar opiniao sobre visual;
- testar o fluxo em um computador compartilhado;
- revisar textos fora do repositorio;
- avaliar o projeto como professor ou banca.

Nesses casos, e melhor mostrar a interface local, gravar video, enviar prints ou
apresentar o roteiro.

## Perfis de acesso

| Perfil | Deve ter GitHub? | Pode alterar codigo? | Pode abrir issue? | Pode sugerir melhoria? | Precisa orientacao? |
| --- | --- | --- | --- | --- | --- |
| Dono/mantenedor | Sim | Sim | Sim | Sim | Nao para tarefas comuns |
| Colaborador tecnico | Sim, se for trabalhar no codigo | Sim, em branch | Sim | Sim | Sim para regras do projeto |
| Integrante com pouco conhecimento em programacao | Talvez | Apenas com orientacao | Sim, se orientado | Sim | Sim |
| Avaliador/professor | Normalmente nao | Nao | Opcional | Sim | Sim, se receber acesso |
| Pessoa que so precisa ver demonstracao | Nao | Nao | Nao precisa | Sim, por conversa/formulario | Sim |

## Responsabilidades por perfil

### Dono/mantenedor do projeto

Pode:

- administrar branches e merges;
- revisar Pull Requests;
- decidir quando uma fase esta completa;
- proteger a `main`;
- remover acesso quando necessario.

Nao deve:

- aceitar mudancas sem revisao minima;
- permitir arquivos sensiveis;
- misturar mudancas de escopo diferente em um mesmo merge.

### Colaborador tecnico

Pode:

- criar branch por tarefa;
- alterar codigo dentro do escopo aprovado;
- adicionar ou ajustar testes;
- revisar documentacao tecnica;
- abrir issue;
- sugerir melhoria.

Nao deve:

- trabalhar direto na `main`;
- fazer push direto na `main`;
- alterar motor, calculos ou normas sem fase aprovada;
- implementar PDF, IA, banco, deploy, disjuntores ou queda de tensao sem fase
  propria;
- subir arquivos sensiveis.

### Integrante com pouco conhecimento em programacao

Pode:

- testar a interface;
- revisar textos;
- abrir issue com ajuda;
- sugerir melhoria;
- ajudar no roteiro;
- relatar bugs.

Nao deve:

- alterar codigo sem orientacao;
- mexer em dependencias;
- alterar regras normativas;
- fazer merge;
- subir arquivos locais sem revisao.

### Pessoa avaliadora ou professor

Normalmente nao precisa de acesso ao GitHub.

Pode contribuir por:

- feedback sobre apresentacao;
- comentarios sobre escopo;
- avaliacao do fluxo;
- sugestoes de melhoria;
- revisao conceitual.

Se receber acesso, deve ser apenas quando houver motivo claro e aprovado.

### Pessoa que so precisa ver demonstracao

Nao precisa de GitHub.

Pode ajudar por:

- assistir demonstracao;
- testar a interface no computador do Rafael;
- comentar pontos confusos;
- enviar prints;
- sugerir melhorias de linguagem ou fluxo.

## Checklist antes de convidar alguem

Antes de conceder permissao de escrita a uma pessoa no repositorio publico:

- confirmar que o repositorio esta privado;
- confirmar que nao ha PDF da ABNT NBR 5410 versionado;
- confirmar que nao ha normas privadas/licenciadas versionadas;
- confirmar que nao ha `.env`;
- confirmar que nao ha senha, token, chave ou API key;
- confirmar que nao ha `.venv/`, `work/`, `site/`, caches ou logs;
- confirmar que a pessoa entende que GitHub nao e site online;
- explicar que a interface roda localmente;
- explicar que nao se trabalha direto na `main`;
- explicar como criar branch;
- explicar como relatar bug;
- explicar como pedir revisao;
- explicar que mudancas fora do escopo precisam de fase aprovada.

Comandos uteis antes de convidar:

```powershell
git status
git ls-files
git check-ignore -v .agents/ .venv/ work/ site/ normas_privadas/ normas_licenciadas/ private_norms/ .env
```

## Regras para colaboradores

Todo colaborador deve seguir:

- nunca trabalhar direto na `main`;
- nao fazer push direto na `main`;
- criar branch por tarefa;
- fazer commits pequenos;
- explicar o que mudou;
- rodar testes antes de pedir revisao;
- nao alterar motor, calculos ou normas sem fase aprovada;
- nao implementar funcionalidade fora do escopo combinado;
- nao subir arquivos pessoais;
- nao subir normas, PDFs, `.env`, senhas, tokens ou chaves;
- nao remover avisos de limitacao do MVP sem revisao.

## Politica de revisao

Toda mudanca deve ser revisada antes de entrar na `main`.

Nivel de revisao recomendado:

- documentacao simples: revisao leve de clareza e escopo;
- interface: revisao visual, teste manual e teste automatizado quando houver;
- motor de engenharia: revisao rigorosa, testes e justificativa tecnica;
- regras normativas: revisao rigorosa, referencia, hipoteses e limitacoes;
- seguranca ou dados sensiveis: revisao rigorosa antes de qualquer merge.

Pull Request pode ser usado futuramente quando o grupo adotar revisao pelo
GitHub.

Bugs devem ser reproduziveis antes da correcao sempre que possivel. O relato
deve indicar o que foi feito, o que era esperado, o que aconteceu, dados usados
e print ou mensagem de erro.

Nao aceitar "vibe code" sem teste, explicacao e revisao. Codigo que "parece
funcionar" mas nao tem justificativa, teste ou escopo claro nao deve entrar na
`main`.

## Como remover acesso

Remover acesso quando:

- a pessoa sair do grupo;
- a pessoa nao precisar mais colaborar;
- houver risco de alteracao indevida;
- houver compartilhamento inadequado do repositorio;
- a colaboracao terminar.

A remocao deve ser feita manualmente no GitHub por quem administra o
repositorio. Esta documentacao nao executa nenhuma remocao automaticamente.

Depois de remover acesso:

- conferir a lista de colaboradores;
- revisar se ha branches ou Pull Requests pendentes da pessoa;
- garantir que nenhum segredo foi compartilhado;
- registrar a decisao fora do codigo, se necessario.

## Como pessoas leigas podem ajudar sem GitHub

Pessoas leigas podem ajudar bastante sem acessar o repositorio:

- testar a interface no computador do Rafael;
- assistir a uma demonstracao;
- revisar textos;
- sugerir melhorias;
- apontar partes confusas;
- ajudar no roteiro da apresentacao;
- enviar prints de bugs;
- dizer se os resultados estao compreensiveis;
- ajudar a preparar slides ou fala.

Esse caminho reduz risco de alteracoes acidentais e evita confundir acesso ao
codigo com acesso ao sistema funcionando.
