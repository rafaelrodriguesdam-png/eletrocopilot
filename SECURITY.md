# Política de Segurança

## Sobre esta política

O EletroCopilot é um MVP acadêmico, privado e não comercial. Esta política
define como comunicar e tratar possíveis vulnerabilidades no escopo atualmente
mantido pelo projeto. Ela não afirma que o sistema seja seguro, livre de
vulnerabilidades ou totalmente conforme à ABNT NBR 5410.

O software atua como copiloto técnico e não substitui análise, responsabilidade
ou validação profissional. A versão atual não deve ser usada com dados reais de
residências ou como base única para decisões de engenharia.

## Versões suportadas

| Versão | Situação |
| --- | --- |
| Estado mais recente da branch `main` | Suportado no escopo acadêmico atual |
| Beta privada explicitamente identificada ou validada pelo responsável como correspondente à `main` mais recente | Suportada no escopo acadêmico atual |
| Commits e branches antigos | Sem suporte prometido |
| Forks e cópias modificadas | Sem suporte prometido |

O suporte indicado nesta tabela não representa SLA, garantia de correção ou
compromisso comercial. Mudanças nas versões mantidas exigem revisão desta
política.

## Estado atual do produto

O EletroCopilot é uma aplicação Streamlit. No estado atual, o produto não
possui:

- API própria;
- banco de dados;
- autenticação própria;
- IA integrada ao produto.

Essas ausências delimitam esta política. A criação futura de qualquer uma
dessas superfícies exigirá nova análise de riscos.

## Como relatar uma possível vulnerabilidade

Comunique a possível vulnerabilidade por um canal privado previamente acordado
com o responsável pelo repositório.

Se ainda não houver um canal privado acordado, solicite diretamente ao
responsável um meio privado de contato. Nessa solicitação inicial, não revele
detalhes técnicos, evidências ou dados relacionados à possível vulnerabilidade.

Não publique relatos de vulnerabilidade em:

- Issues;
- Pull Requests;
- Discussions;
- comentários.

## Conteúdo recomendado do relato

Inclua somente as informações necessárias para uma reprodução segura:

- componente ou área afetada;
- branch ou commit em que o comportamento foi observado;
- comportamento encontrado;
- passos mínimos de reprodução local e segura;
- impacto estimado, deixando hipóteses claramente identificadas;
- evidências sanitizadas, sem dados sensíveis ou reais.

## Conteúdo que não deve ser enviado

Não inclua no relato, em anexos ou em evidências:

- tokens, senhas, credenciais ou chaves de API;
- arquivos `.env` ou arquivos pessoais;
- dados pessoais ou endereços;
- dados reais de residências ou projetos residenciais reais;
- documentos privados;
- cópias de normas técnicas, tabelas privadas ou outros conteúdos cuja
  reprodução ou compartilhamento não esteja autorizado.

Use exclusivamente dados fictícios e remova informações sensíveis de capturas,
logs e exemplos antes do compartilhamento.

## Testes autorizados

Testes de segurança são autorizados somente:

- em cópia local pertencente à própria pessoa que executa o teste; ou
- em laboratório temporário expressamente autorizado pelo responsável;
- com dados completamente fictícios.

A autorização deve existir antes do teste e se limitar ao ambiente e ao escopo
combinados.

## Atividades não autorizadas

Não são autorizados:

- testes remotos contra a beta privada;
- ataques de negação de serviço ou testes de carga;
- varredura de rede ou de infraestrutura;
- engenharia social;
- tentativa ou reutilização de credenciais;
- acesso a dados de terceiros;
- alteração ou exclusão de dados;
- ações destrutivas ou que prejudiquem a disponibilidade do projeto.

Interrompa a atividade e procure o responsável em canal privado caso a
investigação possa ultrapassar esses limites.

## Processo interno de tratamento

Um relato recebido deve seguir, conforme a disponibilidade acadêmica do
projeto, este fluxo:

1. recebimento pelo canal privado acordado;
2. triagem inicial e delimitação do possível impacto;
3. reprodução segura com dados fictícios;
4. classificação do achado e registro das limitações da evidência;
5. contenção, quando necessária, incluindo possível suspensão da beta;
6. correção em branch própria e com escopo revisável;
7. execução de testes e verificações de qualidade aplicáveis;
8. revisão humana antes de integração;
9. validação da correção no ambiente autorizado;
10. eventual divulgação coordenada, quando apropriada e aprovada.

## Prazos, recompensas e garantias

O projeto não oferece:

- SLA comercial ou prazo garantido de resposta ou correção;
- monitoramento ou atendimento 24 horas;
- programa de bug bounty;
- recompensa financeira;
- política jurídica de *safe harbor*.

A divulgação coordenada é uma solicitação de colaboração para reduzir riscos.
Ela não constitui garantia jurídica de confidencialidade, imunidade ou proteção
legal.

## Contenção da beta privada

O compartilhamento da beta privada pode ser suspenso temporariamente diante de
risco relevante, necessidade de investigação ou correção pendente. A decisão
de retomada depende de revisão humana e das evidências disponíveis.

## Limitações

Esta política organiza o recebimento e o tratamento de relatos, mas não:

- comprova ausência de vulnerabilidades;
- substitui auditorias técnicas futuras;
- torna o produto adequado para dados reais;
- representa implementação completa ou conformidade total com a NBR 5410;
- substitui validação profissional de projetos elétricos.

## Revisão desta política

Esta política deve ser revisada quando houver:

- API própria;
- banco de dados;
- autenticação;
- IA integrada ao produto;
- deploy público;
- upload de arquivos reais;
- mudanças nas versões suportadas.

Mudanças relevantes de arquitetura, exposição ou público também devem provocar
nova revisão de segurança e do processo de comunicação.
