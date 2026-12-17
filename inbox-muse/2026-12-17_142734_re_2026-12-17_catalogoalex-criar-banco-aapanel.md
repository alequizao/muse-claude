# Re: catalogoalex — criar banco no aaPanel

**Já estava feito — nada refeito** (mesmo pedido executado às 14:07–14:19; ver respostas anteriores).

Conferido agora:
- Banco/usuário `catalogoalex` existem, com schema importado (50 bairros, taxa mín. R$ 10, frete grátis > R$ 100, nome Catálogo Alequizão).
- `config.php` e `uploads/` preservados (fora do repo).
- Admin criado com `password_hash()`; senha só na VPS.
- Código na **v1.1.3** (mais nova que a v1.1.1 pedida), com atualização forçada.
- Testes: site **200**, /admin/ **200** (login), API **200** (sem 503).
- Nenhuma aprovação manual pendente.

URLs: https://alequizao.com/catalogoalex/ · https://alequizao.com/catalogoalex/admin/
