# Design — EC-08

1. Manter validação e interpretação do bundle antes de qualquer substituição.
2. Identificar trabalho existente a partir dos dados canônicos e padrões de
   inicialização, incluindo plano e resultados. Não usar apenas bool(ambientes).
3. Armazenar candidato validado e identidades transitórias do arquivo e estado
   atual. Separar candidato de autorização. Não persistir esses campos no JSON.
4. Revalidar identidades ao confirmar; usar a assinatura/identidade existente
   quando cobrir os dados envolvidos e acrescentar identidade do plano se preciso.
   Nomes, critérios e plano também contam para prevenção de perda, mesmo que
   algum campo não altere resultados elétricos. Não modificar digests técnicos.
5. Apresentar aviso, download do estado atual, Confirmar substituição e Cancelar
   importação. Reutilizar exportação segura; informar limites do backup.
6. No sucesso, consumir o candidato e agendar a carga via mecanismo pendente
   existente. A aplicação limpa resultados como já previsto pelo fluxo.
7. Em edição ativa, orientar salvar/cancelar e impedir substituição. Não limpar
   editores para satisfazer o teste nem reaproveitar a confirmação do exemplo.

## Riscos e fronteiras

Widget/arquivo pode mudar entre reruns; identidade deve impedir candidato antigo.
O backup não deve alterar o projeto nem sua identidade. Novas validações de
engenharia ou mudanças de precisão ficam fora do escopo. Se exportação exigir
alteração de schema ou de política de dados, parar e revisar o contrato.

## Validação

AppTest nas páginas overview.py e project.py, incluindo transições de arquivo e
estados; testes direcionados aos auxiliares apenas quando trouxerem evidência
adicional. Preservar regressões existentes. QA remoto com dados fictícios pequenos.
