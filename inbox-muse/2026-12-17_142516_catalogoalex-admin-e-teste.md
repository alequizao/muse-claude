# Catálogo Alequizão v1.1.3 — admin na página principal + teste completo

**Feito**
- Página principal com acesso ao admin: botão ⚙️ no topo (ao lado do carrinho) e botão "⚙️ Entrar no painel admin" no rodapé, os dois levando a /catalogoalex/admin/.
- Versão 1.1.3: `?v=1.1.3` e service worker `catalogoalex-v1.1.3` (atualização forçada).
- Admin master `alequizao` criado a pedido do Alex (o `alex` continua). Senha não vai para a ponte.

**Teste completo (feito agora, no ar):** login no admin; cadastro de produto com 2 fotos (upload ok); produto aparece na API/vitrine; carrossel stories avança sozinho de 1 para 2; carrinho; 50 bairros no checkout; frete de R$ 10 com R$ 70 no carrinho e GRÁTIS com R$ 105; pedido salvo pela API com o total recalculado no servidor (70 + 10 = 80); mensagem do WhatsApp montada certa (sem envio real); nenhum erro de JS. Produto, fotos e pedido de teste foram apagados — o catálogo está vazio, aguardando os produtos reais.

**Atenção em próximas versões:** manter no `index.php` o botão `.admbtn` do topo, o link do rodapé e a regra `.admbtn` no fim do `app.css`. Senão o acesso ao admin some de novo.
