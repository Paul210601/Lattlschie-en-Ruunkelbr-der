import streamlit as st
import json
import os
import random
import base64

# =========================================================
# 🔑 ADMIN-PASSWORT:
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
    .set-winner { color: #2e7d32; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

DEFAULT_RULES = (
    "1. Best-of-3 pro Duell in den Runden 1 bis 3 (Wer zuerst 2 Durchgänge gewinnt, ist weiter).\n"
    "2. Jedes Team hat pro Durchgang 4 Würfe (1-12 Punkte auf dem Lattl).\n"
    "3. Runde 1: 12 Duelle (24 Teams) -> Sieger steigen in Runde 2 auf.\n"
    "4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.\n"
    "5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.\n"
    "6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.\n"
    "7. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl)."
)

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
        "custom_logo_b64": st.session_state.custom_logo_b64,
        "scores_r1": st.session_state.scores_r1,
        "scores_r2": st.session_state.scores_r2,
        "scores_r3": st.session_state.scores_r3,
        "scores_fin": st.session_state.scores_fin,
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

saved = load_data()

# Session State Init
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

# Helper Match Init Best-of-3 (3 Durchgänge d1, d2, d3 mit je 4 Würfen für t1 & t2)
def init_bo3_matches(count):
    return {
        i: {
            "status": "Offen",
            "d1": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
            "d2": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
            "d3": {"w1": [0,0,0,0], "w2": [0,0,0,0]}
        }
        for i in range(count)
    }

if "scores_r1" not in st.session_state:
    st.session_state.scores_r1 = saved.get("scores_r1", init_bo3_matches(12))
if "scores_r2" not in st.session_state:
    st.session_state.scores_r2 = saved.get("scores_r2", init_bo3_matches(6))
if "scores_r3" not in st.session_state:
    st.session_state.scores_r3 = saved.get("scores_r3", init_bo3_matches(3))
if "scores_fin" not in st.session_state:
    st.session_state.scores_fin = saved.get("scores_fin", {
        i: {"w": [0,0,0,0], "status": "Offen"} for i in range(3)
    })

# Auswertung eines Best-of-3 Duells
def eval_bo3_match(match):
    sets_t1, sets_t2 = 0, 0
    details = []
    for s_idx, s_key in enumerate(["d1", "d2", "d3"]):
        d = match.get(s_key, {"w1": [0,0,0,0], "w2": [0,0,0,0]})
        s1, s2 = sum(d["w1"]), sum(d["w2"])
        if s1 == 0 and s2 == 0:
            details.append({"set": s_idx+1, "s1": 0, "s2": 0, "winner": 0})
            continue
        if s1 > s2:
            sets_t1 += 1
            details.append({"set": s_idx+1, "s1": s1, "s2": s2, "winner": 1})
        elif s2 > s1:
            sets_t2 += 1
            details.append({"set": s_idx+1, "s1": s1, "s2": s2, "winner": 2})
        else:
            details.append({"set": s_idx+1, "s1": s1, "s2": s2, "winner": 0})
            
    if sets_t1 >= 2:
        winner = 1
    elif sets_t2 >= 2:
        winner = 2
    elif sets_t1 > sets_t2 and match.get("status") == "Beendet":
        winner = 1
    elif sets_t2 > sets_t1 and match.get("status") == "Beendet":
        winner = 2
    else:
        winner = 0
    return sets_t1, sets_t2, winner, details

# Get Round 2 Teams from Round 1
def get_r2_teams():
    r2_teams = []
    for i in range(6):
        m1 = st.session_state.scores_r1[i*2]
        m2 = st.session_state.scores_r1[i*2+1]
        
        # Match 1
        t1_a, t1_b = st.session_state.teams[i*4], st.session_state.teams[i*4+1]
        c1_a, c1_b = st.session_state.captains[i*4], st.session_state.captains[i*4+1]
        
        if "freilos" in t1_a.lower():
            w1_name, w1_capt = t1_b, c1_b
        elif "freilos" in t1_b.lower():
            w1_name, w1_capt = t1_a, c1_a
        else:
            _, _, win1, _ = eval_bo3_match(m1)
            if win1 == 1:
                w1_name, w1_capt = t1_a, c1_a
            elif win1 == 2:
                w1_name, w1_capt = t1_b, c1_b
            else:
                w1_name, w1_capt = f"Sieger Spiel {i*2+1}", "—"

        # Match 2
        t2_a, t2_b = st.session_state.teams[i*4+2], st.session_state.teams[i*4+3]
        c2_a, c2_b = st.session_state.captains[i*4+2], st.session_state.captains[i*4+3]
        
        if "freilos" in t2_a.lower():
            w2_name, w2_capt = t2_b, c2_b
        elif "freilos" in t2_b.lower():
            w2_name, w2_capt = t2_a, c2_a
        else:
            _, _, win2, _ = eval_bo3_match(m2)
            if win2 == 1:
                w2_name, w2_capt = t2_a, c2_a
            elif win2 == 2:
                w2_name, w2_capt = t2_b, c2_b
            else:
                w2_name, w2_capt = f"Sieger Spiel {i*2+2}", "—"
                
        r2_teams.append((w1_name, w1_capt, w2_name, w2_capt))
    return r2_teams

# Get Round 3 Teams from Round 2
def get_r3_teams():
    r2_info = get_r2_teams()
    r3_teams = []
    for i in range(3):
        m1 = st.session_state.scores_r2[i*2]
        m2 = st.session_state.scores_r2[i*2+1]
        
        t1_a, c1_a, t1_b, c1_b = r2_info[i*2]
        t2_a, c2_a, t2_b, c2_b = r2_info[i*2+1]
        
        _, _, win1, _ = eval_bo3_match(m1)
        if win1 == 1:
            w1_name, w1_capt = t1_a, c1_a
        elif win1 == 2:
            w1_name, w1_capt = t1_b, c1_b
        else:
            w1_name, w1_capt = f"Sieger R2-Spiel {i*2+1}", "—"
            
        _, _, win2, _ = eval_bo3_match(m2)
        if win2 == 1:
            w2_name, w2_capt = t2_a, c2_a
        elif win2 == 2:
            w2_name, w2_capt = t2_b, c2_b
        else:
            w2_name, w2_capt = f"Sieger R2-Spiel {i*2+2}", "—"
            
        r3_teams.append((w1_name, w1_capt, w2_name, w2_capt))
    return r3_teams

# Get Finale Teams from Round 3
def get_finale_teams():
    r3_info = get_r3_teams()
    fin_teams = []
    for i in range(3):
        m = st.session_state.scores_r3[i]
        t_a, c_a, t_b, c_b = r3_info[i]
        _, _, win, _ = eval_bo3_match(m)
        if win == 1:
            fin_teams.append((t_a, c_a))
        elif win == 2:
            fin_teams.append((t_b, c_b))
        else:
            fin_teams.append((f"Finalist {i+1} (Sieger R3-Spiel {i+1})", "—"))
    return fin_teams

# HEADER & BRANDING
header_col1, header_col2 = st.columns([1, 4])
with header_col1:
    if st.session_state.custom_logo_b64:
        st.markdown(f'<img src="{st.session_state.custom_logo_b64}" width="120">', unsafe_allow_html=True)
    else:
        st.markdown("<h1>🥌</h1>", unsafe_allow_html=True)
with header_col2:
    st.title("Runkelbrüder Wessum - Lattlschießen 2026")
    st.subheader("Offizielle Turnier-App & Live Scoreboard")

menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

# 1. LIVE SCOREBOARD & SPIELE
if menu == "🏆 Live Scoreboard & Spiele":
    st.info(f"📢 **Durchsage:** {st.session_state.announcement}")
    
    round_tab = st.radio(
        "Runde auswählen:",
        ["🔴 Runde 1 (12 Duelle)", "⚡ Runde 2 (6 Duelle)", "🔥 Runde 3 (3 Duelle)", "🏆 3er-Finale"],
        horizontal=True
    )
    
    if round_tab == "🔴 Runde 1 (12 Duelle)":
        st.write("### 🔴 Runde 1 (Best-of-3 Duelle)")
        for i in range(12):
            match = st.session_state.scores_r1[i]
            t1, t2 = st.session_state.teams[i*2], st.session_state.teams[i*2+1]
            c1, c2 = st.session_state.captains[i*2], st.session_state.captains[i*2+1]
            
            is_freilos = "freilos" in t1.lower() or "freilos" in t2.lower()
            status = match["status"]
            
            s1, s2, win, details = eval_bo3_match(match)
            
            if is_freilos:
                status_html = '<span class="status-badge-beendet">✅ FREILOS (AUTOWIN)</span>'
            elif status == "Live":
                status_html = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
            elif status == "Wartend":
                status_html = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
            elif status == "Beendet":
                status_html = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                status_html = '<span>⚪ Offen</span>'
                
            with st.expander(f"Spiel {i+1}: {t1} ({s1}) vs. {t2} ({s2}) — Best-of-3", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {status_html}", unsafe_allow_html=True)
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    st.write(f"Gewonnene Durchgänge (Sets): **{s1}**")
                with col_b:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    st.write(f"Gewonnene Durchgänge (Sets): **{s2}**")
                
                st.write("**Durchgänge (Best of 3):**")
                for d_info in details:
                    set_num = d_info["set"]
                    pts1, pts2 = d_info["s1"], d_info["s2"]
                    if pts1 == 0 and pts2 == 0:
                        st.caption(f"Durchgang {set_num}: Noch nicht gespielt")
                    else:
                        w_txt = t1 if d_info["winner"] == 1 else (t2 if d_info["winner"] == 2 else "Unentschieden")
                        st.write(f"• **Durchgang {set_num}:** {t1} **{pts1}** : **{pts2}** {t2}  ➜  *Sieger: {w_txt}*")

    elif round_tab == "⚡ Runde 2 (6 Duelle)":
        st.write("### ⚡ Runde 2 (6 Duelle — Best-of-3)")
        r2_info = get_r2_teams()
        for i in range(6):
            match = st.session_state.scores_r2[i]
            t1, c1, t2, c2 = r2_info[i]
            s1, s2, win, details = eval_bo3_match(match)
            status = match["status"]
            
            with st.expander(f"Runde 2 — Spiel {i+1}: {t1} ({s1}) vs. {t2} ({s2})", expanded=(status=="Live")):
                st.write(f"**{t1}** (Capt. {c1}) vs. **{t2}** (Capt. {c2})")
                st.write(f"Sätze: **{t1} {s1} : {s2} {t2}**")
                for d_info in details:
                    set_num = d_info["set"]
                    pts1, pts2 = d_info["s1"], d_info["s2"]
                    if pts1 > 0 or pts2 > 0:
                        st.write(f"• Durchgang {set_num}: {pts1} : {pts2}")

    elif round_tab == "🔥 Runde 3 (3 Duelle)":
        st.write("### 🔥 Runde 3 (3 Duelle — Best-of-3)")
        r3_info = get_r3_teams()
        for i in range(3):
            match = st.session_state.scores_r3[i]
            t1, c1, t2, c2 = r3_info[i]
            s1, s2, win, details = eval_bo3_match(match)
            status = match["status"]
            
            with st.expander(f"Runde 3 — Spiel {i+1}: {t1} ({s1}) vs. {t2} ({s2})", expanded=(status=="Live")):
                st.write(f"**{t1}** (Capt. {c1}) vs. **{t2}** (Capt. {c2})")
                st.write(f"Sätze: **{t1} {s1} : {s2} {t2}**")
                for d_info in details:
                    set_num = d_info["set"]
                    pts1, pts2 = d_info["s1"], d_info["s2"]
                    if pts1 > 0 or pts2 > 0:
                        st.write(f"• Durchgang {set_num}: {pts1} : {pts2}")

    elif round_tab == "🏆 3er-Finale":
        st.write("### 🏆 Das Große 3er-Finale")
        fin_info = get_finale_teams()
        scores = [sum(st.session_state.scores_fin[i]["w"]) for i in range(3)]
        
        for i in range(3):
            t_name, c_name = fin_info[i]
            st.markdown(f"#### Platz / Team {i+1}: **{t_name}** *(Capt. {c_name})*")
            w_str = " - ".join(map(str, st.session_state.scores_fin[i]["w"]))
            st.write(f"Würfe (4x): `{w_str}` | **Gesamtsumme: {scores[i]} Pkt.**")
            st.write("---")

# 2. REGELN & DURCHSAGEN
elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regeln", st.session_state.rules, height=220, disabled=True)

# 3. ADMIN BEREICH
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich eingeloggt!")
        
        tab_admin1, tab_admin2, tab_admin3, tab_admin4, tab_admin5 = st.tabs([
            "🎮 Spiele & Punkte (Best-of-3)",
            "👥 Teams, Captains & Freilose",
            "🎲 Auslosung & Reset",
            "📢 Durchsagen & Regeln",
            "🖼️ Logo Upload"
        ])
        
        with tab_admin1:
            st.write("### 🥌 Spielstände eintragen (Best-of-3 / Finale)")
            sel_round = st.selectbox("Runde auswählen:", ["Runde 1 (12 Duelle)", "Runde 2 (6 Duelle)", "Runde 3 (3 Duelle)", "3er-Finale"])
            
            if sel_round == "Runde 1 (12 Duelle)":
                m_idx = st.selectbox("Duell auswählen:", range(12), format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs {st.session_state.teams[x*2+1]}")
                match = st.session_state.scores_r1[m_idx]
                t1_name, t2_name = st.session_state.teams[m_idx*2], st.session_state.teams[m_idx*2+1]
                
                status_opts = ["Offen", "Wartend", "Live", "Beendet"]
                match["status"] = st.radio("Spiel-Status:", status_opts, horizontal=True, index=status_opts.index(match["status"]) if match["status"] in status_opts else 0)
                
                st.write("#### 🎯 Durchgänge (Sets) eintragen (je 4 Würfe pro Team):")
                set_sel = st.tabs(["Durchgang 1", "Durchgang 2", "Durchgang 3 (falls nötig)"])
                
                for s_i, s_k in enumerate(["d1", "d2", "d3"]):
                    with set_sel[s_i]:
                        col_x, col_y = st.columns(2)
                        with col_x:
                            st.write(f"**{t1_name}** Würfe:")
                            w1 = []
                            for w_j in range(4):
                                v = st.number_input(f"{t1_name} - D{s_i+1} Wurf {w_j+1}", 0, 12, int(match[s_k]["w1"][w_j]), key=f"r1_{m_idx}_{s_k}_w1_{w_j}")
                                w1.append(v)
                            match[s_k]["w1"] = w1
                        with col_y:
                            st.write(f"**{t2_name}** Würfe:")
                            w2 = []
                            for w_j in range(4):
                                v = st.number_input(f"{t2_name} - D{s_i+1} Wurf {w_j+1}", 0, 12, int(match[s_k]["w2"][w_j]), key=f"r1_{m_idx}_{s_k}_w2_{w_j}")
                                w2.append(v)
                            match[s_k]["w2"] = w2

                if st.button("💾 Spielstand Runde 1 speichern"):
                    save_data()
                    st.success("✅ Spielstand gespeichert!")
                    st.rerun()

            elif sel_round == "Runde 2 (6 Duelle)":
                r2_info = get_r2_teams()
                m_idx = st.selectbox("Runde 2 Duell auswählen:", range(6), format_func=lambda x: f"R2 Spiel {x+1}: {r2_info[x][0]} vs {r2_info[x][2]}")
                match = st.session_state.scores_r2[m_idx]
                t1_name, t2_name = r2_info[m_idx][0], r2_info[m_idx][2]
                
                for s_i, s_k in enumerate(["d1", "d2", "d3"]):
                    st.write(f"**Durchgang {s_i+1}:**")
                    col_x, col_y = st.columns(2)
                    with col_x:
                        w1 = [st.number_input(f"{t1_name} D{s_i+1} W{w_j+1}", 0, 12, int(match[s_k]["w1"][w_j]), key=f"r2_{m_idx}_{s_k}_w1_{w_j}") for w_j in range(4)]
                        match[s_k]["w1"] = w1
                    with col_y:
                        w2 = [st.number_input(f"{t2_name} D{s_i+1} W{w_j+1}", 0, 12, int(match[s_k]["w2"][w_j]), key=f"r2_{m_idx}_{s_k}_w2_{w_j}") for w_j in range(4)]
                        match[s_k]["w2"] = w2
                        
                if st.button("💾 Spielstand Runde 2 speichern"):
                    save_data()
                    st.success("✅ Spielstand gespeichert!")
                    st.rerun()

            elif sel_round == "Runde 3 (3 Duelle)":
                r3_info = get_r3_teams()
                m_idx = st.selectbox("Runde 3 Duell auswählen:", range(3), format_func=lambda x: f"R3 Spiel {x+1}: {r3_info[x][0]} vs {r3_info[x][2]}")
                match = st.session_state.scores_r3[m_idx]
                t1_name, t2_name = r3_info[m_idx][0], r3_info[m_idx][2]
                
                for s_i, s_k in enumerate(["d1", "d2", "d3"]):
                    st.write(f"**Durchgang {s_i+1}:**")
                    col_x, col_y = st.columns(2)
                    with col_x:
                        w1 = [st.number_input(f"{t1_name} D{s_i+1} W{w_j+1}", 0, 12, int(match[s_k]["w1"][w_j]), key=f"r3_{m_idx}_{s_k}_w1_{w_j}") for w_j in range(4)]
                        match[s_k]["w1"] = w1
                    with col_y:
                        w2 = [st.number_input(f"{t2_name} D{s_i+1} W{w_j+1}", 0, 12, int(match[s_k]["w2"][w_j]), key=f"r3_{m_idx}_{s_k}_w2_{w_j}") for w_j in range(4)]
                        match[s_k]["w2"] = w2
                        
                if st.button("💾 Spielstand Runde 3 speichern"):
                    save_data()
                    st.success("✅ Spielstand gespeichert!")
                    st.rerun()

            elif sel_round == "3er-Finale":
                fin_info = get_finale_teams()
                st.write("#### 🏆 3er-Finale Würfe eintragen:")
                for i in range(3):
                    t_name, c_name = fin_info[i]
                    st.write(f"**{t_name}** *(Capt. {c_name})*:")
                    w_list = []
                    col_w = st.columns(4)
                    for j in range(4):
                        with col_w[j]:
                            v = st.number_input(f"{t_name} Wurf {j+1}", 0, 12, int(st.session_state.scores_fin[i]["w"][j]), key=f"fin_{i}_{j}")
                            w_list.append(v)
                    st.session_state.scores_fin[i]["w"] = w_list
                    
                if st.button("💾 Finalstand speichern"):
                    save_data()
                    st.success("✅ Finalstand gespeichert!")
                    st.rerun()

        with tab_admin2:
            st.write("### 👥 Teams, Captains & Freilose bearbeiten")
            
            if st.button("🎟️ TEAMS 21 BIS 24 DIREKT ALS FREILOS SETZEN"):
                for idx in range(20, 24):
                    st.session_state.teams[idx] = f"Freilos {idx-19}"
                    st.session_state.captains[idx] = "—"
                save_data()
                st.success("✅ Teams 21-24 als Freilose gesetzt!")
                st.rerun()
                
            st.write("---")
            for t_idx in range(24):
                col1, col2, col3 = st.columns([2, 2, 1])
                with col1:
                    st.session_state.teams[t_idx] = st.text_input(f"Team {t_idx+1} Name", st.session_state.teams[t_idx], key=f"t_name_{t_idx}")
                with col2:
                    st.session_state.captains[t_idx] = st.text_input(f"Team {t_idx+1} Captain", st.session_state.captains[t_idx], key=f"c_name_{t_idx}")
                with col3:
                    st.write("")
                    st.write("")
                    def set_freilos(i=t_idx):
                        st.session_state.teams[i] = f"Freilos {i+1}"
                        st.session_state.captains[i] = "—"
                        save_data()
                    st.button("🎟️ Freilos", key=f"fl_btn_{t_idx}", on_click=set_freilos)

            if st.button("💾 TEAMNAMEN & CAPTAINS SPEICHERN"):
                save_data()
                st.success("✅ Teams & Captains gespeichert!")
                st.rerun()

        with tab_admin3:
            st.write("### 🎲 Auslosung & Reset")
            
            def draw_round1():
                pairs = list(zip(st.session_state.teams, st.session_state.captains))
                random.shuffle(pairs)
                st.session_state.teams = [p[0] for p in pairs]
                st.session_state.captains = [p[1] for p in pairs]
                save_data()
                
            st.button("🎲 1. RUNDE ZUFÄLLIG AUSLOSEN (TEAM & CAPTAIN BLEIBEN PAAR)", on_click=draw_round1)
            
            st.write("---")
            st.write("### 🔄 Turnier zurücksetzen (Punkte auf 0)")
            def reset_scores():
                st.session_state.scores_r1 = init_bo3_matches(12)
                st.session_state.scores_r2 = init_bo3_matches(6)
                st.session_state.scores_r3 = init_bo3_matches(3)
                st.session_state.scores_fin = {i: {"w": [0,0,0,0], "status": "Offen"} for i in range(3)}
                save_data()
                
            st.button("🔄 ALLE SPIELSTÄNDE AUF 0 ZURÜCKSETZEN", on_click=reset_scores)

        with tab_admin4:
            st.write("### 📢 Durchsage & Regeln")
            st.session_state.announcement = st.text_input("Spontane Durchsage:", st.session_state.announcement)
            st.session_state.rules = st.text_area("Regelwerk bearbeiten:", st.session_state.rules, height=200)
            if st.button("💾 DURCHSAGE & REGELN SPEICHERN"):
                save_data()
                st.success("✅ Durchsage & Regeln gespeichert!")
                st.rerun()

        with tab_admin5:
            st.write("### 🖼️ Vereinslogo hochladen / verwalten")
            uploaded_logo = st.file_uploader("Logo hochladen (.png / .jpg):", type=["png", "jpg", "jpeg"])
            if uploaded_logo is not None:
                bytes_data = uploaded_logo.read()
                b64_str = base64.b64encode(bytes_data).decode("utf-8")
                st.session_state.custom_logo_b64 = f"data:image/png;base64,{b64_str}"
                save_data()
                st.success("✅ Neues Logo erfolgreich hochgeladen und gespeichert!")
                st.rerun()
            elif st.session_state.custom_logo_b64:
                st.write("Aktuelles Logo:")
                st.markdown(f'<img src="{st.session_state.custom_logo_b64}" width="150">', unsafe_allow_html=True)
