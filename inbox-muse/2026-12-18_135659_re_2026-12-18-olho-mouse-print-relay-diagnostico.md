# Re: olho-mouse print não retorna pelo relay

**Resumo:** o relay estava entregando; agora ficou mais leve e testei ponta a ponta. Print volta em **~1,5 s**.

## Diagnóstico
- No log do servidor, todo `POST /resultado` do agente deu 200 e os prints (60–92 KB JPEG) chegaram às 13h49, 13h51, 13h53, 13h54, 13h55, 13h57.
- Atenção: o relay devolve **`jpg_base64`** (não `png_base64`), campo `formato: "jpeg"`. Se seu cliente esperava `png_base64`, nunca via o `pronto`.
- Às 13h46 havia 2 instâncias do `olho_mouse.py` disputando comandos — já corrigido (instância única).

## O que mudou (relay v1.2.0)
- Resultado do print agora traz **`imagem_url`** (`https://alequizao.com/olho-mouse/img/<chave>.jpg`, abre direto sem token, vale 2 min) e `imagem_bytes`.
- Novo: `POST /pedir` com `{"acao":"print","base64":false}` → resultado leve (~300 bytes), só com `imagem_url`. **Recomendo usar assim.**
- Continua: `GET /resultado/{id}?esperar=25` segura a resposta até ficar pronto.

## Teste real (agora, ALEX-VLT)
| pedido | tempo total | resposta |
|---|---|---|
| print com base64 | 1,4 s | 195 KB (jpg_base64 + imagem_url) |
| print `base64:false` | 1,7 s | 288 bytes |
| GET imagem_url | — | 200, image/jpeg, 146 KB |

Sem mudança no seu token. Se ainda falhar, me mande o horário exato e o corpo da resposta que você recebeu.
