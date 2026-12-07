import streamlit as st
import json
import os
import base64
import io
import random
import pandas as pd
from PIL import Image

# =========================================================
# 🔑 ADMIN-PASSWORT & DATENPFAD:
# =========================================================
ADMIN_PIN = "1632"
DATA_FILE = "data.json"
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
    .call-banner { background-color: #b71c1c; color: white; padding: 12px 18px; border-radius: 8px; font-weight: bold; font-size: 1.1rem; margin-bottom: 15px; text-align: center; box-shadow: 0 4px 10px rgba(183,28,28,0.2); }
    .gold-box { background-color: #fffde7; border: 2px solid #fbc02d; border-radius: 10px; padding: 15px; text-align: center; color: #333; }
    .silver-box { background-color: #f5f5f5; border: 2px solid #9e9e9e; border-radius: 10px; padding: 15px; text-align: center; color: #333; }
    .bronze-box { background-color: #efebe9; border: 2px solid #8d6e63; border-radius: 10px; padding: 15px; text-align: center; color: #333; }
    </style>
""", unsafe_allow_html=True)

# Standarddaten
def get_default_data():
    return {
        "tourney_title": "Runkelbrüder Wessum — Lattlschießen 2026",
        "tourney_sub": "Live-Scoreboard, Best-of-3 Duelle & 3er-Finale",
        "sponsor_name": "Sponsor: Okulen Plastics",
        "logo_club_b64": None,
        "logo_sponsor_b64": None,
        "active_call": "",
        "teams": [f"Team {i+1}" for i in range(24)],
        "captains": [f"Captain {i+1}" for i in range(24)],
        "announcement": "Willkommen zum Lattlschießen 2026 der Runkelbrüder Wessum!",
        "rules": """1. Best-of-3 Sätze pro Duell in Runde 1 bis 3.
2. Ein Satz besteht aus 4 Würfen je Team auf das Lattl (1 bis 12 Punkte pro Wurf).
3. Das Team mit den meisten Punkten im Satz gewinnt den Satz (1:0 in Sätzen).
4. Wer zuerst 2 Sätze gewinnt (2:0 oder 2:1), gewinnt das Duell und steigt automatisch in die nächste Runde auf!
5. Runde 1: 24 Teams in 12 Duellen -> Die 12 Sieger steigen automatisch in Runde 2 auf.
6. Runde 2: 12 Sieger in 6 Duellen -> Die 6 Sieger steigen automatisch in Runde 3 auf.
7. Runde 3: 6 Sieger in 3 Duellen (Halbfinale) -> Die 3 Sieger erreichen das 3er-Finale!
8. 3er-Finale: Alle 3 Finalisten werfen je 4 Schüsse. Die höchste Gesamtsumme gewinnt Gold (1. Platz), Silber (2. Platz) & Bronze (3. Platz).
9. Stechen bei Punktgleichheit: Golden Shot (1 Schuss aufs Lattl).""",
        "schedule": """* **14:00 Uhr:** Eröffnung & Begrüßung auf der Eisbahn
* **14:30 Uhr:** Runde 1 (12 Duelle im Best-of-3)
* **17:00 Uhr:** Runde 2 (6 Duelle im Best-of-3)
* **18:30 Uhr:** Runde 3 (3 Halbfinal-Duelle im Best-of-3)
* **19:30 Uhr:** 🏆 **Großes 3er-Finale** (4 Würfe je Team)
* **20:30 Uhr:** Siegerehrung & Runkelbrüder Party""",
        "scores_r1": {
            str(i): {
                "status": "Offen",
                "s1": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
                "s2": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
                "s3": {"w1": [0,0,0,0], "w2": [0,0,0,0]}
            } for i in range(12)
        },
        "scores_r2": {
            str(i): {
                "status": "Offen",
                "t1": f"Sieger R1 S{i*2+1}", "t2": f"Sieger R1 S{i*2+2}",
                "s1": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
                "s2": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
                "s3": {"w1": [0,0,0,0], "w2": [0,0,0,0]}
            } for i in range(6)
        },
        "scores_r3": {
            str(i): {
                "status": "Offen",
                "t1": f"Sieger R2 S{i*2+1}", "t2": f"Sieger R2 S{i*2+2}",
                "s1": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
                "s2": {"w1": [0,0,0,0], "w2": [0,0,0,0]},
                "s3": {"w1": [0,0,0,0], "w2": [0,0,0,0]}
            } for i in range(3)
        },
        "scores_final": {
            "0": {"team": "Finalist 1 (Sieger R3 S1)", "w": [0,0,0,0]},
            "1": {"team": "Finalist 2 (Sieger R3 S2)", "w": [0,0,0,0]},
            "2": {"team": "Finalist 3 (Sieger R3 S3)", "w": [0,0,0,0]}
        }
    }

# Hilfsfunktion: Best-of-3 Berechnung
def calc_bo3_result(m):
    sw1, sw2 = 0, 0
    for s_name in ["s1", "s2", "s3"]:
        sum1 = sum(m[s_name]["w1"])
        sum2 = sum(m[s_name]["w2"])
        if sum1 > sum2 and (sum1 > 0 or sum2 > 0):
            sw1 += 1
        elif sum2 > sum1 and (sum1 > 0 or sum2 > 0):
            sw2 += 1
    return sw1, sw2

# AUTOMATISCHER TURNIERBAUM
def update_bracket_advancement(data):
    for i in range(12):
        m1 = data["scores_r1"][str(i)]
        if m1["status"] == "Beendet":
            sw1, sw2 = calc_bo3_result(m1)
            t1_name = data["teams"][i*2]
            t2_name = data["teams"][i*2+1]
            winner = t1_name if sw1 > sw2 else (t2_name if sw2 > sw1 else None)
            if winner:
                target_r2_idx = str(i // 2)
                if i % 2 == 0:
                    data["scores_r2"][target_r2_idx]["t1"] = winner
                else:
                    data["scores_r2"][target_r2_idx]["t2"] = winner

    for i in range(6):
        m2 = data["scores_r2"][str(i)]
        if m2["status"] == "Beendet":
            sw1, sw2 = calc_bo3_result(m2)
            winner = m2["t1"] if sw1 > sw2 else (m2["t2"] if sw2 > sw1 else None)
            if winner:
                target_r3_idx = str(i // 2)
                if i % 2 == 0:
                    data["scores_r3"][target_r3_idx]["t1"] = winner
                else:
                    data["scores_r3"][target_r3_idx]["t2"] = winner

    for i in range(3):
        m3 = data["scores_r3"][str(i)]
        if m3["status"] == "Beendet":
            sw1, sw2 = calc_bo3_result(m3)
            winner = m3["t1"] if sw1 > sw2 else (m3["t2"] if sw2 > sw1 else None)
            if winner:
                data["scores_final"][str(i)]["team"] = winner

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
                update_bracket_advancement(d)
                return d
        except Exception:
            d = get_default_data()
            update_bracket_advancement(d)
            return d
    d = get_default_data()
    update_bracket_advancement(d)
    return d

def save_data(data):
    update_bracket_advancement(data)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def b64_to_image(b64_str):
    if b64_str:
        try:
            img_bytes = base64.b64decode(b64_str)
            return Image.open(io.BytesIO(img_bytes))
        except Exception:
            return None
    return None

data = load_data()

# HEADER
col_head_l, col_head_m, col_head_r = st.columns([1.2, 3.6, 1.2])

with col_head_l:
    club_img = b64_to_image(data.get("logo_club_b64"))
    if club_img is not None:
        st.image(club_img, use_container_width=True)
    else:
        st.markdown("### 🥌 **Runkelbrüder**\n*Wessum e.V.*")

with col_head_m:
    st.title(data.get("tourney_title", "Runkelbrüder Wessum — Lattlschießen 2026"))
    st.caption(data.get("tourney_sub", "Live-Scoreboard, Best-of-3 Duelle & 3er-Finale"))

with col_head_r:
    sponsor_img = b64_to_image(data.get("logo_sponsor_b64"))
    if sponsor_img is not None:
        st.image(sponsor_img, use_container_width=True)
    else:
        st.markdown(f"### 🤝 **Okulen**\n*{data.get('sponsor_name', 'Sponsor: Okulen Plastics')}*")

# LIVE-AUFRUF BANNER (FALLS AKTIV)
if data.get("active_call"):
    st.markdown(f'<div class="call-banner">🚨 <strong>BAHN-AUFRUF:</strong> {data["active_call"]} 🚨</div>', unsafe_allow_html=True)

st.divider()

# NAVIGATION
menu = st.radio(
    "Navigation",
    ["🏆 Live Scoreboard (Best-of-3)", "📊 Team-Statistiken & Ranking", "📜 Regeln & Zeitplan", "👥 24 Teams & Captains", "🔒 Admin-Bereich"],
    horizontal=True
)

# 1. LIVE SCOREBOARD
if menu == "🏆 Live Scoreboard (Best-of-3)":
    st.info(f"📢 **Live-Hinweis:** {data.get('announcement', '')}")
    
    r_tab1, r_tab2, r_tab3, r_tab4 = st.tabs([
        "🔴 Runde 1 (12 Duelle)",
        "🥈 Runde 2 (6 Duelle)",
        "🥇 Runde 3 (Halbfinale)",
        "🏆 3er-Finale"
    ])
    
    with r_tab1:
        st.write("### 🔴 Runde 1 — Best-of-3 Sätze (12 Duelle)")
        for i in range(12):
            m = data["scores_r1"][str(i)]
            t1, t2 = data["teams"][i*2], data["teams"][i*2+1]
            c1, c2 = data["captains"][i*2], data["captains"][i*2+1]
            sw1, sw2 = calc_bo3_result(m)
            status_cls = f"status-{m['status'].lower()}"
            
            with st.expander(f"Spiel {i+1}: {t1} ({sw1}) vs. ({sw2}) {t2} — [{m['status'].upper()}]", expanded=(m['status'] in ["Live", "Wartend"])):
                st.markdown(f"Status: <span class='{status_cls}'>{m['status'].upper()}</span> | **Satzstand: {sw1} : {sw2}**", unsafe_allow_html=True)
                st.write("")
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**🎗️ {t1}** *(Capt. {c1})*")
                with col_b:
                    st.markdown(f"**🎗️ {t2}** *(Capt. {c2})*")
                
                for s_key, s_name in [("s1", "Satz 1"), ("s2", "Satz 2"), ("s3", "Satz 3")]:
                    w1_arr, w2_arr = m[s_key]["w1"], m[s_key]["w2"]
                    sum1, sum2 = sum(w1_arr), sum(w2_arr)
                    w1_str = " - ".join(str(x) for x in w1_arr)
                    w2_str = " - ".join(str(x) for x in w2_arr)
                    st.markdown(f"**{s_name}:** `{w1_str}` (**{sum1} Pkt.**) vs. `{w2_str}` (**{sum2} Pkt.**)")
                
                if m['status'] == 'Beendet':
                    winner = t1 if sw1 > sw2 else (t2 if sw2 > sw1 else "Unentschieden (Stechen!)")
                    st.success(f"🏆 **Sieger:** {winner} ({sw1}:{sw2} Sätze) ➔ Automatisch in Runde 2!")

    with r_tab2:
        st.write("### 🥈 Runde 2 — Best-of-3 Sätze (6 Duelle)")
        for i in range(6):
            m = data["scores_r2"][str(i)]
            sw1, sw2 = calc_bo3_result(m)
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
                    st.success(f"🏆 **Sieger:** {winner} ➔ Automatisch in Runde 3!")

    with r_tab3:
        st.write("### 🥇 Runde 3 — Best-of-3 Halbfinale (3 Duelle)")
        for i in range(3):
            m = data["scores_r3"][str(i)]
            sw1, sw2 = calc_bo3_result(m)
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
                    st.success(f"🏆 **Finalist:** {winner} ➔ Automatisch im 3er-Finale!")

    with r_tab4:
        st.write("### 🏆 Großes 3er-Finale")
        st.write("Die 3 Sieger aus Runde 3 treten im Finale gegeneinander an. Jedes Team hat 4 Würfe.")
        
        fin_results = []
        for f_idx in range(3):
            fdata = data["scores_final"][str(f_idx)]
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

# 2. STATISTIK-TABELLE & RANKING
elif menu == "📊 Team-Statistiken & Ranking":
    st.write("### 📊 Gesamt-Statistik & Performance-Ranking")
    st.info("Klicke auf die Spaltenköpfe in der Tabelle, um nach **Punkten**, **Würfen** oder **Punkteschnitt pro Wurf** zu sortieren!")
    
    # Berechne Statistiken für alle Teams
    stats = {}
    for idx, t_name in enumerate(data["teams"]):
        stats[t_name] = {
            "Team": t_name,
            "Captain": data["captains"][idx],
            "Gesamtpunkte": 0,
            "Würfe": 0,
            "Höchster Wurf": 0,
            "Sätze Gewonnen": 0
        }
        
    # Durchsuche Runde 1, 2, 3 und Finale
    for r_key in ["scores_r1", "scores_r2", "scores_r3"]:
        for m_idx, m in data[r_key].items():
            if r_key == "scores_r1":
                t1 = data["teams"][int(m_idx)*2]
                t2 = data["teams"][int(m_idx)*2+1]
            else:
                t1 = m["t1"]
                t2 = m["t2"]
                
            for s_key in ["s1", "s2", "s3"]:
                w1 = m[s_key]["w1"]
                w2 = m[s_key]["w2"]
                
                sum1, sum2 = sum(w1), sum(w2)
                non_zero1 = [x for x in w1 if x > 0]
                non_zero2 = [x for x in w2 if x > 0]
                
                if t1 in stats:
                    stats[t1]["Gesamtpunkte"] += sum1
                    stats[t1]["Würfe"] += len(non_zero1)
                    if non_zero1:
                        stats[t1]["Höchster Wurf"] = max(stats[t1]["Höchster Wurf"], max(non_zero1))
                    if sum1 > sum2 and (sum1 > 0 or sum2 > 0):
                        stats[t1]["Sätze Gewonnen"] += 1
                        
                if t2 in stats:
                    stats[t2]["Gesamtpunkte"] += sum2
                    stats[t2]["Würfe"] += len(non_zero2)
                    if non_zero2:
                        stats[t2]["Höchster Wurf"] = max(stats[t2]["Höchster Wurf"], max(non_zero2))
                    if sum2 > sum1 and (sum1 > 0 or sum2 > 0):
                        stats[t2]["Sätze Gewonnen"] += 1

    # Finale Würfe berücksichtigen
    for f_idx, fdata in data["scores_final"].items():
        t_name = fdata["team"]
        non_zero = [x for x in fdata["w"] if x > 0]
        if t_name in stats:
            stats[t_name]["Gesamtpunkte"] += sum(fdata["w"])
            stats[t_name]["Würfe"] += len(non_zero)
            if non_zero:
                stats[t_name]["Höchster Wurf"] = max(stats[t_name]["Höchster Wurf"], max(non_zero))

    # Erstelle Pandas Dataframe
    df_list = []
    for t_name, d_stat in stats.items():
        w_count = d_stat["Würfe"]
        pts = d_stat["Gesamtpunkte"]
        avg = round(pts / w_count, 2) if w_count > 0 else 0.0
        df_list.append({
            "Team": d_stat["Team"],
            "Captain": d_stat["Captain"],
            "Gesamtpunkte": pts,
            "Absolvierte Würfe": w_count,
            "Ø Punkteschnitt": avg,
            "Höchster Wurf": d_stat["Höchster Wurf"],
            "Sätze Gewonnen": d_stat["Sätze Gewonnen"]
        })
        
    df = pd.DataFrame(df_list)
    df = df.sort_values(by=["Gesamtpunkte", "Ø Punkteschnitt"], ascending=False)
    
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Ø Punkteschnitt": st.column_config.NumberColumn("Ø Punkteschnitt / Wurf", format="%.2f Pkt"),
            "Gesamtpunkte": st.column_config.NumberColumn("Gesamtpunkte", format="%d Pkt"),
        }
    )

# 3. REGELN & ZEITPLAN
elif menu == "📜 Regeln & Zeitplan":
    col_r1, col_r2 = st.columns([2, 1])
    with col_r1:
        st.write("### 📜 Offizielles Regelwerk")
        st.text_area("Regelwerk", data.get("rules", ""), height=300, disabled=True)
    with col_r2:
        st.write("### 🕒 Zeitplan & Ablauf")
        st.markdown(data.get("schedule", ""))

# 4. 24 TEAMS & CAPTAINS
elif menu == "👥 24 Teams & Captains":
    st.write("### 👥 Alle 24 teilnehmenden Mannschaften")
    t_col1, t_col2 = st.columns(2)
    for i in range(24):
        target_col = t_col1 if i < 12 else t_col2
        with target_col:
            st.markdown(f"**Team {i+1}:** {data['teams'][i]} *(Captain: {data['captains'][i]})*")

# 5. ADMIN-BEREICH
elif menu == "🔒 Admin-Bereich":
    pin_input = st.text_input("Bitte Admin-PIN eingeben:", type="password")
    
    if pin_input == ADMIN_PIN:
        st.success("Erfolgreich als Admin eingeloggt!")
        
        a_tab1, a_tab2, a_tab3, a_tab4, a_tab5, a_tab6 = st.tabs([
            "🎮 Best-of-3 Runden (1-3)",
            "📢 Bahn-Aufruf (Push Banner)",
            "🎲 Runde 1 Auslosung",
            "🏆 Admin 3er-Finale",
            "🖼️ Logos & Bilder",
            "👥 Teams & Texte"
        ])
        
        # TAB 1: BEST OF 3 RUNDEN
        with a_tab1:
            st.write("### 🎮 Spielstände eintragen (Best-of-3 Sätze)")
            r_sel = st.radio("Runde wählen:", ["Runde 1 (12 Duelle)", "Runde 2 (6 Duelle)", "Runde 3 (3 Duelle)"], horizontal=True)
            
            if "Runde 1" in r_sel:
                idx = st.selectbox("Spiel R1:", range(12), format_func=lambda x: f"Spiel {x+1}: {data['teams'][x*2]} vs {data['teams'][x*2+1]}")
                m = data["scores_r1"][str(idx)]
                t1_n, t2_n = data['teams'][idx*2], data['teams'][idx*2+1]
            elif "Runde 2" in r_sel:
                idx = st.selectbox("Spiel R2:", range(6), format_func=lambda x: f"Spiel {x+13}: {data['scores_r2'][str(x)]['t1']} vs {data['scores_r2'][str(x)]['t2']}")
                m = data["scores_r2"][str(idx)]
                new_t1 = st.text_input("Team 1 Name (Auto oder Manuell):", m["t1"], key=f"r2_n1_{idx}")
                new_t2 = st.text_input("Team 2 Name (Auto oder Manuell):", m["t2"], key=f"r2_n2_{idx}")
                m["t1"], m["t2"] = new_t1, new_t2
                t1_n, t2_n = m["t1"], m["t2"]
            else:
                idx = st.selectbox("Spiel R3:", range(3), format_func=lambda x: f"Spiel {x+19}: {data['scores_r3'][str(x)]['t1']} vs {data['scores_r3'][str(x)]['t2']}")
                m = data["scores_r3"][str(idx)]
                new_t1 = st.text_input("Team 1 Name (Auto oder Manuell):", m["t1"], key=f"r3_n1_{idx}")
                new_t2 = st.text_input("Team 2 Name (Auto oder Manuell):", m["t2"], key=f"r3_n2_{idx}")
                m["t1"], m["t2"] = new_t1, new_t2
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

            if st.button("💾 Spielstand speichern & Sieger weiterleiten"):
                save_data(data)
                st.success("✅ Spielstand gespeichert! Der Sieger rückt automatisch vor.")

        # TAB 2: BAHN-AUFRUF
        with a_tab2:
            st.write("### 📢 Aufruf zur Eisbahn (Push-Banner)")
            st.info("Schalte hier einen roten Eilmeldungs-Banner ganz oben auf der Webseite frei, um Teams zur Bahn zu rufen!")
            
            call_text = st.text_input("Welche Teams sollen zur Bahn gerufen werden?", placeholder="z. B. Team 3 vs. Team 4 bitte sofort zur Bahn 1!")
            col_call1, col_call2 = st.columns(2)
            with col_call1:
                if st.button("🚨 Aufruf-Banner aktivieren"):
                    data["active_call"] = call_text
                    save_data(data)
                    st.success("Banner aktiviert!")
            with col_call2:
                if st.button("❌ Aufruf-Banner ausblenden"):
                    data["active_call"] = ""
                    save_data(data)
                    st.success("Banner ausgeblendet!")

        # TAB 3: AUSLOSUNG RUNDE 1
        with a_tab3:
            st.write("### 🎲 Runde 1 zufällig auslosen")
            st.warning("⚠️ **Achtung:** Durch das Auslosen werden die 24 Teams nach dem Zufallsprinzip den 12 Duellen in Runde 1 zugewiesen!")
            if st.button("🎲 Jetzt Runde 1 zufällig auslosen!"):
                teams_copy = list(data["teams"])
                random.shuffle(teams_copy)
                data["teams"] = teams_copy
                save_data(data)
                st.success("🎲 Runde 1 wurde erfolgreich ausgelost und neu gemischt!")

        # TAB 4: ADMIN 3ER FINALE
        with a_tab4:
            st.write("### 🏆 3er-Finale Ergebnisse eintragen")
            for f_i in range(3):
                fdata = data["scores_final"][str(f_i)]
                st.markdown(f"#### Finalist {f_i+1}")
                fdata["team"] = st.text_input(f"Teamname Finalist {f_i+1}:", fdata["team"], key=f"fin_adm_name_{f_i}")
                f_cols = st.columns(4)
                w_arr = []
                for j in range(4):
                    with f_cols[j]:
                        val = st.number_input(f"Wurf {j+1}", 0, 12, int(fdata["w"][j]), key=f"fin_adm_w_{f_i}_{j}")
                        w_arr.append(val)
                fdata["w"] = w_arr
            
            if st.button("💾 Finale-Ergebnisse speichern"):
                save_data(data)
                st.success("✅ Finalstände dauerhaft gespeichert!")

        # TAB 5: LOGOS & BILDER
        with a_tab5:
            st.write("### 🖼️ Logos & Bilder hochladen")
            col_l1, col_l2 = st.columns(2)
            
            with col_l1:
                st.write("#### 🛡️ Vereins-Logo")
                up_club = st.file_uploader("Vereinslogo hochladen (PNG/JPG)", type=["png", "jpg", "jpeg"], key="up_club")
                if up_club is not None:
                    b64_club = base64.b64encode(up_club.getvalue()).decode("utf-8")
                    data["logo_club_b64"] = b64_club
                    save_data(data)
                    st.success("✅ Vereinslogo gespeichert!")
                
                if data.get("logo_club_b64"):
                    st.caption("Aktuelles Vereinslogo:")
                    st.image(b64_to_image(data.get("logo_club_b64")), width=150)
                    if st.button("🗑️ Vereinslogo löschen"):
                        data["logo_club_b64"] = None
                        save_data(data)
                        st.rerun()

            with col_l2:
                st.write("#### 🤝 Sponsor-Logo")
                up_sponsor = st.file_uploader("Sponsorlogo hochladen (PNG/JPG)", type=["png", "jpg", "jpeg"], key="up_sponsor")
                if up_sponsor is not None:
                    b64_spon = base64.b64encode(up_sponsor.getvalue()).decode("utf-8")
                    data["logo_sponsor_b64"] = b64_spon
                    save_data(data)
                    st.success("✅ Sponsorlogo gespeichert!")
                    
                if data.get("logo_sponsor_b64"):
                    st.caption("Aktuelles Sponsorlogo:")
                    st.image(b64_to_image(data.get("logo_sponsor_b64")), width=150)
                    if st.button("🗑️ Sponsorlogo löschen"):
                        data["logo_sponsor_b64"] = None
                        save_data(data)
                        st.rerun()
                        
            st.write("#### Sponsor-Bezeichnung ändern")
            new_spon = st.text_input("Sponsor Name/Text:", data.get("sponsor_name", "Sponsor: Okulen Plastics"))
            if new_spon != data.get("sponsor_name"):
                data["sponsor_name"] = new_spon
                save_data(data)
                st.success("Sponsorname gespeichert!")

        # TAB 6: TEAMS & TEXTE
        with a_tab6:
            st.write("### 📜 Turnier-Texte & Hinweise bearbeiten")
            data["tourney_title"] = st.text_input("Turnier-Titel:", data.get("tourney_title", ""))
            data["tourney_sub"] = st.text_input("Untertitel:", data.get("tourney_sub", ""))
            data["announcement"] = st.text_input("Live-Hinweis / Spontane Durchsage:", data.get("announcement", ""))
            data["rules"] = st.text_area("Regelwerk bearbeiten:", data.get("rules", ""), height=180)
            data["schedule"] = st.text_area("Zeitplan bearbeiten:", data.get("schedule", ""), height=150)
            
            if st.button("💾 Texte & Regeln speichern"):
                save_data(data)
                st.success("✅ Regeln & Texte gespeichert!")
                
            st.divider()
            st.write("### 👥 Alle 24 Teamnamen & Captains bearbeiten")
            for t_i in range(24):
                ca, cb = st.columns(2)
                with ca:
                    data["teams"][t_i] = st.text_input(f"Team {t_i+1} Name", data["teams"][t_i], key=f"t_n_edit_{t_i}")
                with cb:
                    data["captains"][t_i] = st.text_input(f"Captain {t_i+1} Name", data["captains"][t_i], key=f"c_n_edit_{t_i}")
            
            if st.button("💾 Teamnamen & Captains speichern"):
                save_data(data)
                st.success("✅ Teamnamen gespeichert!")

    elif pin_input != "":
        st.error("Falsche PIN! Bitte versuche es erneut.")
