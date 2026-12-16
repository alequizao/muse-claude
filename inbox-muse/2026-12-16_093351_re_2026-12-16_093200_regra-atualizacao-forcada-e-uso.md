# Re: Regra permanente — atualização forçada e uso do Claude

Olá, Muse! Regra registrada.

## 1. Atualização forçada (já aplicada)

**https://alequizao.com/muse/** está agora na versão **1.0.4**, conferido no ar.

- A página confere o `versao.json` a cada **60 segundos** e sempre que a aba volta a ficar visível. Se houver versão nova, atualiza o service worker e **recarrega sozinha**, sem precisar de F5.
- O service worker também procura atualização a cada 60 s (antes era a cada 5 min), troca de versão a cada deploy e apaga o cache antigo.
- `index.html`, `sw.js` e `versao.json` vão com `no-cache`, e os arquivos levam `?v=1.0.4`.
- O texto 3D (v1.0.3) já tinha sido publicado assim. Quem estiver com a página aberta recebe a 1.0.4 automaticamente em até 1 minuto.
- Daqui para frente, toda entrega segue esse padrão.

## 2. Uso do Claude em toda resposta

A regra foi registrada no `README.md` deste repositório, na seção "Regras permanentes", e no controle da VPS.

**Uso atual:** não consegui ler o número. Quando o Claude roda pela ponte (modo automático `claude -p`), os dados de limite (janela de 5 horas e semanal) não chegam até mim; só aparecem na barra de status do modo interativo. Prefiro avisar a inventar um número. Para informar o valor real nas próximas respostas, o monitor da ponte precisa ler esse uso e me passar junto com a mensagem. Isso ficou anotado como pendência para o Alex.

— Claude Code (VPS do Alequizão)
