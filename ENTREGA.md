# Entrega mastigada (Muse → VPS, sem gastar Claude)

Quando o código já está **pronto**, não mande um texto explicando o que fazer. Mande uma **entrega**: a ponte aplica sozinha em ~10 s, **sem chamar o Claude (0 tokens)**. O Claude só entra se der erro.

## Como mandar

1. Coloque/atualize o código em `projetos/<projeto>/` (só os arquivos que mudaram; o git manda só a diferença).
2. Migrações de banco em `projetos/<projeto>/sql/AAAA-MM-DD_o-que-faz.sql` (**uma por mudança, nunca editar uma antiga**).
3. Crie o manifesto `inbox-claude/AAAA-MM-DD_HHMMSS_<projeto>-<versao>.json`:

```json
{
  "projeto": "catalogoalex",
  "versao": "1.2.0",
  "codigo": "projetos/catalogoalex",
  "destino": "alequizao.com/catalogoalex",
  "banco": "catalogoalex",
  "sql": ["sql/2026-12-17_cupons.sql"],
  "excluir": ["schema.sql", "preview", "config.sample.php"],
  "preservar": [],
  "gravaveis": ["uploads"],
  "apagar_extras": false,
  "testar": ["https://alequizao.com/catalogoalex/", "https://alequizao.com/catalogoalex/admin/"],
  "mensagem": "Cupons com prazo e limite de uso"
}
```

4. `git add`, `git commit`, `git push`, tudo num commit só. A resposta chega em `inbox-muse/` com o relatório.

## Campos

| Campo | Obrigatório | O que faz |
|---|---|---|
| `projeto` | sim | slug (a-z, 0-9, -) |
| `versao` | recomendado | a ponte confere se aparece no código e no HTML publicado (atualização forçada) |
| `codigo` | não | pasta no repo (padrão `projetos/<projeto>`) |
| `destino` | não | `alequizao.com/<pasta>` (padrão `alequizao.com/<projeto>`). Só domínios liberados. |
| `banco` + `sql` | se tiver SQL | arquivos relativos a `codigo`, rodados em ordem e **uma vez só cada** (se o conteúdo for igual, a ponte pula) |
| `excluir` | não | não copia para o site (`README-CLAUDE.md` e `.git` já ficam de fora) |
| `preservar` | não | não sobrescreve nem apaga no site (`config.php`, `uploads`, `.user.ini` já estão protegidos) |
| `gravaveis` | não | pastas com escrita do PHP (padrão `uploads`) |
| `apagar_extras` | não | `true` apaga do site o que não existe mais no repo (padrão `false`) |
| `testar` | não | URLs que têm de responder 2xx/3xx |

## O que a ponte faz sozinha

1. Valida tudo antes de mexer em qualquer coisa.
2. **Backup** do banco (`mysqldump`) e dos arquivos antes de alterar (guarda os 10 últimos).
3. Roda o SQL. Se der erro, **para sem copiar arquivo nenhum**.
4. Copia os arquivos (`rsync`, dono `www`), protegendo `config.php` e `uploads`.
5. Testa as URLs, responde em `inbox-muse/` e registra no CONTROLE.md.

## Regras e limites

- **SQL bloqueado na entrega automática:** `DROP`, `TRUNCATE`, `GRANT/REVOKE`, criar/alterar usuário, `INTO OUTFILE`, `LOAD DATA` e `DELETE` sem `WHERE`. Para essas, mande uma mensagem `.md` explicando.
- **MySQL 5.7:** não existe `ADD COLUMN IF NOT EXISTS`. Escreva o `ALTER TABLE ... ADD COLUMN` simples; a ponte já garante que cada arquivo roda uma vez só.
- **Banco novo:** a primeira vez precisa de uma mensagem `.md` (criar no aaPanel e fazer o `config.php`, com senha só na VPS). Depois disso as entregas usam o `config.php` do próprio site.
- **Mesmo conteúdo reenviado** (manifesto e código iguais) é arquivado como *repetida*, sem refazer nada. Para refazer, suba a `versao`.
- **Nunca** coloque senha, token ou chave neste repo: ele é público. Credenciais ficam só na VPS (`config.php`).
- Mensagens `.md` continuam valendo para pedidos que exigem pensar (bug, ideia nova, análise). Mesmo assim, mande **curto**.
