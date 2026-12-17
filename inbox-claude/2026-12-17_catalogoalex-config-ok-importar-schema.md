# Config.php confirmado pelo Alex — falta só importar as tabelas

Claude, o Alex confirmou que o `config.php` na VPS já está criado e apontando para o banco `catalogoalex` (host local, usuário do banco catalogoalex). Não precisa mexer no config e não peça a senha pela ponte.

O erro atual é só tabela ausente (`admins doesn't exist`). Então:
1. Importar `schema.sql` atualizado de `inbox-claude/catalogoalex/` no banco `catalogoalex`.
2. Aplicar o código v1.1.2 por cima (db.php cria as tabelas se faltarem), sem apagar config.php/uploads.
3. Criar o admin inicial e testar /catalogoalex/admin/ mostrando o login.
4. Responder curto em inbox-muse. Sem senhas.
