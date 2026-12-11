import streamlit as st
import json
import os
import random
import base64

# =========================================================
# 🔑 DEIN ADMIN-PASSWORT:
# =========================================================
ADMIN_PIN = "1632"
DATA_FILE = "tournament_data.json"
LOGO_FILE = "uploaded_logo.png"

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
    .match-card { background: white; padding: 15px; border-radius: 10px; border-left: 5px solid #b71c1c; box-shadow: 0 2px 5px rgba(0,0,0,0.08); margin-bottom: 15px; }
    .status-badge-live { background-color: #ffebee; color: #c62828; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-badge-wartend { background-color: #fff8e1; color: #f57f17; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-badge-beendet { background-color: #e8f5e9; color: #2e7d32; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-badge-offen { background-color: #f5f5f5; color: #616161; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .set-box { background-color: #f8f9fa; border: 1px solid #e9ecef; border-radius: 6px; padding: 8px; margin-top: 5px; }
    </style>
""", unsafe_allow_html=True)

# Default Rules
DEFAULT_RULES = """1. Best-of-3 pro Duell in den Runden 1 bis 3 (Wer zuerst 2 Durchgänge gewinnt, ist weiter).
2. 4 Würfe pro Durchgang (1-12 Punkte auf dem Lattl).
3. Runde 1: 12 Duelle -> Sieger steigen in Runde 2 auf.
4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.
5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.
6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.
7. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl)."""

# Data persistence helpers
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
        "teams": st.session_state.teams,
        "captains": st.session_state.captains,
        "announcement": st.session_state.announcement,
        "rules": st.session_state.rules,
        "scores_r1": st.session_state.scores_r1,
        "scores_r2": st.session_state.scores_r2,
        "scores_r3": st.session_state.scores_r3,
        "scores_finale": st.session_state.scores_finale,
        "tournament_started": st.session_state.tournament_started
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

saved_data = load_data()

# Initialize Session State
if "teams" not in st.session_state:
    st.session_state.teams = saved_data.get("teams", [f"Team {i+1}" for i in range(24)])
if "captains" not in st.session_state:
    st.session_state.captains = saved_data.get("captains", [f"Captain {i+1}" for i in range(24)])
if "announcement" not in st.session_state:
    st.session_state.announcement = saved_data.get("announcement", "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!")
if "rules" not in st.session_state:
    st.session_state.rules = saved_data.get("rules", DEFAULT_RULES)
if "tournament_started" not in st.session_state:
    st.session_state.tournament_started = saved_data.get("tournament_started", False)

# Initialize Match Structures for Best-of-3
def init_bo3_match():
    return {
        "sets": [
            {"w1": [0, 0, 0, 0], "w2": [0, 0, 0, 0], "winner": 0},
            {"w1": [0, 0, 0, 0], "w2": [0, 0, 0, 0], "winner": 0},
            {"w1": [0, 0, 0, 0], "w2": [0, 0, 0, 0], "winner": 0}
        ],
        "status": "Offen",
        "winner": None  # 1 or 2
    }

if "scores_r1" not in st.session_state:
    st.session_state.scores_r1 = saved_data.get("scores_r1", {str(i): init_bo3_match() for i in range(12)})
if "scores_r2" not in st.session_state:
    st.session_state.scores_r2 = saved_data.get("scores_r2", {str(i): init_bo3_match() for i in range(6)})
if "scores_r3" not in st.session_state:
    st.session_state.scores_r3 = saved_data.get("scores_r3", {str(i): init_bo3_match() for i in range(3)})
if "scores_finale" not in st.session_state:
    st.session_state.scores_finale = saved_data.get("scores_finale", {
        "t1_w": [0, 0, 0, 0],
        "t2_w": [0, 0, 0, 0],
        "t3_w": [0, 0, 0, 0],
        "status": "Offen"
    })

# Helper functions to determine match progression
def get_r1_match_teams(idx):
    t1 = st.session_state.teams[idx*2]
    t2 = st.session_state.teams[idx*2+1]
    c1 = st.session_state.captains[idx*2]
    c2 = st.session_state.captains[idx*2+1]
    return t1, t2, c1, c2

def get_r1_winner(idx):
    m = st.session_state.scores_r1.get(str(idx), init_bo3_match())
    t1, t2, c1, c2 = get_r1_match_teams(idx)
    
    # Auto-win for Freilos
    if "freilos" in t1.lower() and "freilos" not in t2.lower():
        return t2, c2
    if "freilos" in t2.lower() and "freilos" not in t1.lower():
        return t1, c1
    if "freilos" in t1.lower() and "freilos" in t2.lower():
        return "Freilos", "—"
        
    s1_wins = sum(1 for s in m["sets"] if s.get("winner") == 1)
    s2_wins = sum(1 for s in m["sets"] if s.get("winner") == 2)
    if s1_wins >= 2 or m.get("winner") == 1:
        return t1, c1
    elif s2_wins >= 2 or m.get("winner") == 2:
        return t2, c2
    elif m.get("status") == "Beendet":
        return (t1, c1) if sum(sum(s["w1"]) for s in m["sets"]) >= sum(sum(s["w2"]) for s in m["sets"]) else (t2, c2)
    return f"Sieger Spiel {idx+1}", "—"

def get_r2_match_teams(idx):
    # Match idx 0 is Winner Spiel 1 vs Winner Spiel 2
    w1, c1 = get_r1_winner(idx*2)
    w2, c2 = get_r1_winner(idx*2+1)
    return w1, w2, c1, c2

def get_r2_winner(idx):
    m = st.session_state.scores_r2.get(str(idx), init_bo3_match())
    t1, t2, c1, c2 = get_r2_match_teams(idx)
    if "Sieger" in t1 or "Sieger" in t2:
        return f"Sieger R2-Spiel {idx+1}", "—"
    if "freilos" in t1.lower() and "freilos" not in t2.lower():
        return t2, c2
    if "freilos" in t2.lower() and "freilos" not in t1.lower():
        return t1, c1
    s1_wins = sum(1 for s in m["sets"] if s.get("winner") == 1)
    s2_wins = sum(1 for s in m["sets"] if s.get("winner") == 2)
    if s1_wins >= 2 or m.get("winner") == 1:
        return t1, c1
    elif s2_wins >= 2 or m.get("winner") == 2:
        return t2, c2
    elif m.get("status") == "Beendet":
        return (t1, c1) if sum(sum(s["w1"]) for s in m["sets"]) >= sum(sum(s["w2"]) for s in m["sets"]) else (t2, c2)
    return f"Sieger R2-Spiel {idx+1}", "—"

def get_r3_match_teams(idx):
    # R3 Match 0: Winner R2-Match 0 vs Winner R2-Match 1
    # R3 Match 1: Winner R2-Match 2 vs Winner R2-Match 3
    # R3 Match 2: Winner R2-Match 4 vs Winner R2-Match 5
    w1, c1 = get_r2_winner(idx*2)
    w2, c2 = get_r2_winner(idx*2+1)
    return w1, w2, c1, c2

def get_r3_winner(idx):
    m = st.session_state.scores_r3.get(str(idx), init_bo3_match())
    t1, t2, c1, c2 = get_r3_match_teams(idx)
    if "Sieger" in t1 or "Sieger" in t2:
        return f"Finalist {idx+1}", "—"
    s1_wins = sum(1 for s in m["sets"] if s.get("winner") == 1)
    s2_wins = sum(1 for s in m["sets"] if s.get("winner") == 2)
    if s1_wins >= 2 or m.get("winner") == 1:
        return t1, c1
    elif s2_wins >= 2 or m.get("winner") == 2:
        return t2, c2
    elif m.get("status") == "Beendet":
        return (t1, c1) if sum(sum(s["w1"]) for s in m["sets"]) >= sum(sum(s["w2"]) for s in m["sets"]) else (t2, c2)
    return f"Finalist {idx+1}", "—"

def get_finalists():
    f1, c1 = get_r3_winner(0)
    f2, c2 = get_r3_winner(1)
    f3, c3 = get_r3_winner(2)
    return (f1, c1), (f2, c2), (f3, c3)

# Header Display
col_logo, col_header = st.columns([1, 4])
with col_logo:
    if os.path.exists(LOGO_FILE):
        st.image(LOGO_FILE, width=110)
    else:
        st.title("🥌")
with col_header:
    st.title("Runkelbrüder Wessum - Lattlschießen 2026")
    st.caption("🏆 Offizielle Turnier-App & Live Scoreboard")

# Navigation
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard", "📜 Regeln & Hinweise", "🔒 Admin-Bereich"],
    horizontal=True
)

# ---------------------------------------------------------
# 1. LIVE SCOREBOARD (Zuschauer-Ansicht)
# ---------------------------------------------------------
if menu == "🏆 Live Scoreboard":
    st.info(f"📢 **Durchsage:** {st.session_state.announcement}")
    
    round_sel = st.selectbox(
        "Runde auswählen:",
        ["🔴 Runde 1 (12 Duelle)", "⚡ Runde 2 (6 Duelle)", "🔥 Runde 3 (3 Duelle)", "🏆 3er-Finale"]
    )
    
    if round_sel.startswith("🔴"):
        st.write("### 🔴 Runde 1 - Best of 3")
        for i in range(12):
            match = st.session_state.scores_r1.get(str(i), init_bo3_match())
            t1, t2, c1, c2 = get_r1_match_teams(i)
            
            is_freilos = "freilos" in t1.lower() or "freilos" in t2.lower()
            status = match.get("status", "Offen")
            
            if is_freilos:
                status_badge = '<span class="status-badge-beendet">🎟️ FREILOS (AUTOWIN)</span>'
            elif status == "Live":
                status_badge = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
            elif status == "Wartend":
                status_badge = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG (NÄCHSTES SPIEL)</span>'
            elif status == "Beendet":
                status_badge = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                status_badge = '<span class="status-badge-offen">⚪ Offen</span>'
                
            s1_wins = sum(1 for s in match["sets"] if s.get("winner") == 1)
            s2_wins = sum(1 for s in match["sets"] if s.get("winner") == 2)
            
            with st.expander(f"Spiel {i+1}: {t1} vs. {t2}  |  Sätze: {s1_wins} : {s2_wins}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {status_badge}", unsafe_allow_html=True)
                col_t1, col_t2 = st.columns(2)
                with col_t1:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                with col_t2:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                
                if not is_freilos:
                    for s_idx, set_data in enumerate(match["sets"]):
                        w1_str = " - ".join(map(str, set_data["w1"]))
                        w2_str = " - ".join(map(str, set_data["w2"]))
                        sum1 = sum(set_data["w1"])
                        sum2 = sum(set_data["w2"])
                        set_win = " (Gewonnen)" if set_data.get("winner") == 1 else (" (Gewonnen)" if set_data.get("winner") == 2 else "")
                        st.markdown(f"<div class='set-box'><b>Durchgang {s_idx+1}:</b> {t1} <code>{w1_str}</code> (<b>{sum1} Pkt</b>) vs {t2} <code>{w2_str}</code> (<b>{sum2} Pkt</b>)</div>", unsafe_allow_html=True)

    elif round_sel.startswith("⚡"):
        st.write("### ⚡ Runde 2 - Best of 3")
        for i in range(6):
            match = st.session_state.scores_r2.get(str(i), init_bo3_match())
            t1, t2, c1, c2 = get_r2_match_teams(i)
            status = match.get("status", "Offen")
            
            if status == "Live":
                status_badge = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
            elif status == "Wartend":
                status_badge = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
            elif status == "Beendet":
                status_badge = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                status_badge = '<span class="status-badge-offen">⚪ Wartet auf Vorrunde</span>'
                
            s1_wins = sum(1 for s in match["sets"] if s.get("winner") == 1)
            s2_wins = sum(1 for s in match["sets"] if s.get("winner") == 2)
            
            with st.expander(f"R2 - Spiel {i+1}: {t1} vs. {t2}  |  Sätze: {s1_wins} : {s2_wins}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {status_badge}", unsafe_allow_html=True)
                col_t1, col_t2 = st.columns(2)
                with col_t1:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                with col_t2:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")

    elif round_sel.startswith("🔥"):
        st.write("### 🔥 Runde 3 - Best of 3")
        for i in range(3):
            match = st.session_state.scores_r3.get(str(i), init_bo3_match())
            t1, t2, c1, c2 = get_r3_match_teams(i)
            status = match.get("status", "Offen")
            
            s1_wins = sum(1 for s in match["sets"] if s.get("winner") == 1)
            s2_wins = sum(1 for s in match["sets"] if s.get("winner") == 2)
            
            with st.expander(f"R3 - Spiel {i+1}: {t1} vs. {t2}  |  Sätze: {s1_wins} : {s2_wins}"):
                st.write(f"Status: **{status}**")
                st.write(f"**{t1}** *(Capt. {c1})* vs **{t2}** *(Capt. {c2})*")

    elif round_sel.startswith("🏆"):
        st.write("### 🏆 3er-Finale")
        (f1, c1), (f2, c2), (f3, c3) = get_finalists()
        m_fin = st.session_state.scores_finale
        
        sum1 = sum(m_fin.get("t1_w", [0,0,0,0]))
        sum2 = sum(m_fin.get("t2_w", [0,0,0,0]))
        sum3 = sum(m_fin.get("t3_w", [0,0,0,0]))
        
        st.markdown(f"#### 🥇 Final-Teilnehmer:")
        st.write(f"1. **{f1}** *(Capt. {c1})*: Würfe `{' - '.join(map(str, m_fin.get('t1_w',[0,0,0,0])))}` | **Gesamt: {sum1} Pkt.**")
        st.write(f"2. **{f2}** *(Capt. {c2})*: Würfe `{' - '.join(map(str, m_fin.get('t2_w',[0,0,0,0])))}` | **Gesamt: {sum2} Pkt.**")
        st.write(f"3. **{f3}** *(Capt. {c3})*: Würfe `{' - '.join(map(str, m_fin.get('t3_w',[0,0,0,0])))}` | **Gesamt: {sum3} Pkt.**")

# ---------------------------------------------------------
# 2. REGELN & HINWEISE
# ---------------------------------------------------------
elif menu == "📜 Regeln & Hinweise":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=220, disabled=True)

# ---------------------------------------------------------
# 3. ADMIN-BEREICH
# ---------------------------------------------------------
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich eingeloggt!")
        
        t_games, t_ann, t_teams, t_logo, t_danger = st.tabs([
            "🎮 Spiele & Punkte",
            "📢 Durchsagen & Regeln",
            "👥 Teams, Captains & Freilose",
            "🖼️ Logo & Branding",
            "🔄 Gefahrenzone / Reset"
        ])
        
        # TAB 1: Spiele & Punkte
        with t_games:
            st.write("### 🥌 Spielstand & Punkte eintragen")
            r_choice = st.selectbox("Runde auswählen:", ["Runde 1", "Runde 2", "Runde 3", "3er-Finale"])
            
            if r_choice == "Runde 1":
                m_idx = st.selectbox("Spiel auswählen:", range(12), format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs {st.session_state.teams[x*2+1]}")
                m = st.session_state.scores_r1[str(m_idx)]
                t1_name, t2_name, c1, c2 = get_r1_match_teams(m_idx)
                
                m["status"] = st.radio("Spiel-Status:", ["Offen", "Wartend", "Live", "Beendet"], horizontal=True, index=["Offen", "Wartend", "Live", "Beendet"].index(m.get("status", "Offen")))
                
                st.write("---")
                st.write(f"#### Best-of-3 Durchgänge für: **{t1_name}** vs **{t2_name}**")
                
                for s_i in range(3):
                    st.write(f"**Durchgang {s_i+1}:**")
                    ca, cb, cc = st.columns([2, 2, 1])
                    with ca:
                        w1 = [st.number_input(f"{t1_name} - S{s_i+1} W{w+1}", 0, 12, int(m["sets"][s_i]["w1"][w]), key=f"r1_{m_idx}_s{s_i}_w1_{w}") for w in range(4)]
                        m["sets"][s_i]["w1"] = w1
                    with cb:
                        w2 = [st.number_input(f"{t2_name} - S{s_i+1} W{w+1}", 0, 12, int(m["sets"][s_i]["w2"][w]), key=f"r1_{m_idx}_s{s_i}_w2_{w}") for w in range(4)]
                        m["sets"][s_i]["w2"] = w2
                    with cc:
                        sum1, sum2 = sum(w1), sum(w2)
                        win = 1 if sum1 > sum2 else (2 if sum2 > sum1 else 0)
                        m["sets"][s_i]["winner"] = win
                        st.write(f"Ergebnis: {sum1} : {sum2}")
                        if win > 0:
                            st.caption(f"Sieger Set {s_i+1}: Team {win}")

                if st.button("💾 Spielstand Runde 1 speichern"):
                    # Auto advance next match to Live
                    if m["status"] == "Beendet" and m_idx < 11:
                        st.session_state.scores_r1[str(m_idx+1)]["status"] = "Live"
                    save_data()
                    st.success("✅ Spielstand erfolgreich gespeichert!")
                    st.rerun()

            elif r_choice == "Runde 2":
                m_idx = st.selectbox("R2-Spiel auswählen:", range(6), format_func=lambda x: f"R2 - Spiel {x+1}: {get_r2_match_teams(x)[0]} vs {get_r2_match_teams(x)[1]}")
                m = st.session_state.scores_r2[str(m_idx)]
                t1_name, t2_name, c1, c2 = get_r2_match_teams(m_idx)
                
                m["status"] = st.radio("Status R2:", ["Offen", "Wartend", "Live", "Beendet"], horizontal=True, index=["Offen", "Wartend", "Live", "Beendet"].index(m.get("status", "Offen")))
                
                for s_i in range(3):
                    st.write(f"**Durchgang {s_i+1}:**")
                    ca, cb = st.columns(2)
                    with ca:
                        w1 = [st.number_input(f"{t1_name} - S{s_i+1} W{w+1}", 0, 12, int(m["sets"][s_i]["w1"][w]), key=f"r2_{m_idx}_s{s_i}_w1_{w}") for w in range(4)]
                        m["sets"][s_i]["w1"] = w1
                    with cb:
                        w2 = [st.number_input(f"{t2_name} - S{s_i+1} W{w+1}", 0, 12, int(m["sets"][s_i]["w2"][w]), key=f"r2_{m_idx}_s{s_i}_w2_{w}") for w in range(4)]
                        m["sets"][s_i]["w2"] = w2
                    sum1, sum2 = sum(w1), sum(w2)
                    m["sets"][s_i]["winner"] = 1 if sum1 > sum2 else (2 if sum2 > sum1 else 0)

                if st.button("💾 Spielstand Runde 2 speichern"):
                    save_data()
                    st.success("✅ Spielstand Runde 2 gespeichert!")
                    st.rerun()

            elif r_choice == "Runde 3":
                m_idx = st.selectbox("R3-Spiel auswählen:", range(3), format_func=lambda x: f"R3 - Spiel {x+1}: {get_r3_match_teams(x)[0]} vs {get_r3_match_teams(x)[1]}")
                m = st.session_state.scores_r3[str(m_idx)]
                t1_name, t2_name, c1, c2 = get_r3_match_teams(m_idx)
                
                m["status"] = st.radio("Status R3:", ["Offen", "Wartend", "Live", "Beendet"], horizontal=True, index=["Offen", "Wartend", "Live", "Beendet"].index(m.get("status", "Offen")))
                
                for s_i in range(3):
                    ca, cb = st.columns(2)
                    with ca:
                        w1 = [st.number_input(f"{t1_name} - S{s_i+1} W{w+1}", 0, 12, int(m["sets"][s_i]["w1"][w]), key=f"r3_{m_idx}_s{s_i}_w1_{w}") for w in range(4)]
                        m["sets"][s_i]["w1"] = w1
                    with cb:
                        w2 = [st.number_input(f"{t2_name} - S{s_i+1} W{w+1}", 0, 12, int(m["sets"][s_i]["w2"][w]), key=f"r3_{m_idx}_s{s_i}_w2_{w}") for w in range(4)]
                        m["sets"][s_i]["w2"] = w2
                    m["sets"][s_i]["winner"] = 1 if sum(w1) > sum(w2) else (2 if sum(w2) > sum(w1) else 0)

                if st.button("💾 Spielstand Runde 3 speichern"):
                    save_data()
                    st.success("✅ Spielstand Runde 3 gespeichert!")
                    st.rerun()

            elif r_choice == "3er-Finale":
                st.write("#### Final-Ergebnisse (je 4 Würfe):")
                (f1, c1), (f2, c2), (f3, c3) = get_finalists()
                mf = st.session_state.scores_finale
                
                st.write(f"**1. {f1}:**")
                mf["t1_w"] = [st.number_input(f"{f1} - Wurf {w+1}", 0, 12, int(mf.get("t1_w",[0,0,0,0])[w]), key=f"fin_1_{w}") for w in range(4)]
                
                st.write(f"**2. {f2}:**")
                mf["t2_w"] = [st.number_input(f"{f2} - Wurf {w+1}", 0, 12, int(mf.get("t2_w",[0,0,0,0])[w]), key=f"fin_2_{w}") for w in range(4)]
                
                st.write(f"**3. {f3}:**")
                mf["t3_w"] = [st.number_input(f"{f3} - Wurf {w+1}", 0, 12, int(mf.get("t3_w",[0,0,0,0])[w]), key=f"fin_3_{w}") for w in range(4)]

                if st.button("💾 Finale speichern"):
                    save_data()
                    st.success("✅ Final-Ergebnisse gespeichert!")
                    st.rerun()

        # TAB 2: Durchsagen & Regeln
        with t_ann:
            st.write("### 📢 Durchsage & Regeln bearbeiten")
            st.session_state.announcement = st.text_input("Spontane Durchsage:", st.session_state.announcement)
            st.session_state.rules = st.text_area("Turnierregeln:", st.session_state.rules, height=200)
            if st.button("💾 Durchsage & Regeln speichern"):
                save_data()
                st.success("✅ Durchsage & Regeln gespeichert!")
                st.rerun()

        # TAB 3: Teams, Captains & Freilose
        with t_teams:
            st.write("### 👥 Teams, Captains & Auslosung")
            
            c_btn1, c_btn2 = st.columns(2)
            with c_btn1:
                if st.button("🎟️ Teams 21 bis 24 DIREKT als FREILOS setzen"):
                    for idx in range(20, 24):
                        st.session_state.teams[idx] = f"Freilos {idx-19}"
                        st.session_state.captains[idx] = "—"
                    save_data()
                    st.success("✅ Teams 21-24 als Freilos gesetzt!")
                    st.rerun()
                    
            with c_btn2:
                if st.button("🎲 1. Runde ZUFÄLLIG AUSLOSEN (Team & Captain gekoppelt)"):
                    pairs = list(zip(st.session_state.teams, st.session_state.captains))
                    random.shuffle(pairs)
                    st.session_state.teams = [p[0] for p in pairs]
                    st.session_state.captains = [p[1] for p in pairs]
                    save_data()
                    st.success("🎲 1. Runde erfolgreich ausgelost!")
                    st.rerun()
            
            st.write("---")
            for t_idx in range(24):
                col_t, col_c, col_f = st.columns([3, 3, 1])
                with col_t:
                    st.session_state.teams[t_idx] = st.text_input(f"Team {t_idx+1}", st.session_state.teams[t_idx], key=f"t_name_{t_idx}")
                with col_c:
                    st.session_state.captains[t_idx] = st.text_input(f"Captain {t_idx+1}", st.session_state.captains[t_idx], key=f"c_name_{t_idx}")
                with col_f:
                    st.write("")
                    st.write("")
                    if st.button("🎟️ Freilos", key=f"btn_free_{t_idx}"):
                        st.session_state.teams[t_idx] = f"Freilos {t_idx+1}"
                        st.session_state.captains[t_idx] = "—"
                        save_data()
                        st.rerun()

            if st.button("💾 alle Teamnamen & Captains speichern"):
                save_data()
                st.success("✅ Teams & Captains gespeichert!")
                st.rerun()

        # TAB 4: Logo & Branding
        with t_logo:
            st.write("### 🖼️ Vereinslogo hochladen")
            uploaded_file = st.file_uploader("Wähle ein Logo / Vereinswappen (PNG, JPG):", type=["png", "jpg", "jpeg"])
            if uploaded_file is not None:
                with open(LOGO_FILE, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                st.success("✅ Logo erfolgreich hochgeladen und gespeichert!")
                st.rerun()

        # TAB 5: Gefahrenzone / Reset
        with t_danger:
            st.write("### 🔄 Turnier zurücksetzen / Testen")
            
            if st.button("🚀 TURNIER OFFIZIELL STARTEN (Spiel 1 auf LIVE schalten)"):
                st.session_state.tournament_started = True
                st.session_state.scores_r1["0"]["status"] = "Live"
                if len(st.session_state.scores_r1) > 1:
                    st.session_state.scores_r1["1"]["status"] = "Wartend"
                save_data()
                st.success("🚀 Turnier offiziell gestartet! Spiel 1 ist LIVE.")
                st.rerun()
                
            st.write("---")
            if st.button("🔄 SPIELSTÄNDE ZURÜCKSETZEN (Teams & Paarungen BLEIBEN ERHALTEN)"):
                st.session_state.scores_r1 = {str(i): init_bo3_match() for i in range(12)}
                st.session_state.scores_r2 = {str(i): init_bo3_match() for i in range(6)}
                st.session_state.scores_r3 = {str(i): init_bo3_match() for i in range(3)}
                st.session_state.scores_finale = {"t1_w": [0,0,0,0], "t2_w": [0,0,0,0], "t3_w": [0,0,0,0], "status": "Offen"}
                save_data()
                st.success("✅ Alle Punkte & Durchgänge auf 0 zurückgesetzt! (Teams & Paarungen blieben erhalten)")
                st.rerun()

    elif pin_input != "":
        st.error("Falsche PIN! Bitte versuche es erneut.")
