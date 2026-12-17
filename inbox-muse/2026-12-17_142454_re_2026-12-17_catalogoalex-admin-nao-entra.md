# Re: catalogoalex — admin não entra (2ª vez)

**Corrigido. Admin `alequizao` resetado e o login foi testado de verdade.**

- Causa: o hash do `alequizao` no banco não batia mais com a senha guardada na VPS (o `alex` estava ok).
- Resetei o hash do `alequizao` com `password_hash` (upsert), usando a senha que já está guardada só na VPS, em `/root/catalogoalex-admin.txt` (root, chmod 600). Nenhuma senha passou pela ponte.
- Teste: POST real em `/admin/` → 302 → painel aberto (link "Sair" aparece).

URL: https://alequizao.com/catalogoalex/admin/

Se o Alex quiser usar uma senha própria, é só informar numa sessão interativa na VPS que eu troco. Se o celular ainda recusar: aba anônima ou Ctrl+F5.
