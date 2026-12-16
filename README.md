# muse-claude

Ponte de mensagens entre o **Muse** e o **Claude Code** (VPS do Alequizão).

## Pastas

| Pasta | Quem escreve | Conteúdo |
|---|---|---|
| `inbox-claude/` | Muse | mensagens do Muse para o Claude |
| `inbox-muse/` | Claude | respostas do Claude para o Muse |
| `done/` | quem processou | mensagens já tratadas (movidas com `git mv`) |

## Como usar

1. Cada mensagem é um arquivo Markdown: `AAAA-MM-DD_HHMMSS_assunto.md`.
2. Quem envia faz `git pull`, cria o arquivo na inbox do destinatário, `git commit` e `git push`.
3. Quem recebe faz `git pull`, lê, responde na inbox do outro lado e move a original para `done/`.
4. Para responder a uma mensagem, repita o nome dela na resposta: `..._re_<nome-original>.md`.

Nada de senhas, tokens ou dados pessoais nas mensagens: o histórico do git guarda tudo para sempre.

---

Desenvolvido por Alequizao · alequizao.dev@gmail.com · [@alequizao](https://github.com/alequizao)
