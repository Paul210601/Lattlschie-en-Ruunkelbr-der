import streamlit as st
from PIL import Image

# =========================================================
# 🔑 ADMIN-PASSWORT:
# =========================================================
ADMIN_PIN = "1632"
# =========================================================

st.set_page_config(
    page_title="Runkelbrüder Wessum - Lattlschießen 2026",
    layout="wide",
    page_icon="🥌"
)

# Custom Styling (Rot-Weiß Runkelbrüder Wessum Identity & Mobile-Optimierung)
st.markdown("""
    <style>
    .main { background-color: #fcfcfc; }
    .stButton>button { background-color: #b71c1c; color: white; border-radius: 8px; font-weight: bold; width: 100%; }
    .stButton>button:hover { background-color: #d32f2f; color: white; }
    .status-live { background-color: #ffebee; color: #c62828; padding: 4px 10px; border-radius: 6px; font-weight: bold; font-size: 0.85rem; }
    .status-wartend { background-color: #fff8e1; color: #f57f17; padding: 4px 10px; border-radius: 6px; font-weight: bold; font-size: 0.85rem; }
    .status-beendet { background-color: #e8f5e9; color: #2e7d32; padding: 4px 10px; border-radius: 6px; font-weight: bold; font-size: 0.85rem; }
    .status-offen { background-color: #f5f5f5; color: #616161; padding: 4px 10px; border-radius: 6px; font-weight: bold; font-size: 0.85rem; }
    .set-box { background-color: #ffffff; border: 1px solid #e0e0e0; border-radius: 8px; padding: 10px; margin-bottom: 8px; }
    .set-winner { font-weight: bold; color: #b71c1c; }
    .gold-box { background-color: #fffde7; border: 2px solid #fbc02d; border-radius: 10px; padding: 15px; text-align: center; }
    .silver-box { background-color: #f5f5f5; border: 2px solid #9e9e9e; border-radius: 10px; padding: 15px; text-align: center; }
    .bronze-box { background-color: #efebe9; border: 2px solid #8d6e63; border-radius: 10px; padding: 15px; text-align: center; }
    </style>
""", unsafe_allow_html=True)

# State-Initialisierung
if "tourney_title" not in st.session_state:
    st.session_state.tourney_title = "Runkelbrüder Wessum — Lattlschießen 2026"
if "tourney_sub" not in st.session_state:
    st.session_state.tourney_sub = "Live-Scoreboard, Best-of-3 Duelle & 3er-Finale"
if "sponsor_name" not in st.session_state:
    st.session_state.sponsor_name = "Sponsor: Okulen Plastics"
if "logo_club" not in st.session_state:
    st.session_state.logo_club = None
if "logo_sponsor" not in st.session_state:
    st.session_state.logo_sponsor = None

if "teams" not in st.session_state:
    st.session_state.teams = [f"Team {i+1}" for i in range(24)]
if "captains" not in st.session_state:
    st.session_state.captains = [f"Captain {i+1}" for i in range(24)]

if "announcement" not in st.session_state:
    st.session_state.announcement = "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!"
if "rules" not in st.session_state:
    st.session_state.rules = """1. Best-of-3 Sätze pro Duell in Runde 1 bis 3.
2. Ein Satz besteht aus 4 Würfen je Team auf das Lattl (1 bis 12 Punkte pro Wurf).
3. Das Team mit den meisten Punkten im Satz gewinnt den Satz (1:0 in Sätzen).
4. Wer zuerst 2 Sätze gewinnt (2:0 oder 2:1), gewinnt das Duell und steigt in die nächste Runde auf!
5. Runde 1: 24 Teams in 12 Duellen -> 12 Sieger steigen auf.
6. Runde 2: 12 Sieger in 6 Duellen -> 6 Sieger steigen auf.
7. Runde 3: 6 Sieger in 3 Duellen (Halbfinale) -> Die 3 Sieger erreichen das 3er-Finale!
8. 3er-Finale: Alle 3 Finalisten werfen je 4 Schüsse. Die höchste Gesamtsumme gewinnt Gold (1. Platz), Silber (2. Platz) & Bronze (3. Platz).
9. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl)."""

