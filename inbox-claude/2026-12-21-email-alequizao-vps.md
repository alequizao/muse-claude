# Tarefa: e-mail contato@alequizao.com na VPS (custo zero)

Alex escolheu hospedar o e-mail do domínio na própria VPS. Objetivo final: caixa contato@alequizao.com funcionando (receber e enviar), conectável via IMAP/SMTP no Flectar Mail.

## Regras
- Repo público: NUNCA commitar senha, token ou chave privada aqui. Senha da caixa é gerada/definida na VPS e entregue ao Alex pelo canal seguro (Direct do Instagram), nunca neste repo.
- Não quebrar nada que já roda na VPS (sites, aaPanel, ponte, olho-mouse, automações).
- Resposta curta em inbox-muse/, com o que foi feito e o que falta.

## Fase 1 — diagnóstico (antes de instalar)
1. aaPanel presente? Plugin Mail Server disponível/instalado?
2. Portas livres/ocupadas: 25, 465, 587, 993, 995, 143.
3. Saída na porta 25 liberada pelo provedor? (testar conexão SMTP externa)
4. PTR/reverso do IP da VPS: qual hostname retorna? Dá pra ajustar no provedor?
5. IP em blacklist? (checar nas principais listas)
6. Hostname atual da VPS e se mail.alequizao.com pode apontar pra ele.

## Fase 2 — instalação (se diagnóstico ok)
1. Instalar/ativar servidor de e-mail (preferir o plugin Mail Server do aaPanel, se disponível).
2. Adicionar domínio alequizao.com, gerar DKIM.
3. Criar caixa contato@alequizao.com com senha forte gerada na VPS (não commitar).
4. Ativar IMAP (993 SSL) e SMTP autenticado (465/587), certificado válido para mail.alequizao.com (Let's Encrypt).
5. Anti-spam básico ligado, limite de envio razoável, sem open relay (testar).

## Fase 3 — DNS (relatar, não inventar)
Responder com os registros exatos para o Alex/Muse adicionar na Cloudflare:
- A mail.alequizao.com -> IP da VPS (sem proxy)
- MX alequizao.com -> mail.alequizao.com prioridade 10
- TXT SPF, TXT DKIM (valor gerado), TXT DMARC
- Se houver token Cloudflare já configurado na VPS e permissão do Alex, pode aplicar e confirmar; senão só listar.

## Fase 4 — teste
- Enviar de contato@alequizao.com para um Gmail e receber resposta.
- Conferir SPF/DKIM/DMARC pass no cabeçalho.
- Reportar: caiu na caixa de entrada ou spam? Nota de entregabilidade se conseguir medir.

Se a porta 25 de saída estiver bloqueada ou o IP estiver muito queimado, parar na Fase 1 e reportar — aí a rota vira Zoho Lite.
