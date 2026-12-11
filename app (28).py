import streamlit as st
import json
import os
import random
import base64

# =========================================================
# 🔑 DEIN ADMIN-PASSWORT:
# =========================================================
ADMIN_PIN = "1632"
# =========================================================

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
    .match-card { background: white; padding: 15px; border-radius: 10px; border-left: 5px solid #b71c1c; box-shadow: 0 2px 5px rgba(0,0,0,0.05); margin-bottom: 15px; }
    .status-badge-live { background-color: #ffebee; color: #c62828; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-badge-wartend { background-color: #fff8e1; color: #f57f17; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-badge-beendet { background-color: #e8f5e9; color: #2e7d32; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .freilos-badge { background-color: #e0f7fa; color: #006064; padding: 3px 6px; border-radius: 4px; font-size: 0.85em; font-weight: bold; }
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

def create_blank_match():
    return {
        "status": "Offen",
        "s1_w1": [0, 0, 0, 0],
        "s1_w2": [0, 0, 0, 0],
        "s2_w1": [0, 0, 0, 0],
        "s2_w2": [0, 0, 0, 0],
        "s3_w1": [0, 0, 0, 0],
        "s3_w2": [0, 0, 0, 0],
    }

def create_blank_finale():
    return {
        "status": "Offen",
        "w1": [0, 0, 0, 0],
        "w2": [0, 0, 0, 0],
        "w3": [0, 0, 0, 0],
    }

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
        "scores_fin": st.session_state.scores_fin,
    }
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        st.error(f"Fehler beim Speichern: {e}")

# Load stored data
saved = load_data()

if "teams" not in st.session_state:
    st.session_state.teams = saved.get("teams", [f"Team {i+1}" for i in range(24)])
if "captains" not in st.session_state:
    st.session_state.captains = saved.get("captains", [f"Captain {i+1}" for i in range(24)])
if "announcement" not in st.session_state:
    st.session_state.announcement = saved.get("announcement", "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!")
if "rules" not in st.session_state:
    st.session_state.rules = saved.get("rules", DEFAULT_RULES)

def normalize_match_dict(m):
    blank = create_blank_match()
    if not isinstance(m, dict):
        return blank
    for k, v in blank.items():
        if k not in m:
            m[k] = v
        elif isinstance(v, list) and not isinstance(m[k], list):
            m[k] = v
        elif isinstance(v, list) and len(m[k]) != 4:
            m[k] = (m[k] + [0, 0, 0, 0])[:4]
    return m

if "scores_r1" not in st.session_state:
    raw_r1 = saved.get("scores_r1", {})
    st.session_state.scores_r1 = {
        str(i): normalize_match_dict(raw_r1.get(str(i), raw_r1.get(i, create_blank_match())))
        for i in range(12)
    }

if "scores_r2" not in st.session_state:
    raw_r2 = saved.get("scores_r2", {})
    st.session_state.scores_r2 = {
        str(i): normalize_match_dict(raw_r2.get(str(i), raw_r2.get(i, create_blank_match())))
        for i in range(6)
    }

if "scores_r3" not in st.session_state:
    raw_r3 = saved.get("scores_r3", {})
    st.session_state.scores_r3 = {
        str(i): normalize_match_dict(raw_r3.get(str(i), raw_r3.get(i, create_blank_match())))
        for i in range(3)
    }

if "scores_fin" not in st.session_state:
    raw_fin = saved.get("scores_fin", {})
    blank_fin = create_blank_finale()
    fin_m = raw_fin.get("0", raw_fin.get(0, blank_fin))
    if not isinstance(fin_m, dict):
        fin_m = blank_fin
    for k, v in blank_fin.items():
        if k not in fin_m:
            fin_m[k] = v
    st.session_state.scores_fin = {"0": fin_m}

def is_freilos(team_name):
    return "freilos" in str(team_name).lower()

def calc_match_result(m, name1, name2, capt1="", capt2=""):
    f1 = is_freilos(name1)
    f2 = is_freilos(name2)
    
    if f1 and not f2:
        return {"t1_name": name1, "t2_name": name2, "c1": capt1, "c2": capt2,
                "sets_t1": 0, "sets_t2": 2, "winner": 2, "winner_name": name2, "winner_capt": capt2, "is_freilos": True}
    elif f2 and not f1:
        return {"t1_name": name1, "t2_name": name2, "c1": capt1, "c2": capt2,
                "sets_t1": 2, "sets_t2": 0, "winner": 1, "winner_name": name1, "winner_capt": capt1, "is_freilos": True}
    elif f1 and f2:
        return {"t1_name": name1, "t2_name": name2, "c1": capt1, "c2": capt2,
                "sets_t1": 0, "sets_t2": 0, "winner": 1, "winner_name": name1, "winner_capt": capt1, "is_freilos": True}

    s1_sum1, s1_sum2 = sum(m.get("s1_w1", [0,0,0,0])), sum(m.get("s1_w2", [0,0,0,0]))
    s2_sum1, s2_sum2 = sum(m.get("s2_w1", [0,0,0,0])), sum(m.get("s2_w2", [0,0,0,0]))
    s3_sum1, s3_sum2 = sum(m.get("s3_w1", [0,0,0,0])), sum(m.get("s3_w2", [0,0,0,0]))

    s1_w = 1 if s1_sum1 > s1_sum2 else (2 if s1_sum2 > s1_sum1 else 0)
    s2_w = 1 if s2_sum1 > s2_sum2 else (2 if s2_sum2 > s2_sum1 else 0)
    s3_w = 1 if s3_sum1 > s3_sum2 else (2 if s3_sum2 > s3_sum1 else 0)

    sets_t1 = (1 if s1_w == 1 else 0) + (1 if s2_w == 1 else 0) + (1 if s3_w == 1 else 0)
    sets_t2 = (1 if s1_w == 2 else 0) + (1 if s2_w == 2 else 0) + (1 if s3_w == 2 else 0)

    winner = 1 if sets_t1 > sets_t2 else (2 if sets_t2 > sets_t1 else 0)
    winner_name = name1 if winner == 1 else (name2 if winner == 2 else "TBD")
    winner_capt = capt1 if winner == 1 else (capt2 if winner == 2 else "")

    return {
        "t1_name": name1, "t2_name": name2, "c1": capt1, "c2": capt2,
        "s1_sum1": s1_sum1, "s1_sum2": s1_sum2, "s1_w": s1_w,
        "s2_sum1": s2_sum1, "s2_sum2": s2_sum2, "s2_w": s2_w,
        "s3_sum1": s3_sum1, "s3_sum2": s3_sum2, "s3_w": s3_w,
        "sets_t1": sets_t1, "sets_t2": sets_t2,
        "winner": winner, "winner_name": winner_name, "winner_capt": winner_capt,
        "is_freilos": False
    }

# HEADER
col_logo, col_head = st.columns([1, 4])
with col_logo:
    if os.path.exists(LOGO_FILE):
        try:
            st.image(LOGO_FILE, width=110)
        except Exception:
            st.write("🥌")
    else:
        st.write("🥌")

with col_head:
    st.title("🥌 Runkelbrüder Wessum - Lattlschießen 2026")
    st.caption("Offizielle Turnier-App & Live-Scoreboard")

menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

if menu == "🏆 Live Scoreboard & Spiele":
    st.info(f"📢 **Durchsage:** {st.session_state.announcement}")
    
    round_sel = st.selectbox(
        "Runde auswählen:",
        ["Runde 1 (12 Duelle)", "Runde 2 (6 Duelle)", "Runde 3 (3 Duelle)", "🏆 3er-Finale"]
    )
    
    if round_sel == "Runde 1 (12 Duelle)":
        st.write("### 🔴 Runde 1 (Best-of-3 Duelle)")
        for i in range(12):
            m = st.session_state.scores_r1[str(i)]
            t1_name = st.session_state.teams[i*2]
            t2_name = st.session_state.teams[i*2+1]
            c1_name = st.session_state.captains[i*2]
            c2_name = st.session_state.captains[i*2+1]
            
            res = calc_match_result(m, t1_name, t2_name, c1_name, c2_name)
            status = m["status"]
            
            if res["is_freilos"]:
                status_html = '<span class="freilos-badge">🎟️ FREILOS (AUTOWIN)</span>'
            elif status == "Live":
                status_html = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
            elif status == "Wartend":
                status_html = '<span class="status-badge-wartend">⌛ NÄCHSTES SPIEL</span>'
            elif status == "Beendet":
                status_html = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                status_html = '<span>⚪ Offen</span>'
                
            with st.expander(f"Spiel {i+1}: {t1_name} vs. {t2_name} | Satzstand: {res['sets_t1']} : {res['sets_t2']}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {status_html}", unsafe_allow_html=True)
                if res["is_freilos"]:
                    st.success(f"🏆 {res['winner_name']} rückt automatisch durch Freilos in Runde 2 vor!")
                else:
                    c_a, c_b = st.columns(2)
                    with c_a:
                        st.markdown(f"**🎗️ {t1_name}** *(Capt. {c1_name})*")
                        st.write(f"Durchgang 1: `{'-'.join(map(str, m['s1_w1']))}` ({res['s1_sum1']} Pkt)")
                        st.write(f"Durchgang 2: `{'-'.join(map(str, m['s2_w1']))}` ({res['s2_sum1']} Pkt)")
                        st.write(f"Durchgang 3: `{'-'.join(map(str, m['s3_w1']))}` ({res['s3_sum1']} Pkt)")
                    with c_b:
                        st.markdown(f"**🎗️ {t2_name}** *(Capt. {c2_name})*")
                        st.write(f"Durchgang 1: `{'-'.join(map(str, m['s1_w2']))}` ({res['s1_sum2']} Pkt)")
                        st.write(f"Durchgang 2: `{'-'.join(map(str, m['s2_w2']))}` ({res['s2_sum2']} Pkt)")
                        st.write(f"Durchgang 3: `{'-'.join(map(str, m['s3_w2']))}` ({res['s3_sum2']} Pkt)")
                    
                    st.markdown(f"**Gesamtes Ergebnis:** **{res['sets_t1']} : {res['sets_t2']}** Sätze")

    elif round_sel == "Runde 2 (6 Duelle)":
        st.write("### ⚡ Runde 2 (6 Duelle)")
        for i in range(6):
            r1_m1 = calc_match_result(st.session_state.scores_r1[str(i*2)], st.session_state.teams[i*4], st.session_state.teams[i*4+1], st.session_state.captains[i*4], st.session_state.captains[i*4+1])
            r1_m2 = calc_match_result(st.session_state.scores_r1[str(i*2+1)], st.session_state.teams[i*4+2], st.session_state.teams[i*4+3], st.session_state.captains[i*4+2], st.session_state.captains[i*4+3])

            m1_ready = st.session_state.scores_r1[str(i*2)]["status"] == "Beendet" or r1_m1["is_freilos"]
            m2_ready = st.session_state.scores_r1[str(i*2+1)]["status"] == "Beendet" or r1_m2["is_freilos"]

            t1_name = r1_m1["winner_name"] if m1_ready else f"Sieger Spiel {i*2+1}"
            c1_name = r1_m1["winner_capt"] if m1_ready else ""
            t2_name = r1_m2["winner_name"] if m2_ready else f"Sieger Spiel {i*2+2}"
            c2_name = r1_m2["winner_capt"] if m2_ready else ""

            m = st.session_state.scores_r2[str(i)]
            res = calc_match_result(m, t1_name, t2_name, c1_name, c2_name)
            status = m["status"]

            with st.expander(f"Spiel {i+13}: {t1_name} vs. {t2_name} | Satzstand: {res['sets_t1']} : {res['sets_t2']}", expanded=(status in ["Live", "Wartend"])):
                if not (m1_ready and m2_ready):
                    st.warning("⌛ Wartet auf die Sieger aus Runde 1...")
                else:
                    c_a, c_b = st.columns(2)
                    with c_a:
                        st.markdown(f"**🎗️ {t1_name}** *(Capt. {c1_name})*")
                        st.write(f"Durchgang 1: `{'-'.join(map(str, m['s1_w1']))}` ({res['s1_sum1']} Pkt)")
                        st.write(f"Durchgang 2: `{'-'.join(map(str, m['s2_w1']))}` ({res['s2_sum1']} Pkt)")
                    with c_b:
                        st.markdown(f"**🎗️ {t2_name}** *(Capt. {c2_name})*")
                        st.write(f"Durchgang 1: `{'-'.join(map(str, m['s1_w2']))}` ({res['s1_sum2']} Pkt)")
                        st.write(f"Durchgang 2: `{'-'.join(map(str, m['s2_w2']))}` ({res['s2_sum2']} Pkt)")

    elif round_sel == "Runde 3 (3 Duelle)":
        st.write("### 🔥 Runde 3 (3 Duelle)")
        for i in range(3):
            m = st.session_state.scores_r3[str(i)]
            t1_name = f"Sieger R2 Spiel {i*2+1}"
            t2_name = f"Sieger R2 Spiel {i*2+2}"
            res = calc_match_result(m, t1_name, t2_name)
            with st.expander(f"Spiel {i+19}: {t1_name} vs. {t2_name}"):
                st.write("Wartet auf Ergebnisse aus Runde 2.")

    elif round_sel == "🏆 3er-Finale":
        st.write("### 🏆 Das große 3er-Finale")
        fin = st.session_state.scores_fin["0"]
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**Team 1 (Finalist 1)**")
            st.write(f"Würfe: `{'-'.join(map(str, fin['w1']))}` | **{sum(fin['w1'])} Pkt**")
        with c2:
            st.markdown("**Team 2 (Finalist 2)**")
            st.write(f"Würfe: `{'-'.join(map(str, fin['w2']))}` | **{sum(fin['w2'])} Pkt**")
        with c3:
            st.markdown("**Team 3 (Finalist 3)**")
            st.write(f"Würfe: `{'-'.join(map(str, fin['w3']))}` | **{sum(fin['w3'])} Pkt**")

elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=240, disabled=True)

elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        tab_sp, tab_tm, tab_hin, tab_logo, tab_res = st.tabs([
            "🎮 Spiele & Punkte",
            "👥 Teams & Freilose",
            "📢 Hinweise & Regeln",
            "🖼️ Logo & Branding",
            "🔄 Reset"
        ])
        
        with tab_sp:
            st.write("### 🥌 Punkte & Spielstatus eintragen")
            sel_r = st.selectbox("Runde wählen:", ["Runde 1 (12 Duelle)", "Runde 2 (6 Duelle)", "Runde 3 (3 Duelle)", "🏆 3er-Finale"], key="admin_r_sel")
            
            if sel_r == "Runde 1 (12 Duelle)":
                match_i = st.selectbox("Spiel auswählen:", range(12), format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs {st.session_state.teams[x*2+1]}", key="admin_r1_m")
                m = st.session_state.scores_r1[str(match_i)]
                
                t1 = st.session_state.teams[match_i*2]
                t2 = st.session_state.teams[match_i*2+1]
                
                st.write(f"#### Spiel {match_i+1}: {t1} vs {t2}")
                
                status_opts = ["Offen", "Wartend", "Live", "Beendet"]
                cur_stat = m.get("status", "Offen")
                m["status"] = st.radio("Spielstatus:", status_opts, horizontal=True, index=status_opts.index(cur_stat) if cur_stat in status_opts else 0, key=f"stat_r1_{match_i}")
                
                st.write("---")
                col_d1, col_d2 = st.columns(2)
                with col_d1:
                    st.write(f"**{t1}** Würfe:")
                    st.caption("Durchgang 1:")
                    m["s1_w1"] = [st.number_input(f"{t1} D1-W{j+1}", 0, 12, int(m["s1_w1"][j]), key=f"r1_m{match_i}_s1_w1_{j}") for j in range(4)]
                    st.caption("Durchgang 2:")
                    m["s2_w1"] = [st.number_input(f"{t1} D2-W{j+1}", 0, 12, int(m["s2_w1"][j]), key=f"r1_m{match_i}_s2_w1_{j}") for j in range(4)]
                    st.caption("Durchgang 3 (falls nötig):")
                    m["s3_w1"] = [st.number_input(f"{t1} D3-W{j+1}", 0, 12, int(m["s3_w1"][j]), key=f"r1_m{match_i}_s3_w1_{j}") for j in range(4)]

                with col_d2:
                    st.write(f"**{t2}** Würfe:")
                    st.caption("Durchgang 1:")
                    m["s1_w2"] = [st.number_input(f"{t2} D1-W{j+1}", 0, 12, int(m["s1_w2"][j]), key=f"r1_m{match_i}_s1_w2_{j}") for j in range(4)]
                    st.caption("Durchgang 2:")
                    m["s2_w2"] = [st.number_input(f"{t2} D2-W{j+1}", 0, 12, int(m["s2_w2"][j]), key=f"r1_m{match_i}_s2_w2_{j}") for j in range(4)]
                    st.caption("Durchgang 3 (falls nötig):")
                    m["s3_w2"] = [st.number_input(f"{t2} D3-W{j+1}", 0, 12, int(m["s3_w2"][j]), key=f"r1_m{match_i}_s3_w2_{j}") for j in range(4)]

                if st.button("💾 SPIELSTAND & STATUS SPEICHERN", key="btn_save_r1"):
                    save_data()
                    st.success("✅ Spielstand erfolgreich gespeichert!")
                    st.rerun()

        with tab_tm:
            st.write("### 👥 Teamnamen, Captains & Freilose verwalten")
            
            c_btn1, c_btn2 = st.columns(2)
            with c_btn1:
                if st.button("🎟️ Teams 21 bis 24 direkt als FREILOS setzen"):
                    for idx in range(20, 24):
                        st.session_state.teams[idx] = f"Freilos {idx-19}"
                        st.session_state.captains[idx] = "—"
                    save_data()
                    st.success("✅ Teams 21-24 wurden als Freilose gesetzt!")
                    st.rerun()

            with c_btn2:
                if st.button("🎲 1. Runde zufällig auslosen (Teams & Captains bleiben zusammen)"):
                    pairs = list(zip(st.session_state.teams, st.session_state.captains))
                    random.shuffle(pairs)
                    st.session_state.teams = [p[0] for p in pairs]
                    st.session_state.captains = [p[1] for p in pairs]
                    save_data()
                    st.success("✅ 1. Runde wurde neu gelost!")
                    st.rerun()

            st.write("---")
            for t_idx in range(24):
                col1, col2, col3 = st.columns([2, 2, 1])
                with col1:
                    st.session_state.teams[t_idx] = st.text_input(f"Team {t_idx+1}", st.session_state.teams[t_idx], key=f"tn_{t_idx}")
                with col2:
                    st.session_state.captains[t_idx] = st.text_input(f"Captain {t_idx+1}", st.session_state.captains[t_idx], key=f"tc_{t_idx}")
                with col3:
                    st.write("")
                    st.write("")
                    if st.button("🎟️ Freilos", key=f"btn_fl_{t_idx}"):
                        st.session_state.teams[t_idx] = f"Freilos {t_idx+1}"
                        st.session_state.captains[t_idx] = "—"
                        save_data()
                        st.rerun()

            if st.button("💾 ALLE TEAMNAMEN & CAPTAINS SPEICHERN", key="btn_save_teams"):
                save_data()
                st.success("✅ Teamnamen gespeichert!")
                st.rerun()

        with tab_hin:
            st.write("### 📢 Spontane Durchsage ändern")
            st.session_state.announcement = st.text_input("Durchsage:", st.session_state.announcement)
            st.write("### 📜 Regelwerk anpassen")
            st.session_state.rules = st.text_area("Regeln:", st.session_state.rules, height=200)
            if st.button("💾 DURCHSAGE & REGELN SPEICHERN", key="btn_save_rules"):
                save_data()
                st.success("✅ Durchsage & Regeln gespeichert!")
                st.rerun()

        with tab_logo:
            st.write("### 🖼️ Vereinslogo hochladen")
            up_file = st.file_uploader("Logo-Datei auswählen (PNG / JPG):", type=["png", "jpg", "jpeg"])
            if up_file is not None:
                with open(LOGO_FILE, "wb") as f:
                    f.write(up_file.getbuffer())
                st.success("✅ Logo erfolgreich hochgeladen und aktiviert!")
                st.rerun()

        with tab_res:
            st.write("### 🔄 Gefahrenzone / Reset")
            if st.button("🔄 SPIELSTÄNDE ZURÜCKSETZEN (TEAMS & PAARUNGEN BEHALTEN)", key="btn_reset_scores"):
                st.session_state.scores_r1 = {str(i): create_blank_match() for i in range(12)}
                st.session_state.scores_r2 = {str(i): create_blank_match() for i in range(6)}
                st.session_state.scores_r3 = {str(i): create_blank_match() for i in range(3)}
                st.session_state.scores_fin = {"0": create_blank_finale()}
                save_data()
                st.success("✅ Alle Spielstände zurückgesetzt!")
                st.rerun()

    elif pin_input != "":
        st.error("Falsche PIN!")