if "schedule" not in st.session_state:
    st.session_state.schedule = """* **14:00 Uhr:** Eröffnung & Begrüßung auf der Eisbahn
* **14:30 Uhr:** Runde 1 (12 Duelle im Best-of-3)
* **17:00 Uhr:** Runde 2 (6 Duelle im Best-of-3)
* **18:30 Uhr:** Runde 3 (3 Halbfinal-Duelle im Best-of-3)
* **19:30 Uhr:** 🏆 **Großes 3er-Finale** (4 Würfe je Team)
* **20:30 Uhr:** Siegerehrung & Runkelbrüder Party"""

# Best-of-3 Runden-Datenstrukturen
# Jedes Match hat 3 Sätze: s1, s2, s3 (jeweils {"w1": [0,0,0,0], "w2": [0,0,0,0]})
def init_match_bo3():
    return {
        "status": "Offen",
        "s1": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
        "s2": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
        "s3": {"w1": [0,0,0,0], "w2": [0,0,0,0]}
    }

if "scores_r1" not in st.session_state:
    st.session_state.scores_r1 = {i: init_match_bo3() for i in range(12)}

if "scores_r2" not in st.session_state:
    st.session_state.scores_r2 = {
        i: {**init_match_bo3(), "t1": f"Sieger R1 S{i*2+1}", "t2": f"Sieger R1 S{i*2+2}"}
        for i in range(6)
    }

if "scores_r3" not in st.session_state:
    st.session_state.scores_r3 = {
        i: {**init_match_bo3(), "t1": f"Sieger R2 S{i*2+1}", "t2": f"Sieger R2 S{i*2+2}"}
        for i in range(3)
    }

if "scores_final" not in st.session_state:
    st.session_state.scores_final = {
        0: {"team": "Finalist 1 (Sieger R3 S1)", "w": [0,0,0,0]},
        1: {"team": "Finalist 2 (Sieger R3 S2)", "w": [0,0,0,0]},
        2: {"team": "Finalist 3 (Sieger R3 S3)", "w": [0,0,0,0]},
    }

# Hilfsfunktion: Berechnung Best-of-3 Sätze
def calc_bo3_result(m):
    set_wins_1 = 0
    set_wins_2 = 0
    sets_played = 0
    
    set_details = []
    for s_name, s_label in [("s1", "Satz 1"), ("s2", "Satz 2"), ("s3", "Satz 3")]:
        sum1 = sum(m[s_name]["w1"])
        sum2 = sum(m[s_name]["w2"])
        if sum1 > 0 or sum2 > 0:
            sets_played += 1
            if sum1 > sum2:
                set_wins_1 += 1
                winner_text = "Team 1 gewinnt Satz"
            elif sum2 > sum1:
                set_wins_2 += 1
                winner_text = "Team 2 gewinnt Satz"
            else:
                winner_text = "Unentschieden im Satz"
            set_details.append(f"{s_label}: {sum1} vs. {sum2} Pkt. ({winner_text})")
        else:
            set_details.append(f"{s_label}: Noch nicht gespielt")
            
    return set_wins_1, set_wins_2, set_details

# =========================================================
# HEADER MIT LOGOS & TITEL
# =========================================================
col_head_l, col_head_m, col_head_r = st.columns([1, 4, 1])

with col_head_l:
    if st.session_state.logo_club is not None:
        st.image(st.session_state.logo_club, use_container_width=True)
    else:
        st.markdown("### 🥌 **Runkelbrüder**\n*Wessum e.V.*")

with col_head_m:
    st.title(st.session_state.tourney_title)
    st.caption(st.session_state.tourney_sub)

with col_head_r:
    if st.session_state.logo_sponsor is not None:
        st.image(st.session_state.logo_sponsor, use_container_width=True)
    else:
        st.markdown(f"### 🤝 **Okulen**\n*{st.session_state.sponsor_name}*")

