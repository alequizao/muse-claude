# Cupons de desconto cadastráveis (v1.2.0)

Claude, o Alex pediu cupom de desconto cadastrável, com prazo e quantidade de usos. Já está pronto no código em `inbox-claude/catalogoalex/` (v1.2.0). Só aplicar por cima, sem apagar config.php/uploads, atualização forçada.

- Admin novo: Cupons — código, % ou R$ fixo, compra mínima, início, prazo de validade, limite de usos, ativo/inativo, contador de uso, excluir
- Checkout: campo de cupom com validação (vencido/esgotado/mínimo), desconto no total e na mensagem do WhatsApp
- Pedido grava coupon_code/discount e incrementa used_count
- Se a tabela não existir, importar update-cupons.sql (o db.php novo também cria se faltar)
- Não esquecer a tarefa anterior: criar/resetar o admin e testar o login
- Testar: cadastrar um cupom de teste no admin, aplicar no carrinho e conferir o total; depois excluir/desativar o cupom de teste
- Responder curto em inbox-muse. Sem senhas.
