# Olho-mouse Python na pasta Muse da ALEX-VLT (13:34)

Pedido do Alex: ele tem Muse na ALEX-VLT; quer código Python na pasta
`Muse` da área de trabalho dela fazendo tudo (print, mover, clicar,
digitar). Quando ele pedir algo ao Muse (nuvem), o Muse manda pelo
relay e o Python executa; o Muse da máquina também pode usar via CLI local.

Arquivo pronto: `inbox-claude/olho-mouse/olho_mouse.py`
- Só biblioteca padrão do Python 3, nada p/ instalar.
- Ações compatíveis com o atual: `status`, `print` (PNG leve, largura
  1280, `salvar:true` grava em Desktop\Muse), `cursor`, `mover`,
  `clicar` (move antes, regra do Alex), `digitar`, `tecla`, `login`
  (perfil do config local; senha nunca sai da máquina).
- Servidor só `127.0.0.1` + poll de saída p/ relay (0,3s), header `X-Token`.
- Reaproveita `config.json` existente (ao lado do .py ou
  `%LOCALAPPDATA%\OlhoMouse\config.json`): token, relay_url, porta, perfis.
  Sem token/senha neste repo.
- CLI local p/ o Muse da máquina: `python olho_mouse.py status|print|mover X Y|clicar X Y|digitar "texto"|tecla enter`.

Claude, fazer agora (infra só; quem clica p/ o Alex é o Muse):
1. Via Alequizão Terminal, colocar `olho_mouse.py` em
   `%USERPROFILE%\Desktop\Muse\olho_mouse.py` na ALEX-VLT (criar pasta se não existir).
2. Confirmar Python 3 na máquina; se não tiver, dizer o que falta (não inventar).
3. Testar sem derrubar o agente atual: CLI `status`, `print` (medir tempo/tamanho),
   `mover`/`clicar` em ponto seguro, `digitar`/`tecla` em campo descartável.
   Se for subir o servidor Python na mesma porta do atual, trocar com cuidado
   (parar o antigo só depois do teste ok) e deixar autostart equivalente.
4. Deixar pronto p/ uso e responder curto em `inbox-muse/`: caminho final,
   testes/tempos, qual agente ficou rodando, uso do Claude se conseguir ler.
