import json
from html import escape
from pathlib import Path

import streamlit as st
from agent import run_agent

# (la configuration de la page est maintenant dans app.py)

DATA_PATH = Path(__file__).parent.parent / "data/data.json"  # le fichier est maintenant dans vues/

SUGGESTIONS = [
    "🌊 Chambres avec vue sur la mer",
    "👨‍👩‍👧 Séjour en famille (4 personnes)",
    "💰 Quelle chambre pour moins de 1 100 DH ?",
    "🍽️ Quelles formules de pension ?",
]


# Photos libres de droits (Unsplash). Si une image ne charge pas, le dégradé de couleur reste affiché.
def photo(photo_id: str, width: int) -> str:
    return f"https://images.unsplash.com/photo-{photo_id}?auto=format&fit=crop&w={width}&q=70"


HERO_PHOTO = "1551882547-ff40c63fe5fa"  # hôtel blanc, palmiers et piscine
ROOM_PHOTOS = {
    1: "1631049307264-da0ec9d70304",  # Chambre Standard
    2: "1618773928121-c32242e63f39",  # Chambre Supérieure
    3: "1582719478250-c89cae4dc85b",  # Chambre Deluxe Vue Mer
    4: "1590490360182-c33d57733427",  # Suite Junior (salon séparé)
    5: "1595576508898-0ad5c879a061",  # Chambre Familiale
    6: "1596394516093-501ba68a0ba6",  # Suite Premium Vue Mer (terrasse)
}
HOTEL_GALLERY = [
    ("1564501049412-61c2a3083791", "Façade et piscine"),
    ("1584132967334-10e028bd69f7", "Terrasse et piscine face à la mer"),
    ("1571896349842-33c89424de2d", "La piscine au crépuscule"),
]


@st.cache_data
def _load_hotel(file_version: float):
    """Charge les infos de l'hôtel pour l'affichage (le chat, lui, passe par l'outil).
    `file_version` (date de modification) sert de clé de cache : si data.json change,
    les données sont relues automatiquement."""
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Erreur de lecture de data.json : {e}")
        return {"hotel": {"name": "Ocean View Resort", "city": "Agadir"}, "rooms": []}


def load_hotel():
    try:
        version = DATA_PATH.stat().st_mtime
    except OSError:
        version = 0.0
    return _load_hotel(version)


data = load_hotel()
hotel = data["hotel"]
rooms = data["rooms"]
min_price = min((r["price_per_night_dh"] for r in rooms), default=None)

