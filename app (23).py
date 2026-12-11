import streamlit as st
import json
import os
import random
import base64

# =========================================================
# 🔑 ADMIN-PIN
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

# Datenspeicherung laden & speichern
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return None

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
        "custom_logo_b64": st.session_state.get("custom_logo_b64", "")
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Initialisierung
saved = load_data()

if "teams" not in st.session_state:
    if saved and "teams" in saved:
        st.session_state.teams = saved["teams"]
    else:
        st.session_state.teams = [f"Team {i+1}" for i in range(20)] + [f"Freilos {i-19}" for i in range(20, 24)]

if "captains" not in st.session_state:
    if saved and "captains" in saved:
        st.session_state.captains = saved["captains"]
    else:
        st.session_state.captains = [f"Captain {i+1}" for i in range(20)] + ["—" for _ in range(4)]

if "announcement" not in st.session_state:
    st.session_state.announcement = saved.get("announcement", "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!") if saved else "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!"

if "rules" not in st.session_state:
    st.session_state.rules = saved.get("rules", "1. Best-of-3 pro Duell in den Runden 1 bis 3.
2. 4 Würfe pro Durchgang (1-12 Punkte auf dem Lattl).
3. Runde 1: 12 Duelle -> Sieger steigen in Runde 2 auf.
4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.
5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.
6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.
7. Stechen bei Punktgleichheit: Golden Shot.") if saved else ""

if "scores_r1" not in st.session_state:
    st.session_state.scores_r1 = saved.get("scores_r1", {
        str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(12)
    }) if saved else {str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(12)}

if "scores_r2" not in st.session_state:
    st.session_state.scores_r2 = saved.get("scores_r2", {
        str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(6)
    }) if saved else {str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(6)}

if "scores_r3" not in st.session_state:
    st.session_state.scores_r3 = saved.get("scores_r3", {
        str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(3)
    }) if saved else {str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(3)}

if "scores_finale" not in st.session_state:
    st.session_state.scores_finale = saved.get("scores_finale", {
        str(i): {"w": [0,0,0,0], "status": "Offen"} for i in range(3)
    }) if saved else {str(i): {"w": [0,0,0,0], "status": "Offen"} for i in range(3)}

if "custom_logo_b64" not in st.session_state:
    st.session_state.custom_logo_b64 = saved.get("custom_logo_b64", "") if saved else ""

# Helper zur automatischen Ermittlung der Sieger für Runde 2, 3 und Finale
def get_winner_r1(match_idx):
    m = st.session_state.scores_r1.get(str(match_idx), {})
    t1 = st.session_state.teams[match_idx*2]
    c1 = st.session_state.captains[match_idx*2]
    t2 = st.session_state.teams[match_idx*2+1]
    c2 = st.session_state.captains[match_idx*2+1]
    
    if "freilos" in t1.lower():
        return t2, c2
    if "freilos" in t2.lower():
        return t1, c1
    
    sum1 = sum(m.get("w1", [0,0,0,0]))
    sum2 = sum(m.get("w2", [0,0,0,0]))
    if sum1 > sum2:
        return t1, c1
    elif sum2 > sum1:
        return t2, c2
    return t1, c1

def get_winner_r2(match_idx):
    m = st.session_state.scores_r2.get(str(match_idx), {})
    t1, c1 = get_winner_r1(match_idx*2)
    t2, c2 = get_winner_r1(match_idx*2+1)
    
    sum1 = sum(m.get("w1", [0,0,0,0]))
    sum2 = sum(m.get("w2", [0,0,0,0]))
    if sum1 > sum2:
        return t1, c1
    elif sum2 > sum1:
        return t2, c2
    return t1, c1

def get_winner_r3(match_idx):
    m = st.session_state.scores_r3.get(str(match_idx), {})
    t1, c1 = get_winner_r2(match_idx*2)
    t2, c2 = get_winner_r2(match_idx*2+1)
    
    sum1 = sum(m.get("w1", [0,0,0,0]))
    sum2 = sum(m.get("w2", [0,0,0,0]))
    if sum1 > sum2:
        return t1, c1
    elif sum2 > sum1:
        return t2, c2
    return t1, c1

# Header Bereich
header_col1, header_col2 = st.columns([1, 4])
with header_col1:
    if st.session_state.custom_logo_b64:
        st.markdown(f'<img src="data:image/png;base64,{st.session_state.custom_logo_b64}" style="max-width:120px; width:100%;">', unsafe_allow_html=True)
    elif os.path.exists("Logo_Runkelbrüder.png"):
        st.image("Logo_Runkelbrüder.png", width=120)
    else:
        st.title("🥌")

with header_col2:
    st.title("Runkelbrüder Wessum - Lattlschießen 2026")
    st.subheader("Live-Scoreboard & Turnierplan")

# Hauptnavigation
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📊 Statistiken & Auswertung", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

# =========================================================
# 1. LIVE SCOREBOARD & SPIELE (Besucher View mit Rundenwechsel)
# =========================================================
if menu == "🏆 Live Scoreboard & Spiele":
    st.info(f"📢 **Hinweis:** {st.session_state.announcement}")
    
    # Runden-Wechsel Tabs für Besucher
    round_tab = st.radio(
        "Runde auswählen:",
        ["🔴 Runde 1 (12 Duelle)", "⚡ Runde 2 (6 Duelle)", "🔥 Runde 3 (3 Duelle)", "🏆 3er-Finale"],
        horizontal=True
    )
    
    if round_tab == "🔴 Runde 1 (12 Duelle)":
        st.write("### 🔴 Runde 1 (12 Duelle)")
        for i in range(12):
            m = st.session_state.scores_r1.get(str(i), {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"})
            t1, c1 = st.session_state.teams[i*2], st.session_state.captains[i*2]
            t2, c2 = st.session_state.teams[i*2+1], st.session_state.captains[i*2+1]
            
            is_freilos = "freilos" in t1.lower() or "freilos" in t2.lower()
            status = "Freilos Win" if is_freilos else m.get("status", "Offen")
            
            if status == "Live":
                badge = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
            elif status == "Wartend":
                badge = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
            elif status == "Beendet":
                badge = '<span class="status-badge-beendet">✅ BEENDET</span>'
            elif status == "Freilos Win":
                badge = '<span class="status-badge-freilos">🎟️ FREILOS (AUTOMATISCH WEITER)</span>'
            else:
                badge = '<span>⚪ Offen</span>'
                
            sum1, sum2 = sum(m.get("w1",[0,0,0,0])), sum(m.get("w2",[0,0,0,0]))
            w1_str = " - ".join(str(x) for x in m.get("w1",[0,0,0,0]))
            w2_str = " - ".join(str(x) for x in m.get("w2",[0,0,0,0]))
            
            with st.expander(f"Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {badge}", unsafe_allow_html=True)
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    st.write(f"Würfe:  | **Gesamt: {sum1} Pkt.**")
                with col2:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    st.write(f"Würfe:  | **Gesamt: {sum2} Pkt.**")

    elif round_tab == "⚡ Runde 2 (6 Duelle)":
        st.write("### ⚡ Runde 2 (6 Duelle)")
        for i in range(6):
            m = st.session_state.scores_r2.get(str(i), {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"})
            t1, c1 = get_winner_r1(i*2)
            t2, c2 = get_winner_r1(i*2+1)
            
            status = m.get("status", "Offen")
            if status == "Live":
                badge = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
            elif status == "Wartend":
                badge = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
            elif status == "Beendet":
                badge = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                badge = '<span>⚪ Offen</span>'
                
            sum1, sum2 = sum(m.get("w1",[0,0,0,0])), sum(m.get("w2",[0,0,0,0]))
            w1_str = " - ".join(str(x) for x in m.get("w1",[0,0,0,0]))
            w2_str = " - ".join(str(x) for x in m.get("w2",[0,0,0,0]))
            
            with st.expander(f"R2 Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {badge}", unsafe_allow_html=True)
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    st.write(f"Würfe:  | **Gesamt: {sum1} Pkt.**")
                with col2:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    st.write(f"Würfe:  | **Gesamt: {sum2} Pkt.**")

    elif round_tab == "🔥 Runde 3 (3 Duelle)":
        st.write("### 🔥 Runde 3 (3 Duelle)")
        for i in range(3):
            m = st.session_state.scores_r3.get(str(i), {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"})
            t1, c1 = get_winner_r2(i*2)
            t2, c2 = get_winner_r2(i*2+1)
            
            status = m.get("status", "Offen")
            if status == "Live":
                badge = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
            elif status == "Wartend":
                badge = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
            elif status == "Beendet":
                badge = '<span class="status-badge-beendet">✅ BEENDET</span>'
            else:
                badge = '<span>⚪ Offen</span>'
                
            sum1, sum2 = sum(m.get("w1",[0,0,0,0])), sum(m.get("w2",[0,0,0,0]))
            w1_str = " - ".join(str(x) for x in m.get("w1",[0,0,0,0]))
            w2_str = " - ".join(str(x) for x in m.get("w2",[0,0,0,0]))
            
            with st.expander(f"R3 Spiel {i+1}: {t1} vs. {t2}", expanded=(status in ["Live", "Wartend"])):
                st.markdown(f"Status: {badge}", unsafe_allow_html=True)
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    st.write(f"Würfe:  | **Gesamt: {sum1} Pkt.**")
                with col2:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    st.write(f"Würfe:  | **Gesamt: {sum2} Pkt.**")

    elif round_tab == "🏆 3er-Finale":
        st.write("### 🏆 Das 3er-Finale")
        finalists = [get_winner_r3(0), get_winner_r3(1), get_winner_r3(2)]
        for i in range(3):
            t_name, c_name = finalists[i]
            m = st.session_state.scores_finale.get(str(i), {"w":[0,0,0,0], "status":"Offen"})
            w_list = m.get("w", [0,0,0,0])
            total = sum(w_list)
            w_str = " - ".join(str(x) for x in w_list)
            st.markdown(f"#### 🥇 Finalist {i+1}: **{t_name}** *(Capt. {c_name})*")
            st.write(f"Würfe:  | **Gesamtpunkte: {total} Pkt.**")
            st.divider()

# =========================================================
# 2. STATISTIKEN & AUSWERTUNG
# =========================================================
elif menu == "📊 Statistiken & Auswertung":
    st.write("### 📊 Team-Statistiken (Durchschnitt & Status)")
    stats = []
    for i in range(24):
        t_name = st.session_state.teams[i]
        c_name = st.session_state.captains[i]
        is_f = "freilos" in t_name.lower()
        
        pts = []
        match_idx = i // 2
        m1 = st.session_state.scores_r1.get(str(match_idx), {})
        w_key = "w1" if i % 2 == 0 else "w2"
        if w_key in m1:
            pts.extend(m1[w_key])
            
        total_pts = sum(pts)
        avg_pts = round(total_pts / len(pts), 2) if len(pts) > 0 else 0.0
        status_str = "🎟️ Freilos" if is_f else "🟢 Aktiv"
        
        stats.append({
            "Team": t_name,
            "Captain": c_name,
            "Gesamtpunkte": total_pts,
            "Ø Pkt / Wurf": avg_pts,
            "Status": status_str
        })
    st.dataframe(stats, use_container_width=True)

# =========================================================
# 3. REGELN & DURCHSAGEN
# =========================================================
elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=240, disabled=True)

# =========================================================
# 4. ADMIN-BEREICH (mit Runden-Wechsel)
# =========================================================
elif menu == "🔒 Admin-Bereich":
    pin = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    if pin == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        admin_tab1, admin_tab2, admin_tab3, admin_tab4, admin_tab5 = st.tabs([
            "🎮 Spiele & Punkte",
            "👥 Teams & Freilose",
            "📢 Hinweise & Regeln",
            "🖼️ Logo & Branding",
            "🔄 Reset / Gefahrenzone"
        ])
        
        with admin_tab1:
            st.write("### 🥌 Punkte & Ergebnisse eintragen")
            
            selected_admin_round = st.radio(
                "Runde für Eingabe wählen:",
                ["Runde 1 (12 Duelle)", "Runde 2 (6 Duelle)", "Runde 3 (3 Duelle)", "3er-Finale"],
                horizontal=True
            )
            
            if selected_admin_round == "Runde 1 (12 Duelle)":
                match_idx = st.selectbox(
                    "Duell wählen (Runde 1):",
                    range(12),
                    format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs {st.session_state.teams[x*2+1]}"
                )
                m = st.session_state.scores_r1.get(str(match_idx), {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"})
                
                t1_name = st.session_state.teams[match_idx*2]
                t2_name = st.session_state.teams[match_idx*2+1]
                
                status_opts = ["Offen", "Wartend", "Live", "Beendet"]
                cur_st = m.get("status", "Offen")
                new_st = st.selectbox("Spiel-Status:", status_opts, index=status_opts.index(cur_st) if cur_st in status_opts else 0, key=f"st_r1_{match_idx}")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**{t1_name}** (4 Würfe):")
                    w1 = [st.number_input(f"{t1_name} - Wurf {j+1}", 0, 12, int(m["w1"][j]), key=f"r1_t1_{match_idx}_{j}") for j in range(4)]
                with col_b:
                    st.write(f"**{t2_name}** (4 Würfe):")
                    w2 = [st.number_input(f"{t2_name} - Wurf {j+1}", 0, 12, int(m["w2"][j]), key=f"r1_t2_{match_idx}_{j}") for j in range(4)]
                    
                if st.button("💾 Spielstand Runde 1 speichern", key=f"save_r1_{match_idx}"):
                    st.session_state.scores_r1[str(match_idx)] = {"w1": w1, "w2": w2, "status": new_st}
                    if new_st == "Beendet" and match_idx < 11:
                        nxt = str(match_idx + 1)
                        if st.session_state.scores_r1[nxt]["status"] == "Offen":
                            st.session_state.scores_r1[nxt]["status"] = "Live"
                    save_data()
                    st.success("✅ Runde 1 erfolgreich gespeichert!")
                    st.rerun()

            elif selected_admin_round == "Runde 2 (6 Duelle)":
                match_idx = st.selectbox(
                    "Duell wählen (Runde 2):",
                    range(6),
                    format_func=lambda x: f"R2 Spiel {x+1}: {get_winner_r1(x*2)[0]} vs {get_winner_r1(x*2+1)[0]}"
                )
                m = st.session_state.scores_r2.get(str(match_idx), {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"})
                t1_name, _ = get_winner_r1(match_idx*2)
                t2_name, _ = get_winner_r1(match_idx*2+1)
                
                status_opts = ["Offen", "Wartend", "Live", "Beendet"]
                cur_st = m.get("status", "Offen")
                new_st = st.selectbox("Spiel-Status:", status_opts, index=status_opts.index(cur_st) if cur_st in status_opts else 0, key=f"st_r2_{match_idx}")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**{t1_name}** (4 Würfe):")
                    w1 = [st.number_input(f"{t1_name} - Wurf {j+1}", 0, 12, int(m["w1"][j]), key=f"r2_t1_{match_idx}_{j}") for j in range(4)]
                with col_b:
                    st.write(f"**{t2_name}** (4 Würfe):")
                    w2 = [st.number_input(f"{t2_name} - Wurf {j+1}", 0, 12, int(m["w2"][j]), key=f"r2_t2_{match_idx}_{j}") for j in range(4)]
                    
                if st.button("💾 Spielstand Runde 2 speichern", key=f"save_r2_{match_idx}"):
                    st.session_state.scores_r2[str(match_idx)] = {"w1": w1, "w2": w2, "status": new_st}
                    save_data()
                    st.success("✅ Runde 2 erfolgreich gespeichert!")
                    st.rerun()

            elif selected_admin_round == "Runde 3 (3 Duelle)":
                match_idx = st.selectbox(
                    "Duell wählen (Runde 3):",
                    range(3),
                    format_func=lambda x: f"R3 Spiel {x+1}: {get_winner_r2(x*2)[0]} vs {get_winner_r2(x*2+1)[0]}"
                )
                m = st.session_state.scores_r3.get(str(match_idx), {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"})
                t1_name, _ = get_winner_r2(match_idx*2)
                t2_name, _ = get_winner_r2(match_idx*2+1)
                
                status_opts = ["Offen", "Wartend", "Live", "Beendet"]
                cur_st = m.get("status", "Offen")
                new_st = st.selectbox("Spiel-Status:", status_opts, index=status_opts.index(cur_st) if cur_st in status_opts else 0, key=f"st_r3_{match_idx}")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    st.write(f"**{t1_name}** (4 Würfe):")
                    w1 = [st.number_input(f"{t1_name} - Wurf {j+1}", 0, 12, int(m["w1"][j]), key=f"r3_t1_{match_idx}_{j}") for j in range(4)]
                with col_b:
                    st.write(f"**{t2_name}** (4 Würfe):")
                    w2 = [st.number_input(f"{t2_name} - Wurf {j+1}", 0, 12, int(m["w2"][j]), key=f"r3_t2_{match_idx}_{j}") for j in range(4)]
                    
                if st.button("💾 Spielstand Runde 3 speichern", key=f"save_r3_{match_idx}"):
                    st.session_state.scores_r3[str(match_idx)] = {"w1": w1, "w2": w2, "status": new_st}
                    save_data()
                    st.success("✅ Runde 3 erfolgreich gespeichert!")
                    st.rerun()

            elif selected_admin_round == "3er-Finale":
                finalists = [get_winner_r3(0), get_winner_r3(1), get_winner_r3(2)]
                f_idx = st.selectbox("Finalist wählen:", range(3), format_func=lambda x: f"Finalist {x+1}: {finalists[x][0]}")
                m = st.session_state.scores_finale.get(str(f_idx), {"w":[0,0,0,0], "status":"Offen"})
                t_name, _ = finalists[f_idx]
                
                st.write(f"**{t_name}** (4 Würfe im Finale):")
                w_new = [st.number_input(f"Wurf {j+1}", 0, 12, int(m["w"][j]), key=f"fin_{f_idx}_{j}") for j in range(4)]
                
                if st.button("💾 Finalstand speichern", key=f"save_fin_{f_idx}"):
                    st.session_state.scores_finale[str(f_idx)] = {"w": w_new, "status": "Beendet"}
                    save_data()
                    st.success("✅ Finalstand erfolgreich gespeichert!")
                    st.rerun()

        # Tab 2: Teams, Captains & Freilose
        with admin_tab2:
            st.write("### 👥 Teams, Captains & Auslosung")
            
            c1, c2 = st.columns(2)
            with c1:
                if st.button("🎲 1. Runde zufällig auslosen (Team & Captain bleiben Paar)", key="btn_draw"):
                    pairs = list(zip(st.session_state.teams, st.session_state.captains))
                    random.shuffle(pairs)
                    st.session_state.teams = [p[0] for p in pairs]
                    st.session_state.captains = [p[1] for p in pairs]
                    save_data()
                    st.success("🎲 1. Runde neu gelost!")
                    st.rerun()
            with c2:
                if st.button("🎟️ Teams 21 bis 24 direkt als FREILOS setzen", key="btn_auto_byes"):
                    for idx in range(20, 24):
                        st.session_state.teams[idx] = f"Freilos {idx-19}"
                        st.session_state.captains[idx] = "—"
                    save_data()
                    st.success("🎟️ Teams 21-24 als Freilos markiert!")
                    st.rerun()
                    
            st.divider()
            for idx in range(24):
                col_t1, col_t2, col_btn = st.columns([2, 2, 1])
                with col_t1:
                    st.session_state.teams[idx] = st.text_input(f"Team {idx+1} Name", st.session_state.teams[idx], key=f"input_team_{idx}")
                with col_t2:
                    st.session_state.captains[idx] = st.text_input(f"Team {idx+1} Captain", st.session_state.captains[idx], key=f"input_capt_{idx}")
                with col_btn:
                    st.write("")
                    st.write("")
                    if st.button(f"🎟️ Freilos", key=f"btn_bye_{idx}"):
                        st.session_state.teams[idx] = f"Freilos {idx+1}"
                        st.session_state.captains[idx] = "—"
                        save_data()
                        st.rerun()
                        
            if st.button("💾 Alle Teamnamen & Captains speichern", key="save_teams_captains"):
                save_data()
                st.success("✅ Teamnamen & Captains erfolgreich gespeichert!")
                st.rerun()

        # Tab 3: Hinweise & Regeln
        with admin_tab3:
            st.write("### 📢 Live-Durchsage & Regelwerk")
            st.session_state.announcement = st.text_input("Spontane Durchsage / Hinweis:", st.session_state.announcement)
            st.session_state.rules = st.text_area("Regeln bearbeiten:", st.session_state.rules, height=200)
            if st.button("💾 Durchsage & Regeln speichern", key="save_ann_rules"):
                save_data()
                st.success("✅ Durchsage & Regeln gespeichert!")
                st.rerun()

        # Tab 4: Logo & Branding
        with admin_tab4:
            st.write("### 🖼️ Vereinslogo hochladen")
            uploaded = st.file_uploader("Neues Logo auswählen (.png, .jpg)", type=["png", "jpg", "jpeg"])
            if uploaded is not None:
                b64_str = base64.b64encode(uploaded.read()).decode()
                st.session_state.custom_logo_b64 = b64_str
                save_data()
                st.success("✅ Neues Logo erfolgreich hochgeladen und gespeichert!")
                st.rerun()
                
            if st.session_state.custom_logo_b64:
                st.write("**Aktuell verwendetes Logo:**")
                st.markdown(f'<img src="data:image/png;base64,{st.session_state.custom_logo_b64}" style="max-width:150px;">', unsafe_allow_html=True)
                if st.button("🗑️ Logo entfernen (Standard verwenden)"):
                    st.session_state.custom_logo_b64 = ""
                    save_data()
                    st.rerun()

        # Tab 5: Reset
        with admin_tab5:
            st.write("### 🔄 Gefahrenzone / Reset")
            st.warning("Hier kannst du für ein neues Turnier alle Spielstände auf 0 zurücksetzen. Die eingegebenen Teamnamen, Captains und Paarungen bleiben erhalten!")
            if st.button("🔄 SPIELSTÄNDE ZURÜCKSETZEN (TEAMS & PAARUNGEN BEHALTEN)", key="btn_reset_scores"):
                st.session_state.scores_r1 = {str(i): {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"} for i in range(12)}
                st.session_state.scores_r2 = {str(i): {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"} for i in range(6)}
                st.session_state.scores_r3 = {str(i): {"w1":[0,0,0,0], "w2":[0,0,0,0], "status":"Offen"} for i in range(3)}
                st.session_state.scores_finale = {str(i): {"w":[0,0,0,0], "status":"Offen"} for i in range(3)}
                save_data()
                st.success("✅ Alle Spielstände wurden erfolgreich auf 0 zurückgesetzt!")
                st.rerun()

    elif pin != "":
        st.error("Falsche PIN! Bitte versuche es erneut.")
