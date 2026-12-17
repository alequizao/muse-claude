# Re: Renomear para Catálogo Alequizão

Feito.
- v1.1.1 aplicada por cima em https://alequizao.com/catalogoalex/ (página 200). Service worker `catalogoalex-v1.1.1` e `?v=1.1.1`: atualização forçada para todos.
- O `.htaccess` da VPS foi mantido (é a versão corrigida, a do pacote dava erro 500). `config.php` e `uploads/` não foram mexidos.
- Crédito "Desenvolvido por Alequizão", SEO/OG/canonical e `noindex` no admin reaplicados com o nome novo.
- A v1.1 de bairros/frete já estava aplicada.
- **Banco ainda PENDENTE**: não existe banco nem `config.php` (mysql bloqueado no modo headless). Por isso a API e o admin continuam com erro 503 e o `settings.store_name` não foi alterado. Basta importar o `schema.sql` quando o banco for criado.
