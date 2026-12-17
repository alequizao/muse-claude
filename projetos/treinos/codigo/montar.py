#!/usr/bin/env python3
"""Monta src/dados.json, as páginas estáticas src/e/*.html (SEO) e src/sitemap.xml
a partir de dataset/exercises.json + traducao/pt/*.json + dicionario.py."""
import json, glob, os, re, unicodedata, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dicionario import REGIAO, EQUIP, MUSCULO

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
orig = json.load(open('dataset/exercises.json'))
pt = {}
for f in sorted(glob.glob('traducao/pt/lote*.json')):
    for x in json.load(open(f)):
        pt[x['id']] = x
faltam = [x['id'] for x in orig if x['id'] not in pt]
if faltam:
    sys.exit(f'ERRO: faltam traduções para {len(faltam)} exercícios: {faltam[:10]}')

def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:70]

def mus(m):
    if m not in MUSCULO:
        sys.exit(f'ERRO: músculo sem tradução: {m}')
    return MUSCULO[m]

dados, usados = [], set()
for x in orig:
    t = pt[x['id']]
    nome = t['nome'].strip()
    nome = nome[0].upper() + nome[1:]
    sl = slugify(nome) or x['id']
    if sl in usados:
        sl = f"{sl}-{x['id']}"
    usados.add(sl)
    sec = []
    for m in x.get('secondary_muscles') or []:
        v = mus(m)
        if v not in sec and v != mus(x['target']):
            sec.append(v)
    dados.append({
        'i': x['id'], 'n': nome, 'o': x['name'], 's': sl,
        'r': REGIAO[x['body_part']], 'e': EQUIP[x['equipment']], 'a': mus(x['target']),
        'm': sec, 'p': [p.strip() for p in t['passos'] if p.strip()],
    })

nomes = [d['n'].lower() for d in dados]
dups = {n for n in nomes if nomes.count(n) > 1}
if dups:
    print(f'aviso: {len(dups)} nomes repetidos (ex.: {sorted(dups)[:5]})')

os.makedirs('src/e', exist_ok=True)
json.dump(dados, open('src/dados.json', 'w'), ensure_ascii=False, separators=(',', ':'))

# Páginas estáticas para o Google / IAs
modelo = open('modelo-exercicio.html').read()
for f in glob.glob('src/e/*.html'):
    os.remove(f)
for d in dados:
    e = html.escape
    passos = ''.join(f'<li>{e(p)}</li>' for p in d['p'])
    sec = ', '.join(d['m']) or '—'
    desc = f"{d['n']} ({d['o']}): exercício para {d['a'].lower()}, região {d['r'].lower()}, com {d['e'].lower()}. Passo a passo em português com animação."
    ld = {"@context": "https://schema.org", "@type": "HowTo", "name": d['n'], "alternateName": d['o'],
          "description": desc, "inLanguage": "pt-BR",
          "image": f"https://alequizao.com/treinos/midia/gif/{d['i']}.gif",
          "tool": [{"@type": "HowToTool", "name": d['e']}],
          "step": [{"@type": "HowToStep", "text": p} for p in d['p']]}
    pag = (modelo.replace('{{NOME}}', e(d['n'])).replace('{{ORIGINAL}}', e(d['o']))
           .replace('{{DESC}}', e(desc)).replace('{{SLUG}}', d['s']).replace('{{ID}}', d['i'])
           .replace('{{REGIAO}}', e(d['r'])).replace('{{EQUIP}}', e(d['e'])).replace('{{ALVO}}', e(d['a']))
           .replace('{{SEC}}', e(sec)).replace('{{PASSOS}}', passos)
           .replace('{{LD}}', json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')))
    open(f"src/e/{d['s']}.html", 'w').write(pag)

urls = ['  <url><loc>https://alequizao.com/treinos/</loc><lastmod>__DATA__</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>']
for d in dados:
    urls.append(f"  <url><loc>https://alequizao.com/treinos/e/{d['s']}.html</loc><lastmod>__DATA__</lastmod>"
                f"<image:image><image:loc>https://alequizao.com/treinos/midia/img/{d['i']}.jpg</image:loc></image:image></url>")
open('src/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + '\n'.join(urls) + '\n</urlset>\n')
print(f'ok: {len(dados)} exercícios, {len(glob.glob("src/e/*.html"))} páginas')