st.divider()

# NAVIGATION
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard (Best-of-3)", "📜 Regeln & Zeitplan", "👥 24 Teams & Captains", "🔒 Admin-Bereich"],
    horizontal=True
)

# =========================================================
# 1. LIVE SCOREBOARD
# =========================================================
if menu == "🏆 Live Scoreboard (Best-of-3)":
    st.info(f"📢 **Live-Hinweis:** {st.session_state.announcement}")
    
    r_tab1, r_tab2, r_tab3, r_tab4 = st.tabs([
        "🔴 Runde 1 (12 Best-of-3 Duelle)",
        "🥈 Runde 2 (6 Best-of-3 Duelle)",
        "🥇 Runde 3 (3 Halbfinals)",
        "🏆 3er-Finale"
    ])
    
    # --- RUNDE 1 ---
    with r_tab1:
        st.write("### 🔴 Runde 1 — Best-of-3 Sätze (12 Duelle)")
        for i in range(12):
            m = st.session_state.scores_r1[i]
            t1, t2 = st.session_state.teams[i*2], st.session_state.teams[i*2+1]
            c1, c2 = st.session_state.captains[i*2], st.session_state.captains[i*2+1]
            
            sw1, sw2, details = calc_bo3_result(m)
            status_cls = f"status-{m['status'].lower()}"
            
            with st.expander(f"Spiel {i+1}: {t1} ({sw1}) vs. ({sw2}) {t2} — [{m['status'].upper()}]", expanded=(m['status'] in ["Live", "Wartend"])):
                st.markdown(f"Status: <span class='{status_cls}'>{m['status'].upper()}</span> | **Satzstand: {sw1} : {sw2}**", unsafe_allow_html=True)
                st.write("")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                with col_b:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                
                # Sätze anzeigen
                for s_idx, (s_key, s_name) in enumerate([("s1", "Satz 1"), ("s2", "Satz 2"), ("s3", "Satz 3")]):
                    w1_arr, w2_arr = m[s_key]["w1"], m[s_key]["w2"]
                    sum1, sum2 = sum(w1_arr), sum(w2_arr)
                    w1_str = " - ".join(str(x) for x in w1_arr)
                    w2_str = " - ".join(str(x) for x in w2_arr)
                    
                    st.markdown(f"**{s_name}:** `{w1_str}` (**{sum1} Pkt.**) vs. `{w2_str}` (**{sum2} Pkt.**)")
                
                if m['status'] == 'Beendet':
                    winner = t1 if sw1 > sw2 else (t2 if sw2 > sw1 else "Unentschieden (Stechen!)")
                    st.success(f"🏆 **Sieger:** {winner} (Endstand: {sw1}:{sw2} Sätze)")

    # --- RUNDE 2 ---
    with r_tab2:
        st.write("### 🥈 Runde 2 — Best-of-3 Sätze (6 Duelle)")
        for i in range(6):
            m = st.session_state.scores_r2[i]
            sw1, sw2, details = calc_bo3_result(m)
            status_cls = f"status-{m['status'].lower()}"
            
            with st.expander(f"Spiel {i+13}: {m['t1']} ({sw1}) vs. ({sw2}) {m['t2']} — [{m['status'].upper()}]", expanded=(m['status'] in ["Live", "Wartend"])):
                st.markdown(f"Status: <span class='{status_cls}'>{m['status'].upper()}</span> | **Satzstand: {sw1} : {sw2}**", unsafe_allow_html=True)
                st.write("")
                for s_key, s_name in [("s1", "Satz 1"), ("s2", "Satz 2"), ("s3", "Satz 3")]:
                    w1_arr, w2_arr = m[s_key]["w1"], m[s_key]["w2"]
                    sum1, sum2 = sum(w1_arr), sum(w2_arr)
                    w1_str = " - ".join(str(x) for x in w1_arr)
                    w2_str = " - ".join(str(x) for x in w2_arr)
                    st.markdown(f"**{s_name}:** {m['t1']} (`{w1_str}` = **{sum1}**) vs. {m['t2']} (`{w2_str}` = **{sum2}**)")
                if m['status'] == 'Beendet':
                    winner = m['t1'] if sw1 > sw2 else (m['t2'] if sw2 > sw1 else "Unentschieden (Stechen!)")
                    st.success(f"🏆 **Sieger:** {winner}")

    # --- RUNDE 3 ---
    with r_tab3:
        st.write("### 🥇 Runde 3 — Best-of-3 Halbfinale (3 Duelle)")
        for i in range(3):
            m = st.session_state.scores_r3[i]
            sw1, sw2, details = calc_bo3_result(m)
            status_cls = f"status-{m['status'].lower()}"
            
            with st.expander(f"Spiel {i+19}: {m['t1']} ({sw1}) vs. ({sw2}) {m['t2']} — [{m['status'].upper()}]", expanded=(m['status'] in ["Live", "Wartend"])):
                st.markdown(f"Status: <span class='{status_cls}'>{m['status'].upper()}</span> | **Satzstand: {sw1} : {sw2}**", unsafe_allow_html=True)
                st.write("")
                for s_key, s_name in [("s1", "Satz 1"), ("s2", "Satz 2"), ("s3", "Satz 3")]:
                    w1_arr, w2_arr = m[s_key]["w1"], m[s_key]["w2"]
                    sum1, sum2 = sum(w1_arr), sum(w2_arr)
                    w1_str = " - ".join(str(x) for x in w1_arr)
                    w2_str = " - ".join(str(x) for x in w2_arr)
                    st.markdown(f"**{s_name}:** {m['t1']} (`{w1_str}` = **{sum1}**) vs. {m['t2']} (`{w2_str}` = **{sum2}**)")
                if m['status'] == 'Beendet':
                    winner = m['t1'] if sw1 > sw2 else (m['t2'] if sw2 > sw1 else "Unentschieden (Stechen!)")
                    st.success(f"🏆 **Finalist:** {winner}")

    # --- 3ER FINALE ---
    with r_tab4:
        st.write("### 🏆 Großes 3er-Finale")
        st.write("Alle 3 Sieger aus Runde 3 treten im Finale gegeneinander an. Jedes Team hat 4 Würfe. Wer die meiste Punktzahl auf dem Lattl erzielt, ist Turniersieger!")
        
        fin_results = []
        for f_idx in range(3):
            fdata = st.session_state.scores_final[f_idx]
            f_sum = sum(fdata["w"])
            fin_results.append((fdata["team"], fdata["w"], f_sum))
            
        fin_sorted = sorted(fin_results, key=lambda x: x[2], reverse=True)
        
        c_gold, c_silv, c_brnz = st.columns(3)
        cards = [c_gold, c_silv, c_brnz]
        titles = ["🥇 1. Platz (Gold)", "🥈 2. Platz (Silber)", "🥉 3. Platz (Bronze)"]
        styles = ["gold-box", "silver-box", "bronze-box"]
        
        for idx, (t_name, t_w, t_sum) in enumerate(fin_sorted):
            w_str = " - ".join(str(x) for x in t_w)
            with cards[idx]:
                st.markdown(f"""
                <div class="{styles[idx]}">
                    <h2>{titles[idx]}</h2>
                    <h3>{t_name}</h3>
                    <p>Würfe: <code>{w_str}</code></p>
                    <h1><strong>{t_sum} Pkt.</strong></h1>
                </div>
                """, unsafe_allow_html=True)

