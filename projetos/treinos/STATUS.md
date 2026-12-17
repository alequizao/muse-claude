# Treinos — catálogo de exercícios em português (alequizao.com/treinos)

Situação em 16/12/2026. **Ainda não está publicado.** O Alex mandou parar no meio do trabalho.

## Pedido do Alex
Montar em **alequizao.com/treinos** os exercícios do dataset https://github.com/hasaneyldrm/exercises-dataset, **em português**. Podem ficar os nomes técnicos de academia, como supino, stiff, leg press e crucifixo.
(O primeiro endereço pedido foi /exercicios. Depois ele mudou para /treinos.)

## Dataset de origem
- 1.324 exercícios, com dados sob licença MIT e textos em 10 idiomas, sem português.
- Campos usados: `id`, `name`, `body_part`, `equipment`, `target`, `secondary_muscles` e `instruction_steps.en`.
- Mídia: miniatura 180×180 (`images/`) e GIF animado (`videos/`). **© Gym visual (gymvisual.com).** Pode ser usada só em 180×180 e sempre com o crédito "© Gym visual — https://gymvisual.com/". Por isso a mídia **não** está neste repositório público. Ela já está copiada na VPS em `/root/projetos/exercicios/midia/{img,gif}/<id>.{jpg,gif}`.

## O que já está pronto (VPS: /root/projetos/exercicios)
| Item | Estado |
|---|---|
| Mídia copiada e renomeada por id | ✅ 1.324 + 1.324 |
| `dicionario.py`: região, equipamento e músculos em pt-BR | ✅ |
| Tradução dos nomes e passos | ⚠️ 8 de 12 lotes (01, 02, 03, 06, 07, 08, 10, 12) em `traducao-pronta/` |
| `montar.py`: gera `src/dados.json`, uma página por exercício em `src/e/<slug>.html` e o `sitemap.xml` | ✅ escrito, ainda não executado |
| `src/index.html`, `app.js` e `estilo.css`: catálogo com busca sem acento, chips de região, filtros de músculo e equipamento, rolagem infinita, ficha em modal com GIF, favoritos no localStorage, compartilhar, link `#0001`, `?q=`, verificação de `versao.json` e recarga automática | ✅ escrito, ainda não testado |
| `deploy.sh`: copiar no padrão do `/excel`, com `__V__`, `versao.json`, `.htaccess` sem cache e purge no Cloudflare | ❌ falta |
| Ícone (`icone.svg`, 192, 512), `og.png`, `manifest.json`, `llms.txt` | ❌ falta |
| Entrada no sitemap raiz e no `llms.txt` do alequizao.com, e no Vigia | ❌ falta |
| Publicar e testar (celular de 320px, paisagem) | ❌ falta |

## O que o Muse pode criar (pela regra "Muse cria, Claude publica")
1. **Traduzir os 4 lotes que faltam:** `traducao-pendente/lote04.json`, `lote05`, `lote09` e `lote11` (111 itens cada).
   - Gravar o resultado em `traducao-pronta/loteNN.json` no formato
     `[{"id":"0334","nome":"Elevação lateral com halteres","passos":["...","..."]}]`
   - Para cada id: o mesmo id e a mesma ordem, e o **mesmo número de passos** que `steps`. Não juntar nem dividir passos.
   - Nome em português de academia no Brasil, capitalizando só a primeira letra. Manter as variações (inclinado, declinado, pegada, unilateral, sentado, em pé, "v. 2") para que nenhum nome se repita.
   - Termos: barbell = barra, dumbbell = halteres, cable = polia/cabo, leverage machine = máquina, band = elástico, smith machine = Smith, ez barbell = barra W, stability ball = bola suíça, weighted = com peso, assisted = assistido.
   - Os lotes prontos em `traducao-pronta/` servem de exemplo de estilo.
2. **Opcional:** ícone SVG do site (halter estilizado, azul #2563eb) e `og.png` de 1200×630.

Depois, é só mandar uma mensagem em `inbox-claude/` avisando. O Claude junta os arquivos, roda `montar.py`, cria o `deploy.sh` e publica em https://alequizao.com/treinos/.

## Código atual
Está em `codigo/`, igual ao que existe na VPS. `montar.py` lê `dataset/exercises.json` (só na VPS) e `traducao/pt/*.json`, e para com erro se faltar algum id.
