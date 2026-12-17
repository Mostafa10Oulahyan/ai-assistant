import json
from pathlib import Path

import altair as alt
import boto3
import pandas as pd
import streamlit as st

# Dossier data/ (à la racine du projet) : data.json et reviews.json
DOSSIER_DATA = Path(__file__).parent.parent / "data"

# Couleurs du graphique des avis
COULEURS = {"Positif": "#2e9e5b", "Négatif": "#d64545"}

# Client SageMaker. Sur l'EC2, boto3 utilise le rôle IAM de l'instance (aucune clé à écrire).
runtime = boto3.client("sagemaker-runtime", region_name="eu-west-3")


def charger(nom_fichier):
    """Lit un fichier JSON du dossier data/."""
    with open(DOSSIER_DATA / nom_fichier, "r", encoding="utf-8") as f:
        return json.load(f)


def analyser_avis(texte):
    """Envoie un avis au modèle SageMaker et renvoie 'Positif' ou 'Négatif'."""
    reponse = runtime.invoke_endpoint(
        EndpointName="hotel-sentiment",
        ContentType="application/json",
        # top_k=None : le modèle renvoie le score de chaque sentiment (positif, neutre, négatif)
        Body=json.dumps({"inputs": texte, "parameters": {"top_k": None}}),
    )
    resultat = json.loads(reponse["Body"].read())
    if isinstance(resultat[0], list):  # selon la version, la réponse peut être dans une liste de plus
        resultat = resultat[0]
    scores = {r["label"].lower(): r["score"] for r in resultat}

    # Pas de "neutre" : on compare simplement le score positif et le score négatif
    return "Positif" if scores.get("positive", 0) >= scores.get("negative", 0) else "Négatif"


st.title("📊 Espace manager")
st.write("Bonjour ! Bienvenue dans votre espace de gestion de l'hôtel Ocean View.")

onglet_hotel, onglet_avis = st.tabs(["🏨 Vue d'ensemble", "💬 Analyse des avis"])

# ---------------------------------------------------------------------------
# Onglet 1 : vue d'ensemble de l'hôtel (données de data.json)
# ---------------------------------------------------------------------------
with onglet_hotel:
    donnees_hotel = charger("data.json")
    hotel = donnees_hotel["hotel"]
    chambres = pd.DataFrame(donnees_hotel["rooms"])
    st.caption(f"{hotel['name']} - {hotel['city']}, {hotel['country']}")

    # Quelques chiffres clés
    total_dispo = int(chambres["available_rooms"].sum())
    capacite = int((chambres["available_rooms"] * chambres["max_guests"]).sum())
    prix_moyen = (chambres["price_per_night_dh"] * chambres["available_rooms"]).sum() / total_dispo

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Catégories de chambres", len(chambres))
    col2.metric("Chambres disponibles", total_dispo)
    col3.metric("Capacité d'accueil", f"{capacite} pers.")
    col4.metric("Prix moyen par nuit", f"{prix_moyen:.0f} DH")

    # Graphique : chambres disponibles par catégorie
    st.subheader("Chambres disponibles par catégorie")
    graphique = chambres.rename(columns={"name": "Catégorie", "available_rooms": "Chambres disponibles"})
    st.altair_chart(
        alt.Chart(graphique).mark_bar(color="#ff7900").encode(
            y=alt.Y("Catégorie:N", sort="-x", axis=alt.Axis(title=None, labelLimit=300)),  # noms complets, horizontaux
            x=alt.X("Chambres disponibles:Q", axis=alt.Axis(tickMinStep=1)),
        )
    )

    # Tableau détaillé
    st.subheader("Détail des catégories")
    tableau = chambres[["name", "room_type", "price_per_night_dh", "available_rooms", "max_guests", "area_m2", "view"]]
    tableau = tableau.rename(columns={
        "name": "Catégorie",
        "room_type": "Type",
        "price_per_night_dh": "Prix / nuit (DH)",
        "available_rooms": "Disponibles",
        "max_guests": "Personnes max",
        "area_m2": "Surface (m²)",
        "view": "Vue",
    })
    st.dataframe(tableau, hide_index=True)

# ---------------------------------------------------------------------------
# Onglet 2 : analyse des avis clients avec SageMaker
# ---------------------------------------------------------------------------
with onglet_avis:
    avis = charger("reviews.json")["reviews"]
    st.subheader("Analyse des avis clients")
    st.caption(f"{len(avis)} avis chargés (fichier reviews.json)")

    # 1) Envoyer chaque avis au modèle SageMaker
    if st.button("Analyser les avis"):
        sentiments = []
        barre = st.progress(0)

        try:
            for i, a in enumerate(avis):
                sentiments.append(analyser_avis(a["text"]))
                barre.progress((i + 1) / len(avis))
        except Exception as e:
            print(f"Erreur SageMaker : {e}")  # visible dans les logs
            st.error("Le service d'analyse (SageMaker) est indisponible.")
            st.stop()
        barre.empty()

        # 2) Calculer les pourcentages (on les garde en mémoire pour ne pas rappeler SageMaker)
        pourcentages = pd.Series(sentiments).value_counts(normalize=True) * 100
        pourcentages = pourcentages.reindex(list(COULEURS)).fillna(0).round(1)
        resultat = pourcentages.rename("Pourcentage").rename_axis("Sentiment").reset_index()
        resultat["Etiquette"] = resultat["Pourcentage"].astype(str) + " %"
        st.session_state["resultat_avis"] = resultat

    # 3) Afficher le graphique en barres
    if "resultat_avis" in st.session_state:
        resultat = st.session_state["resultat_avis"]
        st.subheader("Répartition des avis (%)")

        base = alt.Chart(resultat).encode(
            x=alt.X("Sentiment:N", sort=list(COULEURS), axis=alt.Axis(labelAngle=0, title=None)),  # titres horizontaux
            y=alt.Y("Pourcentage:Q", scale=alt.Scale(domain=[0, 100]), title="Pourcentage (%)"),    # axe de 0 à 100
        )
        barres = base.mark_bar().encode(
            color=alt.Color("Sentiment:N", scale=alt.Scale(domain=list(COULEURS), range=list(COULEURS.values())), legend=None)
        )
        valeurs = base.mark_text(dy=-10, fontSize=16).encode(text="Etiquette:N")  # la valeur au-dessus de chaque barre
        st.altair_chart(barres + valeurs)
