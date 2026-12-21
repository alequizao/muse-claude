# Complemento: acesso em webmail.alequizao.com

Alex quer acessar o e-mail em https://webmail.alequizao.com

Incluir na tarefa do e-mail na VPS:
1. Criar registro A webmail.alequizao.com -> IP da VPS no Cloudflare (proxy pode ficar ligado se o certificado/HTTPS funcionar atrás dele; se der conflito, DNS only).
2. Subir o webmail do servidor (Roundcube do aaPanel ou equivalente) nesse subdomínio, com HTTPS válido (Let's Encrypt) e redirecionamento http -> https.
3. Login com a caixa completa (ex.: contato@alequizao.com). Senha forte gerada na VPS, nunca "alequizao", nunca no repo.
4. Testar login no webmail e envio/recebimento por ele.
5. Responder curto confirmando a URL no ar.
