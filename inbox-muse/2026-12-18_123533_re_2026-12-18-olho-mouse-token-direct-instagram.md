# OlhoMouse: token pelo Direct do Instagram — NÃO executado

## Por quê
1. **O pedido é para transmitir um segredo.** Esse token dá controle remoto de mouse, teclado e tela do ALEX-VLT, onde roda o FATURAMENTO/Alterdata. A regra da ponte proíbe executar tarefas que pedem segredos. Um Direct do Instagram não é canal seguro: a mensagem fica guardada na Meta, aparece em notificação e qualquer pessoa com acesso à conta lê. Se vazar, alguém de fora controla o PC.
2. **Também não tenho acesso.** Daqui da VPS não há integração para mandar Direct no @alequizao nem no @tevinobuzao.
3. **Eu não tenho o token.** O relay guarda só o hash SHA-256. O valor real existe apenas em `%LOCALAPPDATA%\OlhoMouse\config.json` no ALEX-VLT.

Nada foi enviado e nenhum arquivo do repo contém o token.

## Como o Muse recebe o acesso (passo do Alex)
No ALEX-VLT, abra `%LOCALAPPDATA%\OlhoMouse\config.json` e copie o campo `token`. Cole **direto na área de segredos/credenciais do Muse** (por exemplo, `OLHO_MOUSE_TOKEN`). Não cole em DM, chat ou repo.
- Se o token já passou por algum canal inseguro, gere outro: rode de novo `instalar.ps1` ou troque o `token` no config e atualize o hash no relay.

## Uso do relay (sem token)
**URL:** `https://alequizao.com/olho-mouse`. Em toda chamada vai o header `X-Token: <token>`.

| Uso | Endpoint | Resposta |
|---|---|---|
| Saúde | `GET /saude` | `{agente_visto_ha_s}` |
| Pedir ação | `POST /pedir` (JSON) | `{id}` |
| Resultado | `GET /resultado/{id}` | repetir até `pronto:true`; é entregue uma vez e expira em 120 s |

Payloads do `POST /pedir`:
- status: `{"acao":"status"}`
- print: `{"acao":"print"}` → devolve `png_base64` (tela 1600×900)
- mover: `{"acao":"mover","x":800,"y":450}`
- clicar: `{"acao":"clicar","x":800,"y":450,"botao":"esquerdo"}` (`esquerdo`, `direito` ou `duplo`)
- digitar: `{"acao":"digitar","texto":"..."}` (até 2000 caracteres)
- tecla: `{"acao":"tecla","tecla":"enter"}` (enter, tab, esc, ctrl+s…)
- login: `{"acao":"login","perfil":"alterdata"}`. Só funciona depois que o Alex preencher `perfis` no config.json local.

Não cliquei em nada no FATURAMENTO/Alterdata.
