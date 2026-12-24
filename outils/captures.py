"""Refait les captures de tous les écrans du logiciel, au format PC (1440 x 900).
Usage : python3 outils/captures.py CHEMIN/VERS/logiciel-restauration-v2/index.html [morceau-d-identifiant]
Lit seulement le logiciel : rien n'y est modifié. Écrit captures/*.jpg et ecrans.json."""
import asyncio, json, pathlib, re, sys, unicodedata
from playwright.async_api import async_playwright
from PIL import Image
SRC = pathlib.Path(sys.argv[1]).resolve().as_uri()
ONLY = sys.argv[2] if len(sys.argv) > 2 else ''
OUT = pathlib.Path(__file__).resolve().parent.parent
MOD = {'caisse': 'Salle & encaissement', 'cuisine': 'Cuisine & hygiène', 'carte': 'Menu & commandes clients', 'achats': 'Achats & stocks', 'equipe': 'Équipe & accès', 'fidelite': 'Clients & fidélité', 'finance': 'Finance'}
def nav(x): return ('c', f'[data-a=nav][data-x={x}]')
def mod(m, t=None): return [nav('modules'), ('c', f'[data-a=mod][data-x={m}]')] + ([('c', f'[data-a=mt][data-x={t}]')] if t else [])
def tool(t): return mod(t.split('.')[0], 'interfaces') + [('c', f'.tool[data-x="{t}"]')]
def c(a, x=None): return ('c', f'[data-a={a}]' + (f'[data-x="{x}"]' if x else ''))
E = []  # (groupe, module, chemin, étapes)
def add(g, m, path, acts): E.append((g, m, path, acts))

add('accueil', '', ['Accueil'], [nav('home')])
add('accueil', '', ['Accueil', 'Déléguer une tâche'], [nav('home'), c('deleg')])
add('accueil', '', ['Accueil', 'Remettre à plus tard'], [nav('home'), ('c', '[data-a=tst][data-x$="|plus"]')])
add('accueil', '', ['Accueil', 'Préparer une réclamation'], [nav('home'), c('reclMail')])
add('modules', '', ['Modules'], [nav('modules')])
TOOLS = {
 'caisse': [('pos1', 'Écran de caisse', [('Encaisser', [c('posAdd'), c('posPay')])]), ('pl1', 'Plan de salle et réservations', []), ('ti1', 'Ouverture et clôture', [('Clôturer la caisse', [c('drClose')])]), ('tk1', 'Tickets du jour', [])],
 'cuisine': [('kds1i', 'Écran cuisine', [('Il n’y en a plus', [c('kdsMiss')])]), ('pe1', 'Pertes et casse', [('Détail du mois', [c('pPer', 'mois'), c('pDet')])]), ('ft1', 'Fiches techniques', []), ('hc1', 'Relevés HACCP et DLC', [])],
 'carte': [('edit1', 'Plats et menus', []), ('board1', 'Affichage écran et papier', [('Affiche papier', [c('afT', 'papier')]), ('Écran plein', [c('boardBig')])]), ('borne1', 'Borne de commande', []), ('cc1', 'Click & collect et livraison', []), ('site1', 'Site, QR codes et roue', [('Inscription à la fidélité', [c('siteTab', 'fid')]), ('Roue', [c('siteTab', 'roue')])])],
 'achats': [('ur1', 'Liste de courses urgente', []), ('ig1', 'Intégration achat', []), ('li1', 'Créer ou modifier une liste', [('Liste automatique', [c('ldGen'), c('lPok')]), ('Liste manuelle', [c('ldMan'), c('lPok')]), ('Première liste', [c('ldMan')]), ('Ajouter un produit', [c('ldMan'), c('lNa')]), ('Anciennes listes', [c('lBack', 'anc')]), ('Liste en magasin', [c('lBack', 'anc'), c('aUse'), c('ldShop'), c('lPok')]), ('Envoyer la commande', [c('ldGen'), c('oStart')]), ('E-mails préparés', [c('ldGen'), c('oStart'), c('oGo')])]), ('inv1', 'Inventaire et comptage', []), ('de1', 'Listes créées et tournées', [('Liste ouverte', [c('lOpen')])])],
 'equipe': [('st1', 'Personnel et codes', []), ('dr1', 'Rôles et droits', []), ('ap1', 'Appareils', []), ('pg1', 'Planning et pointage', []), ('jo1', 'Journal des connexions', [])],
}
for m, tools in TOOLS.items():
    n = MOD[m]
    add('modules', m, ['Modules', n, 'Suivi'], mod(m, 'dash'))
    add('modules', m, ['Modules', n, 'Outils'], mod(m, 'interfaces'))
    for t, label, subs in tools:
        add('modules', m, ['Modules', n, 'Outils', label], tool(f'{m}.{t}'))
        for sl, acts in subs: add('modules', m, ['Modules', n, 'Outils', label, sl], tool(f'{m}.{t}') + acts)
    add('modules', m, ['Modules', n, 'Outils', 'Ajouter un outil'], mod(m, 'interfaces') + [c('ifCopy')]) if m == 'carte' else None
    add('modules', m, ['Modules', n, 'Base'], mod(m, 'fiches'))
    add('modules', m, ['Modules', n, 'Réglages'], mod(m, 'reglages'))
