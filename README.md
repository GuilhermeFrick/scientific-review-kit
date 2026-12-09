# Scientific Review Kit

Um repositório para reproduzir o **procedimento** de revisão de pré-submissão usado no artigo SOME/IP de Guilherme Frick: critérios gerais IEEE, três leituras em contextos separados, congelamento dos pareceres, auditoria e síntese. Saída em português.

O pacote inclui cópias completas das três skills de revisão, suas dependências e licenças. Não é necessário baixar os repositórios inteiros nem instalar as outras skills dessas coleções. Os 34 arquivos recuperados durante a análise original são idênticos, byte a byte, às respectivas cópias deste pacote. Veja `provenance/original_skill_files.json`.

## Conteúdo

| Componente | Função | Local |
|---|---|---|
| IEEE Reviewer | Critérios e roteamento da avaliação técnica | `vendor/ieee-skills/skills/ieee-reviewer/` |
| Dependências IEEE | Referências compartilhadas exigidas pelo manifesto | `vendor/ieee-skills/skills/_shared/` |
| Peer Review, K-Dense | Evidência, método, estatística e reprodutibilidade | `vendor/scientific-agent-skills/skills/peer-review/` |
| Nature Reviewer | Leituras separadas, consenso, severidade e auditoria | `vendor/nature-skills/skills/nature-reviewer/` |
| Protocolo em português | Prompts e configuração aplicados ao cenário IEEE | `prompts/`, `config/`, `docs/ADAPTATIONS.md` |
| Coordenador local | Preparar pacotes, verificar hashes e montar o parecer | `scripts/review.py` |

As skills são projetos da comunidade, não ferramentas oficiais das editoras. As adaptações estão fora de `vendor/`; os arquivos originais não foram modificados.

## Começo rápido

Requisitos: Python 3.11 ou posterior e um agente capaz de ler arquivos e imagens. Git é opcional para usar o ZIP. O código de preparação não chama modelos nem serviços de rede.

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/review.py verify-sources
python scripts/review.py prepare /caminho/artigo.pdf runs/artigo-v1
```

Windows PowerShell, sem precisar ativar o ambiente:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/review.py verify-sources
.\.venv\Scripts\python.exe scripts/review.py prepare "C:\caminho\artigo.pdf" runs/artigo-v1
```

Nos comandos seguintes, use `python` no ambiente virtual ativo, ou substitua por `.\.venv\Scripts\python.exe` no Windows.

### 1. Fazer três leituras separadas

Abra **uma sessão nova para cada pacote**, sem o histórico da revisão anterior:

- `runs/artigo-v1/packets/reviewer_1/`
- `runs/artigo-v1/packets/reviewer_2/`
- `runs/artigo-v1/packets/reviewer_3/`

Em cada sessão, peça:

> Leia START_HERE.md e execute a revisão deste pacote. Trabalhe somente neste diretório. Entregue review.md e execution.json conforme as instruções.

Se usar o Codex CLI, as sessões podem ser iniciadas assim, uma de cada vez:

```bash
codex -C runs/artigo-v1/packets/reviewer_1 "Leia START_HERE.md e execute a revisão deste pacote."
codex -C runs/artigo-v1/packets/reviewer_2 "Leia START_HERE.md e execute a revisão deste pacote."
codex -C runs/artigo-v1/packets/reviewer_3 "Leia START_HERE.md e execute a revisão deste pacote."
```

Esses exemplos foram conferidos no help do Codex CLI 0.172.0-alpha.2. Não use `resume` nem `fork` de uma sessão com outro parecer. O isolamento aqui é de contexto e procedimento; pastas diferentes não são uma barreira de segurança. Também é possível entregar cada pasta completa a uma conversa nova de outra ferramenta com suporte a arquivos.

### 2. Congelar e auditar

Quando os três pacotes contiverem `review.md` e `execution.json`:

```bash
python scripts/review.py freeze runs/artigo-v1
python scripts/review.py audit-packet runs/artigo-v1
```

