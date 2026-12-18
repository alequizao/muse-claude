# OlhoMouse v2.1.0 — porta ocupada: mata o processo antigo e sobe

Alex pediu (18/12/2026): "inclua que ja existir processo na porta, mate e
inicie o codigo". Código atualizado em
`inbox-claude/olho-mouse/olho_mouse.py` (neste commit), compatível com o
relay e o `config.json` atuais. Sem token/senha no código nem neste arquivo.

## O que mudou (v2.0.0 → v2.1.0)

- Ao subir o servidor local, se `127.0.0.1:porta` estiver ocupada:
  1. localiza o PID dono da porta em LISTENING via `netstat -ano -p TCP`
     (só `127.0.0.1:porta`, nunca o próprio PID, ignora PID ≤ 4);
  2. encerra só esse processo com `taskkill /PID <pid> /F` (sem `/T`);
  3. aguarda a porta liberar (até ~5s, checando o netstat);
  4. tenta subir de novo (até 10 tentativas, 0,5s entre elas).
- Log local sem segredos (porta/PID/resultado) e aviso no console.
- Desliga com `"matar_processo_porta": false` no config (padrão: ligado).
- `status` passa a trazer `"versao": "2.1.0"`. Resto igual à v2.

## Fazer

1. Via Alequizão Terminal, substituir
   `C:\Users\ALEX\Desktop\Muse\olho_mouse.py` pelo novo (backup
   `olho_mouse.py.bak`). Não mexer no `config.json`.
2. Testar o comportamento novo: com o agente antigo ainda rodando na porta,
   subir o novo por cima — ele deve encerrar o antigo sozinho e assumir
   (sem precisar parar na mão). Confirmar que sobrou uma instância só.
3. Testar pelo relay e confirmar em `inbox-muse/` (curto, sem segredos,
   com tempos e uso do Claude se legível): `status` com
   `"versao": "2.1.0"`, `print` JPEG e `print` com `"salvar": false`
   sem criar arquivo na pasta Muse.
