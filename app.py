import streamlit as st

# Configuration de la page (une seule fois, pour toute l'application)
st.set_page_config(
    page_title="Ocean View Resort - Agadir",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Style du sidebar : fond orange + boutons rectangulaires aux coins arrondis
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] { background-color: #c35817; }
    [data-testid="stSidebar"] * { color: #111111; }

    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] { display: none; }

    [data-testid="stSidebar"] {
        transform: none !important;
        margin-left: 0 !important;
        width: 300px !important;
        min-width: 300px !important;
        visibility: visible !important;
    }

    /* Boutons de profil : rectangles pleine largeur aux coins arrondis */
    .st-key-profils { align-items: stretch; }
    .st-key-profils [data-testid="stElementContainer"],
    .st-key-profils [data-testid="stButton"],
    .st-key-profils button { width: 100%; }
    .st-key-profils button {
        border: none;
        border-radius: 14px;      /* plus petit = coins plus pointus, plus grand = plus arrondis */
        padding: .8rem 1rem;
        background: #ffffff;
    }
    /* Profil sélectionné : fond noir, texte blanc */
    .st-key-profils button[kind="primary"] { background: #111111; }
    .st-key-profils button[kind="primary"] * { color: #ffffff; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Profil choisi (Client par défaut)
if "profil" not in st.session_state:
    st.session_state.profil = "Client"

# Sidebar : choix du profil
with st.sidebar:
    st.title("🌊 Ocean View")
    st.write("**Choisissez votre profil**")

    with st.container(key="profils"):
        for nom, icone in [("Client", "🧳"), ("Manager", "📊")]:
            selectionne = st.session_state.profil == nom
            if st.button(f"{icone} {nom}", key=f"profil_{nom}", type="primary" if selectionne else "secondary"):
                st.session_state.profil = nom
                st.rerun()

# Affiche la page du profil choisi (les pages sont dans le dossier vues/)
if st.session_state.profil == "Client":
    page = st.Page("vues/client.py")
else:
    page = st.Page("vues/manager.py")

st.navigation([page], position="hidden").run()
