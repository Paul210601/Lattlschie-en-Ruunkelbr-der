import streamlit as st
import json
import os
import random

DATA_FILE = "tournament_data.json"
ADMIN_PIN = "1632"

st.set_page_config(
    page_title="Runkelbrüder Lattlschießen 2026",
    layout="wide",
    page_icon="🥌"
)

# Custom CSS für Vereinsfarben Rot/Weiß & Mobile-Optimierung
st.markdown("""
    <style>
    .main { background-color: #fcfcfc; }
    .stButton>button { background-color: #b71c1c; color: white; border-radius: 8px; font-weight: bold; width: 100%; min-height: 48px; font-size: 16px; }
    .stButton>button:hover { background-color: #d32f2f; color: white; }
    .status-badge-live { background-color: #ffebee; color: #c62828; padding: 6px 12px; border-radius: 6px; font-weight: bold; font-size: 14px; border: 1px solid #ef5350; }
    .status-badge-wartend { background-color: #fff8e1; color: #f57f17; padding: 6px 12px; border-radius: 6px; font-weight: bold; font-size: 14px; border: 1px solid #ffca28; }
    .status-badge-beendet { background-color: #e8f5e9; color: #2e7d32; padding: 6px 12px; border-radius: 6px; font-weight: bold; font-size: 14px; border: 1px solid #66bb6a; }
    .status-badge-offen { background-color: #f5f5f5; color: #616161; padding: 6px 12px; border-radius: 6px; font-weight: bold; font-size: 14px; border: 1px solid #bdbdbd; }
    .save-btn-container { margin-top: 15px; margin-bottom: 15px; }
    </style>
""", unsafe_allow_html=True)

# Daten-Struktur Standardwerte
DEFAULT_TEAMS = [f"Team {i+1}" for i in range(24)]
DEFAULT_CAPTAINS = [f"Captain {i+1}" for i in range(24)]
DEFAULT_ANNOUNCEMENT = "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!"
DEFAULT_RULES = """1. Best-of-3 pro Duell in den Runden 1 bis 3.
2. 4 Würfe pro Durchgang (1-12 Punkte auf dem Lattl).
3. Runde 1: 12 Duelle -> Sieger steigen in Runde 2 auf.
4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.
5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.
6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.
7. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl)."""

# Daten laden
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data
        except Exception:
            pass
    return None

