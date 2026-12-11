import streamlit as st
import json
import os
import base64
import random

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
    .stButton>button { background-color: #b71c1c; color: white; border-radius: 8px; font-weight: bold; width: 100%; min-height: 44px; }
    .stButton>button:hover { background-color: #d32f2f; color: white; }
    .match-card { background: white; padding: 15px; border-radius: 10px; border-left: 5px solid #b71c1c; box-shadow: 0 2px 5px rgba(0,0,0,0.05); margin-bottom: 15px; }
    .status-badge-live { background-color: #ffebee; color: #c62828; padding: 4px 8px; border-radius: 5px; font-weight: bold; font-size: 0.9rem; }
    .status-badge-wartend { background-color: #fff8e1; color: #f57f17; padding: 4px 8px; border-radius: 5px; font-weight: bold; font-size: 0.9rem; }
    .status-badge-beendet { background-color: #e8f5e9; color: #2e7d32; padding: 4px 8px; border-radius: 5px; font-weight: bold; font-size: 0.9rem; }
    .status-badge-freilos { background-color: #e0f7fa; color: #006064; padding: 4px 8px; border-radius: 5px; font-weight: bold; font-size: 0.9rem; }
    .header-box { text-align: center; background: linear-gradient(135deg, #b71c1c, #880e4f); color: white; padding: 20px; border-radius: 12px; margin-bottom: 20px; }
    .header-box h1 { margin: 0; font-size: 1.8rem; font-weight: 800; color: white; }
    .header-box p { margin: 5px 0 0 0; opacity: 0.9; font-size: 1.0rem; }
    </style>
""", unsafe_allow_html=True)

# Datenspeicherung (JSON)
def save_data():
    data = {
        "teams": st.session_state.teams,
        "captains": st.session_state.captains,
        "announcement": st.session_state.announcement,
        "rules": st.session_state.rules,
        "scores_r1": st.session_state.scores_r1,
        "tournament_started": st.session_state.get("tournament_started", False)
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                st.session_state.teams = data.get("teams", [f"Team {i+1}" for i in range(24)])
                st.session_state.captains = data.get("captains", [f"Captain {i+1}" for i in range(24)])
                st.session_state.announcement = data.get("announcement", "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!")
                st.session_state.rules = data.get("rules", "1. Best-of-3 pro Duell in den Runden 1 bis 3.\n2. 4 Würfe pro Durchgang (1-12 Punkte auf dem Lattl).\n3. Runde 1: 12 Duelle -> Sieger steigen in Runde 2 auf.\n4. Runde 2: 6 Duelle -> Sieger steigen in Runde 3 auf.\n5. Runde 3: 3 Duelle -> Alle 3 Sieger spielen das 3er-Finale.\n6. 3er-Finale: Alle 3 Teams werfen je 4 Schüsse, die Gesamtsumme entscheidet über Platz 1, 2 und 3.\n7. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl).")
                st.session_state.scores_r1 = data.get("scores_r1", {str(i): {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(12)})
                # Key alignment: ensure keys are ints or strings as expected
                scores_clean = {}
                for k, v in st.session_state.scores_r1.items():
                    scores_clean[int(k)] = v
                st.session_state.scores_r1 = scores_clean
                st.session_state.tournament_started = data.get("tournament_started", False)
        except Exception as e:
            st.error(f"Fehler beim Laden der Daten: {e}")

# State Initialisierung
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
if "tournament_started" not in st.session_state:
    st.session_state.tournament_started = False

if not os.path.exists(DATA_FILE) and "loaded" not in st.session_state:
    st.session_state.loaded = True
else:
    load_data()

# Header mit Logo & Titel
st.markdown("""
<div class="header-box">
    <h1>🥌 Runkelbrüder Wessum</h1>
    <p>Lattlschießen 2026 — Live Scoreboard & Turnierplan</p>
</div>
""", unsafe_allow_html=True)

# Navigation
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard & Spiele", "📊 Statistiken & Auswertung", "📜 Regeln & Durchsagen", "🔒 Admin-Bereich"],
    horizontal=True
)

def is_freilos(name):
    return "freilos" in str(name).lower() or str(name).strip() == "—" or str(name).strip() == "-"

# 1. Zuschauermodus (Live Scoreboard)
if menu == "🏆 Live Scoreboard & Spiele":
    if st.session_state.announcement:
        st.info(f"📢 **Spontaner Hinweis:** {st.session_state.announcement}")
    
    if not st.session_state.tournament_started:
        st.warning("⏳ Das Turnier hat noch nicht begonnen. Die Paarungen stehen bereit!")

    st.write("### 🔴 Runde 1 (12 Duelle)")
    
    for i in range(12):
        match = st.session_state.scores_r1[i]
        t1, t2 = st.session_state.teams[i*2], st.session_state.teams[i*2+1]
        c1, c2 = st.session_state.captains[i*2], st.session_state.captains[i*2+1]
        
        t1_free = is_freilos(t1)
        t2_free = is_freilos(t2)
        
        status = match["status"]
        if t1_free or t2_free:
            status_html = '<span class="status-badge-freilos">🎟️ FREILOS (AUTOWIN)</span>'
        elif status == "Live":
            status_html = '<span class="status-badge-live">🔴 LIVE AM LATTL</span>'
        elif status == "Wartend":
            status_html = '<span class="status-badge-wartend">⌛ IN VORBEREITUNG</span>'
        elif status == "Beendet":
            status_html = '<span class="status-badge-beendet">✅ BEENDET</span>'
        else:
            status_html = '<span>⚪ Offen</span>'
            
        sum1, sum2 = sum(match["w1"]), sum(match["w2"])
        
        title_t1 = f"🎟️ {t1}" if t1_free else t1
        title_t2 = f"🎟️ {t2}" if t2_free else t2
        
        with st.expander(f"Spiel {i+1}: {title_t1} vs. {title_t2}", expanded=(status in ["Live", "Wartend"])):
            st.markdown(f"**Status:** {status_html}", unsafe_allow_html=True)
            st.write("")
            col1, col2 = st.columns(2)
            with col1:
                if t1_free:
                    st.markdown(f"**🎟️ {t1}** *(Freilos)*")
                    st.write("Automatisch weiter in Runde 2")
                else:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    w_str = " - ".join(map(str, match["w1"]))
                    st.write(f"Würfe: `{w_str}` | **Gesamt: {sum1} Pkt.**")
            with col2:
                if t2_free:
                    st.markdown(f"**🎟️ {t2}** *(Freilos)*")
                    st.write("Automatisch weiter in Runde 2")
                else:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    w_str = " - ".join(map(str, match["w1"]))
                    st.write(f"Würfe: `{w_str}` | **Gesamt: {sum2} Pkt.**")

# 2. Statistiken
elif menu == "📊 Statistiken & Auswertung":
    st.write("### 📊 Team-Übersicht & Durchschnittspunkte")
    
    stats_data = []
    for i in range(24):
        t_name = st.session_state.teams[i]
        c_name = st.session_state.captains[i]
        
        # Calculate stats from R1
        m_idx = i // 2
        m = st.session_state.scores_r1[m_idx]
        is_t1 = (i % 2 == 0)
        shots = m["w1"] if is_t1 else m["w2"]
        opp_shots = m["w2"] if is_t1 else m["w1"]
        opp_name = st.session_state.teams[m_idx*2+1] if is_t1 else st.session_state.teams[m_idx*2]
        
        t_free = is_freilos(t_name)
        opp_free = is_freilos(opp_name)
        
        pts = sum(shots)
        avg = round(pts / 4.0, 2) if pts > 0 else 0.0
        
        status_str = "🟢 Aktiv"
        if t_free:
            status_str = "🎟️ Freilos"
        elif opp_free:
            status_str = "🟢 Weiter (Freilos)"
        elif m["status"] == "Beendet":
            if pts > sum(opp_shots):
                status_str = "🟢 Weiter (Sieger R1)"
            else:
                status_str = "🔴 Ausgeschieden"
                
        stats_data.append({
            "Team": t_name,
            "Captain": c_name,
            "R1 Punkte": pts,
            "Ø Pkt/Wurf": avg,
            "Status": status_str
        })
    
    st.dataframe(stats_data, use_container_width=True)

# 3. Regelbereich
elif menu == "📜 Regeln & Durchsagen":
    st.write("### 📜 Offizielle Turnierregeln")
    st.text_area("Regelwerk", st.session_state.rules, height=220, disabled=True)

# 4. Admin-Bereich mit PIN
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        # Quick Action Header
        st.write("---")
        c_start, c_reset = st.columns(2)
        with c_start:
            if not st.session_state.tournament_started:
                if st.button("🚀 TURNIER OFFIZIELL STARTEN"):
                    st.session_state.tournament_started = True
                    st.session_state.scores_r1[0]["status"] = "Live"
                    if len(st.session_state.scores_r1) > 1:
                        st.session_state.scores_r1[1]["status"] = "Wartend"
                    save_data()
                    st.success("Turnier gestartet! Spiel 1 ist jetzt LIVE!")
                    st.rerun()
            else:
                st.info("🏆 Turnier läuft!")
        with c_reset:
            if st.button("🔄 SPIELSTÄNDE ZURÜCKSETZEN (TEAMS BEHALTEN)"):
                for idx in range(12):
                    st.session_state.scores_r1[idx] = {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"}
                st.session_state.tournament_started = False
                save_data()
                st.success("Alle Spielstände wurden zurückgesetzt. Teams & Paarungen bleiben bestehen!")
                st.rerun()
        st.write("---")
        
        tab1, tab2, tab3 = st.tabs(["🎮 Spiele & Punkte", "👥 Teams, Captains & Freilose", "📢 Live-Hinweise & Regeln"])
        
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
                
            if st.button("💾 Spiel speichern & Status Auto-Update"):
                m["status"] = "Beendet"
                # Auto update next matches
                if match_idx + 1 < 12:
                    st.session_state.scores_r1[match_idx + 1]["status"] = "Live"
                if match_idx + 2 < 12:
                    st.session_state.scores_r1[match_idx + 2]["status"] = "Wartend"
                save_data()
                st.success(f"Spiel {match_idx+1} als Beendet gespeichert! Nächstes Spiel schaltet auf Live.")
                st.rerun()

        with tab3:
            st.write("### 📢 Spontane Durchsage ändern")
            st.session_state.announcement = st.text_input("Neue Durchsage:", st.session_state.announcement)
            
            st.write("### 📜 Regeltext anpassen")
            st.session_state.rules = st.text_area("Regeln bearbeiten:", st.session_state.rules, height=180)
            
            if st.button("💾 Durchsage & Regeln speichern"):
                save_data()
                st.success("Hinweise & Regeln wurden aktualisiert!")
                st.rerun()
            
        with tab2:
            st.write("### 👥 Teamnamen & Captains bearbeiten")
            
            # Quick Button for Freilose 21-24
            st.markdown("#### ⚡ Schnellauswahl für unvollständige Felder")
            if st.button("🎟️ Teams 21 bis 24 direkt als FREILOS setzen (Captain: —)"):
                for f_i in range(20, 24):
                    st.session_state.teams[f_i] = f"Freilos {f_i-19}"
                    st.session_state.captains[f_i] = "—"
                    st.session_state[f"team_name_{f_i}"] = f"Freilos {f_i-19}"
                    st.session_state[f"capt_name_{f_i}"] = "—"
                save_data()
                st.success("Teams 21-24 wurden direkt zu Freilos 1-4 & Captain '—' gesetzt!")
                st.rerun()
                
            st.write("---")
            
            # Shuffle Button
            if st.button("🎲 Duelle zufällig neu auslosen (Teams & Captains bleiben gekoppelt!)"):
                pairs = list(zip(st.session_state.teams, st.session_state.captains))
                random.shuffle(pairs)
                st.session_state.teams = [p[0] for p in pairs]
                st.session_state.captains = [p[1] for p in pairs]
                for idx_p in range(24):
                    st.session_state[f"team_name_{idx_p}"] = st.session_state.teams[idx_p]
                    st.session_state[f"capt_name_{idx_p}"] = st.session_state.captains[idx_p]
                save_data()
                st.success("Duelle neu gelost!")
                st.rerun()
                
            st.write("---")
            
            for t_idx in range(24):
                c_col1, c_col2, c_col3 = st.columns([2, 2, 1])
                with c_col1:
                    val_t = st.text_input(
                        f"Team {t_idx+1} Name",
                        value=st.session_state.teams[t_idx],
                        key=f"team_name_{t_idx}"
                    )
                    st.session_state.teams[t_idx] = val_t
                with c_col2:
                    val_c = st.text_input(
                        f"Team {t_idx+1} Captain",
                        value=st.session_state.captains[t_idx],
                        key=f"capt_name_{t_idx}"
                    )
                    st.session_state.captains[t_idx] = val_c
                with c_col3:
                    st.write("")
                    st.write("")
                    if st.button(f"🎟️ Freilos", key=f"btn_free_{t_idx}"):
                        st.session_state.teams[t_idx] = "Freilos"
                        st.session_state.captains[t_idx] = "—"
                        st.session_state[f"team_name_{t_idx}"] = "Freilos"
                        st.session_state[f"capt_name_{t_idx}"] = "—"
                        save_data()
                        st.success(f"Team {t_idx+1} zu Freilos geändert!")
                        st.rerun()

            st.write("")
            if st.button("💾 Alle Teamnamen & Captains speichern"):
                save_data()
                st.success("Teamnamen & Captains erfolgreich gespeichert!")
                st.rerun()

    elif pin_input != "":
        st.error("Falsche PIN! Bitte versuche es erneut.")
