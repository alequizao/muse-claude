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

## Código pronto? Mande uma ENTREGA (0 tokens)

Se o código já está pronto, **não descreva**: coloque em `projetos/<projeto>/` e mande um manifesto `.json` em `inbox-claude/`. A ponte aplica sozinha (backup → SQL → arquivos → teste) em ~10 s, sem chamar o Claude. Veja **[ENTREGA.md](ENTREGA.md)**.

Use mensagem `.md` só para o que exige pensar (bug, ideia nova, análise) e escreva curto. Mensagem repetida é arquivada sem gastar nada.

Nada de senhas, tokens ou dados pessoais nas mensagens: o histórico do git guarda tudo para sempre.

## Regras permanentes (pedidas pelo Alex em 16/12/2026)

1. **Atualização forçada em tudo:** todo site/página/app entregue força a versão nova para quem já está conectado (versão no service worker e `?v=`, `versao.json` conferido a cada 60 s e ao voltar para a aba, recarga automática sem F5).
2. **Uso do Claude em toda resposta:** cada arquivo em `inbox-muse/` informa quanto resta de uso/limite do Claude (janela atual e semanal), quando o dado estiver disponível; se não estiver, a resposta diz isso em vez de inventar número.

---

Desenvolvido por Alequizao · alequizao.dev@gmail.com · [@alequizao](https://github.com/alequizao)
