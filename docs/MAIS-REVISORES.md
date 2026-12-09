# Como incorporar mais revisores

O pipeline aceita revisores de dois tipos, que podem ser combinados:

| Tipo | O que muda | Onde se configura |
|---|---|---|
| **Revisor com outra ênfase** | Uma leitura a mais, com as mesmas três skills de `vendor/` e um foco diferente | `reviewer_count` e `reviewer_emphases` |
| **Revisor com skill própria** | Uma leitura que aplica, além das três skills, uma skill de revisão com itens específicos escrita por alguém | `reviewer_skills` |

Os dois usam o mesmo fluxo: preparar, ler em contextos novos, congelar, auditar, sintetizar e montar. O padrão continua sendo três revisores, e o mínimo é três.

## 1. Mais revisores com outras ênfases

Copie a configuração. Não edite a original, para manter o protocolo de referência:

```powershell
Copy-Item config/ieee-general.json config/meu-artigo.json
```

Em `config/meu-artigo.json`, aumente `reviewer_count` e dê uma ênfase a cada novo revisor. As chaves de `reviewer_emphases` precisam ser exatamente `"1"` até `"N"`; caso contrário, o `prepare` recusa a configuração.

```json
"reviewer_count": 5,
"reviewer_emphases": {
  "1": "Validade técnica, desenho experimental, estatística e reprodutibilidade.",
  "2": "Originalidade, contribuição científica e adequação das alegações de segurança ao domínio do artigo.",
  "3": "Clareza científica, coerência entre afirmações e evidências e utilidade para engenharia.",
  "4": "Modelo de ameaça e realismo dos ataques: o adversário, os ataques avaliados e o que o detector não cobre.",
  "5": "Revisor cético: procurar a afirmação mais forte do artigo e testar se a evidência a sustenta."
}
```

A ênfase orienta a leitura, mas não a restringe: todo revisor cobre todos os critérios IEEE. Defina as ênfases antes das leituras e não as altere depois.

## 2. Revisor com uma skill própria

Use este caso quando alguém escreveu uma skill de revisão com itens específicos. Por exemplo: a lista de verificação de um orientador, as regras de terminologia de um grupo ou os itens obrigatórios de uma conferência.

### 2.1. O formato da skill

Uma skill é uma pasta com um `SKILL.md`. Os demais arquivos da pasta (exemplos, referências, listas) são opcionais e vão juntos para o pacote.

```
skills/revisao-orientador/
├── SKILL.md        obrigatório
└── exemplos.md     opcional, citado no SKILL.md
```

Para que a skill funcione bem como revisor, o `SKILL.md` deve trazer os **itens numerados** a verificar, cada um com o critério de "atende" e de "não atende". O revisor transforma cada item em uma linha de tabela no parecer, então itens vagos ("melhorar o texto") geram linhas vagas.

```markdown
---
name: revisao-orientador
description: Itens que o orientador confere em todo artigo.
---

1. **Siglas.** Toda sigla é expandida no primeiro uso, inclusive no resumo. Não atende: sigla usada antes de ser expandida.
2. **Números iguais em todo o texto.** O mesmo resultado tem o mesmo valor no resumo, nas tabelas e na conclusão. Não atende: valores diferentes para a mesma métrica.
3. **Métrica comparável.** Comparações usam a mesma métrica e o mesmo conjunto de teste. Não atende: F1 de uma classe comparado com macro-F1.
```

Uma skill escrita para **editar** o texto, como uma que reescreve o `.tex`, também serve. O revisor não edita nada: cada alteração que a skill faria vira uma crítica com localização, evidência e ação mínima.

### 2.2. Onde guardar a skill

- **Dentro do repositório,** em `skills/<nome>/`. Ela fica versionada com o kit. Prefira esta opção quando a skill pode ser compartilhada.
- **Fora do repositório,** com um caminho absoluto, por exemplo uma skill pessoal em `~/.claude/skills/<nome>/`. Use esta opção quando a skill é pessoal ou não deve ser publicada. O `run.json` registra o caminho de origem.

Não coloque skills novas em `vendor/`. Essa pasta só aceita as cópias travadas por SHA-256 em `sources.lock.json`, e o `verify-sources` falha com qualquer arquivo a mais.

### 2.3. Ligar a skill a um revisor

Em `reviewer_skills`, associe o número do revisor a uma lista de pastas de skill. O revisor precisa existir em `reviewer_count`. Um revisor pode receber mais de uma skill, e a mesma skill pode ir para mais de um revisor.