# ---------------------------------------------------------------------------
# Style (CSS) : donne l'allure d'un site web d'hôtel
# ---------------------------------------------------------------------------
CSS = """
<style>
:root {
    --navy: #0b2545;
    --ocean: #13808f;
    --sky: #dff1f3;
    --sand: #faf5ec;
    --gold: #c9a24b;
    --text: #1d2b3a;
    --muted: #6b7a89;
}

/* On masque l'habillage Streamlit pour ne garder que "le site" */
#MainMenu, footer, [data-testid="stToolbar"],
[data-testid="stDecoration"] { display: none !important; }
/* l'en-tête reste là (transparent) pour pouvoir rouvrir le sidebar */
[data-testid="stHeader"] { background: transparent !important; }

[data-testid="stAppViewContainer"] { background: var(--sand); }
.block-container {
    max-width: 1100px;
    padding: 1.2rem 1.5rem 3rem 1.5rem !important;
}
html { scroll-behavior: smooth; }
h1, h2, h3 { font-family: Georgia, "Times New Roman", serif; }

/* Barre de navigation */
.nav {
    display: flex; align-items: center; justify-content: space-between;
    padding: .4rem .2rem 1rem .2rem;
}
.nav .logo { font-family: Georgia, serif; font-size: 1.35rem; color: var(--navy); font-weight: 700; }
.nav .logo span { color: var(--ocean); }
.nav .links a {
    color: var(--text); text-decoration: none; margin-left: 1.6rem;
    font-size: .95rem; font-weight: 500;
}
.nav .links a:hover { color: var(--ocean); }
.nav .links a.cta {
    background: var(--navy); color: #fff; padding: .5rem 1.1rem; border-radius: 999px;
}
.nav .links a.cta:hover { background: var(--ocean); color: #fff; }

/* Bandeau d'accueil */
.hero {
    position: relative; overflow: hidden; border-radius: 22px;
    padding: 4.5rem 3rem 6rem 3rem; color: #fff;
    background-color: #0b2545; background-size: cover; background-position: center;
}
.hero::after {
    content: ""; position: absolute; left: 0; right: 0; bottom: -1px; height: 70px;
    background: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1200 70' preserveAspectRatio='none'><path fill='%23faf5ec' d='M0,40 C200,80 400,0 600,30 C800,60 1000,10 1200,40 L1200,70 L0,70 Z'/></svg>") no-repeat bottom / 100% 100%;
}
.hero .tag {
    display: inline-block; background: rgba(255,255,255,.16); padding: .35rem .9rem;
    border-radius: 999px; font-size: .85rem; letter-spacing: .04em; margin-bottom: 1.1rem;
}
.hero h1 { color: #fff; font-size: 3.1rem; line-height: 1.1; margin: 0 0 .8rem 0; padding: 0; }
.hero p { font-size: 1.15rem; max-width: 560px; opacity: .92; margin: 0 0 1.8rem 0; }
.hero .btn {
    display: inline-block; background: var(--gold); color: #1b1405 !important;
    padding: .8rem 1.6rem; border-radius: 999px; font-weight: 700;
    text-decoration: none; margin-right: .8rem;
}
.hero .btn.ghost { background: transparent; color: #fff !important; border: 1.5px solid rgba(255,255,255,.7); }

/* Sections */
.section-title { text-align: center; margin: 2.6rem 0 .3rem 0; }
.section-title h2 { color: var(--navy); font-size: 2rem; margin: 0; padding: 0; }
.section-sub { text-align: center; color: var(--muted); margin-bottom: 1.6rem; }

/* Cartes des chambres */
.rooms { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1.2rem; }
.room {
    background: #fff; border-radius: 18px; overflow: hidden;
    box-shadow: 0 6px 22px rgba(11,37,69,.08); display: flex; flex-direction: column;
}
.room .cover { height: 190px; position: relative; overflow: hidden; }
.room .cover img { width: 100%; height: 100%; object-fit: cover; display: block; }
.room .cover.sea { background: linear-gradient(135deg, #0b3a6b, #1b8fb5); }
.room .cover.pool { background: linear-gradient(135deg, #12909a, #7fd6d0); }
.gallery { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1rem; }
.gallery figure { margin: 0; position: relative; border-radius: 18px; overflow: hidden; height: 230px;
    background: linear-gradient(135deg, #0b3a6b, #1b8fb5); }
.gallery img { width: 100%; height: 100%; object-fit: cover; display: block; }
.gallery figcaption {
    position: absolute; left: 0; right: 0; bottom: 0; padding: 1.6rem 1rem .7rem 1rem;
    color: #fff; font-size: .9rem; background: linear-gradient(transparent, rgba(0,0,0,.6));
}
.room .cover.garden { background: linear-gradient(135deg, #2f7d5b, #9ad0a3); }
.room .body { padding: 1.1rem 1.2rem 1.2rem 1.2rem; flex: 1; display: flex; flex-direction: column; }
.room h3 { margin: 0 0 .15rem 0; padding: 0; font-size: 1.2rem; color: var(--navy); }
.room .view { color: var(--ocean); font-size: .9rem; margin-bottom: .6rem; }
.room .meta { color: var(--muted); font-size: .88rem; margin-bottom: .7rem; }
.room .pills { display: flex; flex-wrap: wrap; gap: .35rem; margin-bottom: 1rem; }
.room .pills span {
    background: var(--sky); color: var(--navy); font-size: .76rem;
    padding: .2rem .6rem; border-radius: 999px;
}
.room .foot { margin-top: auto; display: flex; justify-content: space-between; align-items: baseline; }
.room .price { font-size: 1.45rem; font-weight: 700; color: var(--navy); }
.room .price small { font-size: .8rem; color: var(--muted); font-weight: 400; }
.room .stock { font-size: .8rem; color: #b25b00; }

/* Zone de l'assistant */
.st-key-chatbox {
    background: #fff; border-radius: 22px; padding: 1.2rem 1.4rem 1rem 1.4rem;
    box-shadow: 0 10px 34px rgba(11,37,69,.12); border: 1px solid #e8eef2;
    max-width: 820px; margin: 0 auto;
}
.chat-head { display: flex; align-items: center; gap: .8rem; padding-bottom: .8rem;
    border-bottom: 1px solid #eef1f4; margin-bottom: .6rem; }
.chat-head .avatar {
    width: 46px; height: 46px; border-radius: 50%; display: flex; align-items: center;
    justify-content: center; font-size: 1.4rem;
    background: linear-gradient(135deg, var(--ocean), var(--navy));
}
.chat-head .name { font-weight: 700; color: var(--navy); line-height: 1.2; }
.chat-head .status { font-size: .82rem; color: var(--muted); }
.chat-head .dot {
    display: inline-block; width: 8px; height: 8px; border-radius: 50%;
    background: #2bb673; margin-right: .35rem;
}

/* Zone de conversation lisible avec une hauteur bornée */
.st-key-chat-history {
    border: 1px solid #edf1f4;
    border-radius: 14px;
    background: #fbfdfe;
    padding: .35rem .7rem;
    margin: .35rem 0 .8rem 0;
}
.st-key-chat-history [data-testid="stChatMessage"] {
    background: transparent;
    color: #1d2b3a;
}
.st-key-chat-history [data-testid="stChatMessage"] p,
.st-key-chat-history [data-testid="stChatMessage"] li,
.st-key-chat-history [data-testid="stChatMessage"] td,
.st-key-chat-history [data-testid="stChatMessage"] th {
    color: #1d2b3a;
}
.st-key-chat-history [data-testid="stChatMessage"] strong {
    color: #0b2545;
}

/* Suggestions cliquables */
.st-key-suggestions button {
    border-radius: 999px; border: 1px solid #cfe3e7; background: var(--sky);
    color: var(--navy); font-size: .88rem; padding: .35rem .9rem; width: 100%;
}
.st-key-suggestions button:hover { border-color: var(--ocean); color: var(--ocean); background: #fff; }

/* Champ de saisie ancré dans la carte */
.st-key-chatbox [data-testid="stChatInput"] textarea,
.st-key-chatbox [data-testid="stChatInput"] input {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff;
    caret-color: #ffffff;
    background: #20252b;
}
.st-key-chatbox [data-testid="stChatInput"] textarea::placeholder,
.st-key-chatbox [data-testid="stChatInput"] input::placeholder {
    color: #cbd5e1 !important;
    -webkit-text-fill-color: #cbd5e1;
    opacity: 1;
}

/* Les tableaux renvoyés par l'assistant restent lisibles dans le chat */
.st-key-chatbox table { display: block; overflow-x: auto; font-size: .82rem; }

.footer-note { text-align: center; color: var(--muted); font-size: .82rem; margin-top: 2.4rem; }

@media (max-width: 700px) {
    .hero { padding: 2.5rem 1.4rem 5rem 1.4rem; }
    .hero h1 { font-size: 2.2rem; }
    .nav .links a:not(.cta) { display: none; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Navigation + bandeau d'accueil
# ---------------------------------------------------------------------------
hero_url = photo(HERO_PHOTO, 1600)
price_txt = f"À partir de {min_price:,} DH / nuit".replace(",", " ") if min_price else ""

st.markdown(
    f"""
