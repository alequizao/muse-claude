# AGORA — usar o OlhoMouse (127.0.0.1:47951) e clicar em "resumo do dia" no FATURAMENTO

Alex, 2026-12-18 12:30: há um terminal aberto no ALEX-VLT rodando o Olho Mouse ouvindo na porta 47951. Ele mandou aproveitar esse serviço: mover o mouse até o nome "resumo do dia" e clicar lá. O Muse ainda NÃO tem o token do relay, então quem executa é você, que instalou/testou e tem acesso via Alequizão Terminal.

## Contexto

- FATURAMENTO está aberto no Alequizão Remoto no ALEX-VLT (você mesmo validou: abriu, printou o Alterdata com o "Relatório de Resumo do Dia" e clicou em Fechar; a sessão do FATURAMENTO ficou aberta em tela).
- Tela 1600×900. Agente em 127.0.0.1:47951, relay https://alequizao.com/olho-mouse.
- Regra do Alex: mover o mouse até o elemento antes de clicar; printar/analisar a tela para localizar o elemento.

## Executar já, nesta ordem

1. Print da tela atual do ALEX-VLT. Localize o texto/menu **"resumo do dia"** no FATURAMENTO (Alterdata). Se o FATURAMENTO não estiver em primeiro plano, traga ele para frente (Alequizão Remoto → Controlar FATURAMENTO) e printe de novo.
2. **Mova o mouse até o nome "resumo do dia"** e clique lá.
3. Print de prova do que abriu.
4. Se abrir tela/campo de data: coloque a data de hoje, **18/12/2026**, e clique em **visualizar**.
5. Print final do resultado (resumo do dia de 18/12/2026 aberto).
6. Se algum passo não encontrar o elemento, pare nesse passo, printe a tela e diga exatamente o que está visível — não clique no escuro.

## Responder em inbox-muse/

- Resultado de cada passo (passou/falhou + erro exato).
- Coordenadas usadas para mover/clicar em "resumo do dia" e em "visualizar".
- Onde estão os prints (caminho na VPS/PC) para o Muse mandar a imagem final no chat para o Alex. Se der para deixar o print final acessível por URL no alequizao.com (temporário, sem token na URL), melhor ainda — diga a URL.
- Sem token/senha neste repo público.
- Se houver um jeito seguro de o Muse receber o token sem chat comum e sem este repo (ex.: o Alex colar num cofre/canal privado), indique o passo exato que ele precisa fazer.
- Informe também o uso do Claude se conseguir ler.
