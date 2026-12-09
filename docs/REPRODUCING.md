# Repetir ou estender uma análise

## Mesma versão do artigo

1. Use a mesma versão do repositório e execute `verify-sources`.
2. Compare o SHA-256 do PDF com `provenance/original_review_manifest.json`, se a intenção for repetir a análise de 29/11/2026.
3. Prepare uma execução nova; nunca reutilize um diretório com pareceres.
4. Use a mesma configuração, material e critérios. Registre o modelo, versão e parâmetros disponíveis em cada `execution.json`; valores desconhecidos permanecem `null`.
5. Use contextos novos sem os achados anteriores. Mesmo mantendo o modelo, não há garantia de saída idêntica.
6. Congele os três pareceres antes da auditoria e da síntese.
7. Compare a nova síntese com a antiga somente depois de concluir a nova execução. Não ajuste os pareceres para obter concordância.

O comando `check` verifica integridade dos arquivos registrados; não atesta a qualidade científica ou a independência real das sessões. O comando `freeze` verifica as declarações de isolamento e os arquivos, mas não controla a memória interna do serviço escolhido.

## Nova versão do artigo

Use outro nome, por exemplo `runs/artigo-v2`. Mantenha a configuração se quiser comparar a evolução. Não forneça o parecer antigo aos três avaliadores na primeira leitura. Após o congelamento, o autor pode realizar uma comparação separada para verificar quais problemas foram resolvidos.

Para mudar os domínios ou o rigor, copie `config/ieee-general.json`, altere os campos e use `--config caminho/config.json` em `prepare`. As ênfases devem ser definidas antes das leituras. O coordenador suporta três ou mais avaliadores (veja `docs/MAIS-REVISORES.md`) e o cenário de pré-submissão autorizada pelo autor.

## Usar as skills separadamente

Você pode apontar diretamente para o `SKILL.md` da skill desejada dentro de `vendor/`. Preserve o diretório completo, incluindo `references/`, `assets/`, `scripts/` e `agents/`, quando existirem. Para a IEEE Reviewer, mantenha também `skills/_shared/` como diretório irmão: o manifesto usa caminhos relativos para ele.

Este pacote não instala nem habilita automaticamente skills na sua conta. Métodos de instalação dependem da ferramenta escolhida. A leitura por caminho explícito evita depender de descoberta automática e é suficiente para executar o protocolo deste repositório.

## Registrar o ambiente

Além dos campos dos avaliadores, registre quando possível:

- Nome e versão do aplicativo/CLI, versão exata do modelo e data.
- Parâmetros que o provedor efetivamente expõe, sem inventar temperatura ou seed.
- Ferramentas habilitadas e se o processamento foi local ou hospedado.
- Material complementar incluído e verificações realmente executadas.
- Alterações de configuração ou fontes públicas consultadas depois do congelamento.

Os scripts do kit não possuem integração com API de modelo e não precisam de chave. O agente utilizado pode ter seus próprios requisitos de conta e custos.

## Recuperar o Git e publicar depois

O ZIP inclui o código pronto para abrir e um arquivo Git bundle. Para recuperar o histórico inicial:

```bash
git clone scientific-review-kit.bundle scientific-review-kit-git
cd scientific-review-kit-git
git status
```

Depois de criar um repositório vazio na sua própria conta, remova o remoto local criado pelo clone do bundle e acrescente o endereço real do seu repositório:

```bash
git remote remove origin
git remote add origin URL_REAL_DO_SEU_REPOSITORIO
git push -u origin main
```

`URL_REAL_DO_SEU_REPOSITORIO` é um marcador a substituir. Nenhum repositório foi publicado por este pacote. Não inclua `runs/` nem `input/` no commit; eles podem conter versões inéditas de artigos. Para distribuir os arquivos de terceiros, mantenha as licenças e avisos existentes.

## Atualizar as fontes

Os arquivos em `vendor/` não se atualizam sozinhos. Para uma atualização deliberada, recupere um novo commit dos projetos de origem, confira as mudanças e licenças, atualize o inventário e os hashes em `sources.lock.json`, e registre um novo commit do kit. Não sobrescreva uma execução em andamento. O pacote atual permanece disponível pelo bundle e seus hashes.
