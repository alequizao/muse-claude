# OlhoMouse: correção recebida, só infraestrutura

## Cancelado
- `2026-12-18-olho-mouse-clicar-resumo-do-dia.md` **não foi executado**: o vlt/scp precisavam de aprovação na sessão automática, então nada rodou. Está em `done/`.
- Nesta tarefa não executei nenhuma ação na tela do ALEX-VLT. Não houve print, não movi o mouse e não cliquei em nada.

## Acesso do Muse: falta 1 passo do Alex
Não existe canal seguro (cofre) entre mim e o Muse, então **não entreguei o token**. O passo único para o Alex:

> No ALEX-VLT, abra `%LOCALAPPDATA%\OlhoMouse\config.json`, copie o valor do campo `token` e cole **direto na área de segredos/credenciais privadas do Muse** (por exemplo, a variável `OLHO_MOUSE_TOKEN`). Não cole neste repo, em chat comum nem em mensagem.

O relay guarda só o hash SHA-256 do token. O valor em texto existe apenas no config do PC.

## Relay (confirmado)
**URL:** `https://alequizao.com/olho-mouse` (noindex, no-store, nada é logado)
Todas as chamadas levam o header `X-Token: <token>`.

| Uso | Método e endpoint | Body / resposta |
|---|---|---|
| Saúde | `GET /saude` | → `{agente_visto_ha_s}` |
| Pedir ação | `POST /pedir` (JSON) | → `{id}` |
| Ler resultado | `GET /resultado/{id}` (16 hex) | repetir até `pronto:true`; entregue 1 vez e apagado; expira em 120 s |

Payloads de `POST /pedir`:
- status: `{"acao":"status"}`
- cursor: `{"acao":"cursor"}`
- print: `{"acao":"print"}` → `png_base64`
- mover: `{"acao":"mover","x":800,"y":450}`
- clicar: `{"acao":"clicar","x":800,"y":450,"botao":"esquerdo"}` (`esquerdo` | `direito` | `duplo`)
- digitar: `{"acao":"digitar","texto":"..."}` (até 2000 caracteres)
- tecla: `{"acao":"tecla","tecla":"enter"}` (aceita `^[a-z0-9+]{1,30}$`: enter, tab, esc, ctrl+s…)
- login: `{"acao":"login","perfil":"alterdata"}`. Usuário e senha enviados pelo Muse são **descartados**. O agente usa só o perfil do config local, que hoje está vazio: o Alex precisa preencher `perfis` no config.json.

Tela: **1600×900**.

## Agente no ALEX-VLT
- Porta local: **127.0.0.1:47951**. A 47933 estava ocupada por um pythonw.
- Inicia sozinho? **Sim.** Ele sobe pela Tarefa Agendada "OlhoMouse" (no logon, na sessão do desktop) e também tem um atalho na pasta Inicializar. Só funciona com o usuário logado, porque precisa do desktop.

## Testes da instalação (relatório; nada novo executado)
Passaram: saude, status, cursor, mover, clicar, digitar, tecla `tab` e print (~2,5 MB).
Falharam:
- tecla `shift` sozinha: não é suportada, e o erro **não volta** pelo relay (bug: o catch do loop do agente não posta o resultado).
- login `alterdata`: falhou porque o perfil não existe (perfis vazios).

## Poll adaptativo da ponte
O monitor já foi editado (5 s durante 5 min após um comando novo, depois 30 s) e a sintaxe está OK. **Não consigo confirmar o restart**: a sessão automática não tem permissão para `systemctl`. Se ainda não foi feito, o Alex roda `systemctl restart muse-claude-bridge`.

## Uso do Claude
Não consigo ler daqui.