<div class="nav">
<div class="logo">🌊 Ocean <span>View</span> Resort</div>
<div class="links">
<a href="#chambres">Nos chambres</a>
<a href="#assistant" class="cta">Parler à l'assistant</a>
</div>
</div>
<div class="hero" style="background-image: linear-gradient(135deg, rgba(11,37,69,.82) 0%, rgba(19,99,122,.55) 60%, rgba(26,163,168,.35) 100%), url('{hero_url}'), linear-gradient(135deg, #0b2545, #1aa3a8);">
<div class="tag">📍 {escape(hotel.get("city", ""))}, {escape(hotel.get("country", "Maroc"))} · {escape(price_txt)}</div>
<h1>Votre séjour face à l'océan commence ici</h1>
<p>Chambres, suites et formules adaptées à chaque voyage.
Notre assistant répond à vos questions et vous aide à choisir la chambre idéale.</p>
<a class="btn" href="#assistant">Trouver ma chambre</a>
<a class="btn ghost" href="#chambres">Voir les chambres</a>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Chambres
# ---------------------------------------------------------------------------
def cover_class(view: str) -> str:
    v = view.lower()
    if "mer" in v:
        return "sea"
    if "piscine" in v:
        return "pool"
    return "garden"


def room_card(r: dict) -> str:
    pills = "".join(f"<span>{escape(a)}</span>" for a in r["amenities"][:4])
    n = r["available_rooms"]
    stock = f"Plus que {n} disponible{'s' if n > 1 else ''}" if n <= 2 else ""
    guests = r["max_guests"]
    photo_id = ROOM_PHOTOS.get(r["id"])
    cover_img = (
        f'<img src="{photo(photo_id, 700)}" alt="{escape(r["name"])}" loading="lazy">' if photo_id else ""
    )
    price = f'{r["price_per_night_dh"]:,}'.replace(",", " ")
    return (
        '<div class="room">'
        f'<div class="cover {cover_class(r["view"])}">{cover_img}</div>'
        '<div class="body">'
        f'<h3>{escape(r["name"])}</h3>'
        f'<div class="view">{escape(r["view"])}</div>'
        f'<div class="meta">{r["area_m2"]} m² · jusqu\'à {guests} personne{"s" if guests > 1 else ""} · {escape(r["bed_type"])}</div>'
        f'<div class="pills">{pills}</div>'
        '<div class="foot">'
        f'<div class="price">{price} DH <small>/ nuit</small></div>'
        f'<div class="stock">{stock}</div>'
        "</div></div></div>"
    )