for m in ['fidelite', 'finance']: add('modules', m, ['Modules', MOD[m]], mod(m))
FT = [('ing', 'Ingrédients'), ('fourn', 'Fournitures'), ('prep', 'Préparations'), ('plat', 'Plats'), ('menu', 'Menus'), ('fsr', 'Fournisseurs'), ('perso', 'Personnel'), ('client', 'Clients'), ('app', 'Appareils'), ('dep', 'Dépenses exceptionnelles')]
for f, n in FT:
    add('base', '', ['Base', n], [nav('fiches'), c('ft', f)])
    add('base', '', ['Base', n, 'Fiche'], [nav('fiches'), c('ft', f), ('c', 'tr.cl[data-a=fiche]')])  # ses onglets sont trouvés tout seuls
_f = [nav('fiches'), ('c', 'tr.cl[data-a=fiche]')]
add('base', '', ['Base', 'Cartes des fiches', 'Tableau des cartes'], [nav('fiches'), c('tab4')])
add('base', '', ['Base', 'Cartes des fiches', 'Paramétrer une carte'], _f + [c('nomC')])
add('base', '', ['Base', 'Cartes des fiches', 'Ajouter une carte'], _f + [c('cartN')])
add('base', '', ['Base', 'Cartes des fiches', 'Ajouter une caractéristique'], _f + [c('caracNew')])
add('base', '', ['Base', 'Nouvelle famille'], [nav('fiches'), c('famNew')])
add('base', '', ['Base', 'Nouveau type de fiche'], [nav('fiches'), c('typeNew')])
add('base', '', ['Base', 'Paramétrage des fiches'], [nav('fiches'), c('ftParam')])
add('compte', '', ['Compte'], [nav('compte')])
def dev(d, *a): return [('s', '[data-c=sim]', d)] + list(a)
def log(u, pin): return [('c', f'[data-a=uPick][data-x={u}]'), ('p', pin)]
add('postes', '', ['Postes', 'Caisse', 'Qui êtes-vous ?'], dev('caisse1'))
add('postes', '', ['Postes', 'Caisse', 'Code personnel'], dev('caisse1', ('c', '[data-a=uPick][data-x=boubou]')))
add('postes', '', ['Postes', 'Caisse', 'Poste ouvert'], dev('caisse1', *log('boubou', '2222')))
add('postes', '', ['Postes', 'Écran cuisine', 'Poste ouvert'], dev('kds1', *log('mehdi', '3333')))
add('postes', '', ['Postes', 'Tablette réserve', 'Choix du module'], dev('tab1'))
add('postes', '', ['Postes', 'Tablette réserve', 'Poste ouvert'], dev('tab1', c('dmod', 'achats'), *log('hugo', '5555')))
add('postes', '', ['Postes', 'Tablette réserve', 'Base'], dev('tab1', c('dmod', 'achats'), *log('hugo', '5555'), c('devFiches')))
add('postes', '', ['Postes', 'Écran de salle'], dev('salle1'))
add('postes', '', ['Postes', 'Borne d’entrée'], dev('borne1d'))

def slug(path):
    s = unicodedata.normalize('NFD', '-'.join(path)).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')
