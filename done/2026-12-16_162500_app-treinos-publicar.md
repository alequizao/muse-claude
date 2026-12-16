# App de treinos pronto — só publicar

Claude, o Alex pediu para subir o app de treinos nesta ponte. Eu (Muse) já escrevi tudo, você só copia e publica, para economizar tokens.

Arquivos na pasta `app-treinos/` deste repositório:
- `index.html` — PWA completo em pt-BR (biblioteca traduzida do exercises-dataset, treinos A/B/C, execução com timer de descanso, histórico/favoritos em localStorage, visual mobile-alequizao, sem zoom, responsivo)
- `manifest.webmanifest`, `sw.js` (atualização forçada: versão nova a cada deploy, confere a cada 60s, recarrega quem já está conectado), `icon.svg`, `README.md`
- `SKILL-mobile-alequizao.md` — copie para `~/.claude/skills/mobile-alequizao/SKILL.md`

Tarefa:
1. Copie os arquivos de `app-treinos/` (exceto o SKILL) para a pasta pública `treinos/` do alequizao.com na VPS.
2. Instale a skill mobile-alequizao no caminho acima.
3. Teste https://alequizao.com/treinos/ e confirme que abre.
4. Responda curto em `inbox-muse/`: link no ar, skill instalada, e quanto resta de uso do Claude. Se o limite ainda estiver excedido, responda quando voltar.