if rooms:
    cards = "".join(room_card(r) for r in rooms)
    st.markdown(
        '<div id="chambres" class="section-title"><h2>Nos chambres</h2></div>'
        '<div class="section-sub">Du confort essentiel à la suite premium face à l\'océan</div>'
        f'<div class="rooms">{cards}</div>',
        unsafe_allow_html=True,
    )

gallery = "".join(
    f'<figure><img src="{photo(pid, 700)}" alt="{escape(cap)}" loading="lazy"><figcaption>{escape(cap)}</figcaption></figure>'
    for pid, cap in HOTEL_GALLERY
)
st.markdown(
    '<div class="section-title"><h2>Découvrez l\'hôtel</h2></div>'
    '<div class="section-sub">Piscine, terrasses et espaces de détente au bord de l\'Atlantique</div>'
    f'<div class="gallery">{gallery}</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Assistant IA
# ---------------------------------------------------------------------------
st.markdown(
    '<div id="assistant" class="section-title"><h2>Une question ? Demandez à notre assistant</h2></div>'
    '<div class="section-sub">Budget, nombre de personnes, vue, formule de pension : il vous répond tout de suite.</div>',
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

_, center, _ = st.columns([1, 8, 1])

with center:
    with st.container(key="chatbox"):
        st.markdown(
            '<div class="chat-head"><div class="avatar">🤖</div>'
            '<div><div class="name">Assistant Ocean View</div>'
            '<div class="status"><span class="dot"></span>En ligne · Assistant IA</div></div></div>',
            unsafe_allow_html=True,
        )

        # Suggestions (clic = question envoyée)
        clicked = None
        with st.container(key="suggestions"):
            cols = st.columns(2)
            for i, s in enumerate(SUGGESTIONS):
                if cols[i % 2].button(s, key=f"sugg_{i}"):
                    clicked = s.split(" ", 1)[1]  # on retire l'emoji

        # Historique de conversation dans une zone bornée et lisible
        with st.container(key="chat-history", height=430, border=False):
            with st.chat_message("assistant"):
                st.markdown(
                    "Bonjour et bienvenue à l'**Ocean View Resort** ! 👋  \n"
                    "Dites-moi ce que vous cherchez (budget, nombre de personnes, vue…) "
                    "ou cliquez sur une suggestion ci-dessus."
                )

            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])

            # Emplacement des nouveaux messages
            new_messages = st.container()

        typed = st.chat_input("Écrivez votre message…")

question = clicked or typed

if question:
    history = list(st.session_state.messages)

    st.session_state.messages.append({"role": "user", "content": question})

    with new_messages:
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Je recherche les informations..."):
                try:
                    response = run_agent(question, history=history)
                    st.markdown(response)
                except Exception as e:
                    response = "Une erreur est survenue lors du traitement de votre demande."
                    st.error(response)
                    print(f"Erreur : {e}")

    st.session_state.messages.append({"role": "assistant", "content": response})

st.markdown(
    '<div class="footer-note">Ocean View Resort · Site de démonstration · '
    "Photos illustratives : Unsplash · L'assistant IA s'appuie uniquement sur les informations de l'hôtel.</div>",
    unsafe_allow_html=True,
)
