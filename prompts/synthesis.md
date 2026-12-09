# Síntese após os pareceres congelados e a auditoria

Leia `config.json`, `ADAPTATIONS.md`, todos os pareceres em `frozen/` (um por avaliador, conforme `reviewer_count`), `audit.md` e o artigo em `source/`. Não altere nem peça nova edição dos pareceres originais.

Produza `synthesis.md` em português com:

1. Identificação da versão e avaliação limitada de prontidão, sem decisão editorial.
2. Contribuição e resultados sustentados pelo material.
3. Questões consolidadas S1, S2 etc., ordenadas por impacto. Cada uma aponta para os IDs originais, páginas e evidência. Preserve discordâncias de severidade e bloqueio. Consenso exige que pelo menos dois pareceres tenham apontado o mesmo problema; não infira unanimidade sobre a severidade.
4. Riscos e afirmações ainda não sustentadas. Diferencie limitação declarada, informação ausente, hipótese e defeito demonstrado.
5. Ajustes menores com os respectivos IDs. Questões maiores não devem ser convertidas em menores só para facilitar a revisão.
6. Plano proporcional: correções de texto/documentação; verificações indispensáveis; novos experimentos condicionados às alegações que o autor escolher manter.
7. Síntese pelos critérios gerais IEEE e limites da análise.
8. Fontes públicas efetivamente consultadas e atribuição das três skills. Inclua a referência atual da K-Dense quando seu método tiver contribuído materialmente; confira os metadados em fonte primária antes de citá-los.

Críticas que vêm de skills adicionais de um avaliador (seção "Itens das skills adicionais" e campo `reviewer_skills` em `config.json`) contam para o consenso como as demais; indique de qual skill vieram. Não apresente a auditoria posterior como uma descoberta independente dos avaliadores. Não use diferenças de execução como erros sem comprovação. Não faça promessas de aceitação editorial.

Declare que os pareceres são gerados por IA e que independência de contexto não equivale a diversidade de especialistas humanos. Se os metadados mostrarem falha de isolamento, explicite a limitação. Indique o que foi e não foi reproduzido experimentalmente.

Não repita os apêndices nem toda a tabela da auditoria em `synthesis.md`; o comando de montagem fará essa inclusão, preservando os originais.
