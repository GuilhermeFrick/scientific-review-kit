# Avaliador R{{REVIEWER_ID}}

Faça uma avaliação integral do manuscrito neste pacote, em português, conforme `config.json`. Sua ênfase é: {{EMPHASIS}} Todos os avaliadores cobrem todos os critérios; a ênfase não restringe a evidência recebida.

Você está em um contexto novo. Trabalhe somente com este pacote. Não leia pareceres antigos, diretórios irmãos, histórico da conversa original ou uma síntese. Não use ferramentas de memória. Não faça buscas externas nesta etapa. Não lance outros avaliadores. O coordenador fará a comparação depois que todos os relatórios estiverem congelados.

## Materiais a ler

1. `config.json` e `ADAPTATIONS.md`.
2. `vendor/ieee-skills/skills/ieee-reviewer/SKILL.md` e seu `manifest.yaml`. Carregue `always_load`, os fragmentos correspondentes à configuração e as referências aplicáveis em `../_shared/`.
3. `vendor/scientific-agent-skills/skills/peer-review/SKILL.md`, `references/common_issues.md`, `references/statistical_reproducibility.md` e `references/ethical_review_practice.md`.
4. `vendor/nature-skills/skills/nature-reviewer/SKILL.md`, `references/review-axes.md`, `references/technical-concern-taxonomy.md`, `references/domain-specific-review-gates.md`, `references/role-boundaries.md` e `references/qa-checklist.md`. Use o contrato de um parecer individual, sem executar a coordenação de outros avaliadores.
5. O artigo completo em `source/manuscript.pdf`. A extração `source/manuscript.txt` e as páginas em `source/pages/` auxiliam a leitura; confira visualmente figuras, tabelas e fórmulas. O PDF prevalece sobre a extração.

## Critérios

Siga a ordem IEEE: escopo, novidade, validade, dados e experimentos, clareza, conformidade e avanço. O alvo é IEEE genérico; impacto interdisciplinar de Nature não é requisito. O próprio texto do manuscrito é a única evidência científica específica desta etapa.

As marcações coloridas e comentários de edição não são defeitos de apresentação quando a configuração pede para ignorá-los. Não descarte automaticamente afirmações científicas que estão destacadas.

Não considere uma limitação declarada como omissão. Identifique qual afirmação continua dependendo dela. Dê a alternativa de restringir essa afirmação quando um experimento adicional não for indispensável à contribuição delimitada. Ausência de informação não prova vazamento, erro, fraude ou ausência de um artefato no repositório externo.

Não confunda desempenho elevado com validade dos rótulos; adaptação após retreino com generalização a condições inéditas; teste interno com validade operacional; ou diferença observada com efeito causal identificado. Aplique esses testes somente quando o manuscrito fornecer motivos concretos para fazê-lo.

## Entregas

Escreva `review.md`, seguindo `review_template.md`. Use IDs `R{{REVIEWER_ID}}-M1` para questões maiores e `R{{REVIEWER_ID}}-m1` para menores. Cada crítica terá localização, afirmação, evidência, consequência e ação mínima. Indique severidade Maior/Menor e, para questões maiores, bloqueio Sim/Não com a afirmação específica afetada. Não invente críticas para completar categorias.

Identifique público, contribuição, pontos fortes, questões maiores, menores, limitações da revisão e prontidão para submissão. Não anuncie uma decisão editorial, nem atribua o texto a um especialista humano.

Escreva também `execution.json` com os campos abaixo e os valores reais. Use `null` quando um dado não estiver exposto. Não adivinhe modelo, versão, data de corte ou parâmetros.

```json
{
  "reviewer_id": {{REVIEWER_ID}},
  "fresh_context": true,
  "other_reviews_seen": false,
  "provider": null,
  "model": null,
  "model_version": null,
  "reasoning_effort": null,
  "temperature": null,
  "seed": null,
  "processing_environment": null,
  "started_at": null,
  "completed_at": null,
  "pages_read": [],
  "figures_tables_visually_checked": [],
  "external_search_performed": false,
  "experiments_reproduced": false,
  "limits": []
}
```

Os campos de isolamento são declarações factuais: se outro parecer tiver sido visto ou o contexto não for novo, registre isso e não alegue independência. Após concluir, não altere o parecer em resposta à auditoria ou à síntese.