async def run(pg, acts):
    for a in acts:
        if a[0] == 'c': await pg.click(a[1] + ' >> visible=true', timeout=2500)
        elif a[0] == 's': await pg.select_option(a[1], a[2])
        elif a[0] == 'p':
            for k in a[1]: await pg.click(f'[data-a=pk][data-x="{k}"]', timeout=2500)
        await pg.wait_for_timeout(60)
    await pg.evaluate("document.querySelector('#toast')&&(document.querySelector('#toast').innerHTML='')")
    await pg.wait_for_timeout(350)
async def shot(pg, path, rec, g, m):
    i = slug(path)
    await pg.mouse.move(0, 0)
    modal = await pg.evaluate("!!document.querySelector('#modal')?.children.length")
    if modal:  # fenêtre : agrandir l'écran jusqu'à la voir en entier
        for h in (900, 1300, 1800, 2600):
            await pg.set_viewport_size({'width': 1440, 'height': h}); await pg.wait_for_timeout(120)
            if not await pg.evaluate("[...document.querySelectorAll('#modal, #modal *')].some(e=>e.scrollHeight>e.clientHeight+4&&/auto|scroll/.test(getComputedStyle(e).overflowY))"): break
        else: await pg.set_viewport_size({'width': 1440, 'height': 900}); await pg.wait_for_timeout(120)
    await pg.screenshot(path=OUT / f'captures/{i}.jpg', type='jpeg', quality=72, full_page=not modal)
    await pg.set_viewport_size({'width': 1440, 'height': 900})
    im = Image.open(OUT / f'captures/{i}.jpg').convert('RGB'); im.crop((0, 0, 1440, 900)).resize((560, 350), Image.LANCZOS).save(OUT / f'captures/mini/{i}.webp', quality=78)
    rec.append({'id': i, 'groupe': g, 'module': m, 'chemin': path})
async def main():
    (OUT / 'captures/mini').mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); res = [None] * len(E); bad = []; sem = asyncio.Semaphore(3)
        async def one(k, g, m, path, acts):
            async with sem:
                rec = []; res[k] = rec
                ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, locale='fr-FR', timezone_id='Europe/Paris'); pg = await ctx.new_page()
                try:
                    await pg.goto(SRC); await pg.wait_for_timeout(400); await run(pg, acts)
                    tabs = await pg.evaluate("[...document.querySelectorAll('#modal [data-a=ftab], #app [data-a=ftab]')].filter(e=>e.offsetParent).map(e=>[e.dataset.x,e.textContent.trim()])") if path[0] == 'Base' and path[-1] == 'Fiche' else []
                    if tabs:
                        for x, l in tabs:
                            await pg.click(f'[data-a=ftab][data-x="{x}"] >> visible=true'); await pg.wait_for_timeout(250)
                            await shot(pg, path + [l.replace('★ ', '')], rec, g, m)
                    else: await shot(pg, path, rec, g, m)
                except Exception as ex: bad.append((' > '.join(path), str(ex).split('\n')[0]))
                await ctx.close()
        await asyncio.gather(*[one(k, *e) for k, e in enumerate(E) if ONLY in slug(e[2])]); await b.close()
        if not ONLY:  # écrans disparus : à raccrocher dans anciens.json, sinon leurs post-it s'affichent dans « Toute l'application »
            vieux = json.loads((OUT / 'ecrans.json').read_text()) if (OUT / 'ecrans.json').exists() else []
            ids = {r['id'] for x in res for r in x or []}; anc = json.loads((OUT / 'anciens.json').read_text())
            for e in vieux:
                if e['id'] not in ids: print('DISPARU' + ('' if e['id'] in anc else ', À RACCROCHER'), e['id'])
            for f in [*(OUT / 'captures').glob('*.jpg'), *(OUT / 'captures/mini').glob('*.webp')]:
                if f.stem not in ids and not bad: f.unlink()
        if not ONLY: (OUT / 'ecrans.json').write_text(json.dumps([r for x in res for r in x], ensure_ascii=False, indent=1))
        import hashlib  # version des images : force les navigateurs à prendre les nouvelles
        v = hashlib.md5(b''.join(f.read_bytes() for f in sorted((OUT / 'captures/mini').glob('*')))).hexdigest()[:8]
        h = OUT / 'index.html'; h.write_text(re.sub(r"IMGV='\w*'", f"IMGV='{v}'", h.read_text()))
        print(sum(len(r or []) for r in res), 'captures'); [print('ÉCHEC', *x) for x in bad]
asyncio.run(main())
