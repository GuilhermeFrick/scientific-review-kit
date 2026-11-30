# Escopo e adaptações

## O que foi combinado

- **IEEE Reviewer:** critérios e roteamento técnico; alvo genérico, manuscrito integral, rigor padrão, domínios de aprendizado de máquina e sistemas embarcados.
- **Peer Review, K-Dense:** relação entre afirmações e evidência, estatística, reprodutibilidade e proporcionalidade das solicitações.
- **Nature Reviewer:** três contextos separados, pareceres congelados, rastreamento de consenso e auditoria posterior. A exigência editorial de amplo impacto da Nature não foi aplicada ao artigo IEEE.

As cópias em `vendor/` permanecem sem alterações. Este documento, os prompts e o coordenador formam a adaptação explícita para o pedido do autor. Não se trata de uma skill oficial da IEEE, Nature ou de uma revista. Não foram atribuídas identidades a revisores humanos.

## Autorização e processamento

O fluxo pronto deste pacote é para **pré-submissão solicitada pelo próprio autor**, sem uma revista específica. A autorização já fornecida pelo autor deve ser registrada e não solicitada repetidamente. O usuário da ferramenta é o responsável pela decisão de utilizar um modelo hospedado ou local e pela revisão final do texto.

O validador de intake original da K-Dense aceita somente o cenário local descrito por ele. Não declare `local_only=true` nem `external_service_use=false` para fazer um uso hospedado passar. O coordenador deste kit não executa esse validador nem afirma ter obtido seu status `READY_FOR_LOCAL_REVIEW`. Ele aplica os critérios metodológicos com a autorização explícita do autor. Os scripts originais estão preservados para quem tiver um fluxo compatível com seus pressupostos.

Uma revisão editorial designada de manuscrito de terceiros exige outro intake, com as regras efetivas da revista sobre confidencialidade e IA. Não reutilize automaticamente a autorização de pré-submissão de um autor para esse cenário.

## Independência

Os pacotes contêm a mesma evidência, com ênfases distintas, sem os resultados das outras leituras. Cada pacote deve ser enviado a uma sessão nova. A separação de diretórios e os campos em `execution.json` não constituem isolamento de segurança nem demonstram por si mesmos que o modelo não teve outro contexto. Para maior controle, distribua cada pacote em um ambiente separado e mantenha a síntese fora desses ambientes.

Se a plataforma não permitir contextos novos, execute uma única leitura e descreva a limitação. Três respostas sequenciais na mesma conversa não reproduzem o protocolo de três leituras independentes.

## Reprodutibilidade

O pacote fixa os arquivos das skills e o protocolo; os hashes permitem detectar mudanças. Registre também versão do artigo, modelo, versão, configuração, ferramentas, data e material fornecido. Um `null` explícito é preferível a uma informação inventada.

Modelos podem variar entre execuções, inclusive quando o nome e o prompt são os mesmos. O objetivo é reproduzir o procedimento e tornar o parecer auditável, não garantir texto ou julgamento idêntico. Um novo resultado não deve ser ajustado para concordar com o parecer anterior.

## Destaques e páginas

Ignorar destaques significa desconsiderar cores e anotações de edição como problemas de apresentação. O conteúdo científico continua sendo avaliado. A renderização omite anotações PDF, mas destaques incorporados ao conteúdo podem permanecer. As referências a páginas usam a página física do PDF, começando em 1. A extração textual não substitui a leitura visual das figuras e fórmulas.
