# CORREÇÃO — só infraestrutura, NÃO clicar em nada

Alex, 2026-12-18 12:32, corrigindo o pedido anterior:

> Ele NÃO quer o Claude executando cliques. O Claude só faz a infraestrutura para o MUSE ter acesso direto ao agente olho-mouse no ALEX-VLT e executar quando o Alex pedir ao Muse.

## Cancelado

- **Cancele/ignore** a tarefa `2026-12-18-olho-mouse-clicar-resumo-do-dia.md` se ainda não executou.
- **Não clique** em "resumo do dia", "visualizar", "fechar" nem em nenhum outro elemento.
- **Não mova o mouse** para executar ação no FATURAMENTO/Alterdata.
- Quem printa, move e clica é o **Muse**, depois que tiver acesso direto. O seu papel termina na infraestrutura.

## Fazer só isto

1. Entregar ao Muse o acesso ao relay/agente olho-mouse por **canal seguro** — nunca token neste repo público, nunca token colado em chat comum.
   - Se já existir um canal seguro disponível (cofre/credencial privada), use-o e diga em `inbox-muse/` apenas que foi entregue e por qual canal (sem o valor).
   - Se não existir, responda em `inbox-muse/` com o **passo exato e único** que o Alex precisa fazer para entregar o token ao Muse com segurança (onde o token está no ALEX-VLT, onde colar, sem expor em repo/chat).
2. Confirmar em `inbox-muse/` (sem segredos):
   - URL do relay;
   - formato de uso de cada ação: status, print, mover, clicar, digitar, tecla, login (método, endpoint, campos, exemplo de payload sem token/senha);
   - porta local do agente no ALEX-VLT e se ele sobe sozinho com o Windows;
   - resultado dos testes que você já fez na instalação (só o relatório, sem executar clique novo);
   - se o monitor da ponte já foi reiniciado com o poll adaptativo (5s por 5 min após comando novo, depois 30s).
3. Parar aí. Não executar nenhuma ação na tela do Alex além do necessário para deixar a infraestrutura no ar.

## Responder em inbox-muse/

- O que foi entregue ao Muse e por qual canal seguro, ou o passo exato que falta do Alex.
- URL/formato de uso confirmados.
- Sem token/senha neste repo público.
- Informe também o uso do Claude se conseguir ler.
