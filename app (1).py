import streamlit as st

# =========================================================
# 🔑 DEIN ADMIN-PASSWORT:
# =========================================================
ADMIN_PIN = "1632"
# =========================================================

st.set_page_config(
    page_title="Runkelbrüder Wessum - Lattlschießen 2026",
    layout="wide",
    page_icon="🥌"
)

# Custom Styling (Rot-Weiß Runkelbrüder Wessum Identity)
st.markdown("""
    <style>
    .main { background-color: #fcfcfc; }
    .stButton>button { background-color: #b71c1c; color: white; border-radius: 8px; font-weight: bold; width: 100%; }
    .stButton>button:hover { background-color: #d32f2f; color: white; }
    .status-live { background-color: #ffebee; color: #c62828; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-wartend { background-color: #fff8e1; color: #f57f17; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-beendet { background-color: #e8f5e9; color: #2e7d32; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    .status-offen { background-color: #f5f5f5; color: #616161; padding: 4px 8px; border-radius: 5px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# State-Initialisierung
if "teams" not in st.session_state:
    st.session_state.teams = [f"Team {i+1}" for i in range(24)]
if "captains" not in st.session_state:
    st.session_state.captains = [f"Captain {i+1}" for i in range(24)]
if "announcement" not in st.session_state:
    st.session_state.announcement = "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!"
if "rules" not in st.session_state:
    st.session_state.rules = """1. Best-of-3 pro Duell in Runde 1 bis 3 (je 4 Würfe pro Team).
2. Lattl-Punkte: Wertung 1 bis 12 Punkte je Wurf.
3. Runde 1: 24 Teams in 12 Duellen -> 12 Sieger steigen auf.
4. Runde 2: 12 Sieger in 6 Duellen -> 6 Sieger steigen auf.
5. Runde 3: 6 Sieger in 3 Duellen -> Die 3 Sieger erreichen das 3er-Finale.
6. 3er-Finale: Alle 3 Finalisten werfen je 4 Schüsse. Die Gesamtsumme entscheidet über Platz 1 (Gold), Platz 2 (Silber) & Platz 3 (Bronze).
7. Stechen: Bei Punktgleichheit entscheidet der Golden Shot (1 Schuss)."""

# Runden-Datenstrukturen
if "scores_r1" not in st.session_state:
    st.session_state.scores_r1 = {i: {"w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(12)}
if "scores_r2" not in st.session_state:
    st.session_state.scores_r2 = {i: {"t1": f"Sieger R1 S{i*2+1}", "t2": f"Sieger R1 S{i*2+2}", "w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(6)}
if "scores_r3" not in st.session_state:
    st.session_state.scores_r3 = {i: {"t1": f"Sieger R2 S{i*2+1}", "t2": f"Sieger R2 S{i*2+2}", "w1": [0,0,0,0], "w2": [0,0,0,0], "status": "Offen"} for i in range(3)}
if "scores_final" not in st.session_state:
    st.session_state.scores_final = {
        0: {"team": "Finalist 1 (Sieger R3 S1)", "w": [0,0,0,0]},
        1: {"team": "Finalist 2 (Sieger R3 S2)", "w": [0,0,0,0]},
        2: {"team": "Finalist 3 (Sieger R3 S3)", "w": [0,0,0,0]},
    }

# Kopfbereich
st.title("🥌 Runkelbrüder Wessum - Lattlschießen 2026")
st.subheader("Offizielle Turnier-Webseite & Live-Scoreboard")

menu = st.radio("Navigation", ["🏆 Live Scoreboard & Spiele", "📜 Regeln & Zeitplan", "🔒 Admin-Bereich"], horizontal=True)

# ---------------------------------------------------------
# 1. LIVE SCOREBOARD
# ---------------------------------------------------------
if menu == "🏆 Live Scoreboard & Spiele":
    st.info(f"📢 **Live-Hinweis:** {st.session_state.announcement}")
    
    r_tab1, r_tab2, r_tab3, r_tab4 = st.tabs(["🔴 Runde 1 (12 Duelle)", "🥈 Runde 2 (6 Duelle)", "🥇 Runde 3 (3 Duelle)", "🏆 3er-Finale"])
    
    with r_tab1:
        st.write("### Runde 1 — 24 Teams in 12 Duellen")
        for i in range(12):
            m = st.session_state.scores_r1[i]
            t1, t2 = st.session_state.teams[i*2], st.session_state.teams[i*2+1]
            c1, c2 = st.session_state.captains[i*2], st.session_state.captains[i*2+1]
            s1, s2 = sum(m["w1"]), sum(m["w2"])
            st_cls = f"status-{m['status'].lower()}"
            w1_str = " - ".join(str(x) for x in m["w1"])
            w2_str = " - ".join(str(x) for x in m["w2"])
            
            with st.expander(f"Spiel {i+1}: {t1} vs. {t2} — [{m['status'].upper()}]", expanded=(m['status'] in ["Live", "Wartend"])):
                st.markdown(f"Status: <span class='{st_cls}'>{m['status'].upper()}</span>", unsafe_allow_html=True)
                st.write("")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                    st.write(f"Würfe: `{w1_str}` | **Gesamt: {s1} Pkt.**")
                with col_b:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                    st.write(f"Würfe: `{w2_str}` | **Gesamt: {s2} Pkt.**")
                if m['status'] == 'Beendet':
                    winner = t1 if s1 > s2 else (t2 if s2 > s1 else "Unentschieden (Stechen!)")
                    st.success(f"🏆 **Sieger:** {winner}")

    with r_tab2:
        st.write("### Runde 2 — 12 Sieger in 6 Duellen")
        for i in range(6):
            m = st.session_state.scores_r2[i]
            s1, s2 = sum(m["w1"]), sum(m["w2"])
            st_cls = f"status-{m['status'].lower()}"
            w1_str = " - ".join(str(x) for x in m["w1"])
            w2_str = " - ".join(str(x) for x in m["w2"])
            with st.expander(f"Spiel {i+13}: {m['t1']} vs. {m['t2']} — [{m['status'].upper()}]", expanded=(m['status'] in ["Live", "Wartend"])):
                st.markdown(f"Status: <span class='{st_cls}'>{m['status'].upper()}</span>", unsafe_allow_html=True)
                st.write("")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**🎗️ {m['t1']}**")
                    st.write(f"Würfe: `{w1_str}` | **Gesamt: {s1} Pkt.**")
                with col_b:
                    st.markdown(f"**🎗️ {m['t2']}**")
                    st.write(f"Würfe: `{w2_str}` | **Gesamt: {s2} Pkt.**")

    with r_tab3:
        st.write("### Runde 3 — 6 Sieger in 3 Duellen (Halbfinale)")
        for i in range(3):
            m = st.session_state.scores_r3[i]
            s1, s2 = sum(m["w1"]), sum(m["w2"])
            st_cls = f"status-{m['status'].lower()}"
            w1_str = " - ".join(str(x) for x in m["w1"])
            w2_str = " - ".join(str(x) for x in m["w2"])
            with st.expander(f"Spiel {i+19}: {m['t1']} vs. {m['t2']} — [{m['status'].upper()}]", expanded=(m['status'] in ["Live", "Wartend"])):
                st.markdown(f"Status: <span class='{st_cls}'>{m['status'].upper()}</span>", unsafe_allow_html=True)
                st.write("")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**🎗️ {m['t1']}**")
                    st.write(f"Würfe: `{w1_str}` | **Gesamt: {s1} Pkt.**")
                with col_b:
                    st.markdown(f"**🎗️ {m['t2']}**")
                    st.write(f"Würfe: `{w2_str}` | **Gesamt: {s2} Pkt.**")

    with r_tab4:
        st.write("### 🏆 3er-Finale (Die besten 3 Teams)")
        st.write("Alle 3 Finalisten treten direkt gegeneinander an. Die höchste Gesamtsumme gewinnt das Turnierschild!")
        
        fin_results = []
        for f_idx in range(3):
            f_data = st.session_state.scores_final[f_idx]
            f_sum = sum(f_data["w"])
            fin_results.append((f_data["team"], f_data["w"], f_sum))
        
        # Sortieren nach Punkten
        fin_sorted = sorted(fin_results, key=lambda x: x[2], reverse=True)
        
        col1, col2, col3 = st.columns(3)
        medals = ["🥇 1. Platz (Gold)", "🥈 2. Platz (Silber)", "🥉 3. Platz (Bronze)"]
        cols = [col1, col2, col3]
        for idx, (t_name, t_w, t_sum) in enumerate(fin_sorted):
            w_str = " - ".join(str(x) for x in t_w)
            with cols[idx]:
                st.markdown(f"### {medals[idx]}")
                st.markdown(f"**{t_name}**")
                st.write(f"Würfe: `{w_str}`")
                st.markdown(f"## **{t_sum} Punkte**")

# ---------------------------------------------------------
# 2. REGELN & ZEITPLAN
# ---------------------------------------------------------
elif menu == "📜 Regeln & Zeitplan":
    col_r1, col_r2 = st.columns([2, 1])
    with col_r1:
        st.write("### 📜 Offizielles Regelwerk")
        st.text_area("Regeln", st.session_state.rules, height=250, disabled=True)
    with col_r2:
        st.write("### 🕒 Zeitplan (12.12.2026)")
        st.markdown("""
        * **14:00 Uhr:** Eröffnung & Begrüßung
        * **14:30 Uhr:** Runde 1 (12 Duelle)
        * **17:00 Uhr:** Runde 2 (6 Duelle)
        * **18:30 Uhr:** Runde 3 (3 Duelle)
        * **19:30 Uhr:** 🏆 **3er-Finale**
        * **20:30 Uhr:** Siegerehrung & Feier
        """)

# ---------------------------------------------------------
# 3. ADMIN-BEREICH
# ---------------------------------------------------------
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        a_tab1, a_tab2, a_tab3, a_tab4, a_tab5 = st.tabs([
            "🔴 Admin Runde 1", "🥈 Admin Runde 2", "🥇 Admin Runde 3", "🏆 Admin 3er-Finale", "👥 Teams & Einstellungen"
        ])
        
        with a_tab1:
            st.write("### Spielstände Runde 1 eintragen")
            idx1 = st.selectbox("Spiel Runde 1 auswählen:", range(12), format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs {st.session_state.teams[x*2+1]}")
            m = st.session_state.scores_r1[idx1]
            m["status"] = st.radio("Status Spiel R1:", ["Offen", "Wartend", "Live", "Beendet"], horizontal=True, index=["Offen", "Wartend", "Live", "Beendet"].index(m["status"]), key=f"r1_st_{idx1}")
            c_a, c_b = st.columns(2)
            with c_a:
                st.write(f"**{st.session_state.teams[idx1*2]}**:")
                m["w1"] = [st.number_input(f"Wurf {j+1}", 0, 12, int(m["w1"][j]), key=f"r1_t1_{idx1}_{j}") for j in range(4)]
            with c_b:
                st.write(f"**{st.session_state.teams[idx1*2+1]}**:")
                m["w2"] = [st.number_input(f"Wurf {j+1}", 0, 12, int(m["w2"][j]), key=f"r1_t2_{idx1}_{j}") for j in range(4)]

        with a_tab2:
            st.write("### Spielstände Runde 2 eintragen")
            idx2 = st.selectbox("Spiel Runde 2 auswählen:", range(6), format_func=lambda x: f"Spiel {x+13}: {st.session_state.scores_r2[x]['t1']} vs {st.session_state.scores_r2[x]['t2']}")
            m2 = st.session_state.scores_r2[idx2]
            m2["t1"] = st.text_input(f"Team 1 (Spiel {idx2+13}):", m2["t1"], key=f"r2_name1_{idx2}")
            m2["t2"] = st.text_input(f"Team 2 (Spiel {idx2+13}):", m2["t2"], key=f"r2_name2_{idx2}")
            m2["status"] = st.radio("Status Spiel R2:", ["Offen", "Wartend", "Live", "Beendet"], horizontal=True, index=["Offen", "Wartend", "Live", "Beendet"].index(m2["status"]), key=f"r2_st_{idx2}")
            c_a, c_b = st.columns(2)
            with c_a:
                st.write(f"**{m2['t1']}**:")
                m2["w1"] = [st.number_input(f"Wurf {j+1}", 0, 12, int(m2["w1"][j]), key=f"r2_t1_{idx2}_{j}") for j in range(4)]
            with c_b:
                st.write(f"**{m2['t2']}**:")
                m2["w2"] = [st.number_input(f"Wurf {j+1}", 0, 12, int(m2["w2"][j]), key=f"r2_t2_{idx2}_{j}") for j in range(4)]

        with a_tab3:
            st.write("### Spielstände Runde 3 eintragen")
            idx3 = st.selectbox("Spiel Runde 3 auswählen:", range(3), format_func=lambda x: f"Spiel {x+19}: {st.session_state.scores_r3[x]['t1']} vs {st.session_state.scores_r3[x]['t2']}")
            m3 = st.session_state.scores_r3[idx3]
            m3["t1"] = st.text_input(f"Team 1 (Spiel {idx3+19}):", m3["t1"], key=f"r3_name1_{idx3}")
            m3["t2"] = st.text_input(f"Team 2 (Spiel {idx3+19}):", m3["t2"], key=f"r3_name2_{idx3}")
            m3["status"] = st.radio("Status Spiel R3:", ["Offen", "Wartend", "Live", "Beendet"], horizontal=True, index=["Offen", "Wartend", "Live", "Beendet"].index(m3["status"]), key=f"r3_st_{idx3}")
            c_a, c_b = st.columns(2)
            with c_a:
                st.write(f"**{m3['t1']}**:")
                m3["w1"] = [st.number_input(f"Wurf {j+1}", 0, 12, int(m3["w1"][j]), key=f"r3_t1_{idx3}_{j}") for j in range(4)]
            with c_b:
                st.write(f"**{m3['t2']}**:")
                m3["w2"] = [st.number_input(f"Wurf {j+1}", 0, 12, int(m3["w2"][j]), key=f"r3_t2_{idx3}_{j}") for j in range(4)]

        with a_tab4:
            st.write("### 🏆 3er-Finale eintragen")
            for f_idx in range(3):
                fdata = st.session_state.scores_final[f_idx]
                st.markdown(f"#### Finalist {f_idx+1}")
                fdata["team"] = st.text_input(f"Teamname Finalist {f_idx+1}:", fdata["team"], key=f"fin_name_{f_idx}")
                f_cols = st.columns(4)
                w_new = []
                for j in range(4):
                    with f_cols[j]:
                        val = st.number_input(f"Wurf {j+1}", 0, 12, int(fdata["w"][j]), key=f"fin_w_{f_idx}_{j}")
                        w_new.append(val)
                fdata["w"] = w_new

        with a_tab5:
            st.write("### 📢 Durchsage & Regeln")
            st.session_state.announcement = st.text_input("Live-Hinweis:", st.session_state.announcement)
            st.session_state.rules = st.text_area("Regelwerk:", st.session_state.rules, height=180)
            
            st.write("### 👥 Teams & Captains (24 Teams)")
            for t_i in range(24):
                ca, cb = st.columns(2)
                with ca:
                    st.session_state.teams[t_i] = st.text_input(f"Team {t_i+1}", st.session_state.teams[t_i], key=f"tm_n_{t_i}")
                with cb:
                    st.session_state.captains[t_i] = st.text_input(f"Captain {t_i+1}", st.session_state.captains[t_i], key=f"cp_n_{t_i}")
    elif pin_input != "":
        st.error("Falsche PIN!")