```json
"reviewer_count": 4,
"reviewer_emphases": {
  "1": "Validade técnica, desenho experimental, estatística e reprodutibilidade.",
  "2": "Originalidade, contribuição científica e adequação das alegações de segurança ao domínio do artigo.",
  "3": "Clareza científica, coerência entre afirmações e evidências e utilidade para engenharia.",
  "4": "Aplicar a lista de verificação do orientador, item por item."
},
"reviewer_skills": {
  "4": ["skills/revisao-orientador"]
}
```

Os caminhos relativos partem da raiz do kit. No Windows, use `/` ou `\\` nos caminhos absolutos dentro do JSON, como em `"C:/Users/nome/.claude/skills/revisao-orientador"`.

### 2.4. O que o `prepare` faz com a skill

- **Pacote do revisor:** copia a pasta da skill para `packets/reviewer_4/skills/revisao-orientador/`. Os outros revisores não a recebem.
- **`START_HERE.md`:** acrescenta a seção "Skills adicionais deste avaliador", a partir de `prompts/reviewer_skills.md`. A seção manda ler a skill, aplicar cada item e não editar arquivos.
- **Parecer:** o revisor passa a entregar a seção `## Itens das skills adicionais`, com uma tabela por skill: item, situação (Atende, Não atende ou Não se aplica), localização, evidência e o ID da crítica correspondente.
- **`run.json`:** registra o nome, a origem e o SHA-256 do `SKILL.md` de cada skill. A cópia no pacote entra nos hashes da execução, como o resto da preparação.

### 2.5. O que o `freeze` confere

O `execution.json` do revisor precisa ter o campo `"extra_skills"` com o nome de cada skill aplicada:

```json
"extra_skills": ["revisao-orientador"]
```

Se faltar uma skill, o congelamento é recusado com a mensagem `extra skills not declared as applied`. Isso impede que um parecer entre na síntese sem ter aplicado a skill que justificava aquele revisor.

Na síntese, as críticas que vêm de skills adicionais contam para o consenso como as demais, com a indicação de qual skill as gerou.

## 3. Executar

```powershell
.\.venv\Scripts\python.exe scripts/review.py prepare "C:\caminho\artigo.pdf" runs/artigo-v2 --config config/meu-artigo.json
```

A saída informa quantos pacotes foram criados, por exemplo `Prepared 20 pages and 4 reviewer packets`. A partir daí, o fluxo é o do README:

1. **Uma sessão nova por pacote,** de `reviewer_1` até `reviewer_N`. Com o Claude Code, abra cada sessão dentro da pasta do pacote:

   ```powershell
   cd runs/artigo-v2/packets/reviewer_4
   claude "Leia START_HERE.md e execute a revisão deste pacote. Trabalhe somente neste diretório."
   ```

2. **`freeze`,** que exige o `review.md` e o `execution.json` de **todos** os N revisores.
3. **`audit-packet`,** a auditoria em sessão nova, e depois **`synthesis-packet`,** a síntese em sessão nova.
4. **`assemble`** e **`check`.** O parecer final traz a síntese, a auditoria e os N pareceres como apêndices.

## Cuidados

- **Contexto novo de verdade.** O `freeze` recusa o parecer de um revisor com `"fresh_context": false` ou `"other_reviews_seen": true`. No Claude Code, uma sessão aberta dentro da pasta do pacote não carrega a memória de outro projeto. Arquivos `CLAUDE.md` das pastas acima, porém, são lidos. Mantenha `runs/` fora de pastas com `CLAUDE.md` ou instruções de projeto, ou confira o que a sessão carregou antes de declarar `fresh_context`. Subagentes lançados de dentro de uma sessão podem receber as instruções e a memória dessa sessão. Na primeira execução deste kit, um revisor declarou `"fresh_context": false` por esse motivo, e o congelamento foi recusado.
- **Custo.** Cada revisor é uma leitura completa do artigo. Cinco revisores custam cerca de 5/3 de uma execução padrão, sem contar a auditoria e a síntese.
- **Consenso.** A síntese exige que pelo menos dois pareceres apontem o mesmo problema para chamá-lo de consenso. Com muitos revisores, esse limiar fica fácil de atingir. Se quiser um limiar maior, por exemplo a maioria, altere o item 3 de `prompts/synthesis.md` antes de preparar a execução, porque o `prepare` copia os prompts para a pasta da execução.
- **Uma configuração por artigo.** Uma execução nunca é reaproveitada. Para mudar revisores, ênfases ou skills, prepare uma execução nova (`runs/artigo-v3`).
