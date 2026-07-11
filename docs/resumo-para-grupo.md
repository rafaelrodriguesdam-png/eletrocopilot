# Resumo para o Grupo

## O que é o EletroCopilot

O EletroCopilot é um software acadêmico para ajudar na organização de projetos
elétricos residenciais.

Ele funciona como um copiloto técnico: ajuda a organizar dados, calcular partes
do projeto que já foram implementadas e gerar relatórios preliminares.

Ele não substitui um técnico ou engenheiro.

## O que o MVP já faz

Hoje o projeto já consegue:

- abrir uma interface local no navegador;
- carregar um exemplo residencial pronto;
- cadastrar ambientes;
- cadastrar cargas específicas;
- calcular previsão de iluminação;
- calcular previsão de tomadas de uso geral;
- somar cargas específicas;
- sugerir uma divisão lógica inicial de circuitos;
- calcular corrente por circuito;
- mostrar que condutores ainda estão pendentes;
- gerar memorial, lista de materiais preliminar e relatório consolidado.

## O que ainda não faz

O projeto ainda não possui:

- site online;
- login;
- banco de dados;
- IA funcionando;
- PDF;
- disjuntores;
- queda de tensão;
- DR, DPS ou eletrodutos;
- planta elétrica;
- diagrama unifilar;
- cabos finais.

## GitHub não é o site online

GitHub é o lugar onde o código fica guardado e versionado.

Ele não significa que o sistema está publicado na internet. Por enquanto, a
interface roda localmente no computador de quem executa o projeto.

Mesmo que o repositório esteja privado no GitHub, isso não cria um link público
da interface. Outras pessoas só conseguem usar o MVP se rodarem o projeto
localmente ou se, no futuro, o grupo fizer um deploy aprovado.

Para abrir a interface, usamos:

```powershell
uv run streamlit run streamlit_app.py
```

E acessamos:

```text
http://127.0.0.1:8501
```

Esse endereço funciona no próprio computador. Não é um site público.

## Como cada pessoa pode ajudar

Integrantes com perfil técnico podem ajudar em:

- testes;
- revisão de regras;
- organização do código;
- documentação;
- validação dos resultados;
- preparação de futuras fases.

Integrantes sem foco em programação podem ajudar em:

- roteiro de apresentação;
- revisão de textos;
- slides;
- gravação de demonstração;
- organização visual;
- levantamento de dúvidas de usuários;
- conferência se a linguagem está clara para pessoas leigas.

## Mensagem importante para apresentação

O EletroCopilot ainda é um MVP acadêmico. Ele mostra o caminho do produto e já
possui uma base técnica organizada, mas ainda não é uma ferramenta profissional
completa para uso em obra.

Toda decisão final de projeto deve ser validada por profissional habilitado.
