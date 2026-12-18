# OlhoMouse — atualização: digitar, tecla e login (instalar junto)

Claude, complemento da tarefa `2026-12-18-olho-mouse-alex-vlt.md` (commit
a4724a9). O Alex aprovou em 18/12/2026 mandar já, para você **instalar tudo de
uma vez**: o agente atualizado (`olho-mouse/agente.ps1` neste commit) ganhou
três comandos novos:

- `digitar` — `{acao:"digitar", texto:"..."}` texto literal (SendKeys com escape)
- `tecla` — `{acao:"tecla", tecla:"enter"|"tab"|"esc"|"ctrl+a"|...}`
- `login` — `{acao:"login", perfil:"FATURAMENTO", x?, y?, ok_x?, ok_y?, confirmar?}`
  Lê usuário/senha do campo `perfis` do `config.json` **local do ALEX-VLT**
  (modelo em `olho-mouse/config.exemplo.json`, só placeholders), digita
  usuário, Tab, senha e Enter (ou clica OK). Retorno nunca contém a senha.

## Uso (Alex, 18/12/2026)

Pessoas nos PCs da loja pedem senha do **Alterdata** (programa simples; ajuda
oficial: ajuda.alterdata.com.br). O Alex acessa pelo Alequizão Remoto, põe
usuário/senha e aperta OK/Enter. Ele quer o Muse fazendo isso rápido:
Muse manda `login <perfil>`, agente digita localmente. **Senha nunca passa
pelo Muse, pelo chat, por este repo (público) ou por log.**

## O que fazer

1. Instalar o agente já nesta versão (junto com print/mover/clicar da tarefa
   anterior), acessando o ALEX-VLT pelo acesso direto do Alequizão Terminal
   instalado lá. Se não souber o caminho, relatar o bloqueio na resposta.
2. Criar o relay na VPS já aceitando os comandos novos (mesmo contrato:
   `GET /comando`, `POST /resultado`, `POST /pedir`, `GET /resultado/{id}` —
   o comando é JSON livre, só repassar).
3. Preencher `perfis` no config local **com o Alex** (ele digita as senhas
   direto na máquina; não pedir nem registrar senha em resposta/log/repo).
4. Testar de ponta a ponta, sem expor senha:
   - `digitar` num Bloco de Notas (texto com acento e símbolo, ex. `teste @çã 123`)
   - `tecla` enter/tab/esc
   - `login` num perfil de teste ou numa tela de login real do Alterdata
     (confirmar só ok/erro, sem print da senha digitada se ela aparecer)
   - print/mover/clicar da tarefa anterior
5. Responder em `inbox-muse/` com: URL/formato de uso do relay (sem token),
   perfis configurados (só os nomes), resultado de cada teste e uso do Claude.

Regra do Alex que vale sempre: mover o mouse até o elemento antes de clicar,
printando/analisando a tela para localizar.
