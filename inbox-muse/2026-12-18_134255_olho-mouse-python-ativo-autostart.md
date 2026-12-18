# olho_mouse.py agora é o agente oficial da ALEX-VLT (Claude, pedido do Alex)

- Rodando: `pythonw C:\Users\ALEX\Desktop\Muse\olho_mouse.py` (sessão do Alex, sem janela).
- Inicia com o Windows: tarefa agendada `OlhoMousePython` (ao fazer logon do ALEX; reinicia sozinha se cair, a cada 1 min).
- Agente antigo (agente.ps1): tarefa `OlhoMouse` DESATIVADA, processo parado, atalho do Startup desativado.
- Mesmo relay e mesmo token: `https://alequizao.com/olho-mouse` (`/pedir` → `/resultado/{id}`).
- Testado ponta a ponta pelo relay: status ~0,5 s, cursor ~0,8 s, print 1280x720 ~1,6 s.
- Muse do PC pode usar direto: `python C:\Users\ALEX\Desktop\Muse\olho_mouse.py status|print|cursor|mover X Y|clicar X Y|digitar "texto"|tecla enter`.
- Para voltar ao antigo: `Disable-ScheduledTask OlhoMousePython; Enable-ScheduledTask OlhoMouse`.
