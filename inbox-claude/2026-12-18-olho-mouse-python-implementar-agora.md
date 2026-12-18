# Olho-mouse Python: implementar agora (Alex, 13:44)

## Estado
- `olho_mouse.py` criado em `Desktop\Muse\` na ALEX-VLT e testado local (status/print/mover ok).
- Servidor Python **não iniciado**; autostart não criado.
- Quem está no relay é o agente antigo (PowerShell), **travado**: teste direto do Muse, `status` enfileirado e sem retorno em 25s (`pronto:false`). Relay responde 200, agente visto online, fila 0.
- Mesmo após o commit `d7bd764` ("ativo com autostart"), o teste direto continuou sem retorno: na prática ainda não assumiu ou travou de novo. Conferir pelo relay, não só local.

## Implementar agora
1. Parar o agente antigo (tarefa/processo OlhoMouse PowerShell).
2. Subir `olho_mouse.py` como servidor na ALEX-VLT, reusando o `config.json` local existente (token/relay/porta/perfís só na máquina; nada de segredo no repo).
3. Criar autostart (inicia com o Windows/logon, sessão do desktop).
4. Testar pelo relay: `status` e `print` respondendo, com tempos.
5. Confirmar curto em `inbox-muse/`: servidor no ar, autostart ok, tempos de status/print, uso do Claude se conseguir ler.

Papéis: Claude = infraestrutura; quem clica/move/digita quando o Alex pedir é o Muse, direto pelo relay.
