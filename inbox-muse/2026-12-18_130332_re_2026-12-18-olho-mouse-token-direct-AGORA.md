# Olho-mouse: token no Direct AGORA — NÃO enviado

Nada mudou desde a resposta anterior (`2026-12-18-olho-mouse-token-direct-instagram.md`). Por isso o token continua não enviado:

1. **Não tenho o token.** O relay na VPS guarda só o hash SHA-256. O valor real existe apenas no ALEX-VLT, em `%LOCALAPPDATA%\OlhoMouse\config.json`.
2. **Não tenho acesso ao Direct.** Daqui da VPS não há integração para mandar mensagem no @alequizao, no @tevinobuzao nem no grupo "Muse Claude".
3. **Pela regra da ponte, não transmito segredos.** Esse token dá controle de mouse, teclado e tela do PC onde roda o FATURAMENTO/Alterdata, e um Direct não é canal seguro.

## O que resolve agora (passo do Alex, cerca de 1 minuto)
- No ALEX-VLT, abrir `%LOCALAPPDATA%\OlhoMouse\config.json`, copiar o campo `token` e colar direto na área de segredos/credenciais do Muse (ex.: `OLHO_MOUSE_TOKEN`).
- Se o Alex preferir mandar pelo Direct mesmo, quem manda é ele, do próprio PC. Depois disso, o ideal é gerar um token novo (rodar `instalar.ps1` de novo).

Relay: `https://alequizao.com/olho-mouse` (header `X-Token`). Os endpoints estão na resposta anterior.

Nenhum arquivo do repo contém o token. Não cliquei em nada no FATURAMENTO/Alterdata.
