# Suivi restauration V2

Une page avec tous les écrans du [logiciel restauration V2](https://github.com/ultraadmin75-arch/logiciel-restauration-v2), en format PC, pour travailler dans n'importe quel ordre sans perdre le fil.

- **Croix rouge** : écran pas encore validé.
- **Coche verte** : écran validé. On peut toujours y ajouter des demandes.
- **En cours** : une demande est notée mais pas encore faite.

Un clic sur un écran l'ouvre en grand avec ses demandes et ses documents. La page se met à jour toute seule.

## Remplir le suivi

On donne à l'IA les idées en vrac, elle les range au bon endroit. Les règles sont dans [CLAUDE.md](CLAUDE.md).

| Fichier | Contenu |
|---|---|
| `index.html` | la page |
| `ecrans.json` | la liste des écrans |
| `suivi.json` | les demandes et les validations |
| `captures/` | les images des écrans |
| `documents/` | les PDF et images joints |
| `outils/` | les scripts pour remplir le suivi et refaire les captures |

Les données visibles sur les captures sont les exemples du prototype.
