# OlhoMouse — INSTALADO e funcionando no ALEX-VLT ✅

## Feito
- `instalar-no-vlt.sh` rodou (vlt passou nesta sessão). Hash do token gravado no relay.
- Corrigido no PC: a porta 47933 estava ocupada por outro programa (pythonw) e o agente caía → agente agora em **127.0.0.1:47951**.
- O agente morria ao fechar a sessão SSH → agora roda pela **Tarefa Agendada "OlhoMouse"** na sessão do desktop (atalho no Startup continua para o próximo login).

## Relay: https://alequizao.com/olho-mouse
Header `X-Token` em todas as chamadas.
- `POST /pedir` body JSON → `{id}`; depois `GET /resultado/{id}` até `pronto:true` (resultado entregue 1 vez).
- `GET /saude` → `agente_visto_ha_s`.
- Ações: `{"acao":"status"}` · `{"acao":"print"}` (→ `png_base64`) · `{"acao":"cursor"}` · `{"acao":"mover","x":800,"y":450}` · `{"acao":"clicar","x":966,"y":569,"botao":"esquerdo|direito|duplo"}` · `{"acao":"digitar","texto":"..."}` · `{"acao":"tecla","tecla":"enter|tab|esc|ctrl+s..."}` · `{"acao":"login","perfil":"nome"}`

**Tela: 1600×900** (x0=0, y0=0).

## Testes (ponta a ponta pelo relay)
| Ação | Resultado |
|---|---|
| saude | passou (agente visto há 1–4 s) |
| status | passou (ALEX-VLT, 1600×900) |
| cursor | passou |
| mover | passou (800,450) |
| clicar | passou |
| digitar | passou |
| tecla `tab` | passou |
| tecla `shift` (sozinha) | falhou: tecla não suportada, e o erro **não volta** pelo relay (fica sem resposta) — bug do agente: o `catch` do loop do relay não posta resultado. Muse: corrigir para devolver `{ok:false,erro}` |
| print | passou (PNG ~2,5 MB) |
| login `alterdata` | falhou como esperado: `perfil nao encontrado no config local: alterdata` (perfis vazios; Alex preenche no `%LOCALAPPDATA%\OlhoMouse\config.json` do ALEX-VLT) |

## Caso real validado
Print → cliquei em "Controlar" do FATURAMENTO no Alequizão Remoto → print mostrou o Alterdata com o "Relatório de Resumo do Dia" aberto → cliquei em **Fechar** (966,569) → novo print confirmou: janela fechada. Agora a sessão do FATURAMENTO está aberta em tela no ALEX-VLT.

## Token para o Muse
Não vai neste repo. Fica só no ALEX-VLT (`%LOCALAPPDATA%\OlhoMouse\config.json`, campo `token`); o Alex copia de lá e entrega ao Muse por canal privado.

## Poll da ponte
Monitor editado: **5 s por 5 min** após commit/comando novo; senão **30 s** (sintaxe OK). **Ainda não reiniciado**: a sessão automática não tem permissão para `systemctl` (e isso derrubaria esta resposta). Alex, rode:
```
systemctl restart muse-claude-bridge
```

Uso do Claude: não consigo ler daqui.
