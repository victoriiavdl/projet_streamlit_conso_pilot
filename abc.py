import streamlit as st

# --- Page config ---
st.set_page_config(page_title="Comparateur Énergie", layout="centered")

# --- Style CSS personnalisé ---
st.markdown("""
    <style>
    .stApp { background-color: #0C2340 !important; }
            
    /* Zoom logiciel (Chrome/Edge) */
    html { zoom: 1.15; }  /* 1.10 = +10%, 1.25 = +25%, ajuste comme tu veux */

    /* Élargir la zone de contenu */
    .main .block-container { max-width: 1400px; padding-top: 2rem; }
    
    .title {
        font-size: 35px;
        text-align: center;
        color: white;
        font-weight: bold;
    }
    .highlight {
        color: #FFB800;
    }

    .custom-box {
        background-color: white;
        padding: 40px 0;
        border-radius: 10px;
        text-align: center;
        cursor: pointer;
        transition: 0.3s;
        border: 3px solid transparent;
        font-size: 20px;      
        line-height: 1.2;
    }
    .custom-box:hover {
        border: 3px solid #FFB800;
    }
    .icon {
        font-size: 40px;
        margin-bottom: 10px;
    }
    .compare-button {
        background-color: #FFB800;
        color: white;
        font-weight: bold;
        padding: 15px;
        border: none;
        border-radius: 30px;
        width: 100%;
        font-size: 18px;
    }
    body {
        background-color: #0C2340;
    }
    </style>
""", unsafe_allow_html=True)

# --- Logo & Titre ---
st.image("C:/Users/victo/Downloads/logo_consopilot (1).svg", width=300)
st.markdown('<div class="title">OPTIMISEZ VOS HEURES DE CONSOMMATION<br><span class="highlight">RÉDUISEZ VOS FACTURES D&rsquo;ÉLECTRICITÉ</span></div>', unsafe_allow_html=True)

# --- Progress bar (visuelle) ---
st.markdown("""
    <div style="margin: 30px auto; width: 80%; height: 4px; background-color: #ccc;">
        <div style="width: 20%; height: 100%; background-color: #FFB800;"></div>
    </div>
""", unsafe_allow_html=True)

# --- Sous-titre ---
#st.markdown('<div class="subtitle">Sélectionnez l\'offre souhaitée :</div>', unsafe_allow_html=True)

# --- Choix : 3 colonnes avec icônes et texte ---
col1, col2= st.columns(2)
with col1:
    st.markdown('<div class="custom-box">🌍<br><strong> Comment ça fonctionne en France ? </strong></div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="custom-box">⚡<br><strong>Pourquoi passer au système heures pleines/heures creuses ?</strong></div>', unsafe_allow_html=True)

# --- Bouton principal ---
st.markdown('<br><br><button class="compare-button">SIMULATION PERSONNALISÉE ➜</button>', unsafe_allow_html=True)
