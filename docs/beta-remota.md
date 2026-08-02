# Beta remota pública

## Estado atual

O EletroCopilot possui uma beta pública no Streamlit Community Cloud:

```text
https://eletrocopilot-beta.streamlit.app
```

O repositório público armazena código e documentação. O Streamlit Community
Cloud hospeda a interface.

A beta continua sendo acadêmica, preliminar e não comercial.

## Configuração registrada

- repositório: público;
- branch: `main`;
- entrypoint: `streamlit_app.py`;
- Python: `3.13`;
- dependências: `pyproject.toml` e `uv.lock`;
- acesso: público;
- persistência: somente sessão do Streamlit;
- banco de dados: inexistente;
- autenticação própria: inexistente.

## Uso responsável

- utilizar somente dados fictícios;
- não inserir endereços, dados pessoais ou projetos reais;
- exportar JSON antes de encerrar uma sessão quando for necessário preservar
  dados de teste;
- não usar os resultados como base única para executar uma instalação;
- submeter resultados a revisão profissional.

## Estados de publicação

- **Preparado**: branch e checks aprovados, ainda sem confirmação remota;
- **Publicado**: commit disponível na URL;
- **Validado**: smoke remoto, logs e fluxos principais conferidos;
- **Suspenso**: acesso interrompido por manutenção, risco ou falha.

## Smoke remoto

Verificar:

1. abertura da página pública;
2. carregamento do exemplo;
3. geração de resultados;
4. circuitos TUG segregados;
5. gráficos;
6. exportação e importação JSON;
7. CSV;
8. memorial, materiais e relatório;
9. estado de resultados desatualizados;
10. tela estreita;
11. ausência de traceback público;
12. correspondência entre commit e deploy.

## Limites

A beta não entrega projeto executivo completo, PDF, IA, banco, login,
disjuntores, DR, DPS, queda de tensão, eletrodutos, diagrama unifilar, planta
automática ou seleção final de cabos.

## Suspensão

Diante de risco ou falha relevante:

1. suspender ou tornar o app privado;
2. registrar commit, horário e comportamento;
3. reproduzir localmente com dados fictícios;
4. corrigir em branch própria;
5. executar gates;
6. revisar;
7. publicar novamente;
8. repetir o smoke remoto.