def save_data():
    data = {
        "teams": st.session_state.teams,
        "captains": st.session_state.captains,
        "pairings_r1": st.session_state.pairings_r1,
        "scores_r1": st.session_state.scores_r1,
        "announcement": st.session_state.announcement,
        "rules": st.session_state.rules,
        "started": st.session_state.started
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Session State initialisieren
saved_data = load_data()

if "teams" not in st.session_state:
    st.session_state.teams = saved_data["teams"] if saved_data and "teams" in saved_data else DEFAULT_TEAMS
if "captains" not in st.session_state:
    st.session_state.captains = saved_data["captains"] if saved_data and "captains" in saved_data else DEFAULT_CAPTAINS
if "pairings_r1" not in st.session_state:
    if saved_data and "pairings_r1" in saved_data:
        st.session_state.pairings_r1 = saved_data["pairings_r1"]
    else:
        st.session_state.pairings_r1 = [[i*2, i*2+1] for i in range(12)]

if "scores_r1" not in st.session_state:
    if saved_data and "scores_r1" in saved_data:
        # Key conversion strings to ints
        st.session_state.scores_r1 = {int(k): v for k, v in saved_data["scores_r1"].items()}
    else:
        st.session_state.scores_r1 = {
            i: {"w1": [0, 0, 0, 0], "w2": [0, 0, 0, 0], "status": "Offen"}
            for i in range(12)
        }

if "announcement" not in st.session_state:
    st.session_state.announcement = saved_data["announcement"] if saved_data and "announcement" in saved_data else DEFAULT_ANNOUNCEMENT
if "rules" not in st.session_state:
    st.session_state.rules = saved_data["rules"] if saved_data and "rules" in saved_data else DEFAULT_RULES
if "started" not in st.session_state:
    st.session_state.started = saved_data["started"] if saved_data and "started" in saved_data else False


# HEADER & LOGO BEREICH
col_logo, col_title = st.columns([1, 4])
with col_logo:
    logo_path = "Logo_Runkelbrüder.png"
    fahne_path = "Runkel_Fahne.jpg"
    if os.path.exists(logo_path):
        st.image(logo_path, width=110)
    elif os.path.exists(fahne_path):
        st.image(fahne_path, width=110)
    elif os.path.exists("/workspace/knowledge/Logo_Runkelbrüder.png"):
        st.image("/workspace/knowledge/Logo_Runkelbrüder.png", width=110)
    else:
        st.markdown("<h1 style='text-align: center;'>🥌</h1>", unsafe_allow_html=True)

with col_title:
    st.title("Runkelbrüder Wessum - Lattlschießen 2026")
    st.caption("🏆 Offizielle Turnier-App & Live-Scoreboard")

st.divider()

# NAVIGATION
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📊 Statistiken & Tabellen", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

# 1. LIVE SCOREBOARD
if menu == "🏆 Live Scoreboard & Spiele":
    if st.session_state.announcement:
        st.info(f"📢 **Spontaner Hinweis:** {st.session_state.announcement}")
    
    if not st.session_state.started:
        st.warning("⏳ **Das Turnier ist noch nicht gestartet.** Im Admin-Bereich kann das Turnier offiziell gestartet werden!")
    
    st.write("### 🔴 Runde 1 (12 Duelle)")
    
    for i in range(12):
        pair = st.session_state.pairings_r1[i]
        t1_idx, t2_idx = pair[0], pair[1]
        t1, t2 = st.session_state.teams[t1_idx], st.session_state.teams[t2_idx]
        c1, c2 = st.session_state.captains[t1_idx], st.session_state.captains[t2_idx]
        
        match = st.session_state.scores_r1[i]
        status = match["status"]
        
        if status == "Live":
            status_html = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
        elif status == "Wartend":
            status_html = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG (NÄCHSTES SPIEL)</span>'
        elif status == "Beendet":
            status_html = '<span class="status-badge-beendet">✅ BEENDET</span>'
        else:
            status_html = '<span class="status-badge-offen">⚪ Offen</span>'
            
        sum1, sum2 = sum(match["w1"]), sum(match["w2"])
        
        with st.expander(f"Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"])):
            st.markdown(f"**Status:** {status_html}", unsafe_allow_html=True)
            st.write("")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**🎗️ {t1}**  \n*(Captain: {c1})*")
                w_str1 = " - ".join(map(str, match["w1"]))
                st.write(f"Würfe: `{w_str1}`")
                st.markdown(f"### **{sum1} Pkt.**")
            with col2:
                st.markdown(f"**🎗️ {t2}**  \n*(Captain: {c2})*")
                w_str2 = " - ".join(map(str, match["w2"]))
                st.write(f"Würfe: `{w_str2}`")
                st.markdown(f"### **{sum2} Pkt.**")

# 2. STATISTIKEN & TABELLEN
elif menu == "📊 Statistiken & Tabellen":
    st.write("### 📊 Gesamtübersicht & Statistik")
    
    table_data = []
    for i in range(24):
        t_name = st.session_state.teams[i]
        c_name = st.session_state.captains[i]
        
        # Punkte aus R1 suchen
        total_pts = 0
        status_text = "🟢 Aktiv"
        played = False
        
        for m_idx, pair in enumerate(st.session_state.pairings_r1):
            match = st.session_state.scores_r1[m_idx]
            if i == pair[0]:
                total_pts = sum(match["w1"])
                if match["status"] == "Beendet":
                    played = True
                    other_pts = sum(match["w2"])
                    status_text = "🟢 Weiter" if total_pts >= other_pts else "🔴 Ausgeschieden"
                break
            elif i == pair[1]:
                total_pts = sum(match["w2"])
                if match["status"] == "Beendet":
                    played = True
                    other_pts = sum(match["w1"])
                    status_text = "🟢 Weiter" if total_pts >= other_pts else "🔴 Ausgeschieden"
                break
                
        avg_pts = round(total_pts / 4.0, 1) if played else 0.0
        
        table_data.append({
            "Team": t_name,
            "Captain": c_name,
            "Gesamtpunkte": total_pts,
            "Ø Pkt / Wurf": avg_pts,
            "Status": status_text
        })
        
    st.dataframe(table_data, use_container_width=True, height=600)