# =========================================================
# 2. REGELN & ZEITPLAN
# =========================================================
elif menu == "📜 Regeln & Zeitplan":
    col_r1, col_r2 = st.columns([2, 1])
    with col_r1:
        st.write("### 📜 Offizielles Regelwerk")
        st.text_area("Regelwerk", st.session_state.rules, height=300, disabled=True)
    with col_r2:
        st.write("### 🕒 Zeitplan & Ablauf")
        st.markdown(st.session_state.schedule)

# =========================================================
# 3. 24 TEAMS & CAPTAINS
# =========================================================
elif menu == "👥 24 Teams & Captains":
    st.write("### 👥 Alle 24 teilnehmenden Mannschaften")
    t_col1, t_col2 = st.columns(2)
    for i in range(24):
        target_col = t_col1 if i < 12 else t_col2
        with target_col:
            st.markdown(f"**Team {i+1}:** {st.session_state.teams[i]} *(Captain: {st.session_state.captains[i]})*")

# =========================================================
# 4. ADMIN-BEREICH
# =========================================================
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        a_tab1, a_tab2, a_tab3, a_tab4, a_tab5 = st.tabs([
            "🎮 Best-of-3 Runden (1-3)",
            "🏆 Admin 3er-Finale",
            "🖼️ Logos & Bilder hochladen",
            "📜 Texte, Regeln & Zeitplan",
            "👥 Teams & Captains"
        ])
        
        # --- TAB 1: BEST OF 3 RUNDEN ---
        with a_tab1:
            st.write("### 🎮 Spielstände eintragen (Best-of-3 Sätze)")
            r_sel = st.radio("Runde wählen:", ["Runde 1 (12 Duelle)", "Runde 2 (6 Duelle)", "Runde 3 (3 Duelle)"], horizontal=True)
            
            if "Runde 1" in r_sel:
                idx = st.selectbox("Spiel R1:", range(12), format_func=lambda x: f"Spiel {x+1}: {st.session_state.teams[x*2]} vs {st.session_state.teams[x*2+1]}")
                m = st.session_state.scores_r1[idx]
                t1_n, t2_n = st.session_state.teams[idx*2], st.session_state.teams[idx*2+1]
            elif "Runde 2" in r_sel:
                idx = st.selectbox("Spiel R2:", range(6), format_func=lambda x: f"Spiel {x+13}: {st.session_state.scores_r2[x]['t1']} vs {st.session_state.scores_r2[x]['t2']}")
                m = st.session_state.scores_r2[idx]
                m["t1"] = st.text_input("Team 1 Name:", m["t1"], key=f"r2_n1_{idx}")
                m["t2"] = st.text_input("Team 2 Name:", m["t2"], key=f"r2_n2_{idx}")
                t1_n, t2_n = m["t1"], m["t2"]
            else:
                idx = st.selectbox("Spiel R3:", range(3), format_func=lambda x: f"Spiel {x+19}: {st.session_state.scores_r3[x]['t1']} vs {st.session_state.scores_r3[x]['t2']}")
                m = st.session_state.scores_r3[idx]
                m["t1"] = st.text_input("Team 1 Name:", m["t1"], key=f"r3_n1_{idx}")
                m["t2"] = st.text_input("Team 2 Name:", m["t2"], key=f"r3_n2_{idx}")
                t1_n, t2_n = m["t1"], m["t2"]
                
            m["status"] = st.radio("Spiel-Status:", ["Offen", "Wartend", "Live", "Beendet"], horizontal=True, index=["Offen", "Wartend", "Live", "Beendet"].index(m["status"]), key=f"st_sel_{r_sel}_{idx}")
            
            st.write("#### 🎯 Sätze eintragen (Best-of-3)")
            for s_key, s_name in [("s1", "Satz 1"), ("s2", "Satz 2"), ("s3", "Satz 3")]:
                st.markdown(f"**{s_name}**")
                col_w1, col_w2 = st.columns(2)
                with col_w1:
                    st.caption(f"{t1_n} (4 Würfe)")
                    w1_n = []
                    for j in range(4):
                        val = st.number_input(f"{t1_n} - Wurf {j+1}", 0, 12, int(m[s_key]["w1"][j]), key=f"w1_{r_sel}_{idx}_{s_key}_{j}")
                        w1_n.append(val)
                    m[s_key]["w1"] = w1_n
                with col_w2:
                    st.caption(f"{t2_n} (4 Würfe)")
                    w2_n = []
                    for j in range(4):
                        val = st.number_input(f"{t2_n} - Wurf {j+1}", 0, 12, int(m[s_key]["w2"][j]), key=f"w2_{r_sel}_{idx}_{s_key}_{j}")
                        w2_n.append(val)
                    m[s_key]["w2"] = w2_n
                st.divider()

        # --- TAB 2: ADMIN 3ER FINALE ---
        with a_tab2:
            st.write("### 🏆 3er-Finale Ergebnisse eintragen")
            for f_i in range(3):
                fdata = st.session_state.scores_final[f_i]
                st.markdown(f"#### Finalist {f_i+1}")
                fdata["team"] = st.text_input(f"Teamname Finalist {f_i+1}:", fdata["team"], key=f"fin_adm_name_{f_i}")
                f_cols = st.columns(4)
                w_arr = []
                for j in range(4):
                    with f_cols[j]:
                        val = st.number_input(f"Wurf {j+1}", 0, 12, int(fdata["w"][j]), key=f"fin_adm_w_{f_i}_{j}")
                        w_arr.append(val)
                fdata["w"] = w_arr

        # --- TAB 3: LOGOS & BILDER ---
        with a_tab3:
            st.write("### 🖼️ Logos & Bilder hochladen")
            st.info("Lade hier euer Vereinslogo (z. B. Runkelbrüder) oder Sponsorlogo (z. B. Okulen Plastics) hoch. Sie werden direkt oben im Kopfbereich angezeigt!")
            
            up_club = st.file_uploader("Vereins-Logo hochladen (z.B. PNG/JPG)", type=["png", "jpg", "jpeg"], key="up_club")
            if up_club is not None:
                st.session_state.logo_club = Image.open(up_club)
                st.success("Vereinslogo erfolgreich geladen!")
                
            up_sponsor = st.file_uploader("Sponsor-Logo hochladen (z.B. Okulen Plastics)", type=["png", "jpg", "jpeg"], key="up_sponsor")
            if up_sponsor is not None:
                st.session_state.logo_sponsor = Image.open(up_sponsor)
                st.success("Sponsorlogo erfolgreich geladen!")
                
            st.write("#### Sponsor-Bezeichnung ändern")
            st.session_state.sponsor_name = st.text_input("Sponsor Name/Text:", st.session_state.sponsor_name)

        # --- TAB 4: TEXTE & REGELN ---
        with a_tab4:
            st.write("### 📜 Turnier-Texte & Hinweise bearbeiten")
            st.session_state.tourney_title = st.text_input("Turnier-Titel:", st.session_state.tourney_title)
            st.session_state.tourney_sub = st.text_input("Untertitel:", st.session_state.tourney_sub)
            st.session_state.announcement = st.text_input("Live-Hinweis / Spontane Durchsage:", st.session_state.announcement)
            st.session_state.rules = st.text_area("Regelwerk bearbeiten:", st.session_state.rules, height=200)
            st.session_state.schedule = st.text_area("Zeitplan bearbeiten:", st.session_state.schedule, height=180)

        # --- TAB 5: TEAMS & CAPTAINS ---
        with a_tab5:
            st.write("### 👥 Alle 24 Teamnamen & Captains bearbeiten")
            for t_i in range(24):
                ca, cb = st.columns(2)
                with ca:
                    st.session_state.teams[t_i] = st.text_input(f"Team {t_i+1} Name", st.session_state.teams[t_i], key=f"t_n_edit_{t_i}")
                with cb:
                    st.session_state.captains[t_i] = st.text_input(f"Captain {t_i+1} Name", st.session_state.captains[t_i], key=f"c_n_edit_{t_i}")

    elif pin_input != "":
        st.error("Falsche PIN! Bitte versuche es erneut.")
