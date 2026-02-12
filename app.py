import streamlit as st
import pandas as pd
import io

# -----------------------------------------------------------------------------
# 1. SETUP
# -----------------------------------------------------------------------------
st.set_page_config(page_title="SEO Implementatie Tool", layout="wide", page_icon="🚀")

# Styling voor een iets frissere look
st.markdown("""
    <style>
    .block-container {padding-top: 2rem;}
    div[data-testid="stMetricValue"] {font-size: 1.2rem;}
    </style>
    """, unsafe_allow_html=True)

st.title("🚀 SEO Implementatie Tool")
st.markdown("Verwerk stap-voor-stap de content adviezen uit de analyse.")

# -----------------------------------------------------------------------------
# 2. BESTAND LADEN
# -----------------------------------------------------------------------------
uploaded_file = st.file_uploader("📂 Sleep je CSV bestand hierheen", type=['csv'])

if uploaded_file is not None:
    try:
        # We proberen te detecteren of het bestand puntkomma of komma gebruikt
        df = pd.read_csv(uploaded_file, sep=None, engine='python')
        
        # Kolomnamen opschonen (spaties weghalen aan begin/eind)
        df.columns = df.columns.str.strip()
        
        if 'Pagina URL' not in df.columns:
            st.error("❌ Ik mis de kolom 'Pagina URL'. Check je export instellingen.")
            st.stop()
            
    except Exception as e:
        st.error(f"Fout bij lezen bestand: {e}")
        st.stop()
else:
    st.info("👆 Begin met het uploaden van je sheet.")
    st.stop()

# -----------------------------------------------------------------------------
# 3. SELECTIE WORKFLOW
# -----------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Navigatie")
    
    # URL Kiezen
    urls = df['Pagina URL'].dropna().unique()
    selected_url = st.selectbox("Kies URL:", urls)
    
    # Data ophalen voor deze URL
    row = df[df['Pagina URL'] == selected_url].iloc[0]
    
    st.divider()
    
    # Onderdeel Kiezen
    onderdeel = st.radio(
        "Kies onderdeel:",
        ["Meta's", "Koppen", "Hero & Body", "FAQ"],
        captions=["Titel & Omschrijving", "H1, H2, H3 structuur", "Content blokken", "Vraag & Antwoord"]
    )
    
    st.divider()
    st.success(f"Geselecteerd:\n{selected_url}")

# -----------------------------------------------------------------------------
# 4. WEERGAVE FUNCTIES
# -----------------------------------------------------------------------------
def clean_text(text):
    if pd.isna(text) or str(text).strip() == "":
        return None
    return str(text)

def render_comparison(label, old_val, new_val, is_code=False):
    """Toont een mooi blok met oud vs nieuw"""
    c1, c2 = st.columns([1, 1])
    
    old_clean = clean_text(old_val)
    new_clean = clean_text(new_val)
    
    with c1:
        st.markdown(f"**🔴 Huidige {label}**")
        if old_clean:
            st.warning(old_clean)
        else:
            st.caption("Geen data")
            
    with c2:
        st.markdown(f"**🟢 Nieuw Advies {label}**")
        if new_clean:
            if is_code:
                st.code(new_clean, language="text") # Code blok voor makkelijk kopiëren
            else:
                st.info(new_clean)
        else:
            st.error("⚠️ Geen advies ingevuld")

# -----------------------------------------------------------------------------
# 5. HOOFD SCHERM
# -----------------------------------------------------------------------------

st.header(f"Aan de slag met: {onderdeel}")

# --- META'S ---
if onderdeel == "Meta's":
    st.subheader("Meta Titel")
    # Check lengte
    nieuwe_titel = clean_text(row.get('Nieuwe meta titel'))
    lengte = len(nieuwe_titel) if nieuwe_titel else 0
    if lengte > 60:
        st.caption(f"⚠️ Let op: Nieuwe titel is {lengte} tekens (ideaal is < 60).")
    
    render_comparison("Meta Titel", row.get('Meta-titel'), row.get('Nieuwe meta titel'), is_code=True)
    
    st.divider()
    
    st.subheader("Meta Omschrijving")
    render_comparison("Omschrijving", row.get('Meta-omschrijving'), row.get('Nieuwe meta omschrijving'), is_code=True)


