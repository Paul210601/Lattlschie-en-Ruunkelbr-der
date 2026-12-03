import streamlit as st

# =========================================================
# 🔑 DEIN ADMIN-PASSWORT:
# =========================================================
ADMIN_PIN = "1632"
# =========================================================

st.set_page_config(
    page_title="Runkelbrüder Lattlschießen 2026",
    layout="wide",
    page_icon="🥌"
)

# Custom CSS für Vereinsfarben Rot/Weiß & Mobile-Optimierung
st.markdown("""
    <style>
    .main { background-color: #fcfcfc; }
    .stButton>button { background-color: #b71c1c; color: white; border-radius: 8px; font-weight: bold; width: 100%; }
    .stButton>button:hover { background-color: #d32f2f; color: white; }
    .match-card { background: white; padding: 15px; border-radius: 10px; border-left: 5px solid #b71c1c; box-shadow: 0 2px 5px rgba(0,0,0,0.05); margin-bottom: 15px; }
    .status-badge-live { background-color: #ffebee; color: #c62828; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-badge-wartend { background-color: #fff8e1; color: #f57f17; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-badge-beendet { background-color: #e8f5e9; color: #2e7d32; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# Initialisierung des Speicherzustands
if "teams" not in st.session_state:
    st.session_state.teams = [f"Team {i+1}" for i in range(24)]
if "captains" not in st.session_state:
    st.session_state.captains = [f"Captain {i+1}" for i in range(24)]
if "announcement" not in st.session_state:
    st.session_state.announcement = "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!"
if "rules" not in st.session_state:
    st.session_state.rules = "1. Best-of-3 pro Duell in den Runden 1 bis 3.\n2. 4 Würfe pro Durchgang (1-12 Punkte auf dem Lattl).\n3. Runde 1: 12 Duelle -> Sieger steigen in Runde 2 auf.\n4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.\n5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.\n6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.\n7. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl)."

if "scores_r1" not in st.session_state:
    st.session_state.scores_r1 = {
        i: {"w1": [0, 0, 0, 0], "w2": [0, 0, 0, 0], "status": "Offen"}
        for i in range(12)
    }

# Kopfbereich & Titel
st.title("🥌 Runkelbrüder Wessum - Lattlschießen 2026")
st.subheader("Live-Scoreboard & Turnierplan")

# Navigation
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

# 1. Zuschauermodus (Live Scoreboard)
if menu == "🏆 Live Scoreboard & Spiele":
    st.info(f"📢 **Spontaner Hinweis:** {st.session_state.announcement}")
    
    st.write("### 🔴 Runde 1 (12 Duelle)")
    for i in range(12):
        match = st.session_state.scores_r1[i]
        t1, t2 = st.session_state.teams[i*2], st.session_state.teams[i*2+1]
        c1, c2 = st.session_state.captains[i*2], st.session_state.captains[i*2+1]
        
        status = match["status"]
        if status == "Live":
            status_html = '<span class="status-badge-live">🔴 LIVE</span>'
        elif status == "Wartend":
            status_html = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG (NÄCHSTES SPIEL)</span>'
        elif status == "Beendet":
            status_html = '<span class="status-badge-beendet">✅ BEENDET</span>'
        else:
            status_html = '<span>⚪ Offen</span>'
            
        sum1, sum2 = sum(match["w1"]), sum(match["w2"])
        
        with st.expander(f"Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"])):
            st.markdown(f"Status: {status_html}", unsafe_allow_html=True)
            st.write("")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                w_str = " - ".join(map(str, match["w1"]))
                st.write(f"Würfe: `{w_str}` | **Gesamt: {sum1} Pkt.**")
            with col2:
                st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                w_str = " - ".join(map(str, match["w2"]))
                st.write(f"Würfe: `{w_str}` | **Gesamt: {sum2} Pkt.**")

# 2. Regelbereich
elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=220, disabled=True)

# 3. Admin-Bereich mit PIN
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        tab1, tab2, tab3 = st.tabs(["🎮 Spiele & Punkte", "📢 Live-Hinweise & Regeln", "👥 Teamnamen & Captains"])
        
        with tab1:
            st.write("### 🥌 Spielstände Runde 1 eintragen")
            match_idx = st.selectbox(
                "Spiel auswählen:",
                range(12),
                format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs {st.session_state.teams[x*2+1]}"
            )
            
            m = st.session_state.scores_r1[match_idx]
            current_status = m["status"]
            status_options = ["Offen", "Wartend", "Live", "Beendet"]
            m["status"] = st.radio(
                "Spiel-Status setzen:",
                status_options,
                horizontal=True,
                index=status_options.index(current_status) if current_status in status_options else 0
            )
            
            t1_name = st.session_state.teams[match_idx*2]
            t2_name = st.session_state.teams[match_idx*2+1]
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.write(f"**{t1_name}** (4 Würfe):")
                w1_new = []
                for j in range(4):
                    val = st.number_input(f"{t1_name} - Wurf {j+1}", 0, 12, int(m["w1"][j]), key=f"t1_{match_idx}_{j}")
                    w1_new.append(val)
                m["w1"] = w1_new
            
            with col_b:
                st.write(f"**{t2_name}** (4 Würfe):")
                w2_new = []
                for j in range(4):
                    val = st.number_input(f"{t2_name} - Wurf {j+1}", 0, 12, int(m["w2"][j]), key=f"t2_{match_idx}_{j}")
                    w2_new.append(val)
                m["w2"] = w2_new

        with tab2:
            st.write("### 📢 Spontane Durchsage ändern")
            st.session_state.announcement = st.text_input("Neue Durchsage:", st.session_state.announcement)
            
            st.write("### 📜 Regeltext anpassen")
            st.session_state.rules = st.text_area("Regeln bearbeiten:", st.session_state.rules, height=180)
            
        with tab3:
            st.write("### 👥 Teams & Teamcaptains bearbeiten")
            for t_idx in range(24):
                c_col1, c_col2 = st.columns(2)
                with c_col1:
                    st.session_state.teams[t_idx] = st.text_input(f"Team {t_idx+1} Name", st.session_state.teams[t_idx], key=f"team_name_{t_idx}")
                with c_col2:
                    st.session_state.captains[t_idx] = st.text_input(f"Team {t_idx+1} Captain", st.session_state.captains[t_idx], key=f"capt_name_{t_idx}")

    elif pin_input != "":
        st.error("Falsche PIN! Bitte versuche es erneut.")
