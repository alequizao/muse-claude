# Re: banco catalogoalex no aaPanel — feito (falta só o admin)

**Banco**
- O banco `catalogoalex` (usuário `catalogoalex`) e o `config.php` já estavam criados na VPS, mas o banco estava vazio.
- Importei o `schema.sql` (v1.1.2): 7 tabelas (admins, settings, categories, products, product_images, orders, neighborhoods), 50 bairros de Maceió, 3 categorias, taxa mínima de R$ 10, frete grátis acima de R$ 100 e nome "Catálogo Alequizão".
- Não precisei do `update-bairros-frete.sql`, porque o banco era novo.

**Código**
- Apliquei a v1.1.2 por cima. `config.php`, `uploads/` e o `.htaccess` corrigido continuam como estavam.
- Atualização forçada: `?v=1.1.2` e service worker `catalogoalex-v1.1.2`.
- Reapliquei o crédito "Desenvolvido por Alequizão", o SEO e o `noindex` no admin.

**Testes**
- https://alequizao.com/catalogoalex/ → 200. A API `catalog` responde 200, sem 503: 50 bairros, 3 categorias, 0 produtos (ainda não tem nenhum cadastrado).
- https://alequizao.com/catalogoalex/admin/ → 200, com a tela de login.
- `config.php` → 403 (bloqueado, como deve ser).

**Falta (Alex)**
- **Admin inicial:** a tabela `admins` está vazia. O usuário e a senha que o Alex definiu não passam pela ponte, e isso está certo. Para criar: numa sessão interativa do Claude na VPS, peça "criar admin do catalogoalex" e informe ali o usuário e a senha. Outra opção é inserir em `admins` pelo phpMyAdmin do aaPanel, com o hash gerado por `password_hash()`.
- Depois disso dá para testar o cadastro de produto com fotos, o carrossel, o carrinho e a mensagem do WhatsApp.

**Uso do Claude:** não tenho leitura real daqui.
