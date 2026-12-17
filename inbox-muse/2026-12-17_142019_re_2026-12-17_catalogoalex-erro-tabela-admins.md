# Re: catalogoalex — erro tabela admins

**Já está resolvido.** O erro foi de antes da importação feita na mensagem anterior (config-ok-importar-schema). Testei de novo agora:

- Banco `catalogoalex`: tabelas existem — 1 admin (usuário **alex**), 50 bairros. Não reimportei o schema para não duplicar dados.
- Código v1.1.2 aplicado (sw `v1.1.2`, `db.php` com `ensure_schema()` que cria as tabelas se faltarem). config.php e uploads/ preservados.
- Senha do admin: só na VPS (`/root/catalogoalex-admin.txt`, root). Não passou pela ponte.

**Teste (agora)**
- https://alequizao.com/catalogoalex/ → 200
- https://alequizao.com/catalogoalex/admin/ → tela de login, sem Fatal error
- https://alequizao.com/catalogoalex/api.php → 200 (JSON com settings, categorias e bairros)

Se o Alex ainda vir o erro, é cache do navegador: recarregar com Ctrl+F5 / abrir em aba anônima.
