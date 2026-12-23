"""Remplit suivi.json sans l'abîmer.

  python3 outils/suivi.py chercher encaisser
  python3 outils/suivi.py ajouter ID "Texte de la demande" --auteur Prénom --doc documents/plan.pdf "Plan de salle"
  python3 outils/suivi.py fait ID 1            la demande n° 1 de l'écran est faite (--annuler pour revenir)
  python3 outils/suivi.py valider ID           l'écran passe au vert (--annuler pour revenir)
  python3 outils/suivi.py voir ID
  python3 outils/suivi.py bilan

ID « general » : ce qui concerne toute l'application."""
import argparse, datetime, json, pathlib, sys, unicodedata
R = pathlib.Path(__file__).resolve().parent.parent
F = R / 'suivi.json'
E = json.loads((R / 'ecrans.json').read_text())
S = json.loads(F.read_text())
NOM = {e['id']: ' › '.join(e['chemin']) for e in E} | {'general': 'Toute l’application'}
JOUR = datetime.date.today().isoformat()
norm = lambda t: unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower()
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
c = p.add_subparsers(dest='c', required=True)
a = c.add_parser('chercher'); a.add_argument('mots', nargs='+')
a = c.add_parser('ajouter'); a.add_argument('id'); a.add_argument('texte'); a.add_argument('--auteur', default=''); a.add_argument('--doc', nargs=2, action='append', default=[], metavar=('FICHIER', 'NOM'))
a = c.add_parser('fait'); a.add_argument('id'); a.add_argument('n', type=int); a.add_argument('--annuler', action='store_true')
a = c.add_parser('valider'); a.add_argument('id'); a.add_argument('--annuler', action='store_true')
a = c.add_parser('voir'); a.add_argument('id')
c.add_parser('bilan')
o = p.parse_args()
def voir(i):
    x = S['ecrans'].get(i, {})
    print(NOM[i], '|', 'validé le ' + x['valide'] if x.get('valide') else 'à valider')
    for n, b in enumerate(x.get('briques', []), 1): print(f"  {n}. [{'fait' if b.get('fait') else 'en cours'}] {b['texte']}", *[d['fichier'] for d in b.get('docs', [])])
if o.c == 'chercher':
    for i, n in NOM.items():
        if all(norm(m) in norm(n) for m in o.mots): print(i, '|', n)
    sys.exit()
if o.c == 'bilan':
    v = [e for e in E if S['ecrans'].get(e['id'], {}).get('valide')]
    print(f'{len(v)} validés sur {len(E)}')
    for i, x in S['ecrans'].items():
        if any(not b.get('fait') for b in x.get('briques', [])): voir(i)
    sys.exit()
if o.id not in NOM: sys.exit(f'Écran inconnu : {o.id}. Utiliser « chercher ».')
if o.c == 'voir': voir(o.id); sys.exit()
x = S['ecrans'].setdefault(o.id, {})
if o.c == 'ajouter':
    for f, _ in o.doc:
        if not f.startswith('https://') and not (f.startswith('documents/') and (R / f).is_file()): sys.exit(f'Document introuvable dans documents/ : {f}')
    b = {'texte': o.texte, 'date': JOUR}
    if o.auteur: b['auteur'] = o.auteur
    if o.doc: b['docs'] = [{'fichier': f, 'nom': n} for f, n in o.doc]
    x.setdefault('briques', []).append(b)
elif o.c == 'fait':
    l = x.get('briques', [])
    if not 1 <= o.n <= len(l): sys.exit('Numéro de demande inconnu.')
    if o.annuler: l[o.n - 1].pop('fait', None)
    else: l[o.n - 1]['fait'] = JOUR
elif o.annuler: x.pop('valide', None)
else: x['valide'] = JOUR
if not x: del S['ecrans'][o.id]
S['maj'] = JOUR
F.write_text(json.dumps(S, ensure_ascii=False, indent=1) + '\n')
voir(o.id)
