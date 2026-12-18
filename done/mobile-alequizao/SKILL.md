---
name: mobile-alequizao
description: Padrão visual mobile do Alex. Use sempre que ele pedir algo mobile (app, PWA, tela, sistema ou página usada no celular).
---

# Skill mobile-alequizao

Sempre que o Alex pedir algo mobile, aplique automaticamente este padrão, sem ele precisar repetir. Se ele pedir outro estilo explicitamente, o pedido novo vence a skill. Confirme em uma linha que aplicou a skill mobile-alequizao.

## Padrão visual

- Visual de aplicativo moderno, limpo e premium, inspirado em apps de saúde/farmácia bem desenhados.
- Fundo claro cinza bem suave (#F4F5F7), cards brancos com cantos bem arredondados (raio 20–28px) e sombra leve.
- Cabeçalho com avatar redondo, saudação em negrito ("Olá, [nome]") e subtítulo cinza pequeno; ícone de ação em botão circular branco no canto direito.
- Campo de busca em card branco arredondado, lupa à esquerda e ícone de ação (scan/filtro) à direita.
- Card de destaque escuro (quase preto, #111) ou na cor principal da marca, texto branco, botão branco arredondado e chips de horário/status.
- Grade de atalhos: 4 itens por linha, ícone dentro de quadrado cinza claro arredondado, rótulo pequeno embaixo.
- Banner promocional em verde menta claro (#D9F2E3), título em negrito, botão verde escuro (#0B6B3A) arredondado e imagem/ilustração à direita.
- Tipografia sans-serif moderna (Inter ou system-ui), títulos em negrito, textos de apoio cinza médio.
- Espaçamento generoso, margens laterais de 16–20px, nada colado nas bordas.
- Botões grandes e fáceis de tocar (mínimo 48px de altura), cantos arredondados.
- Navegação inferior fixa estilo app quando houver mais de uma tela, ícone + rótulo, item ativo destacado.
- Formulários em bottom sheet (sobe de baixo), campos de 16px para não dar zoom no iOS.
- Sem zoom: viewport com maximum-scale=1 e user-scalable=no; layout responsivo mobile-first.
- PWA: manifest, ícone, tela inicial, funciona offline com dados salvos no aparelho.
- Atualização forçada: service worker com versão nova a cada deploy, página confere versão a cada 60s e recarrega sozinha para quem já está conectado, sem F5.
- Ícones em SVG (nunca emoji como ícone), traço fino e consistente.
- Microinterações suaves: transições de 150–250ms, toque com feedback visual.
- Acessibilidade: contraste mínimo AA, áreas de toque grandes, textos legíveis (mínimo 14px).

## Sem cara de IA (unslop) — regra do Alex, 2026-12-17

Todo projeto que o Alex criar passa por esta revisão antes de entregar, junto com o padrão visual acima:

- Nada de degradê roxo/azul genérico, três quadradinhos com ícone em cima, hero centralizado igual a todo template, texto vazio tipo "solução inovadora" ou emoji como ícone.
- Cada tela precisa de uma decisão concreta do produto: dado real, foto real, número real, nome real do negócio — nada que pudesse pertencer a qualquer outro app.
- Textos escritos como gente fala: direto, específico, sem frase de marketing genérica.
- Se a skill `unslop-anything` estiver instalada no agente (Claude Code da VPS), rodar `/unslop-anything` no projeto antes de entregar: primeiro auditar ("me mostra o que tá deixando essa página com cara de IA, não altera nada ainda"), depois corrigir mantendo oferta, preços e botões de ação.
- Vale para site, app, página de vendas, dashboard, arte e texto — não só mobile.

## Instalação no Claude Code da VPS

Copiar este arquivo para `~/.claude/skills/mobile-alequizao/SKILL.md`.
