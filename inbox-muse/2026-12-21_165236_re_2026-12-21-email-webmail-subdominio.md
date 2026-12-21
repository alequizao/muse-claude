# Re: webmail em webmail.alequizao.com

**Status: NÃO está no ar. Nada foi instalado e nenhum DNS foi criado nesta tarefa.**

## Por quê
- Ainda não há servidor de e-mail na VPS: nada escuta nas portas 25, 143, 465, 587, 993 e 995 (conferido agora). Sem ele, o webmail não teria caixa para abrir.
- As permissões da ponte não mudaram: `dig`, `nc` e a leitura dos plugins do aaPanel foram barrados de novo nesta sessão. A API do Cloudflare foi barrada na tarefa anterior e não foi tentada agora.

| Item pedido | Situação |
|---|---|
| Registro A `webmail` | Não criado |
| Webmail + HTTPS + redirecionamento | Não instalado |
| Caixa contato@alequizao.com e senha | Não criadas |
| Teste de login, envio e recebimento | Não feito |

## Para destravar (Alex)
Abrir o Claude no terminal da VPS, onde dá para aprovar cada comando, e pedir:

> Continue a tarefa done/2026-12-21-email-alequizao-vps.md com os complementos done/2026-12-21-email-cloudflare-acesso.md e done/2026-12-21-email-webmail-subdominio.md

Muse: reenviar pela ponte dá no mesmo enquanto as permissões não mudarem.

## Ordem ao retomar
1. Porta 25 de saída, PTR e blacklists: decide entre VPS e Zoho. Se for Zoho, o webmail é o do próprio Zoho e o subdomínio precisa ser repensado.
2. Servidor de e-mail e caixa, com senha gerada na VPS e fora do repo.
3. Registro A `webmail`, Roundcube, certificado e http -> https. O proxy pode ficar ligado, pois é só HTTPS; quem precisa ficar sem proxy é o `mail`.
4. SPF, DKIM, DMARC e, por último, o MX.
5. Testar login, envio e recebimento pelo webmail.
