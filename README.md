# Stock du laboratoire

Petite application web Flask pour gérer le stock d'un laboratoire : ajouter des
composants, les rechercher, modifier leurs informations et retirer des quantités.

Les données sont stockées dans un simple fichier JSON — pas de base de données à
installer.

## Installation

Prérequis : Python 3.8 ou plus récent.

```bash
pip install -r requirements.txt
```

## Lancer

```bash
python app.py
```

Puis ouvrir <http://127.0.0.1:5000> dans le navigateur.

Le serveur écoute uniquement sur `127.0.0.1` : il n'est pas accessible depuis le
réseau. Pour arrêter, faire `Ctrl+C` dans le terminal.

## Fonctions

| Action | Page | Description |
|---|---|---|
| Consulter | `/` | Liste du stock, avec recherche par nom ou catégorie (`?q=mot`) |
| Ajouter | `/ajouter` | Nouveau composant ; si le nom existe déjà, la quantité s'additionne |
| Modifier | `/modifier/<id>` | Change le nom, la catégorie ou la quantité |
| Retirer | `/retirer/<id>` | Retire une quantité ; à zéro, le composant est supprimé |

Les quantités inférieures à 5 sont affichées en rouge.

## Structure

```
app.py              Code Python : modèle, lecture/écriture JSON, routes
donnees.json        Le stock (liste de composants)
requirements.txt    Dépendances Python
templates/          Pages HTML (base.html = menu commun)
static/style.css    Mise en forme
```

## Comment les données circulent

Il n'y a pas de base de données : `donnees.json` est la seule source de vérité.

1. Le navigateur envoie une requête HTTP au serveur Flask.
2. Flask appelle `charger_stock()`, qui lit le fichier JSON en mémoire.
3. La route modifie la liste en mémoire.
4. `sauvegarder_stock()` réécrit le fichier **entier**.
5. Flask renvoie une redirection `302` vers `/`, et le navigateur recharge la page.

Chaque requête relit le fichier : rien n'est gardé en mémoire entre deux requêtes.

## Format des données

`donnees.json` contient une liste d'objets :

```json
[
    {
        "id": 1,
        "nom": "Résistance 220 ohms",
        "categorie": "Électronique",
        "quantite": 50
    }
]
```

Le fichier est créé automatiquement au premier ajout s'il n'existe pas.

## Limites connues

- **Pas de verrou (lock).** La séquence lire → modifier → écrire n'est pas
  protégée. Deux requêtes simultanées peuvent se perdre mutuellement. Suffisant
  pour un usage à une personne ; à remplacer par SQLite si plusieurs utilisateurs
  écrivent en même temps.
- **Mode debug activé.** `app.run(debug=True)` recharge le serveur à chaque
  modification du code et expose un débogueur dans le navigateur. À désactiver
  avant tout déploiement.
- **Pas d'authentification.** Toute personne ayant accès à la machine peut
  modifier le stock.
