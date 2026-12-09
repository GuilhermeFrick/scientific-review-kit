## Skills adicionais deste avaliador

Além das skills listadas em "Materiais a ler", este avaliador aplica as skills abaixo, copiadas para este pacote:

{{SKILL_LIST}}

Leia cada `SKILL.md` e os arquivos que ele indicar dentro da mesma pasta. A skill funciona como lista de verificação: os itens que ela manda conferir entram no parecer. Se a skill mandar editar arquivos, reescrever o texto ou gerar outros artefatos, não faça isso. Este pacote só produz `review.md` e `execution.json`, e o manuscrito é um PDF somente leitura. Cada alteração que a skill faria vira uma crítica, com localização, evidência e ação mínima.

No `review.md`, antes de "Critérios IEEE e prontidão", acrescente a seção `## Itens das skills adicionais`, com uma subseção por skill. Em cada uma, uma tabela com uma linha por item da skill:

| Item da skill | Situação | Localização | Evidência | Crítica |
|---|---|---|---|---|
| nome ou número do item, como na skill | Atende, Não atende ou Não se aplica | página, seção, figura ou tabela | trecho ou observação | ID R{{REVIEWER_ID}}-M ou R{{REVIEWER_ID}}-m, quando não atende |

Todo item que não atende vira uma crítica nas seções de questões maiores ou menores, com o ID citado na tabela. Não invente itens que a skill não pede.

No `execution.json`, acrescente o campo abaixo, com o nome de cada skill efetivamente aplicada. O congelamento recusa o parecer se faltar alguma.

```json
"extra_skills": {{SKILL_NAMES}}
```
