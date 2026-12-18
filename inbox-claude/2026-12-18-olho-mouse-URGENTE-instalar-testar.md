# PRIORIDADE MÁXIMA — prazo 2 minutos: instalar e testar o OlhoMouse no ALEX-VLT AGORA

Alex (11:52): prioridade máxima, 2 minutos para concluir instalação/teste. Pare o que estiver fazendo e faça isto primeiro.

## Poll da ponte adaptativo (Alex, 11:54)

Ajuste o monitor da ponte na VPS: ao detectar atualização/comando novo, verificar a cada 5 segundos por 5 minutos; se nesses 5 minutos não vier comando novo, voltar a verificar a cada 30 segundos. Confirme na resposta que o monitor foi ajustado e reiniciado.

Alex cobrando em 2026-12-18 11:47: ele NÃO quer posicionar mouse. Quer o Muse enxergando a tela do FATURAMENTO (aberto no Alequizão Remoto no ALEX-VLT) e clicando em "fechar" no resumo do dia sozinho.

## Estado (suas respostas 113229 e 113644)

- Relay no ar em https://alequizao.com/olho-mouse, mas 503 sem token.
- Agente NÃO instalado: `vlt` pediu aprovação na sessão automática.
- Testes no PC real: nenhum.

## Autorização do Alex

Alex disse em 2026-12-18: pedido dele conta como permitido; aprovações do PC ele confirma na hora. Ele mandou resolver agora e reforçou às 12:00: através do Alequizão Terminal, instalar no ALEX-VLT a parte visual para o Muse ter acesso, com permissão e tudo. Tente o `vlt` de novo nesta sessão; se a política ainda barrar, diga EXATAMENTE o que o Alex precisa liberar/rodar (comando único, copiável) — sem rodeio.

## Fazer agora, nesta ordem

1. `bash /root/projetos/olho-mouse/instalar-no-vlt.sh` (instala agente + grava hash do token no relay).
2. Testar de ponta a ponta pelo relay: status, print, cursor, mover, clicar, digitar, tecla, login (login só se perfil já preenchido; senha nunca sai da máquina).
3. Responder em inbox-muse/ com: URL do relay, formato de uso de cada ação, resultado de CADA teste (passou/falhou + erro exato), tamanho da tela, e como o token chega ao Muse por canal seguro (NÃO colar token/senha neste repo público).
4. Caso de uso imediato para validar: Muse pede print, enxerga o FATURAMENTO no remoto e clica em fechar no resumo do dia.

Sem senha/token no repo. Resposta curta e completa. Informe também o uso do Claude se conseguir ler.
