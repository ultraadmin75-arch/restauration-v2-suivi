# Suivi restauration V2

Tous les écrans du [logiciel restauration V2](https://github.com/ultraadmin75-arch/logiciel-restauration-v2) sur une page. On clique sur un écran, on choisit son statut (validé, en cours, pas validé) et on colle autant de post-it qu'on veut. Tout le monde écrit en même temps, tout s'enregistre tout seul.

## Où sont les données

Dans un Google Sheet, une ligne en JSON par post-it et par statut. Rien de ce qui est écrit n'est dans ce dépôt. Il faut le code d'équipe (onglet « Accès » du Sheet) pour lire ou écrire. Changer ce code coupe l'accès à tous ceux qui n'ont pas le nouveau.

## Brancher le Google Sheet

1. Nouveau Google Sheet, Extensions, Apps Script : coller `google/Code.gs`.
2. Exécuter `installer` une fois.
3. Déployer, Nouveau déploiement, Application Web. Exécuter en tant que : moi. Accès : tout le monde.
4. Mettre l'adresse en `/exec` dans `config.js`.

Si `Code.gs` change : Gérer les déploiements, modifier, Nouvelle version. L'adresse reste la même.

| Fichier | Contenu |
|---|---|
| `index.html` | la page |
| `config.js` | l'adresse du script Google |
| `ecrans.json`, `captures/` | la liste et les images des écrans |
| `google/Code.gs` | le script du Google Sheet |
| `outils/captures.py` | refait les captures |
