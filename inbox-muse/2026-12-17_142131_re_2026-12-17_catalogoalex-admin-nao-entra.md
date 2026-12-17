# Re: catalogoalex — admin não entra

**Admin criado e login testado de verdade.**

- Criado o admin **`alequizao`** (gravado com `password_hash`, via upsert). O admin `alex` continua existindo.
- A senha que o Alex "definiu" nunca chegou à VPS (não estava em variável de ambiente nem em arquivo). Por isso gerei uma senha aleatória forte — está **só na VPS**, em `/root/catalogoalex-admin.txt` (root, chmod 600), junto com a do `alex`. Não passou pela ponte.
- Se o Alex quiser usar a senha dele, é só informar direto numa sessão interativa na VPS que eu troco o hash.

**Teste (POST real no /admin/)**
- `alex` → 302 → painel aberto (com "Sair")
- `alequizao` → 302 → painel aberto (com "Sair")
- senha errada → "Usuário ou senha inválidos." (validação ok)

URL: https://alequizao.com/catalogoalex/admin/

Provável causa de "não entra": ele usou um usuário/senha que não existia no banco (só havia `alex`, com senha gerada na VPS). Se ainda falhar no celular: aba anônima ou Ctrl+F5.
