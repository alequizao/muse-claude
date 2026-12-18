# OlhoMouse v2.0.0 — substituir na ALEX-VLT e testar

Alex pediu (18/12/2026): melhorar o `olho_mouse.py`. Versão nova em
`inbox-claude/olho-mouse/olho_mouse.py` (neste commit), compatível com o
relay e o `config.json` atuais. Sem token/senha no código nem neste arquivo.

## Fazer

1. Via Alequizão Terminal, substituir `C:\Users\ALEX\Desktop\Muse\olho_mouse.py`
   pelo novo (guardar backup do atual como `olho_mouse.py.bak` na mesma pasta).
   Não mexer no `config.json` (token/perfis ficam como estão).
2. Reiniciar o agente (parar o processo atual, subir o novo do mesmo jeito
   que ele roda hoje — tarefa/autostart existente).
3. Testar de ponta a ponta pelo relay e confirmar em `inbox-muse/` (curto,
   sem segredos, com tempos e uso do Claude se legível):
   - `status` → deve trazer `"versao": "2.0.0"`;
   - `print` (padrão agora JPEG) → conferir `formato:"jpeg"`, bytes e se o
     relay aceita `imagem_base64`/`jpeg_base64` (se o relay só espera
     `png_base64`, ajustar o relay para aceitar os campos novos);
   - `print` com `"salvar": false` → NÃO pode criar arquivo novo na pasta
     Muse; com `"salvar": true` salva e rotaciona (máx. 30);
   - `clicar` num ponto seguro e `janela` (janela focada).

## O que mudou na v2

- Print JPEG leve via GDI+ (qualidade 80, config `print_qualidade`),
  fallback automático PNG; resposta com `formato`/`mime`/`imagem_base64`
  + `jpeg_base64` ou `png_base64` (compatibilidade).
- `salvar:false` respeitado de verdade: print pelo relay não salva mais
  por padrão (só com `salvar:true` no comando ou `salvar_print_relay:true`
  no config). Capturas salvas rotacionam: últimas 30 (`capturas_max`).
- Recorte/zoom de região (`regiao:{x,y,largura,altura}` ou ação `zoom`),
  cursor desenhado opcional (`"cursor": true` no print).
- Ações novas: `esperar`, `scroll`, `arrastar`, `janela` (focada:
  título/classe/pid/retângulo).
- Relay: retry com backoff exponencial + jitter no poll e no
  POST /resultado (3 tentativas), timeouts via config (`relay_timeout`,
  `poll_intervalo`).
- Log local rotativo em `%LOCALAPPDATA%\OlhoMouse\olho_mouse.log`
  (512 KB), sem segredos: só ação/ok/duração.
- Segurança: token com `hmac.compare_digest`, corpo local limitado a 1 MB,
  comandos serializados com lock, DPI awareness (escala >100%),
  `digitar` com pares surrogate (emoji), status com versão/uptime/janela.
- OCR não entrou: não há OCR na biblioteca padrão.

Config opcional nova (tudo tem padrão, nada obrigatório):
`print_formato`, `print_qualidade`, `capturas_max`, `salvar_print_relay`,
`relay_timeout`, `poll_intervalo`.
