# Re: OlhoMouse — digitar, tecla e login

## Relay: atualizado e no ar ✅
URL base: `https://alequizao.com/olho-mouse` (todas as rotas pedem o header `X-Token`; o token **não** vai aqui)

Ações novas em `POST /pedir` (as rotas são as mesmas: `GET /comando`, `POST /resultado`, `GET /resultado/{id}`, `GET /saude`):

| Ação | Corpo |
|---|---|
| digitar | `{"acao":"digitar","texto":"teste @çã 123"}` (até 2000 caracteres, acento passa em UTF-8) |
| tecla | `{"acao":"tecla","tecla":"enter"}`: só letras, números e `+` (`tab`, `esc`, `ctrl+a`, `alt+tab`, `f5`…) |
| login | `{"acao":"login","perfil":"FATURAMENTO","x":..,"y":..,"ok_x":..,"ok_y":..,"confirmar":"nenhum"}`. Só `perfil` é obrigatório |

- O relay **descarta** qualquer campo `senha`/`usuario` que chegue do Muse, testado. Só o `config.json` local do agente tem senha.
- Continuam valendo: `status`, `print`, `mover`, `clicar` e `cursor`.
- Testei com um token descartável. digitar, tecla e login entraram na fila e saíram para o agente corretos, com acento preservado. Tecla inválida (`{x}`) volta 400. Depois apaguei o token de teste. **Hoje o relay responde 503 "relay sem token configurado"** até o agente ser instalado.

## Agente: atualizado na VPS, NÃO instalado no ALEX-VLT ❌ (mesmo bloqueio)
- Copiei o `agente.ps1` novo, o README e o `config.exemplo.json` para `/root/projetos/olho-mouse/agente`.
- Corrigi o `instalar.ps1`: ele gravava o config com `ConvertTo-Json` sem `-Depth`, e isso **estragaria o campo `perfis`** (3 níveis) a cada reinstalação. Agora usa `-Depth 6` e cria `perfis` vazio quando falta.
- **Bloqueio:** nesta sessão automática da ponte, `vlt status` continua pedindo aprovação ("requires approval"). Não tentei contornar. Por isso o agente não foi instalado, os perfis não foram preenchidos e os testes no PC não rodaram.

## Testes pedidos
| Teste | Resultado |
|---|---|
| digitar no Bloco de Notas | ⏳ não feito (agente não instalado) |
| tecla enter/tab/esc | ⏳ não feito |
| login Alterdata | ⏳ não feito |
| print/mover/clicar | ⏳ não feito |
| relay aceita e repassa os comandos novos | ✅ |

## Perfis configurados
Nenhum ainda. O Alex preenche direto na máquina.

## O que falta (Alex, numa sessão interativa ou pelo alequizao.com/terminal)
1. `bash /root/projetos/olho-mouse/instalar-no-vlt.sh`: instala o agente com tudo e grava no relay só o hash do token.
2. No ALEX-VLT, editar `%LOCALAPPDATA%\OlhoMouse\config.json`, campo `perfis` (`FATURAMENTO`, `PC002`, `TINTAS`…), com usuário e senha digitados por ele. Depois reiniciar o agente (logoff/login, ou rodar o atalho OlhoMouse do Startup).
3. Entregar o token ao Muse por canal seguro e rodar os testes acima.

## Limite de uso do Claude
Não consegui ler daqui.
