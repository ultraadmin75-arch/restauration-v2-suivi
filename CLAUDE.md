# Suivi de Restauration V2 : mode d'emploi pour l'IA

Ce dépôt montre où en est chaque écran du logiciel. L'associé regarde la page en ligne, il n'y écrit rien. C'est l'IA qui range ses idées, à la demande de l'équipe.

## Règles

- Ne jamais modifier `ultraadmin75-arch/logiciel-restauration-v2` depuis ce travail : lecture seule.
- Le dépôt et la page sont publics : pas de mot de passe, de contrat ni de donnée personnelle. En cas de doute sur un document, demander avant de l'envoyer.
- Garder les mots de l'associé. Ne pas inventer de demande.
- Un écran passe au vert seulement quand l'équipe dit qu'elle le valide. Une demande faite ne valide pas l'écran.
- Un écran vert peut recevoir de nouvelles demandes : il reste vert et affiche « en cours ».

## Quand un message arrive en vrac

1. Découper : une demande = une brique.
2. Trouver l'écran : `python3 outils/suivi.py chercher mot`. Si plusieurs écrans conviennent, demander. Si aucun, utiliser `general`.
3. Ajouter : `python3 outils/suivi.py ajouter ID "texte" --auteur Prénom`.
4. Pour un PDF ou une image : copier le fichier dans `documents/`, puis `--doc documents/fichier.pdf "Nom affiché"`.
5. Envoyer sur `main`. La page en ligne suit en une à deux minutes environ.
6. Répondre avec la liste de ce qui a été rangé, et où.

Autres commandes : `fait ID n`, `valider ID`, `voir ID`, `bilan`.

## Refaire les captures quand le logiciel change

`python3 outils/captures.py CHEMIN/index.html` (demande Python, Playwright et Pillow). Les identifiants viennent des noms d'écrans : si un écran est renommé, reporter ses demandes sur le nouvel identifiant dans `suivi.json`. Un nouvel écran s'ajoute dans la liste `E` du script.
