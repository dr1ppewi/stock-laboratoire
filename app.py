# =====================================================================
#  GESTION DE STOCK DU LABORATOIRE  -  Projet Flask minimal
#  Fonctions : ajouter, retirer, rechercher des composants
#  Sauvegarde : fichier JSON (donnees.json)
# =====================================================================
import json
import os
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "labo-secret"          # necessaire pour flash()

# Chemin du fichier JSON (a cote de app.py)
FICHIER = os.path.join(os.path.dirname(__file__), "donnees.json")


# ---------------------------------------------------------------------
# 1) MODELE DE DONNEES
#    Un composant est un dictionnaire :
#    {"id": 1, "nom": "Resistance 220 ohms", "categorie": "Electronique",
#     "quantite": 50}
#    Le stock est une LISTE de composants.
# ---------------------------------------------------------------------
def nouveau_composant(id_, nom, categorie, quantite):
    return {
        "id": id_,
        "nom": nom,
        "categorie": categorie,
        "quantite": quantite,
    }


# ---------------------------------------------------------------------
# 2) SAUVEGARDE / CHARGEMENT JSON
# ---------------------------------------------------------------------
def charger_stock():
    """Lit le fichier JSON. Retourne une liste vide s'il n'existe pas."""
    if not os.path.exists(FICHIER):
        return []
    with open(FICHIER, "r", encoding="utf-8") as f:
        return json.load(f)


def sauvegarder_stock(stock):
    """Ecrit la liste complete dans le fichier JSON."""
    with open(FICHIER, "w", encoding="utf-8") as f:
        json.dump(stock, f, indent=4, ensure_ascii=False)


def prochain_id(stock):
    """Donne un nouvel identifiant unique."""
    if not stock:
        return 1
    return max(c["id"] for c in stock) + 1


# ---------------------------------------------------------------------
# 3) RECHERCHE
# ---------------------------------------------------------------------
def rechercher(stock, mot):
    """Retourne les composants dont le nom ou la categorie contient 'mot'."""
    mot = mot.lower().strip()
    if mot == "":
        return stock
    return [c for c in stock
            if mot in c["nom"].lower() or mot in c["categorie"].lower()]


# ---------------------------------------------------------------------
# 4) ROUTES (le MENU de l'application)
# ---------------------------------------------------------------------
@app.route("/")
def accueil():
    """Page principale : liste du stock + recherche (?q=mot)."""
    stock = charger_stock()
    q = request.args.get("q", "")
    resultats = rechercher(stock, q)
    return render_template("index.html", composants=resultats, q=q)


@app.route("/ajouter", methods=["GET", "POST"])
def ajouter():
    """Formulaire d'ajout. Si le composant existe deja, on ajoute la quantite."""
    if request.method == "POST":
        nom = request.form["nom"].strip()
        categorie = request.form["categorie"].strip()
        quantite = int(request.form["quantite"])

        if nom == "" or quantite <= 0:
            flash("Nom obligatoire et quantite positive.", "erreur")
            return redirect(url_for("ajouter"))

        stock = charger_stock()

        # Composant deja present ? -> on augmente la quantite
        for c in stock:
            if c["nom"].lower() == nom.lower():
                c["quantite"] += quantite
                sauvegarder_stock(stock)
                flash(f"Quantite de « {c['nom']} » mise a jour.", "ok")
                return redirect(url_for("accueil"))

        stock.append(nouveau_composant(prochain_id(stock), nom,
                                       categorie, quantite))
        sauvegarder_stock(stock)
        flash(f"« {nom} » ajoute au stock.", "ok")
        return redirect(url_for("accueil"))

    return render_template("ajouter.html")


@app.route("/retirer/<int:id_>", methods=["GET", "POST"])
def retirer(id_):
    """Retire une quantite. Si la quantite tombe a 0, le composant est supprime."""
    stock = charger_stock()
    composant = next((c for c in stock if c["id"] == id_), None)

    if composant is None:
        flash("Composant introuvable.", "erreur")
        return redirect(url_for("accueil"))

    if request.method == "POST":
        quantite = int(request.form["quantite"])

        if quantite <= 0 or quantite > composant["quantite"]:
            flash("Quantite invalide (superieure au stock ?).", "erreur")
            return redirect(url_for("retirer", id_=id_))

        composant["quantite"] -= quantite
        if composant["quantite"] == 0:
            stock.remove(composant)          # plus rien -> on supprime
        sauvegarder_stock(stock)
        flash("Retrait effectue.", "ok")
        return redirect(url_for("accueil"))

    return render_template("retirer.html", c=composant)


@app.route("/modifier/<int:id_>", methods=["GET", "POST"])
def modifier(id_):
    """Modifie les informations d'un composant existant."""
    stock = charger_stock()
    composant = next((c for c in stock if c["id"] == id_), None)

    if composant is None:
        flash("Composant introuvable.", "erreur")
        return redirect(url_for("accueil"))

    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        categorie = request.form.get("categorie", "").strip()

        try:
            quantite = int(request.form.get("quantite", ""))
        except ValueError:
            quantite = 0

        if not nom or not categorie or quantite <= 0:
            flash("Nom et catégorie obligatoires, quantité positive.", "erreur")
            return redirect(url_for("modifier", id_=id_))

        doublon = next(
            (c for c in stock
             if c["id"] != id_ and c["nom"].lower() == nom.lower()),
            None,
        )
        if doublon is not None:
            flash("Un composant portant ce nom existe déjà.", "erreur")
            return redirect(url_for("modifier", id_=id_))

        composant["nom"] = nom
        composant["categorie"] = categorie
        composant["quantite"] = quantite
        sauvegarder_stock(stock)
        flash(f"« {nom} » mis à jour.", "ok")
        return redirect(url_for("accueil"))

    return render_template("modifier.html", c=composant)


# ---------------------------------------------------------------------
# 5) LANCEMENT
# ---------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
