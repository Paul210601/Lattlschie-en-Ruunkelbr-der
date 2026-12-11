import os
import json
import base64
import random
import streamlit as st

ADMIN_PIN = "1632"
DATA_FILE = "tournament_data.json"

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

DEFAULT_RULES = (
    "1. Best-of-3 pro Duell in den Runden 1 bis 3.\n"
    "2. 4 Würfe pro Durchgang (1-12 Punkte auf dem Lattl).\n"
    "3. Runde 1: 12 Duelle -> Sieger steigen in Runde 2 auf.\n"
    "4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.\n"
    "5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.\n"
    "6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.\n"
    "7. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl)."
)

def load_saved_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_current_data():
    data = {
        "teams": st.session_state.get("teams"),
        "captains": st.session_state.get("captains"),
        "announcement": st.session_state.get("announcement"),
        "rules": st.session_state.get("rules"),
        "scores_r1": st.session_state.get("scores_r1"),
        "scores_r2": st.session_state.get("scores_r2"),
        "scores_r3": st.session_state.get("scores_r3"),
        "scores_fin": st.session_state.get("scores_fin"),
        "custom_logo_b64": st.session_state.get("custom_logo_b64", "")
    }
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

saved = load_saved_data()

if "teams" not in st.session_state:
    st.session_state.teams = saved.get("teams", [f"Team {i+1}" for i in range(24)])
if "captains" not in st.session_state:
    st.session_state.captains = saved.get("captains", [f"Captain {i+1}" for i in range(24)])
if "announcement" not in st.session_state:
    st.session_state.announcement = saved.get("announcement", "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!")
if "rules" not in st.session_state:
    st.session_state.rules = saved.get("rules", DEFAULT_RULES)
if "custom_logo_b64" not in st.session_state:
    st.session_state.custom_logo_b64 = saved.get("custom_logo_b64", "")

# Initialisierung Spielstände R1, R2, R3, Finale
if "scores_r1" not in st.session_state:
    st.session_state.scores_r1 = saved.get("scores_r1", {
        str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"}
        for i in range(12)
    })
if "scores_r2" not in st.session_state:
    st.session_state.scores_r2 = saved.get("scores_r2", {
        str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"}
        for i in range(6)
    })
if "scores_r3" not in st.session_state:
    st.session_state.scores_r3 = saved.get("scores_r3", {
        str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"}
        for i in range(3)
    })
if "scores_fin" not in st.session_state:
    st.session_state.scores_fin = saved.get("scores_fin", {
        str(i): {"w": [0,0,0,0], "status": "Offen"}
        for i in range(3)
    })

# Hilfsfunktionen zur Bestimmung von Siegern
def get_r1_winner(match_idx):
    m = st.session_state.scores_r1.get(str(match_idx), {})
    t1 = st.session_state.teams[match_idx*2]
    c1 = st.session_state.captains[match_idx*2]
    t2 = st.session_state.teams[match_idx*2+1]
    c2 = st.session_state.captains[match_idx*2+1]
    
    # Automatisch wenn Freilos
    if "freilos" in t1.lower():
        return t2, c2, True
    if "freilos" in t2.lower():
        return t1, c1, True
        
    if m.get("status") == "Beendet":
        s1, s2 = sum(m.get("w1", [0]*4)), sum(m.get("w2", [0]*4))
        if s1 >= s2:
            return t1, c1, True
        else:
            return t2, c2, True
    return f"Sieger Spiel {match_idx+1}", "—", False

def get_r2_match_teams(m_idx):
    # m_idx = 0..5
    t1, c1, ready1 = get_r1_winner(m_idx*2)
    t2, c2, ready2 = get_r1_winner(m_idx*2+1)
    return (t1, c1, ready1), (t2, c2, ready2)

def get_r2_winner(match_idx):
    (t1, c1, r1), (t2, c2, r2) = get_r2_match_teams(match_idx)
    m = st.session_state.scores_r2.get(str(match_idx), {})
    if r1 and r2 and m.get("status") == "Beendet":
        s1, s2 = sum(m.get("w1", [0]*4)), sum(m.get("w2", [0]*4))
        if s1 >= s2:
            return t1, c1, True
        else:
            return t2, c2, True
    return f"Sieger R2-Spiel {match_idx+1}", "—", False

