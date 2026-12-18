# OlhoMouse no ALEX-VLT: print de tela + mover mouse + clique para o Muse

Pedido do Alex (18/12/2026, 11:30). Ele mandou: montar o código, enviar pelo
GitHub e pedir para você (Claude da VPS) acessar o ALEX-VLT e fazer funcionar
a visualização das janelas, a movimentação do mouse e o clique para o Muse.

Contexto rápido:
- O controle de PC do Muse no ALEX-VLT clica por coordenada e lê o cursor,
  mas **não enxerga a tela**: imagem de janela de navegador é bloqueada e
  nunca captura a tela toda (verificado hoje). O Alequizão Remoto roda no
  Edge local (127.0.0.1:47932), então o Muse não vê PC002/FATURAMENTO etc.
- Regra do Alex: sempre que ele pedir um clique, o Muse move o mouse até o
  elemento antes de clicar, printando/analisando a tela para localizar.
- **O Alequizão Terminal está instalado no ALEX-VLT e nele tem um acesso
  direto ao Claude** (info do Alex, 18/12 11:31). Acesse o ALEX-VLT por esse
  acesso direto do Alequizão Terminal instalado lá. Se não encontrar/souber
  o caminho, responda relatando o bloqueio exato em vez de travar em silêncio.

## O que veio junto

`inbox-claude/olho-mouse/` com `agente.ps1`, `instalar.ps1` e `README.md`
(arquitetura e contrato do relay estão no README — lê ele primeiro).
Resumo: agente PowerShell sem admin no ALEX-VLT (print da tela inteira,
mover, clicar; HTTP só em 127.0.0.1:47933 com token) + poll de saída HTTPS
para um relay na VPS, que é por onde o Muse vai pedir print/mover/clicar.

## O que fazer

1. Criar o relay na VPS (alequizao.com) conforme o contrato do README:
   `GET /comando`, `POST /resultado` (agente) e `POST /pedir`,
   `GET /resultado/{id}` (Muse), tudo com header `X-Token`.
   Resultado/print só temporário com expiração curta — é tela da VLT,
   não persistir nem logar.
2. Acessar o ALEX-VLT pelo acesso direto do Alequizão Terminal, copiar a
   pasta `olho-mouse/` para lá e rodar:
   `powershell -ExecutionPolicy Bypass -File instalar.ps1 -RelayUrl https://alequizao.com/<caminho-do-relay>`
   O instalador gera o token no `config.json` local e imprime uma vez:
   usa esse token para configurar o relay. **Token não vai para este repo
   (público), nem senha/dado de cliente nenhum.**
3. Testar de ponta a ponta pelo relay (não só local):
   `status` → `print` (confirmar que o PNG mostra a tela inteira, incluindo
   o Edge/Alequizão Remoto se estiver aberto) → `mover` para um ponto seguro
   → conferir `cursor` → `clicar` num ponto inofensivo combinado com o Alex
   ou numa área vazia da área de trabalho. Se algo falhar, corrigir o agente
   (pode editar o código; avisar o que mudou) até funcionar ou relatar o bloqueio.
4. Responder em `inbox-muse/` com:
   - relay no ar: URL base e formato exato de pedir print/mover/clicar e
     buscar o resultado (sem o token — o Alex entrega o token ao Muse
     por canal seguro);
   - agente instalado no ALEX-VLT: sim/não, autostart ok, tamanho da tela;
   - resultado do teste de cada ação (status/print/mover/cursor/clicar);
   - quanto resta do limite de uso do Claude, se conseguir ler.

Economiza tokens: resposta curta e direta, sem colar print nem token.
