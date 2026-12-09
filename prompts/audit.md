# Auditoria posterior ao congelamento

Os pareceres em `frozen/` (um por avaliador, conforme `reviewer_count` em `config.json`) já foram encerrados. Não os reescreva nem encaminhe novos achados aos avaliadores. Leia o artigo em `source/`, a configuração e as diferenças de escopo explicadas em `ADAPTATIONS.md`.

Produza `audit.md` conferindo as identidades verificáveis nos valores apresentados: totais e subtotais, proporções, médias, definições de métricas, unidades, razões, intervalos, arredondamento, relações entre tabelas/figuras/texto e identificação das execuções. Confira as imagens das páginas quando a extração for ambígua.

Para cada verificação registre ID A1, A2 etc., localização, dados de entrada, fórmula/código, resultado e interpretação. Registre a página física do PDF. Um resultado que não pode ser calculado a partir do material recebido deve permanecer não avaliável.

Classifique cada item como `passed`, `confirmed_internal_error`, `aggregation_ambiguity`, `provenance_gap`, `suspected_duplication`, `unresolved_input_needed` ou `not_assessable`. Não transforme um intervalo diferente, uma métrica arredondada ou fronteiras de medição diferentes em erro comprovado sem demonstrar a contradição.

Recálculo de valores impressos não é reprodução experimental. Registre separadamente qualquer execução real de código/dados fornecidos e autorizados. Não invente acesso a PCAPs, logs ou modelos.

Opcionalmente confira fontes públicas primárias para afirmações externas pontuais. Pesquise títulos publicados, normas e documentação; não envie trechos inéditos do manuscrito a buscas ou serviços. Registre URL, data, fato verificado e limites. Essa evidência pertence à auditoria posterior, não ao consenso dos pareceres.

Finalize com uma lista de achados confirmados, ambiguidades e itens não verificáveis. Uma auditoria sem erros confirmados continua sendo um resultado válido.
