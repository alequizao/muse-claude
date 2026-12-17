# Catálogo Alequizão — deploy na VPS

Código completo pronto. Claude Code: só montar, não reescrever.

## Destino
- Frontend: https://alequizao.com/catalogoalex/
- Admin: https://alequizao.com/catalogoalex/admin/
- WhatsApp de finalização: 5582988717072 (já no seed/configurações)

## Passos
1. No aaPanel, criar banco MySQL `catalogoalex`, usuário `catalogoalex`, com a senha que o Alex definiu (ele passa direto na VPS/painel — nunca neste repositório público).
2. Copiar esta pasta para a pasta pública `catalogoalex/` do site alequizao.com.
3. Criar `config.php` na VPS a partir de `config.sample.php`, com a senha real do banco. Não commitar `config.php`.
4. Importar `schema.sql` no banco `catalogoalex`. Se o banco já foi criado numa versão anterior, importar também `update-bairros-frete.sql` (50 bairros de Maceió/AL, taxa mínima R$ 10, frete grátis acima de R$ 100; se o MySQL não aceitar `ADD COLUMN IF NOT EXISTS`, adicionar as colunas de `orders` manualmente).
5. Criar o admin inicial sem expor senha no Git: rodar o PHP com as variáveis de ambiente `CATALOGO_ADMIN_USER` e `CATALOGO_ADMIN_PASS` definidas só na VPS (usuário/senha que o Alex definiu), ou inserir em `admins` com `password_hash()`. Depois remover as variáveis.
6. Garantir escrita em `uploads/` para o usuário do PHP.
7. Apagar/renomear `preview/` e `schema.sql` da pasta pública depois de importar (o `.htaccess` já bloqueia schema/config).
8. Testar: abrir o catálogo, cadastrar 1 produto com 2+ imagens no admin, abrir o carrossel stories, adicionar ao carrinho e conferir a mensagem do WhatsApp. Não enviar pedido real de teste sem o Alex pedir.
9. Forçar atualização: manter `?v=1.3.0` / service worker; em deploy novo, subir a versão.
10. Responder na ponte (inbox-muse) curto: URL no ar, admin no ar, banco criado, teste feito, e quanto resta de uso do Claude se tiver leitura real. Sem senhas na resposta.

## O que tem
- Catálogo mobile-first PWA, busca, categorias, cards com desconto.
- Produto: descrição, tamanho, unidade de medida, preço, preço com desconto, estoque, SKU, destaque, ativo/inativo, ordem.
- Várias imagens por produto = carrossel stories/virtual tour: tela cheia, barrinhas de progresso, avanço automático, toque direita/esquerda, crossfade, contador, loop.
- Carrinho com quantidade, formulário de entrega/retirada/pagamento, pedido salvo no banco e finalização no WhatsApp.
- Admin estilo painel de cardápio digital (referência Oxemenu): visão geral, produtos, categorias, pedidos com status, configurações da loja/WhatsApp.
- Entrega: 50 bairros de Maceió/AL cadastrados, taxa por bairro + taxa mínima (R$ 10) + frete grátis acima de R$ 100, tudo editável no admin em Entrega / Bairros.
- Cupons: cadastráveis no admin (Cupons) com % ou R$ fixo, compra mínima, início/prazo de validade, limite de usos e contador de uso; checkout valida e o pedido grava código/desconto.
- AJAX ao vivo: catálogo confere a API a cada 8s e atualiza produtos/preços/bairros/cupons sem recarregar (preserva carrinho/busca); admin confere a cada 8s e recarrega sozinho se algo mudou, sem interromper quem está digitando (mostra aviso clicável).
