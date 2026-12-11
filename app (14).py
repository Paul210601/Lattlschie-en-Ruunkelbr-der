import streamlit as st
import json
import os
import random

# =========================================================
# 🔑 ADMIN-PASSWORT & PERSISTENZ
# =========================================================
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
    .status-active { color: #2e7d32; font-weight: bold; }
    .status-out { color: #c62828; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Daten laden & speichern (JSON-Dateibasierte Speichergarantie)
# ---------------------------------------------------------
def default_data():
    teams_data = [{"team": f"Team {i+1}", "captain": f"Captain {i+1}"} for i in range(24)]
    scores_r1 = {
        str(i): {"w1": [0, 0, 0, 0], "w2": [0, 0, 0, 0], "status": "Offen"}
        for i in range(12)
    }
    return {
        "teams": teams_data,
        "announcement": "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!",
        "rules": "1. Best-of-3 pro Duell in den Runden 1 bis 3.\n2. 4 Würfe pro Durchgang (1-12 Punkte auf dem Lattl).\n3. Runde 1: 12 Duelle -> Sieger steigen in Runde 2 auf.\n4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.\n5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.\n6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.\n7. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl).",
        "scores_r1": scores_r1
    }

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default_data()
    return default_data()

def save_data():
    data = {
        "teams": st.session_state.teams,
        "announcement": st.session_state.announcement,
        "rules": st.session_state.rules,
        "scores_r1": st.session_state.scores_r1
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# Session State initialisieren aus JSON
if "initialized" not in st.session_state:
    saved = load_data()
    st.session_state.teams = saved.get("teams", default_data()["teams"])
    st.session_state.announcement = saved.get("announcement", default_data()["announcement"])
    st.session_state.rules = saved.get("rules", default_data()["rules"])
    st.session_state.scores_r1 = saved.get("scores_r1", default_data()["scores_r1"])
    st.session_state.initialized = True

# Kopfbereich & Titel
st.title("🥌 Runkelbrüder Wessum - Lattlschießen 2026")
st.subheader("Live-Scoreboard & Turnierplan")

# Navigation
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📊 Statistiken & Auswertung", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

# =========================================================
# 1. LIVE SCOREBOARD & SPIELE (ORIGINAL OPTIK)
# =========================================================
if menu == "🏆 Live Scoreboard & Spiele":
    st.info(f"📢 **Spontaner Hinweis:** {st.session_state.announcement}")
    
    st.write("### 🔴 Runde 1 (12 Duelle)")
    for i in range(12):
        match_key = str(i)
        match = st.session_state.scores_r1.get(match_key, {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"})
        
        t1_item = st.session_state.teams[i*2]
        t2_item = st.session_state.teams[i*2+1]
        
        t1_name, c1_name = t1_item["team"], t1_item["captain"]
        t2_name, c2_name = t2_item["team"], t2_item["captain"]
        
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
        
        with st.expander(f"Spiel {i+1}: {t1_name} vs. {t2_name}", expanded=(status in ["Live", "Wartend"])):
            st.markdown(f"Status: {status_html}", unsafe_allow_html=True)
            st.write("")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**🎗️ {t1_name}** *(Capt. {c1_name})*")
                w_str = " - ".join(map(str, match["w1"]))
                st.write(f"Würfe: `{w_str}` | **Gesamt: {sum1} Pkt.**")
            with col2:
                st.markdown(f"**🎗️ {t2_name}** *(Capt. {c2_name})*")
                w_str = " - ".join(map(str, match["w2"]))
                st.write(f"Würfe: `{w_str}` | **Gesamt: {sum2} Pkt.**")

# =========================================================
# 2. STATISTIKEN & AUSWERTUNG (MOBILE-FREUNDLICH & Ø PKT)
# =========================================================
elif menu == "📊 Statistiken & Auswertung":
    st.write("### 📊 Team-Statistik & Status")
    
    stats_data = []
    for idx, item in enumerate(st.session_state.teams):
        team_name = item["team"]
        captain_name = item["captain"]
        
        match_idx = idx // 2
        match_key = str(match_idx)
        match = st.session_state.scores_r1.get(match_key, {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"})
        
        is_t1 = (idx % 2 == 0)
        throws = match["w1"] if is_t1 else match["w2"]
        opp_throws = match["w2"] if is_t1 else match["w1"]
        
        total_pts = sum(throws)
        opp_total = sum(opp_throws)
        valid_throws = [w for w in throws if w > 0]
        avg_pts = round(sum(valid_throws) / len(valid_throws), 2) if valid_throws else 0.0
        
        status_str = "🟢 Aktiv"
        if match["status"] == "Beendet":
            if total_pts < opp_total:
                status_str = "🔴 Ausgeschieden"
            elif total_pts > opp_total:
                status_str = "🟢 Weiter"
            else:
                status_str = "🟡 Stechen"
                
        stats_data.append({
            "Team": team_name,
            "Captain": captain_name,
            "Spiel": f"Spiel {match_idx+1}",
            "Gesamt Pkt.": total_pts,
            "Ø Pkt / Wurf": avg_pts,
            "Status": status_str
        })
        
    st.dataframe(
        stats_data,
        use_container_width=True,
        hide_index=True
    )

# =========================================================
# 3. REGELBEREICH
# =========================================================
elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=220, disabled=True)

# =========================================================
# 4. ADMIN-BEREICH (MIT KOSTENLOSER SPEICHERUNG & DECOUPLING FIX)
# =========================================================
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        tab1, tab2, tab3, tab4 = st.tabs(["🎮 Spiele & Punkte", "📢 Live-Hinweise & Regeln", "👥 Teamnamen & Captains", "🔀 Auslosung & Reset"])
        
        # TAB 1: Spiele & Punkte
        with tab1:
            st.write("### 🥌 Spielstände Runde 1 eintragen")
            match_idx = st.selectbox(
                "Spiel auswählen:",
                range(12),
                format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]['team']} vs {st.session_state.teams[x*2+1]['team']}"
            )
            
            match_key = str(match_idx)
            m = st.session_state.scores_r1[match_key]
            current_status = m["status"]
            status_options = ["Offen", "Wartend", "Live", "Beendet"]
            
            new_status = st.radio(
                "Spiel-Status setzen:",
                status_options,
                horizontal=True,
                index=status_options.index(current_status) if current_status in status_options else 0
            )
            if new_status != m["status"]:
                m["status"] = new_status
                save_data()
            
            t1_name = st.session_state.teams[match_idx*2]["team"]
            t2_name = st.session_state.teams[match_idx*2+1]["team"]
            
            col_a, col_b = st.columns(2)
            changed = False
            with col_a:
                st.write(f"**{t1_name}** (4 Würfe):")
                w1_new = []
                for j in range(4):
                    val = st.number_input(f"{t1_name} - Wurf {j+1}", 0, 12, int(m["w1"][j]), key=f"t1_{match_idx}_{j}")
                    w1_new.append(val)
                if w1_new != m["w1"]:
                    m["w1"] = w1_new
                    changed = True
            
            with col_b:
                st.write(f"**{t2_name}** (4 Würfe):")
                w2_new = []
                for j in range(4):
                    val = st.number_input(f"{t2_name} - Wurf {j+1}", 0, 12, int(m["w2"][j]), key=f"t2_{match_idx}_{j}")
                    w2_new.append(val)
                if w2_new != m["w2"]:
                    m["w2"] = w2_new
                    changed = True
                    
            if changed:
                save_data()
                st.toast("💾 Daten gespeichert!")

        # TAB 2: Live-Hinweise
        with tab2:
            st.write("### 📢 Spontane Durchsage ändern")
            new_ann = st.text_input("Neue Durchsage:", st.session_state.announcement)
            if new_ann != st.session_state.announcement:
                st.session_state.announcement = new_ann
                save_data()
                st.success("Durchsage gespeichert!")
            
            st.write("### 📜 Regeltext anpassen")
            new_rules = st.text_area("Regeln bearbeiten:", st.session_state.rules, height=180)
            if new_rules != st.session_state.rules:
                st.session_state.rules = new_rules
                save_data()
                st.success("Regeln gespeichert!")

        # TAB 3: Teamnamen & Captains (Fest miteinander gekoppelt!)
        with tab3:
            st.write("### 👥 Teamnamen & Captains bearbeiten (Bleiben fest zusammen!)")
            st.info("💡 Änderungen hier werden automatisch in einer Datei gespeichert und gehen nie verloren.")
            
            updated_teams = []
            for idx, item in enumerate(st.session_state.teams):
                col_t, col_c = st.columns(2)
                with col_t:
                    t_val = st.text_input(f"Team {idx+1}", item["team"], key=f"team_in_{idx}")
                with col_c:
                    c_val = st.text_input(f"Captain {idx+1}", item["captain"], key=f"capt_in_{idx}")
                updated_teams.append({"team": t_val, "captain": c_val})
                
            if st.button("💾 Alle Teamnamen & Captains speichern"):
                st.session_state.teams = updated_teams
                save_data()
                st.success("Teams & Captains erfolgreich gespeichert!")

        # TAB 4: Auslosung (Festes Team+Captain Objekt!)
        with tab4:
            st.write("### 🔀 Teams neu auslosen")
            st.warning("⚠️ Die Auslosung mischt die Teams zufällig in die Duelle. Team und Captain bleiben dabei 100% zusammen!")
            
            if st.button("🎲 Duelle zufällig auslosen"):
                random.shuffle(st.session_state.teams)
                save_data()
                st.success("Teams wurden neu gelost! Team und Captain blieben perfekt zusammen.")
                st.rerun()
                
            st.markdown("---")
            st.write("### 🔄 Auf Standardwerte zurücksetzen")
            if st.button("🚨 Alle Daten zurücksetzen"):
                def_d = default_data()
                st.session_state.teams = def_d["teams"]
                st.session_state.scores_r1 = def_d["scores_r1"]
                st.session_state.announcement = def_d["announcement"]
                st.session_state.rules = def_d["rules"]
                save_data()
                st.success("Alle Daten auf Standardwerte zurückgesetzt!")
                st.rerun()
