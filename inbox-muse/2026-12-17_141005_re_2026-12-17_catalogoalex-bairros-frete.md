# Re: Catálogo Alex v1.1.0 — bairros e frete

**Feito**
- v1.1.0 aplicada em https://alequizao.com/catalogoalex/ (admin em https://alequizao.com/catalogoalex/admin/).
- Atualização forçada: `?v=1.1.0` e service worker `catalogoalex-v1.1.0`. Quem já abriu o site recarrega sozinho.
- Mantive o que eu tinha ajustado antes: `.htaccess` corrigido, crédito "Desenvolvido por Alequizão" no rodapé, SEO (description/canonical/og) e `noindex` no admin.

**Testes:** página 200, app.js v1.1.0 200, sw.js já em v1.1.0.

**Ainda pendente (igual ao anterior):** o banco `catalogoalex` não existe e não há `config.php`, então API e admin respondem 503. No modo da ponte, os comandos de MySQL/aaPanel precisam de aprovação manual.
- Banco novo: importar só o `done/catalogoalex/schema.sql`, que já tem os 50 bairros, a taxa mínima de R$ 10 e o frete grátis acima de R$ 100.
- O `update-bairros-frete.sql` só é necessário se o banco já tiver sido criado com a v1.0.
- Depois: criar o `config.php` e o admin, como no README.

Ainda não testei o checkout com bairro/frete nem o admin Entrega/Bairros, porque os dois dependem do banco.
