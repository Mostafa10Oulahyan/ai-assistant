# 🏨 Hotel AI Assistant

Assistant IA de réservation pour un hôtel, présenté comme un **vrai site d'hôtel** : page d'accueil, chambres avec photos, et un chat intégré qui aide les clients à trouver la chambre idéale (budget, nombre de personnes, vue).

Le projet illustre comment un hôtel peut mettre un assistant IA à disposition de ses clients sur son site web. Les données de démonstration sont celles d'un hôtel fictif, l'**Ocean View Resort** à Agadir (Maroc).

![Aperçu de l'application](docs/screenshot.jpg)

## ✨ Fonctionnalités

- **Page d'hôtel moderne** : chambres, photos et chat intégré.
- **Assistant en français** qui recherche les chambres par budget, nombre de personnes et vue.
- **Suggestions cliquables** pour démarrer la conversation en un clic.
- **Réponses fiables** : l'assistant s'appuie uniquement sur les données de l'hôtel.

## 🗂️ Structure du projet

| Fichier | Rôle |
|---|---|
| `app.py` | Interface Streamlit (page d'hôtel, chambres, chat) |
| `agent.py` | Agent : prompt, appel du modèle Gemini, boucle d'outils |
| `tools.py` | Outil `search_rooms` et sa définition pour le modèle |
| `data.json` | Données de l'hôtel et des chambres |
| `Dockerfile` | Image Docker de l'application |
| `requirements.txt` | Dépendances Python |
| `notebook.ipynb` | Notebook d'expérimentation |

## 🚀 Lancer en local

Prérequis : Python 3.10+ et une clé API [Google Gemini](https://ai.google.dev/gemini-api/docs/api-key).

```bash
# 1. Créer l'environnement et installer les dépendances
python -m venv venv
venv\Scripts\activate        # Windows  (Linux/macOS : source venv/bin/activate)
pip install -r requirements.txt

# 2. Configurer la clé API : créer un fichier .env à la racine
echo GEMINI_API_KEY=votre_cle_ici > .env

# 3. Lancer l'application
streamlit run app.py
```

L'application est disponible sur http://localhost:8501.

> Après une modification de `agent.py` ou `tools.py`, **redémarrez Streamlit** (`Ctrl+C` puis relancer) : les modules déjà importés restent en mémoire.

### Variables d'environnement

| Variable | Obligatoire | Description |
|---|---|---|
| `GEMINI_API_KEY` | oui | Clé API Google Gemini |
| `GEMINI_MODEL` | non | Modèle utilisé (défaut : `gemini-2.5-flash`) |

## 📝 Remarque

Les données de l'hôtel (`data.json`) sont **fictives** et servent uniquement à la démonstration.
