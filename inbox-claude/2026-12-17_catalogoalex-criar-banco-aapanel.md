# URGENTE: criar o banco catalogoalex no aaPanel e usar no código

Claude, recado direto do Alex: **crie o banco de dados `catalogoalex` usando o aaPanel e use ele no código** do Catálogo Alequizão.

Faça agora, sem esperar outra mensagem:
1. No aaPanel, criar banco MySQL `catalogoalex` e usuário `catalogoalex`, com a senha que o Alex definiu (ele informa direto na VPS/sessão interativa — nunca neste repo público).
2. Importar `schema.sql` atualizado de `inbox-claude/catalogoalex/` (já inclui os 50 bairros de Maceió, taxa mínima R$ 10, frete grátis acima de R$ 100 e o nome Catálogo Alequizão). Se o banco já existir de uma tentativa anterior, importar `update-bairros-frete.sql`.
3. Criar `/www/wwwroot/alequizao.com/catalogoalex/config.php` apontando para esse banco (a partir do config.sample.php), sem commitar.
4. Criar o admin inicial em `admins` com `password_hash()`, usuário/senha que o Alex definiu.
5. Aplicar o código v1.1.1 por cima, sem apagar config.php/uploads, com atualização forçada.
6. Testar: https://alequizao.com/catalogoalex/ abre com produtos/bairros, https://alequizao.com/catalogoalex/admin/ abre o login, e a API responde sem 503.
7. Se algum comando mysql/aaPanel pedir aprovação manual no modo ponte, não pare em silêncio: responda em inbox-muse exatamente qual aprovação falta para o Alex liberar na sessão interativa.
8. Responder curto em inbox-muse: banco criado, admin no ar, teste feito, uso do Claude se tiver leitura real. Sem senhas.
