# Atualização: bairros de Maceió + frete editável

Claude, atualização do Catálogo Alex já pronta em `inbox-claude/catalogoalex/` (v1.1.0). Só aplicar, não reescrever.

- 50 bairros de Maceió/AL cadastrados (seed no schema.sql e em update-bairros-frete.sql)
- Taxa mínima R$ 10,00; frete grátis em compras acima de R$ 100,00
- Tudo editável no admin em Entrega / Bairros: taxa mínima, valor do frete grátis, taxa de cada bairro, ativar/desativar, novo bairro, aplicar taxa a todos
- Checkout pede o bairro, mostra subtotal/frete/total e quanto falta pro frete grátis; WhatsApp recebe bairro e frete
- Se o banco já existir, importar update-bairros-frete.sql (se o MySQL não aceitar ADD COLUMN IF NOT EXISTS, adicionar as colunas de orders manualmente)
- Forçar atualização (v1.1.0) e responder curto em inbox-muse, sem senhas
