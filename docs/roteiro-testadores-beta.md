# Roteiro para testadores beta

Tempo estimado: 20 a 30 minutos.

Use somente dados ficticios. Nao use o resultado como projeto executivo e nao
use nenhuma informacao para executar instalacao real.

## Antes de comecar

- Use computador, tablet ou celular disponivel.
- Nao informe nome real de cliente, endereco real ou dados pessoais.
- Se fizer captura de tela, confirme que ela nao contem dado pessoal.
- Se a sessao for importante, exporte JSON antes de fechar o app.

## Roteiro

1. Abrir o aplicativo.
2. Explicar, com suas palavras, o que acredita que ele faz.
3. Criar um projeto ficticio.
4. Cadastrar dois ambientes ficticios.
5. Adicionar tres TUEs/cargas especificas, sendo duas no mesmo ambiente.
6. Editar uma carga.
7. Remover uma carga.
8. Gerar resultados.
9. Localizar circuitos, correntes e graficos.
10. Em **Relatórios e exportação**, abrir o memorial. Expandir **Exportar memorial em PDF**, baixar e abrir o arquivo. Conferir se o nome do projeto, as tabelas e o aviso de validação profissional aparecem no PDF. Abrir também o relatório consolidado.
11. Alterar um dado de entrada.
12. Perceber o estado `Desatualizados` e confirmar que o download do PDF desapareceu.
13. Gerar novamente e confirmar que o download voltou a aparecer.
14. Exportar JSON.
15. Importar o JSON exportado.
16. Provocar um erro de validacao, por exemplo campo obrigatorio vazio.
17. Testar pelo celular ou tela estreita, quando possivel.
18. Informar onde ficou confuso.

## O que observar

- O aviso `Versao beta para testes` ficou claro?
- Voce entendeu que deve usar somente dados ficticios?
- Voce entendeu que o sistema nao substitui validacao profissional?
- Voce conseguiu cadastrar ambientes sem ajuda?
- Voce conseguiu adicionar mais de uma TUE no mesmo ambiente?
- Voce entendeu quando os resultados ficaram `Desatualizados`?
- Voce conseguiu encontrar JSON, CSV, graficos, memorial em PDF e relatorio?
- Alguma mensagem parece tecnica demais?
- Alguma parte parece prometer mais do que o MVP entrega?

## Limites importantes

O EletroCopilot ainda não implementa IA, banco, login, disjuntores, queda
acumulada da instalação, DR, DPS, eletrodutos, planta elétrica, diagrama
unifilar ou cabos finais. A estimativa acadêmica de queda por trecho tem
[roteiro próprio](qa-queda-tensao.md), a executar após a publicação dessa etapa.

Os resultados sao preliminares e devem ser revisados por profissional habilitado.
