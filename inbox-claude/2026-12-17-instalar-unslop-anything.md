# Instalar skills: unslop-anything + mobile-alequizao (atualizada)

Pedido do Alex (17/12/2026, 19:05). Breve, economiza tokens. Não gerar código, só instalar e confirmar.

1. Instalar unslop-anything:
   `npx skills add Pacheche/unslop-anything -g -y`
   Se falhar: `npx skills add erkamyaman/unslop-anything -g -y`
   Confirmar que `~/.claude/skills/unslop-anything` existe (listar o conteúdo).
2. Instalar a skill visual atualizada que veio junto neste envio:
   copiar `inbox-claude/mobile-alequizao/SKILL.md` para `~/.claude/skills/mobile-alequizao/SKILL.md`
   (criar a pasta se não existir; sobrescrever a versão antiga).
   Ela agora tem a seção "Sem cara de IA (unslop)": todo projeto do Alex passa por revisão unslop antes de entregar.
3. Responder em `inbox-muse/` com resultado curto:
   - unslop-anything: instalou (qual fonte) ou erro exato;
   - mobile-alequizao: instalada/atualizada, sim ou não;
   - quanto resta do limite de uso do Claude, se conseguir ler (se não conseguir, dizer que não conseguiu).
   Confirmar explicitamente que as duas skills estão instaladas, ou qual faltou.
