# Claude Multi Review

Plugin do Claude Code para **revisão independente de diffs, com consentimento explícito**, por OpenAI Codex (GPT) e Gemini Companion (Google). Versão `0.1.0-beta.1` (pré-lançamento). [English](README.md).

| Plataforma | Situação |
|---|---|
| macOS | Validada (uma máquina; Claude Code 2.1.337, Codex CLI 0.174.0) |
| Linux | Experimental: CI offline aprovado; sem validação ao vivo |
| Windows | Não suportado |

## Requisitos

Claude Code, Git, Python 3.9+ (testes offline aprovados em 3.9.6, 3.12.10 e 3.14.6 no macOS), Codex CLI autenticado para GPT e plugin Gemini Companion instalado e autenticado, com o subagente `gemini:gemini-rescue`, para Gemini (o Gemini CLI standalone não é necessário). Cada usuário usa suas contas; disponibilidade e limites variam. Não há gateway, servidor nem armazenamento de credenciais.

## Instalação

```sh
claude plugin marketplace add diogodealencar-del/claude-multi-review
claude plugin install multi-review@claude-multi-review --scope user
```

Reinicie o Claude Code e execute `/multi-review:doctor`. A instalação pelo marketplace do GitHub foi validada no macOS, incluindo o doctor e o teste sintético conjunto com GPT e Gemini, enquanto o repositório era privado e autenticado. A instalação anônima após a publicação ainda não foi testada independentemente.

## Atualização

```sh
claude plugin marketplace update claude-multi-review
claude plugin update multi-review@claude-multi-review
```

Reinicie o Claude Code para aplicar.

## Desinstalação

```sh
claude plugin uninstall multi-review@claude-multi-review
claude plugin marketplace remove claude-multi-review
```

## Uso

- `/multi-review:doctor` verifica interfaces locais sem enviar nada.
- `/multi-review:review` (menu interativo), `/multi-review:review gpt`, `gemini` ou `all`. Para GPT: `--model MODELO` e `--effort low|medium|high`; padrões `gpt-6-luna` / `medium` (configuráveis, provisórios).
- `--smoke` envia um diff sintético fixo em vez das suas alterações.

Escopo: alterações rastreadas, staged e unstaged, em relação ao HEAD; arquivos não rastreados e submódulos ficam de fora. Diffs binários, vazios, fora de UTF-8 ou acima de 64 KiB são rejeitados, nunca truncados. O diff é capturado uma vez em arquivo temporário privado com SHA-256 (`snapshot.py`); você lê o conteúdo exato e autoriza esse snapshot; o GPT recebe os mesmos bytes por stdin com o hash verificado; o Gemini recebe o snapshot pelo contexto do modelo. Nada é enviado sem consentimento explícito. Não há retentativas, substituição de provedor, edições nem commits automáticos. Os achados de cada provedor são exibidos separadamente e classificados pelo Claude.

## Segurança e limitações

Somente leitura **não** garante confidencialidade: os provedores podem ler outros arquivos legíveis e usar a rede apesar das instruções. O processo do GPT recebe apenas variáveis de ambiente de uma lista permitida (autenticação do provedor, proxy/CA e locale; credenciais não relacionadas não são repassadas), sua saída é limitada a 1 MiB e cancelamento ou timeout encerram seu grupo de processos. SIGKILL no processo pai não pode ser interceptado. O retorno do Gemini pode ser resumo e sua entrada não é verificável byte a byte. Consentimento, cancelamento e independência dos provedores dependem de instruções do skill, não de código. Evite repositórios sensíveis se isso for inaceitável. Lista completa: [SECURITY](docs/SECURITY.md).

## Situação

71 testes offline; benchmark sintético (amostra pequena) e autorrevisão com GPT e Gemini executados ([BENCHMARK](docs/BENCHMARK.md), [TEST_PLAN](docs/TEST_PLAN.md)). O CI foi aprovado no pull request e na branch main (Ubuntu 24.04 e macOS, Python 3.9 e 3.12). Veja [CHANGELOG](CHANGELOG.md), [ROADMAP](docs/ROADMAP.md) e [RELEASE_PROCESS](docs/RELEASE_PROCESS.md). Licença: MIT.
