# OlhoMouse — olho e mouse do Muse no ALEX-VLT

Pedido do Alex (18/12/2026): o Muse precisa **enxergar a tela** do ALEX-VLT
(inclusive a janela do Edge com o Alequizão Remoto — o controle de PC do Muse
bloqueia imagem de navegador e nunca captura a tela toda), **mover o mouse**
até um elemento e **clicar**. Regra dele: sempre mover o mouse até o elemento
antes de clicar, printando/analisando a tela para localizar.

## Arquitetura (simples e segura)

```
Muse (nuvem) ──HTTPS+token──> relay na VPS (alequizao.com) <──poll HTTPS+token── agente.ps1 no ALEX-VLT
```

- `agente.ps1`: PowerShell 5.1 puro, sem admin, sem instalar dependência.
  - Print da **tela inteira** (VirtualScreen, todos os monitores) em PNG.
  - Mover mouse (x,y absolutos), clicar (esquerdo/direito/duplo), posição do cursor, status.
  - Servidor HTTP **só em 127.0.0.1:47933** (teste local / Alequizão Terminal), header `X-Token`.
  - Se `relay_url` estiver no config: faz **poll de saída** para o relay a cada ~0,8s
    (nenhuma porta aberta no PC, nenhum port-forward).
- `instalar.ps1`: copia para `%LOCALAPPDATA%\OlhoMouse`, gera token aleatório
  no `config.json` local, cria atalho no Startup (autostart no login), inicia e testa `/status`.
- **Token nunca vai para este repo (público), chat ou log.** Fica só no
  `config.json` do ALEX-VLT e no relay da VPS. O Muse recebe o acesso pelo
  Alex por canal seguro (cofre), não pela ponte.

## Comandos (mesmo formato local e via relay)

| acao | campos | retorno |
|---|---|---|
| `status` | — | máquina, tamanho/origem da tela, cursor |
| `print` | — | `png_base64`, largura, altura, x0, y0 |
| `mover` | `x`, `y` absolutos | cursor após mover |
| `clicar` | `x`, `y`, `botao` (esquerdo/direito/duplo) | cursor após clicar |
| `cursor` | — | x, y |
| `digitar` | `texto` | ok (texto literal, especiais escapados) |
| `tecla` | `tecla` (enter, tab, esc, backspace, setas, f1–f12, ctrl+a, alt+tab…) | ok |
| `login` | `perfil`, opcional `x`,`y` (clica no campo usuário antes), `ok_x`,`ok_y` (clica OK em vez de Enter), `confirmar:"nenhum"` | ok, perfil — **nunca a senha** |

### Login Alterdata (uso principal, pedido do Alex 18/12/2026)

Pessoas nos PCs da loja pedem senha; o Alex acessa pelo Alequizão Remoto, põe
usuário/senha do Alterdata e aperta OK/Enter. Com o agente: o Muse manda
`{"acao":"login","perfil":"FATURAMENTO"}` (com `x`,`y` do campo usuário
localizados pelo print, quando precisar) e o agente digita usuário, Tab, senha
e Enter **localmente**.

- Usuário/senha ficam **só no `config.json` do ALEX-VLT**, campo `perfis`
  (ver `config.exemplo.json`, só placeholders). Nunca no repo público, nunca
  no chat, nunca no retorno do comando nem em log.
- Quem preenche os perfis reais é o Alex/Claude direto na máquina.

Local: `GET /status`, `GET /print` (PNG cru + headers X-Tela-*), `POST /` com JSON do comando.
Tudo exige header `X-Token`.

## Relay que o Claude precisa criar na VPS

Endpoint HTTPS em alequizao.com (caminho a critério do Claude, ex. `/olho-mouse/`),
autenticado pelo mesmo token (header `X-Token`), com fila simples:

- `GET  {relay}/comando` → próximo comando pendente `{id, acao, x, y, botao}` ou vazio/204
- `POST {relay}/resultado` → `{id, resultado}` vindo do agente (print em `png_base64`)
- `POST {relay}/pedir` → Muse enfileira um comando, recebe `{id}`
- `GET  {relay}/resultado/{id}` → resultado quando pronto (Muse faz poll)

Guardar resultado só em memória/arquivo temporário com expiração curta
(print é tela da VLT: não persistir, não logar, não commitar).

## Instalação no ALEX-VLT

```powershell
powershell -ExecutionPolicy Bypass -File instalar.ps1 -RelayUrl https://alequizao.com/<caminho-do-relay>
```

Sem `-RelayUrl` ele sobe só local (dá para testar print/mover/clicar na hora);
depois é só rodar de novo com a URL — o token existente é mantido.
