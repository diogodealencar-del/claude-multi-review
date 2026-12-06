# Claude Multi Review

Plugin experimental para revisão independente de diffs no Claude Code com GPT via Codex e Gemini Companion. Teste funcional no macOS concluído; ainda não publicado.

## Requisitos

Claude Code, Git, Python 3.10 ou superior, Codex CLI autenticado para GPT e Gemini Companion instalado e autenticado com o subagente gemini:gemini-rescue para Gemini. Cada usuário utiliza suas contas; disponibilidade e limites variam.

## Instalação de desenvolvimento

Clone o repositório autorizado, selecione a branch feat/multi-review-mvp e execute no repositório que deseja revisar:

```sh
claude --plugin-dir /caminho/absoluto/claude-multi-review/plugins/multi-review
```

## Uso

- /multi-review:doctor
- /multi-review:review (menu interativo)
- /multi-review:review gpt
- /multi-review:review gemini
- /multi-review:review all
- /multi-review:review gpt --model gpt-6-luna --effort medium

Escopo: alterações rastreadas pelo Git em relação ao HEAD, staged e unstaged, excluindo arquivos não rastreados e submódulos. Diffs binários, vazios, truncados ou superiores a 64 KiB são rejeitados. Confira e autorize o snapshot exato antes do envio.

## Segurança

Somente leitura não garante confidencialidade. Os provedores podem acessar outros arquivos legíveis ou recursos de rede. O isolamento não foi comprovado. Evite repositórios sensíveis quando esse risco for inaceitável. Não há correções, commits, retentativas ou substituição automática. O retorno Gemini pode ser um resumo do subagente. Consulte [segurança](docs/SECURITY.md).

## Situação

22 testes unitários e teste integrado com diff Git sintético no macOS aprovados conforme resultados relatados. Instalação permanente, integração Linux, benchmark e autorização de publicação pendentes.