# 3. REGELN & DURCHSAGEN
elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📢 Aktuelle Durchsage")
    st.info(st.session_state.announcement)
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=250, disabled=True)

# 4. ADMIN-BEREICH
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        # Turnier Start Button
        st.write("---")
        col_start1, col_start2 = st.columns([2, 1])
        with col_start1:
            if not st.session_state.started:
                if st.button("🚀 TURNIER OFFIZIELL STARTEN"):
                    st.session_state.started = True
                    st.session_state.scores_r1[0]["status"] = "Live"
                    st.session_state.scores_r1[1]["status"] = "Wartend"
                    save_data()
                    st.success("Das Turnier wurde gestartet! Spiel 1 ist jetzt LIVE.")
                    st.rerun()
            else:
                st.info("Status: 🟢 Turnier läuft bereits!")
        with col_start2:
            pass
        st.write("---")
        
        tab1, tab2, tab3, tab4 = st.tabs([
            "🎮 Spiele & Punkte", 
            "👥 Teams & Auslosung", 
            "📢 Durchsagen & Regeln", 
            "🔄 Gefahrenzone / Reset"
        ])
        
        # TAB 1: Spiele & Punkte eintragen
        with tab1:
            st.write("### 🥌 Spielstände eintragen & verwalten")
            match_idx = st.selectbox(
                "Spiel auswählen:",
                range(12),
                format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[st.session_state.pairings_r1[x][0]]} vs {st.session_state.teams[st.session_state.pairings_r1[x][1]]} [{st.session_state.scores_r1[x]['status']}]"
            )
            
            pair = st.session_state.pairings_r1[match_idx]
            t1_idx, t2_idx = pair[0], pair[1]
            t1_name = st.session_state.teams[t1_idx]
            t2_name = st.session_state.teams[t2_idx]
            
            m = st.session_state.scores_r1[match_idx]
            
            st.write("#### Manueller Status-Überlauf (optional):")
            status_options = ["Offen", "Wartend", "Live", "Beendet"]
            chosen_status = st.radio(
                "Spiel-Status:",
                status_options,
                horizontal=True,
                index=status_options.index(m["status"]) if m["status"] in status_options else 0,
                key=f"status_radio_{match_idx}"
            )
            
            st.write("---")
            col_a, col_b = st.columns(2)
            
            with col_a:
                st.subheader(f"🎗️ {t1_name}")
                w1_inputs = []
                for j in range(4):
                    v = st.number_input(
                        f"Wurf {j+1}", 
                        min_value=0, max_value=12, 
                        value=int(m["w1"][j]), 
                        key=f"w1_{match_idx}_{j}"
                    )
                    w1_inputs.append(v)
            
            with col_b:
                st.subheader(f"🎗️ {t2_name}")
                w2_inputs = []
                for j in range(4):
                    v = st.number_input(
                        f"Wurf {j+1}", 
                        min_value=0, max_value=12, 
                        value=int(m["w2"][j]), 
                        key=f"w2_{match_idx}_{j}"
                    )
                    w2_inputs.append(v)
            
            st.write("")
            # EXTRAGROSSER SPEICHERBUTTON FÜR JEDES SPIEL
            if st.button(f"💾 SPIEL {match_idx+1} SPEICHERN & STATUS AUTO-UPDATE", key=f"save_match_{match_idx}"):
                m["w1"] = w1_inputs
                m["w2"] = w2_inputs
                
                # Wenn gepunkte eingetragen wurden, automatisch Beendet setzen
                m["status"] = "Beendet"
                
                # Nächstes Spiel automatisch auf LIVE setzen, übernächstes auf WARTEND
                if match_idx + 1 < 12:
                    st.session_state.scores_r1[match_idx + 1]["status"] = "Live"
                if match_idx + 2 < 12:
                    st.session_state.scores_r1[match_idx + 2]["status"] = "Wartend"
                    
                save_data()
                st.success(f"✅ Spiel {match_idx+1} wurde gespeichert und als BEENDET markiert! Das nächste Spiel ist jetzt LIVE.")
                st.rerun()

        # TAB 2: Teams & Auslosung
        with tab2:
            st.write("### 👥 Teams & Captains verwalten")
            
            col_t1, col_t2 = st.columns(2)
            new_teams = list(st.session_state.teams)
            new_captains = list(st.session_state.captains)
            
            for i in range(24):
                with (col_t1 if i < 12 else col_t2):
                    c_input1, c_input2 = st.columns(2)
                    with c_input1:
                        new_teams[i] = st.text_input(f"Team {i+1}", value=st.session_state.teams[i], key=f"t_edit_{i}")
                    with c_input2:
                        new_captains[i] = st.text_input(f"Captain {i+1}", value=st.session_state.captains[i], key=f"c_edit_{i}")
            
            if st.button("💾 TEAMNAMEN & CAPTAINS SPEICHERN"):
                st.session_state.teams = new_teams
                st.session_state.captains = new_captains
                save_data()
                st.success("✅ Teamnamen und Captains erfolgreich gespeichert!")
                st.rerun()
                
            st.divider()
            st.write("### 🎲 Auslosung (Team & Captain bleiben fest zusammen)")
            if st.button("🎲 RUNDE 1 ZUFÄLLIG AUSLOSEN"):
                # Indizes 0..23 mischen
                indices = list(range(24))
                random.shuffle(indices)
                new_pairings = []
                for i in range(12):
                    new_pairings.append([indices[i*2], indices[i*2+1]])
                st.session_state.pairings_r1 = new_pairings
                save_data()
                st.success("🎲 Paarungen wurden neu gelost! Team und Captains sind fest zusammengeblieben.")
                st.rerun()

        # TAB 3: Durchsagen & Regeln
        with tab3:
            st.write("### 📢 Live-Hinweise & Regeln anpassen")
            new_ann = st.text_input("Spontaner Hinweis auf der Startseite:", value=st.session_state.announcement)
            new_rules = st.text_area("Offizielles Regelwerk:", value=st.session_state.rules, height=200)
            
            if st.button("💾 DURCHSAGE & REGELN SPEICHERN"):
                st.session_state.announcement = new_ann
                st.session_state.rules = new_rules
                save_data()
                st.success("✅ Durchsage und Regelwerk wurden gespeichert!")
                st.rerun()

        # TAB 4: Gefahrenzone / Reset
        with tab4:
            st.write("### 🔄 Turnier-Reset für Tests & Neustart")
            st.warning("Hier kannst du zum Testen die Spielstände zurücksetzen. Teams und Auslosung bleiben zu 100 % erhalten!")
            
            confirm_reset_scores = st.checkbox("Ja, ich möchte alle Ergebnisse & Punkte zurücksetzen")
            if confirm_reset_scores:
                if st.button("🔄 SPIELSTÄNDE ZURÜCKSETZEN (TEAMS & PAARUNGEN BEHALTEN)"):
                    for i in range(12):
                        st.session_state.scores_r1[i] = {"w1": [0, 0, 0, 0], "w2": [0, 0, 0, 0], "status": "Offen"}
                    st.session_state.started = False
                    save_data()
                    st.success("✅ Alle Punkte & Spielstatusse wurden zurückgesetzt. Teams und Auslosung sind unverändert geblieben!")
                    st.rerun()
