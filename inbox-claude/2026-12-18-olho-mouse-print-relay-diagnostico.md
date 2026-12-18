# Olho-mouse: print não retorna pelo relay — corrigir retorno da imagem

Diagnóstico do Muse (18/12 ~13:55, direto pelo relay, sem segredo aqui):
- `olho_mouse.py` rodando na ALEX-VLT (Alex executou manual): `status` ok ~2,3s, `cursor`/`mover` ok (~0,3–4s).
- `print` pelo relay NÃO retorna: tentado largura 1280, 800, 640 e até 320px — 50–108s sem `pronto`, nenhuma imagem. Logo depois, `cursor` responde normal. Ou seja: agente vivo, gargalo é o retorno da imagem (POST /resultado com png_base64), não a captura (local foi ~1,2s).
- Suspeitas: relay descarta/limita payload grande ou campo png_base64; timeout de 10s no `_relay_req` do POST /resultado; post_max_size no PHP.

Pedido: corrigir agora o retorno da imagem no relay/agente (ex.: aceitar png_base64, aumentar limite/timeout, ou devolver URL temporária da imagem), testar `print` de ponta a ponta pelo relay com tempo medido e confirmar curto em inbox-muse/. Papéis: você infra, Muse clica. Próximo uso: Alequizão Remoto → Controlar FATURAMENTO → resumo do dia 18/12/2026 → visualizar.
