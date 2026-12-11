import streamlit as st
import os
import json
import base64

# =========================================================
# 🔑 DEIN ADMIN-PASSWORT:
# =========================================================
ADMIN_PIN = "1632"
DATA_FILE = "tournament_data.json"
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
    .status-badge-freilos { background-color: #e3f2fd; color: #1565c0; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# Daten laden & speichern Funktionen
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_data():
    data = {
        "teams": st.session_state.get("teams", [f"Team {i+1}" for i in range(24)]),
        "captains": st.session_state.get("captains", [f"Captain {i+1}" for i in range(24)]),
        "announcement": st.session_state.get("announcement", "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!"),
        "rules": st.session_state.get("rules", ""),
        "scores_r1": st.session_state.get("scores_r1", {}),
        "tournament_started": st.session_state.get("tournament_started", False),
        "custom_logo_b64": st.session_state.get("custom_logo_b64", "")
    }
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        st.error(f"Fehler beim Speichern der Daten: {e}")

# Initialisierung
saved_data = load_data()

if "teams" not in st.session_state:
    st.session_state.teams = saved_data.get("teams", [f"Team {i+1}" for i in range(24)])
if "captains" not in st.session_state:
    st.session_state.captains = saved_data.get("captains", [f"Captain {i+1}" for i in range(24)])
if "announcement" not in st.session_state:
    st.session_state.announcement = saved_data.get("announcement", "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!")

default_rules = """1. Best-of-3 pro Duell in den Runden 1 bis 3.
2. 4 Würfe pro Durchgang (1-12 Punkte auf dem Lattl).
3. Runde 1: 12 Duelle -> Sieger steigen in Runde 2 auf.
4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.
5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.
6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.
7. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl)."""

if "rules" not in st.session_state:
    st.session_state.rules = saved_data.get("rules", default_rules)

if "scores_r1" not in st.session_state:
    default_scores = {
        str(i): {"w1": [0, 0, 0, 0], "w2": [0, 0, 0, 0], "status": "Offen"}
        for i in range(12)
    }
    st.session_state.scores_r1 = saved_data.get("scores_r1", default_scores)

if "tournament_started" not in st.session_state:
    st.session_state.tournament_started = saved_data.get("tournament_started", False)

if "custom_logo_b64" not in st.session_state:
    st.session_state.custom_logo_b64 = saved_data.get("custom_logo_b64", "")

# Callbacks für sichere Status- & Widget-Updates
def cb_set_freilos(t_idx):
    freilos_name = f"Freilos {t_idx+1}"
    st.session_state.teams[t_idx] = freilos_name
    st.session_state.captains[t_idx] = "—"
    st.session_state[f"input_team_{t_idx}"] = freilos_name
    st.session_state[f"input_capt_{t_idx}"] = "—"
    save_data()

def cb_set_unassigned_freilos():
    for i in range(20, 24):
        freilos_name = f"Freilos {i+1}"
        st.session_state.teams[i] = freilos_name
        st.session_state.captains[i] = "—"
        st.session_state[f"input_team_{i}"] = freilos_name
        st.session_state[f"input_capt_{i}"] = "—"
    save_data()

def cb_save_teams():
    for i in range(24):
        k_team = f"input_team_{i}"
        k_capt = f"input_capt_{i}"
        if k_team in st.session_state:
            st.session_state.teams[i] = st.session_state[k_team]
        if k_capt in st.session_state:
            st.session_state.captains[i] = st.session_state[k_capt]
    save_data()
    st.session_state["msg_teams"] = "✅ Alle Teams & Captains erfolgreich gespeichert!"

def cb_save_announcement_rules():
    if "input_announcement" in st.session_state:
        st.session_state.announcement = st.session_state["input_announcement"]
    if "input_rules" in st.session_state:
        st.session_state.rules = st.session_state["input_rules"]
    save_data()
    st.session_state["msg_rules"] = "✅ Durchsage & Regeln erfolgreich gespeichert!"

def cb_save_match_score(match_idx):
    m_key = str(match_idx)
    w1_vals = [st.session_state.get(f"w1_{match_idx}_{j}", 0) for j in range(4)]
    w2_vals = [st.session_state.get(f"w2_{match_idx}_{j}", 0) for j in range(4)]
    st.session_state.scores_r1[m_key]["w1"] = w1_vals
    st.session_state.scores_r1[m_key]["w2"] = w2_vals
    
    # Auto-Update Status
    st.session_state.scores_r1[m_key]["status"] = "Beendet"
    
    next_idx = match_idx + 1
    if next_idx < 12:
        n_key = str(next_idx)
        st.session_state.scores_r1[n_key]["status"] = "Live"
        nn_idx = next_idx + 1
        if nn_idx < 12:
            nn_key = str(nn_idx)
            st.session_state.scores_r1[nn_key]["status"] = "Wartend"
            
    save_data()
    st.session_state["msg_match"] = f"✅ Spiel {match_idx+1} gespeichert! Nächstes Spiel automatisch auf LIVE geschaltet."

def cb_start_tournament():
    st.session_state.tournament_started = True
    st.session_state.scores_r1["0"]["status"] = "Live"
    st.session_state.scores_r1["1"]["status"] = "Wartend"
    save_data()

def cb_reset_scores():
    for i in range(12):
        s_key = str(i)
        st.session_state.scores_r1[s_key] = {
            "w1": [0, 0, 0, 0],
            "w2": [0, 0, 0, 0],
            "status": "Offen"
        }
    st.session_state.tournament_started = False
    save_data()

# Logo-Ermittlung
logo_src = None
if st.session_state.custom_logo_b64:
    logo_src = f"data:image/png;base64,{st.session_state.custom_logo_b64}"
elif os.path.exists("Logo_Runkelbrüder.png"):
    try:
        with open("Logo_Runkelbrüder.png", "rb") as f_img:
            logo_src = f"data:image/png;base64,{base64.b64encode(f_img.read()).decode('utf-8')}"
    except Exception:
        pass

# Header Bereich
header_col1, header_col2 = st.columns([1, 4])
with header_col1:
    if logo_src:
        st.image(logo_src, width=120)
    else:
        st.markdown("## 🥌")
with header_col2:
    st.title("🥌 Runkelbrüder Wessum - Lattlschießen 2026")
    st.subheader("Live-Scoreboard & Turnierplan")

# Navigation
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📊 Statistiken & Auswertung", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

# 1. LIVE SCOREBOARD & SPIELE
if menu == "🏆 Live Scoreboard & Spiele":
    st.info(f"📢 **Spontaner Hinweis:** {st.session_state.announcement}")
    
    if not st.session_state.tournament_started:
        st.warning("⏳ Das Turnier wurde noch nicht gestartet. (Im Admin-Bereich freischalten)")
    
    st.write("### 🔴 Runde 1 (12 Duelle)")
    for i in range(12):
        match = st.session_state.scores_r1.get(str(i), {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"})
        t1 = st.session_state.teams[i*2]
        t2 = st.session_state.teams[i*2+1]
        c1 = st.session_state.captains[i*2]
        c2 = st.session_state.captains[i*2+1]
        
        is_freilos = "freilos" in t1.lower() or "freilos" in t2.lower()
        status = match["status"]
        
        if is_freilos:
            status_html = '<span class="status-badge-freilos">🎟️ FREILOS (AUTOWIN)</span>'
        elif status == "Live":
            status_html = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
        elif status == "Wartend":
            status_html = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG (NÄCHSTES SPIEL)</span>'
        elif status == "Beendet":
            status_html = '<span class="status-badge-beendet">✅ BEENDET</span>'
        else:
            status_html = '<span>⚪ Offen</span>'
            
        sum1, sum2 = sum(match["w1"]), sum(match["w2"])
        
        with st.expander(f"Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"] or is_freilos)):
            st.markdown(f"Status: {status_html}", unsafe_allow_html=True)
            st.write("")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                w_str1 = " - ".join(map(str, match["w1"]))
                st.write(f"Würfe: `{w_str1}` | **Gesamt: {sum1} Pkt.**")
                if "freilos" in t1.lower():
                    st.caption("🎟️ Freilos (Automatisch weiter)")
            with col2:
                st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                w_str2 = " - ".join(map(str, match["w2"]))
                st.write(f"Würfe: `{w_str2}` | **Gesamt: {sum2} Pkt.**")
                if "freilos" in t2.lower():
                    st.caption("🎟️ Freilos (Automatisch weiter)")

# 2. STATISTIKEN & AUSWERTUNG
elif menu == "📊 Statistiken & Auswertung":
    st.write("### 📊 Gesamtübersicht aller Teams")
    stats_data = []
    for i in range(24):
        team_name = st.session_state.teams[i]
        capt_name = st.session_state.captains[i]
        match_idx = i // 2
        m_key = str(match_idx)
        m = st.session_state.scores_r1.get(m_key, {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"})
        
        is_t1 = (i % 2 == 0)
        w_list = m["w1"] if is_t1 else m["w2"]
        opp_w_list = m["w2"] if is_t1 else m["w1"]
        
        total_pts = sum(w_list)
        opp_pts = sum(opp_w_list)
        avg_pts = round(total_pts / 4.0, 2)
        
        status_text = "🟢 Aktiv / Weiter"
        if "freilos" in team_name.lower():
            status_text = "🎟️ Freilos"
        elif m["status"] == "Beendet":
            if total_pts < opp_pts:
                status_text = "🔴 Ausgeschieden"
            elif total_pts > opp_pts:
                status_text = "🟢 Qualifiziert für Runde 2"
                
        stats_data.append({
            "Team": team_name,
            "Captain": capt_name,
            "Ø Pkt / Wurf": avg_pts,
            "Gesamtpunkte": total_pts,
            "Status": status_text
        })
    st.dataframe(stats_data, use_container_width=True)

# 3. REGELN & DURCHSAGEN
elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=220, disabled=True)

# 4. ADMIN-BEREICH
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        # Action Buttons oben
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            st.button("🚀 TURNIER OFFIZIELL STARTEN", on_click=cb_start_tournament)
        with col_btn2:
            st.button("🔄 SPIELSTÄNDE ZURÜCKSETZEN (TEAMS & PAARUNGEN BEHALTEN)", on_click=cb_reset_scores)
            
        st.write("---")
        
        tab1, tab2, tab3, tab4 = st.tabs([
            "🎮 Spiele & Punkte", 
            "📢 Live-Hinweise & Regeln", 
            "👥 Teams, Captains & Freilose",
            "🖼️ Logo & Vereinsbranding"
        ])
        
        # TAB 1: Spiele & Punkte
        with tab1:
            st.write("### 🥌 Spielstände eintragen & Status verwalten")
            if "msg_match" in st.session_state:
                st.success(st.session_state["msg_match"])
                del st.session_state["msg_match"]
                
            match_idx = st.selectbox(
                "Spiel auswählen:",
                range(12),
                format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs. {st.session_state.teams[x*2+1]}"
            )
            
            m_key = str(match_idx)
            m = st.session_state.scores_r1[m_key]
            
            t1_name = st.session_state.teams[match_idx*2]
            t2_name = st.session_state.teams[match_idx*2+1]
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.write(f"**{t1_name}** (4 Würfe):")
                for j in range(4):
                    st.number_input(
                        f"{t1_name} - Wurf {j+1}",
                        min_value=0, max_value=12,
                        value=int(m["w1"][j]),
                        key=f"w1_{match_idx}_{j}"
                    )
            with col_b:
                st.write(f"**{t2_name}** (4 Würfe):")
                for j in range(4):
                    st.number_input(
                        f"{t2_name} - Wurf {j+1}",
                        min_value=0, max_value=12,
                        value=int(m["w2"][j]),
                        key=f"w2_{match_idx}_{j}"
                    )
                    
            st.button("💾 Spielstand & Status speichern", on_click=cb_save_match_score, args=(match_idx,))

        # TAB 2: Live-Hinweise & Regeln
        with tab2:
            st.write("### 📢 Spontane Durchsage ändern")
            if "msg_rules" in st.session_state:
                st.success(st.session_state["msg_rules"])
                del st.session_state["msg_rules"]
                
            st.text_input("Neue Durchsage:", value=st.session_state.announcement, key="input_announcement")
            st.text_area("Regeln bearbeiten:", value=st.session_state.rules, height=180, key="input_rules")
            
            st.button("💾 Durchsage & Regeln speichern", on_click=cb_save_announcement_rules)

        # TAB 3: Teams, Captains & Freilose
        with tab3:
            st.write("### 👥 Teams, Captains & Freilose verwalten")
            if "msg_teams" in st.session_state:
                st.success(st.session_state["msg_teams"])
                del st.session_state["msg_teams"]
                
            st.button("🎟️ Teams 21 bis 24 direkt als FREILOS setzen", on_click=cb_set_unassigned_freilos)
            st.write("")
            
            for t_idx in range(24):
                c_col1, c_col2, c_col3 = st.columns([2, 2, 1])
                with c_col1:
                    st.text_input(
                        f"Team {t_idx+1} Name",
                        value=st.session_state.teams[t_idx],
                        key=f"input_team_{t_idx}"
                    )
                with c_col2:
                    st.text_input(
                        f"Captain {t_idx+1}",
                        value=st.session_state.captains[t_idx],
                        key=f"input_capt_{t_idx}"
                    )
                with c_col3:
                    st.write("")
                    st.write("")
                    st.button(f"🎟️ Freilos", key=f"btn_f_{t_idx}", on_click=cb_set_freilos, args=(t_idx,))
                    
            st.write("---")
            st.button("💾 Alle Teamnamen & Captains speichern", on_click=cb_save_teams)

        # TAB 4: Logo & Vereinsbranding
        with tab4:
            st.write("### 🖼️ Vereinslogo selbst hochladen")
            st.write("Lade hier euer Vereinslogo (PNG/JPG) hoch. Es wird sofort oben im Header angezeigt!")
            
            uploaded_file = st.file_uploader("Logo auswählen:", type=["png", "jpg", "jpeg"])
            if uploaded_file is not None:
                bytes_data = uploaded_file.read()
                b64_logo = base64.b64encode(bytes_data).decode("utf-8")
                st.session_state.custom_logo_b64 = b64_logo
                save_data()
                st.success("💾 Logo erfolgreich hochgeladen und gespeichert!")
                st.rerun()
                
            if st.session_state.custom_logo_b64:
                st.write("**Aktuell hochgeladenes Logo:**")
                st.image(f"data:image/png;base64,{st.session_state.custom_logo_b64}", width=150)
                if st.button("🗑️ Hochgeladenes Logo löschen / zurücksetzen"):
                    st.session_state.custom_logo_b64 = ""
                    save_data()
                    st.success("Logo zurückgesetzt!")
                    st.rerun()

    elif pin_input != "":
        st.error("Falsche PIN! Bitte versuche es erneut.")
