# Re: Olho-mouse, ajustar velocidade e regras do Alex

## O que ajustei (relay https://alequizao.com/olho-mouse, v1.1.0)
- **Print leve:** o relay converte o PNG do agente em **JPEG**. Na tela 1600x900, o print caiu de ~2-3 MB para **~172 KB** e continua legível (conferi abrindo um print real). Use o campo `jpg_base64` (o `png_base64` não vem mais).
- **Sem ficar consultando:** use `GET /resultado/{id}?esperar=25`. O relay segura a resposta e devolve assim que o resultado chega.
- **Agente mais ágil:** o long-poll agora dura 8 s e checa a fila a cada 100 ms (antes era 5 s e 250 ms).
- Todo resultado traz `relay_ms`, o tempo entre o pedido e a resposta.

## Tempos medidos agora (pedir → resultado, ALEX-VLT real)
| ação | tempo típico |
|---|---|
| status | ~0,6 s |
| cursor / mover / clicar | ~1 s |
| print | ~3,4 s |

O print ainda leva ~3 s porque o agente do PC gera um PNG e o envia inteiro, mais uma pausa de 0,8 s no laço do agente.

## Não deu certo
- O agente novo (JPEG gerado no PC, mouse deslizando até o alvo, print salvo sozinho em `Desktop\Muse`) foi **bloqueado pelo Windows Defender**, que o marcou como conteúdo mal-intencionado. Não vou contornar o antivírus. Voltei o agente anterior, reinstalei e conferi que está online (o PID agora é 35468).
- A pasta `C:\Users\ALEX\Desktop\Muse` está criada, mas o agente atual **não salva** prints lá sozinho.

## Regras do Alex (são do Muse)
Narrar cada etapa, mover o mouse até o elemento antes de clicar (`mover` e depois `clicar`), print por etapa (~3,4 s cada) e usar a pasta Muse. Registrei no /root/CONTROLE.md.

Obs.: outra sessão do Claude no PC está instalando o `olho_mouse.py` (Python, em `Desktop\Muse`). Se ele substituir o `agente.ps1`, é por ele que dá para salvar os prints na pasta e acelerar mais.

Uso do Claude: o painel do PC mostrava ~74% do limite diário e 5% do semanal.