Abra uma sessão nova em `runs/artigo-v1/audit/` e peça para executar `START_HERE.md`. A entrega será `audit.md`. Só agora pode ocorrer a conferência externa pontual de fontes públicas. Não envie os achados de volta aos avaliadores.

### 3. Sintetizar e montar

```bash
python scripts/review.py synthesis-packet runs/artigo-v1
```

Abra uma sessão nova em `runs/artigo-v1/synthesis/`, execute `START_HERE.md` e gere `synthesis.md`. Depois:

```bash
python scripts/review.py assemble runs/artigo-v1
python scripts/review.py check runs/artigo-v1
```

O resultado estará em **`runs/artigo-v1/output/parecer.md`**, acompanhado de `provenance.json`. A montagem preserva os três pareceres, acrescenta a auditoria e coloca a síntese primeiro. Para PDF, use seu editor Markdown ou peça a conversão à ferramenta escolhida, conferindo a paginação e a renderização antes de compartilhar.

## Mais revisores ou revisores com skills próprias

O número de revisores vem de `reviewer_count` na configuração (três por padrão, no mínimo três), com uma ênfase por revisor em `reviewer_emphases`. Uma skill de revisão escrita por alguém, com itens específicos, entra no pipeline pelo campo `reviewer_skills`, que a liga a um revisor: o `prepare` copia a skill para o pacote dele, o parecer ganha uma tabela com cada item da skill e o `freeze` confere se ela foi aplicada. O passo a passo está em **`docs/MAIS-REVISORES.md`**.

## Um único pedido ao agente coordenador

Se a plataforma tiver execução de comandos e subagentes com contexto novo, você pode abrir este repositório e pedir:

> Use este repositório para revisar meu artigo em /caminho/artigo.pdf. Sou o autor e autorizo a análise. Siga o README e docs/ADAPTATIONS.md, use critérios gerais IEEE, ignore marcações editoriais, prepare três leituras em contextos novos, congele os pareceres, faça a auditoria posterior e produza a síntese em português. Registre as versões realmente disponíveis e não invente resultados. Não publique o manuscrito. Entregue o parecer consolidado com localização, severidade, evidência e ação mínima para cada crítica.

Se não houver três contextos novos, o agente deve declarar essa limitação e fazer uma única leitura. Três respostas da mesma conversa não reproduzem a independência do protocolo.

## O que é e não é reproduzido

O pacote fixa as skills, os prompts, a configuração, os arquivos de entrada e as etapas. Ele **não promete um parecer textual idêntico**: modelos, versões e execuções podem variar. O nome exato e a configuração completa do modelo da análise original não estavam disponíveis para registro; o manifesto histórico deixa esses campos desconhecidos.

O coordenador foi criado depois da primeira análise para tornar o procedimento repetível. Ele não foi o programa que executou aquela análise. A preparação e a preservação de artefatos são automatizadas; o julgamento científico continua sendo produzido pelo agente e verificado pelo autor. Não há execução automática dos experimentos do artigo.

O manuscrito e o conteúdo dos pareceres anteriores não estão no código do projeto. Coloque cada nova versão em uma execução diferente. `input/` e `runs/` ficam fora do Git para impedir que dados de trabalho entrem no pacote por acidente.

## Verificação e licenças

```bash
python scripts/review.py verify-sources
python -m unittest discover -s tests -v
```

`sources.lock.json` contém os commits de origem e SHA-256 dos 96 arquivos de terceiros. Os arquivos originais são MIT (IEEE Reviewer e K-Dense) ou Apache-2.0 (Nature Reviewer), conforme suas licenças preservadas. O código novo do coordenador e a documentação são MIT. Veja `THIRD_PARTY_NOTICES.md`.

O arquivo `scientific-review-kit.bundle`, entregue junto do código, permite recuperar o repositório Git inicial com `git clone scientific-review-kit.bundle scientific-review-kit-git`. Ele não contém credenciais nem aponta para uma conta remota. Para publicar depois, configure seu próprio repositório remoto conforme `docs/REPRODUCING.md`.
