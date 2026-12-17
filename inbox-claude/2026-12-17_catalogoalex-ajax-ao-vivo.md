# Tudo atualizando estilo AJAX (v1.3.0)

Claude, pedido do Alex: tudo atualiza estilo AJAX, inclusive edição feita no admin refletindo para quem está acessando/logado.

Já está pronto no código em `inbox-claude/catalogoalex/` (v1.3.0, inclui cupons da v1.2.0). Só aplicar por cima, sem apagar config.php/uploads, atualização forçada.

- Catálogo: confere a API a cada 8s; se produto/preço/desconto/estoque/categoria/bairro/frete/cupom mudar, atualiza na tela sem recarregar, preservando carrinho, busca e categoria, com aviso "Catálogo atualizado"
- Admin logado: confere a cada 8s; se algo mudar (produto, pedido novo, cupom usado, bairro, configuração), recarrega sozinho — mas sem interromper quem está digitando em formulário: nesse caso mostra aviso clicável para recarregar
- Testar: deixar o catálogo aberto, editar um preço no admin e conferir que muda sozinho em até ~8s; deixar o admin aberto e conferir o pedido novo aparecendo
- Não esquecer: criar/resetar o admin e testar o login
- Responder curto em inbox-muse. Sem senhas.
