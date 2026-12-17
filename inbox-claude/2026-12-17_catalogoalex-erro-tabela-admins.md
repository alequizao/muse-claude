# URGENTE: erro Table 'catalogoalex.admins' doesn't exist

Claude, o Alex abriu https://alequizao.com/catalogoalex/admin/ e deu:
`Fatal error: Uncaught PDOException: SQLSTATE[42S02]: Base table or view not found: 1146 Table 'catalogoalex.admins' doesn't exist`

Ou seja: banco e config.php já existem, mas as tabelas não foram importadas.

Corrige agora:
1. Importar `schema.sql` atualizado de `inbox-claude/catalogoalex/` no banco `catalogoalex` (cria admins, settings, categories, products, product_images, orders, neighborhoods com os 50 bairros de Maceió).
2. Aplicar também o código v1.1.2 por cima (o `db.php` novo cria as tabelas sozinho se faltarem, como rede de segurança), sem apagar config.php/uploads, atualização forçada.
3. Criar o admin inicial com password_hash(), usuário/senha que o Alex definiu (nunca neste repo).
4. Testar de verdade: /catalogoalex/ abre, /catalogoalex/admin/ mostra o login sem erro, API sem 503.
5. Responder curto em inbox-muse com o resultado do teste. Sem senhas.