# --- HERO & BODY ---
elif onderdeel == "Hero & Body":
    st.subheader("Hero Sectie")
    render_comparison("Hero Tekst", None, row.get('Hero'), is_code=True)
    
    st.divider()
    
    st.subheader("Body Content Advies")
    render_comparison("Body", row.get('Body'), row.get('Nieuwe Body'), is_code=False)


# --- KOPPEN ---
elif onderdeel == "Koppen":
    # Data verzamelen
    items = []
    
    # H1
    for i in range(1, 3):
        if f"Nieuwe H1.{i}" in df.columns:
            nw = row.get(f"Nieuwe H1.{i}")
            if pd.notna(nw):
                items.append({"tag": "H1", "id": i, "oud": row.get(f"Oude H1.{i}"), "nieuw": nw})
                
    # H2 (tot 15 gechecked op basis van je lijst)
    for i in range(1, 16):
        if f"Nieuwe H2.{i}" in df.columns:
            nw = row.get(f"Nieuwe H2.{i}")
            if pd.notna(nw):
                items.append({"tag": "H2", "id": i, "oud": row.get(f"Oude H2.{i}"), "nieuw": nw})

    # H3 (tot 20)
    for i in range(1, 21):
        if f"Nieuwe H3.{i}" in df.columns:
            nw = row.get(f"Nieuwe H3.{i}")
            if pd.notna(nw):
                items.append({"tag": "H3", "id": i, "oud": row.get(f"Oude H3.{i}"), "nieuw": nw})

    if not items:
        st.info("Geen adviezen voor koppen gevonden bij deze URL.")
    else:
        # Session state voor navigatie
        if 'kop_idx' not in st.session_state:
            st.session_state.kop_idx = 0
            
        # Zorg dat index binnen bereik blijft (voor als je wisselt van URL)
        if st.session_state.kop_idx >= len(items):
            st.session_state.kop_idx = 0

        # Navigatie balk
        col_prev, col_stat, col_next = st.columns([1, 2, 1])
        
        with col_prev:
            if st.button("⬅️ Vorige", use_container_width=True):
                st.session_state.kop_idx = max(0, st.session_state.kop_idx - 1)
        
        with col_next:
            if st.button("Volgende ➡️", use_container_width=True):
                st.session_state.kop_idx = min(len(items) - 1, st.session_state.kop_idx + 1)
        
        # Huidige item
        curr = items[st.session_state.kop_idx]
        
        with col_stat:
            st.markdown(f"<div style='text-align:center'><b>{curr['tag']}</b> - Advies {st.session_state.kop_idx + 1} van {len(items)}</div>", unsafe_allow_html=True)
            st.progress((st.session_state.kop_idx + 1) / len(items))

        st.markdown("---")
        render_comparison(f"{curr['tag']} (nr {curr['id']})", curr['oud'], curr['nieuw'], is_code=True)


# --- FAQ ---
elif onderdeel == "FAQ":
    faqs = []
    for i in range(1, 6):
        v = row.get(f"FAQ vraag {i}")
        a = row.get(f"FAQ antwoord {i}")
        if pd.notna(v) or pd.notna(a):
            faqs.append({"vraag": v, "antwoord": a, "id": i})
            
    if not faqs:
        st.warning("Geen FAQ data gevonden.")
    else:
        for f in faqs:
            with st.expander(f"FAQ {f['id']}: {str(f['vraag'])[:50]}...", expanded=True):
                st.markdown("**Vraag:**")
                st.code(f['vraag'], language="text")
                st.markdown("**Antwoord:**")
                st.code(f['antwoord'], language="text")