def get_r3_match_teams(m_idx):
    # m_idx = 0..2
    t1, c1, ready1 = get_r2_winner(m_idx*2)
    t2, c2, ready2 = get_r2_winner(m_idx*2+1)
    return (t1, c1, ready1), (t2, c2, ready2)

def get_r3_winner(match_idx):
    (t1, c1, r1), (t2, c2, r2) = get_r3_match_teams(match_idx)
    m = st.session_state.scores_r3.get(str(match_idx), {})
    if r1 and r2 and m.get("status") == "Beendet":
        s1, s2 = sum(m.get("w1", [0]*4)), sum(m.get("w2", [0]*4))
        if s1 >= s2:
            return t1, c1, True
        else:
            return t2, c2, True
    return f"Sieger R3-Spiel {match_idx+1}", "—", False

# Header
col_logo, col_head = st.columns([1, 4])
with col_logo:
    if st.session_state.custom_logo_b64:
        st.markdown(f'<img src="{st.session_state.custom_logo_b64}" style="max-width:110px; border-radius:10px;">', unsafe_allow_html=True)
    else:
        st.write("🥌")

with col_head:
    st.title("Runkelbrüder Wessum - Lattlschießen 2026")
    st.subheader("Live-Scoreboard & Turnierplan")

menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

if menu == "🏆 Live Scoreboard & Spiele":
    st.info(f"📢 **Spontaner Hinweis:** {st.session_state.announcement}")
    
    selected_round = st.radio(
        "Runde auswählen:",
        ["🔴 Runde 1 (12 Duelle)", "⚡ Runde 2 (6 Duelle)", "🔥 Runde 3 (3 Duelle)", "🏆 3er-Finale"],
        horizontal=True
    )
    
    if selected_round == "🔴 Runde 1 (12 Duelle)":
        st.write("### 🔴 Runde 1")
        for i in range(12):
            match = st.session_state.scores_r1.get(str(i), {})
            t1, t2 = st.session_state.teams[i*2], st.session_state.teams[i*2+1]
            c1, c2 = st.session_state.captains[i*2], st.session_state.captains[i*2+1]
            
            is_freilos = "freilos" in t1.lower() or "freilos" in t2.lower()
            status = "Beendet (Freilos)" if is_freilos else match.get("status", "Offen")
            
            if status == "Live":
                badge = '<span class="status-badge-live">🔴 LIVE</span>'
            elif status == "Wartend":
                badge = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
            elif "Beendet" in status:
                badge = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                badge = '<span>⚪ Offen</span>'
                
            sum1, sum2 = sum(match.get("w1", [0]*4)), sum(match.get("w2", [0]*4))
            
            with st.expander(f"Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {badge}", unsafe_allow_html=True)
                c_a, c_b = st.columns(2)
                with c_a:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    w_str = " - ".join(map(str, match.get("w1", [0]*4)))
                    st.write(f"Würfe: `{w_str}` | **Gesamt: {sum1} Pkt.**")
                with c_b:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    w_str = " - ".join(map(str, match.get("w2", [0]*4)))
                    st.write(f"Würfe: `{w_str}` | **Gesamt: {sum2} Pkt.**")

    elif selected_round == "⚡ Runde 2 (6 Duelle)":
        st.write("### ⚡ Runde 2 (6 Duelle)")
        for i in range(6):
            (t1, c1, r1), (t2, c2, r2) = get_r2_match_teams(i)
            match = st.session_state.scores_r2.get(str(i), {})
            status = match.get("status", "Offen")
            
            if status == "Live":
                badge = '<span class="status-badge-live">🔴 LIVE</span>'
            elif status == "Wartend":
                badge = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
            elif status == "Beendet":
                badge = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                badge = '<span>⚪ Offen</span>'
                
            sum1, sum2 = sum(match.get("w1", [0]*4)), sum(match.get("w2", [0]*4))
            
            with st.expander(f"R2 - Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {badge}", unsafe_allow_html=True)
                c_a, c_b = st.columns(2)
                with c_a:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    if r1 and r2:
                        w_str = " - ".join(map(str, match.get("w1", [0]*4)))
                        st.write(f"Würfe: `{w_str}` | **Gesamt: {sum1} Pkt.**")
                    else:
                        st.write("*(Wartet auf Sieger aus Runde 1)*")
                with c_b:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    if r1 and r2:
                        w_str = " - ".join(map(str, match.get("w2", [0]*4)))
                        st.write(f"Würfe: `{w_str}` | **Gesamt: {sum2} Pkt.**")
                    else:
                        st.write("*(Wartet auf Sieger aus Runde 1)*")

    elif selected_round == "🔥 Runde 3 (3 Duelle)":
        st.write("### 🔥 Runde 3 (3 Duelle)")
        for i in range(3):
            (t1, c1, r1), (t2, c2, r2) = get_r3_match_teams(i)
            match = st.session_state.scores_r3.get(str(i), {})
            status = match.get("status", "Offen")
            
            if status == "Live":
                badge = '<span class="status-badge-live">🔴 LIVE</span>'
            elif status == "Wartend":
                badge = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
            elif status == "Beendet":
                badge = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                badge = '<span>⚪ Offen</span>'
                
            sum1, sum2 = sum(match.get("w1", [0]*4)), sum(match.get("w2", [0]*4))
            
            with st.expander(f"R3 - Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {badge}", unsafe_allow_html=True)
                c_a, c_b = st.columns(2)
                with c_a:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    if r1 and r2:
                        w_str = " - ".join(map(str, match.get("w1", [0]*4)))
                        st.write(f"Würfe: `{w_str}` | **Gesamt: {sum1} Pkt.**")
                    else:
                        st.write("*(Wartet auf Sieger aus Runde 2)*")
                with c_b:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    if r1 and r2:
                        w_str = " - ".join(map(str, match.get("w2", [0]*4)))
                        st.write(f"Würfe: `{w_str}` | **Gesamt: {sum2} Pkt.**")
                    else:
                        st.write("*(Wartet auf Sieger aus Runde 2)*")

    elif selected_round == "🏆 3er-Finale":
        st.write("### 🏆 3er-Finale")
        fin_teams = []
        for i in range(3):
            t, c, r = get_r3_winner(i)
            fin_teams.append((t, c, r))
            
        for i in range(3):
            t, c, r = fin_teams[i]
            m = st.session_state.scores_fin.get(str(i), {})
            sum_p = sum(m.get("w", [0]*4))
            with st.expander(f"Finalist {i+1}: {t}", expanded=True):
                st.markdown(f"**🎗️ {t}** *(Capt. {c})*")
                if r:
                    w_str = " - ".join(map(str, m.get("w", [0]*4)))
                    st.write(f"Würfe: `{w_str}` | **Gesamt: {sum_p} Pkt.**")
                else:
                    st.write("*(Wartet auf Qualifikation aus Runde 3)*")

elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=240, disabled=True)

elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        tab_admin1, tab_admin2, tab_admin3, tab_admin4 = st.tabs([
            "🎮 Spiele & Punkte", 
            "👥 Teams, Captains & Freilose", 
            "📢 Durchsage & Regeln", 
            "🖼️ Logo & Reset"
        ])
        
        with tab_admin1:
            st.write("### 🥌 Spielstände eintragen")
            r_sel = st.radio("Runde wählen:", ["Runde 1", "Runde 2", "Runde 3", "3er-Finale"], horizontal=True)
            
            if r_sel == "Runde 1":
                m_idx = st.selectbox(
                    "Spiel auswählen:",
                    range(12),
                    format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs {st.session_state.teams[x*2+1]}"
                )
                m = st.session_state.scores_r1.get(str(m_idx), {"w1":[0]*4, "w2":[0]*4, "status":"Offen"})
                t1_n, t2_n = st.session_state.teams[m_idx*2], st.session_state.teams[m_idx*2+1]
                
                st.write(f"**Status für Spiel {m_idx+1}:**")
                stat_opts = ["Offen", "Wartend", "Live", "Beendet"]
                cur_stat = m.get("status", "Offen")
                new_stat = st.radio("Status:", stat_opts, horizontal=True, index=stat_opts.index(cur_stat) if cur_stat in stat_opts else 0)
                
                col_w1, col_w2 = st.columns(2)
                with col_w1:
                    st.write(f"**{t1_n}** Würfe:")
                    nw1 = [st.number_input(f"{t1_n} W{j+1}", 0, 12, int(m.get("w1",[0]*4)[j]), key=f"r1_w1_{m_idx}_{j}") for j in range(4)]
                with col_w2:
                    st.write(f"**{t2_n}** Würfe:")
                    nw2 = [st.number_input(f"{t2_n} W{j+1}", 0, 12, int(m.get("w2",[0]*4)[j]), key=f"r1_w2_{m_idx}_{j}") for j in range(4)]
                    
                if st.button("💾 Spielstand Runde 1 speichern"):
                    st.session_state.scores_r1[str(m_idx)] = {"w1": nw1, "w2": nw2, "status": new_stat}
                    save_current_data()
                    st.success("Erfolgreich gespeichert!")
                    st.rerun()

            elif r_sel == "Runde 2":
                m_idx = st.selectbox(
                    "Spiel auswählen (Runde 2):",
                    range(6),
                    format_func=lambda x: f"R2 - Spiel {x+1}: {get_r2_match_teams(x)[0][0]} vs {get_r2_match_teams(x)[1][0]}"
                )
                m = st.session_state.scores_r2.get(str(m_idx), {"w1":[0]*4, "w2":[0]*4, "status":"Offen"})
                (t1_n, _, r1), (t2_n, _, r2) = get_r2_match_teams(m_idx)
                
                stat_opts = ["Offen", "Wartend", "Live", "Beendet"]
                cur_stat = m.get("status", "Offen")
                new_stat = st.radio("Status R2:", stat_opts, horizontal=True, index=stat_opts.index(cur_stat) if cur_stat in stat_opts else 0)
                
                col_w1, col_w2 = st.columns(2)
                with col_w1:
                    st.write(f"**{t1_n}** Würfe:")
                    nw1 = [st.number_input(f"{t1_n} W{j+1}", 0, 12, int(m.get("w1",[0]*4)[j]), key=f"r2_w1_{m_idx}_{j}") for j in range(4)]
                with col_w2:
                    st.write(f"**{t2_n}** Würfe:")
                    nw2 = [st.number_input(f"{t2_n} W{j+1}", 0, 12, int(m.get("w2",[0]*4)[j]), key=f"r2_w2_{m_idx}_{j}") for j in range(4)]
                    
                if st.button("💾 Spielstand Runde 2 speichern"):
                    st.session_state.scores_r2[str(m_idx)] = {"w1": nw1, "w2": nw2, "status": new_stat}
                    save_current_data()
                    st.success("Erfolgreich gespeichert!")
                    st.rerun()

            elif r_sel == "Runde 3":
                m_idx = st.selectbox(
                    "Spiel auswählen (Runde 3):",
                    range(3),
                    format_func=lambda x: f"R3 - Spiel {x+1}: {get_r3_match_teams(x)[0][0]} vs {get_r3_match_teams(x)[1][0]}"
                )
                m = st.session_state.scores_r3.get(str(m_idx), {"w1":[0]*4, "w2":[0]*4, "status":"Offen"})
                (t1_n, _, r1), (t2_n, _, r2) = get_r3_match_teams(m_idx)
                
                stat_opts = ["Offen", "Wartend", "Live", "Beendet"]
                cur_stat = m.get("status", "Offen")
                new_stat = st.radio("Status R3:", stat_opts, horizontal=True, index=stat_opts.index(cur_stat) if cur_stat in stat_opts else 0)
                
                col_w1, col_w2 = st.columns(2)
                with col_w1:
                    st.write(f"**{t1_n}** Würfe:")
                    nw1 = [st.number_input(f"{t1_n} W{j+1}", 0, 12, int(m.get("w1",[0]*4)[j]), key=f"r3_w1_{m_idx}_{j}") for j in range(4)]
                with col_w2:
                    st.write(f"**{t2_n}** Würfe:")
                    nw2 = [st.number_input(f"{t2_n} W{j+1}", 0, 12, int(m.get("w2",[0]*4)[j]), key=f"r3_w2_{m_idx}_{j}") for j in range(4)]
                    
                if st.button("💾 Spielstand Runde 3 speichern"):
                    st.session_state.scores_r3[str(m_idx)] = {"w1": nw1, "w2": nw2, "status": new_stat}
                    save_current_data()
                    st.success("Erfolgreich gespeichert!")
                    st.rerun()

            elif r_sel == "3er-Finale":
                f_idx = st.selectbox(
                    "Finalist auswählen:",
                    range(3),
                    format_func=lambda x: f"Finalist {x+1}: {get_r3_winner(x)[0]}"
                )
                m = st.session_state.scores_fin.get(str(f_idx), {"w":[0]*4, "status":"Offen"})
                t_n, _, _ = get_r3_winner(f_idx)
                
                st.write(f"**{t_n}** Würfe im Finale:")
                nw = [st.number_input(f"{t_n} W{j+1}", 0, 12, int(m.get("w",[0]*4)[j]), key=f"fin_w_{f_idx}_{j}") for j in range(4)]
                
                if st.button("💾 Finalstand speichern"):
                    st.session_state.scores_fin[str(f_idx)] = {"w": nw, "status": "Beendet"}
                    save_current_data()
                    st.success("Erfolgreich gespeichert!")
                    st.rerun()

        with tab_admin2:
            st.write("### 👥 Teams & Captains verwalten")
            
            if st.button("🎲 1. RUNDE ZUFÄLLIG AUSLOSEN (TEAM & CAPTAIN BLEIBEN PAAR)"):
                pairs = list(zip(st.session_state.teams, st.session_state.captains))
                random.shuffle(pairs)
                st.session_state.teams = [p[0] for p in pairs]
                st.session_state.captains = [p[1] for p in pairs]
                save_current_data()
                st.success("1. Runde erfolgreich ausgelost!")
                st.rerun()
                
            if st.button("🎟️ Teams 21-24 als FREILOS setzen"):
                for idx in range(20, 24):
                    st.session_state.teams[idx] = f"Freilos {idx-19}"
                    st.session_state.captains[idx] = "—"
                save_current_data()
                st.success("Teams 21 bis 24 wurden als Freilos gesetzt!")
                st.rerun()
                
            st.write("---")
            for t_idx in range(24):
                c_a, c_b, c_c = st.columns([2, 2, 1])
                with c_a:
                    st.session_state.teams[t_idx] = st.text_input(f"Team {t_idx+1} Name", st.session_state.teams[t_idx], key=f"t_name_{t_idx}")
                with c_b:
                    st.session_state.captains[t_idx] = st.text_input(f"Team {t_idx+1} Captain", st.session_state.captains[t_idx], key=f"c_name_{t_idx}")
                with c_c:
                    st.write("")
                    st.write("")
                    if st.button("🎟️ Freilos", key=f"btn_fl_{t_idx}"):
                        st.session_state.teams[t_idx] = f"Freilos {t_idx+1}"
                        st.session_state.captains[t_idx] = "—"
                        save_current_data()
                        st.rerun()
                        
            if st.button("💾 Alle Teamnamen & Captains speichern"):
                save_current_data()
                st.success("Teamdaten erfolgreich gespeichert!")
                st.rerun()

        with tab_admin3:
            st.write("### 📢 Spontane Durchsage ändern")
            st.session_state.announcement = st.text_input("Neue Durchsage:", st.session_state.announcement)
            
            st.write("### 📜 Regeltext anpassen")
            st.session_state.rules = st.text_area("Regeln bearbeiten:", st.session_state.rules, height=200)
            
            if st.button("💾 Durchsage & Regeln speichern"):
                save_current_data()
                st.success("Durchsage & Regeln gespeichert!")
                st.rerun()

        with tab_admin4:
            st.write("### 🖼️ Logo hochladen")
            uploaded_logo = st.file_uploader("Vereinslogo hochladen (PNG/JPG):", type=["png", "jpg", "jpeg"])
            if uploaded_logo is not None:
                bytes_data = uploaded_logo.read()
                b64 = base64.b64encode(bytes_data).decode("utf-8")
                mime = uploaded_logo.type
                st.session_state.custom_logo_b64 = f"data:{mime};base64,{b64}"
                save_current_data()
                st.success("Logo erfolgreich hochgeladen und gespeichert!")
                st.rerun()
                
            st.write("---")
            st.write("### 🔄 Gefahrenzone / Turnier zurücksetzen")
            if st.button("🔄 SPIELSTÄNDE ZURÜCKSETZEN (TEAMS & PAARUNGEN BEHALTEN)"):
                st.session_state.scores_r1 = {str(i): {"w1":[0]*4, "w2":[0]*4, "status":"Offen"} for i in range(12)}
                st.session_state.scores_r2 = {str(i): {"w1":[0]*4, "w2":[0]*4, "status":"Offen"} for i in range(6)}
                st.session_state.scores_r3 = {str(i): {"w1":[0]*4, "w2":[0]*4, "status":"Offen"} for i in range(3)}
                st.session_state.scores_fin = {str(i): {"w":[0]*4, "status":"Offen"} for i in range(3)}
                save_current_data()
                st.success("Alle Spielstände wurden auf 0 zurückgesetzt!")
                st.rerun()
