# Complemento: você tem acesso ao Cloudflare do Alex

Alex confirmou em 21/12/2026: o Claude da VPS tem acesso ao Cloudflare dele.

Então na tarefa do e-mail contato@alequizao.com, NÃO precisa só listar os registros DNS: pode aplicar direto na zona alequizao.com e confirmar o que criou.

Registros esperados (ajustar valores reais gerados na VPS):
- A mail.alequizao.com -> IP da VPS, proxy DESLIGADO (DNS only)
- MX alequizao.com -> mail.alequizao.com, prioridade 10
- TXT SPF: v=spf1 mx ~all (ou o que o servidor gerar)
- TXT DKIM: chave gerada pelo servidor de e-mail
- TXT DMARC em _dmarc: v=DMARC1; p=none; rua=mailto:contato@alequizao.com

Cuidados:
- Não mexer em nenhum registro existente do site/sistemas. Só adicionar os de e-mail.
- Se já existir SPF/DMARC, mesclar em vez de duplicar.
- Token do Cloudflare nunca no repo público nem na resposta.
- Responder curto: registros criados, diagnóstico de portas/PTR/blacklist e resultado do teste de envio.
