import streamlit as st
import pandas as pd
import random
import json

# Page Config (Mobile-First)
st.set_page_config(
    page_title="Lattlschießen — Runkelbrüder Wessum",
    page_icon="🥌",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Mobile Optimization & Clean Styling
st.markdown("""
<style>
    /* Mobile responsive containers */
    .stApp {
        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }
    
    /* Responsive card headers */
    .mobile-header {
        background: linear-gradient(135deg, #1b4332 0%, #2d6a4f 100%);
        color: white;
        padding: 15px;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .mobile-header h1 {
        font-size: 1.5rem !important;
        margin: 0;
        color: #ffffff !important;
    }
    
    .mobile-header p {
        font-size: 0.9rem;
        margin-top: 5px;
        color: #d8f3dc;
    }

    /* Status Badges */
    .badge-active {
        background-color: #d4edda;
        color: #155724;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
        display: inline-block;
    }
    
    .badge-out {
        background-color: #f8d7da;
        color: #721c24;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
        display: inline-block;
    }
    
    .badge-winner {
        background-color: #fff3cd;
        color: #856404;
        padding: 4px 10px;
        border-radius: 12px;
        font-weight: bold;
        font-size: 0.85rem;
        display: inline-block;
    }

    /* Mobile Table Customization */
    div[data-testid="stDataFrame"] {
        width: 100% !important;
    }
    
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: bold;
        padding: 8px 16px;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# INITIAL SESSION STATE
# ----------------------------------------------------

# Default 24 Teams with explicit linked Captains
DEFAULT_TEAMS = [
    {"id": i+1, "team": f"Team {i+1}", "captain": f"Captain {chr(65 + (i % 26))}"}
    for i in range(24)
]

if 'teams' not in st.session_state:
    st.session_state.teams = DEFAULT_TEAMS

if 'matches' not in st.session_state:
    st.session_state.matches = {
        "Runde 1": [],
        "Runde 2": [],
        "Runde 3": [],
        "Finale": []
    }

if 'stats' not in st.session_state:
    # Stats dict mapping team_id to {total_points: 0, total_throws: 0, status: 'Aktiv'}
    st.session_state.stats = {
        t['id']: {"total_points": 0, "total_throws": 0, "status": "🟢 Aktiv"}
        for t in st.session_state.teams
    }

if 'admin_logged_in' not in st.session_state:
    st.session_state.admin_logged_in = False

# ----------------------------------------------------
# HELPER FUNCTIONS
# ----------------------------------------------------

def draw_round_1():
    """Auslosung der 12 Spiele für Runde 1. Team + Captain bleiben strikt als Objekt gekoppelt!"""
    # Create a copy of teams list containing linked objects
    shuffled_teams = st.session_state.teams.copy()
    random.shuffle(shuffled_teams)
    
    r1_matches = []
    for i in range(0, 24, 2):
        t1 = shuffled_teams[i]
        t2 = shuffled_teams[i+1]
        r1_matches.append({
            "match_id": (i // 2) + 1,
            "team1": t1,  # Entire dict {id, team, captain}
            "team2": t2,  # Entire dict {id, team, captain}
            "scores_t1": [0, 0, 0], # Sets 1, 2, 3
            "scores_t2": [0, 0, 0],
            "throws_t1": [0, 0, 0], # Throws count per set
            "throws_t2": [0, 0, 0],
            "winner": None,
            "completed": False
        })
    st.session_state.matches["Runde 1"] = r1_matches
    # Reset stats
    for t in st.session_state.teams:
        st.session_state.stats[t['id']] = {"total_points": 0, "total_throws": 0, "status": "🟢 Aktiv"}

def get_team_by_id(team_id):
    for t in st.session_state.teams:
        if t['id'] == team_id:
            return t
    return {"team": f"Team {team_id}", "captain": "Unbekannt"}

# ----------------------------------------------------
# HEADER & NAVIGATION
# ----------------------------------------------------

st.markdown("""
<div class="mobile-header">
    <h1>🥌 Lattlschießen Wessum</h1>
    <p>Runkelbrüder • Offizielles Turnier & Live-Scoreboard</p>
</div>
""", unsafe_allow_html=True)

# Admin Login Bar
with st.sidebar:
    st.header("🔒 Admin-Bereich")
    if not st.session_state.admin_logged_in:
        pwd = st.text_input("Passwort", type="password", key="admin_pwd_input")
        if st.button("Einloggen"):
            if pwd == "123456" or pwd == "runkel":
                st.session_state.admin_logged_in = True
                st.success("Erfolgreich als Admin eingeloggt!")
                st.rerun()
            else:
                st.error("Falsches Passwort! (Test: 123456)")
    else:
        st.success("Angemeldet als Administrator")
        if st.button("Abmelden"):
            st.session_state.admin_logged_in = False
            st.rerun()
            
    st.markdown("---")
    st.subheader("⚙️ Turnier-Steuerung")
    if st.session_state.admin_logged_in:
        if st.button("🎲 Neue Auslosung (Runde 1)"):
            draw_round_1()
            st.success("Runde 1 neu ausgelost!")
            st.rerun()

# Tabs selection
tabs = st.tabs([
    "🏆 Live-Turnier", 
    "📊 Statistik & Status", 
    "👥 Teams & Captains", 
    "📜 Spielregeln"
])

# ----------------------------------------------------
# TAB 1: LIVE TURNIER & SPIELE
# ----------------------------------------------------
with tabs[0]:
    st.subheader("🎯 Spielplan & Ergebnisse")
    
    round_sel = st.selectbox("Wähle die Turnierrunde:", ["Runde 1 (12 Spiele)", "Runde 2 (6 Spiele)", "Runde 3 (3 Spiele)", "Finale (3er Finale)"])
    
    r_key = round_sel.split(" ")[0] + (" " + round_sel.split(" ")[1] if "Runde" in round_sel else "")
    current_matches = st.session_state.matches.get(r_key, [])
    
    if not current_matches:
        st.info("Für diese Runde wurde noch keine Auslosung durchgeführt.")
        if st.session_state.admin_logged_in and r_key == "Runde 1":
            if st.button("Jetzt Runde 1 auslosen"):
                draw_round_1()
                st.rerun()
    else:
        for idx, match in enumerate(current_matches):
            t1 = match["team1"]
            t2 = match["team2"]
            
            with st.expander(f"Spiel #{match['match_id']}: {t1['team']} ({t1['captain']}) vs. {t2['team']} ({t2['captain']})", expanded=not match['completed']):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"**🔴 {t1['team']}**")
                    st.caption(f"Captain: {t1['captain']}")
                    if match['completed']:
                        st.markdown(f"**Punkte:** {sum(match['scores_t1'])}")
                
                with col2:
                    st.markdown(f"**🔵 {t2['team']}**")
                    st.caption(f"Captain: {t2['captain']}")
                    if match['completed']:
                        st.markdown(f"**Punkte:** {sum(match['scores_t2'])}")
                
                # Admin Scoring Interface
                if st.session_state.admin_logged_in:
                    st.markdown("---")
                    st.markdown("**Ergebniseingabe (Punkte pro Durchgang, max 12 Pkt/Wurf):**")
                    
                    c_s1, c_s2 = st.columns(2)
                    with c_s1:
                        p1_s1 = st.number_input(f"{t1['team']} - Satz 1", min_value=0, max_value=48, value=match['scores_t1'][0], key=f"p1_s1_{r_key}_{idx}")
                        p1_s2 = st.number_input(f"{t1['team']} - Satz 2", min_value=0, max_value=48, value=match['scores_t1'][1], key=f"p1_s2_{r_key}_{idx}")
                        p1_s3 = st.number_input(f"{t1['team']} - Satz 3", min_value=0, max_value=48, value=match['scores_t1'][2], key=f"p1_s3_{r_key}_{idx}")
                    
                    with c_s2:
                        p2_s1 = st.number_input(f"{t2['team']} - Satz 1", min_value=0, max_value=48, value=match['scores_t2'][0], key=f"p2_s1_{r_key}_{idx}")
                        p2_s2 = st.number_input(f"{t2['team']} - Satz 2", min_value=0, max_value=48, value=match['scores_t2'][1], key=f"p2_s2_{r_key}_{idx}")
                        p2_s3 = st.number_input(f"{t2['team']} - Satz 3", min_value=0, max_value=48, value=match['scores_t2'][2], key=f"p2_s3_{r_key}_{idx}")
                    
                    if st.button(f"Ergebnis speichern (Spiel #{match['match_id']})", key=f"save_{r_key}_{idx}"):
                        match['scores_t1'] = [p1_s1, p1_s2, p1_s3]
                        match['scores_t2'] = [p2_s1, p2_s2, p2_s3]
                        
                        tot1 = sum(match['scores_t1'])
                        tot2 = sum(match['scores_t2'])
                        
                        if tot1 > tot2:
                            match['winner'] = t1['id']
                            st.session_state.stats[t1['id']]['status'] = "🟢 Weiter"
                            st.session_state.stats[t2['id']]['status'] = "🔴 Ausgeschieden"
                        elif tot2 > tot1:
                            match['winner'] = t2['id']
                            st.session_state.stats[t2['id']]['status'] = "🟢 Weiter"
                            st.session_state.stats[t1['id']]['status'] = "🔴 Ausgeschieden"
                        
                        # Update stats total points (assuming 4 throws per set = 12 total throws)
                        st.session_state.stats[t1['id']]['total_points'] += tot1
                        st.session_state.stats[t1['id']]['total_throws'] += 12
                        st.session_state.stats[t2['id']]['total_points'] += tot2
                        st.session_state.stats[t2['id']]['total_throws'] += 12
                        
                        match['completed'] = True
                        st.success("Ergebnis gespeichert!")
                        st.rerun()

# ----------------------------------------------------
# TAB 2: STATISTIK & STATUS (MOBILE OPTIMIZED)
# ----------------------------------------------------
with tabs[1]:
    st.subheader("📊 Gesamtstatistik & Status")
    st.caption("Farbliche Kennzeichnung: Wer ist weiter, wer ist raus? Übersichtliche Punkte-Durchschnitte.")
    
    stats_data = []
    for t in st.session_state.teams:
        t_id = t['id']
        s_info = st.session_state.stats.get(t_id, {"total_points": 0, "total_throws": 0, "status": "🟢 Aktiv"})
        
        tot_pts = s_info["total_points"]
        tot_th = s_info["total_throws"]
        avg = round(tot_pts / tot_th, 2) if tot_th > 0 else 0.0
        
        stats_data.append({
            "Team": t['team'],
            "Captain": t['captain'],
            "Status": s_info['status'],
            "Gesamtpunkte": tot_pts,
            "Ø Pkt / Wurf": avg
        })
    
    df_stats = pd.DataFrame(stats_data)
    
    # Sort: Active first, then higher points
    df_stats = df_stats.sort_values(by=["Status", "Gesamtpunkte"], ascending=[True, False])
    
    # Mobile Full Width Table Rendering
    st.dataframe(
        df_stats,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Team": st.column_config.TextColumn("Team", width="medium"),
            "Captain": st.column_config.TextColumn("Captain", width="medium"),
            "Status": st.column_config.TextColumn("Status", width="small"),
            "Gesamtpunkte": st.column_config.NumberColumn("Gesamt Pkt", format="%d"),
            "Ø Pkt / Wurf": st.column_config.NumberColumn("Ø / Wurf", format="%.2f")
        }
    )

# ----------------------------------------------------
# TAB 3: TEAMS & CAPTAINS (1:1 GEKOPPELT)
# ----------------------------------------------------
with tabs[2]:
    st.subheader("👥 Alle 24 Teams & Captains")
    st.info("💡 **Garantierte Auslosungs-Kopplung:** Bei der Auslosung bleiben Teamname und Captain unzertrennlich fest zusammen!")
    
    teams_df = pd.DataFrame(st.session_state.teams)
    
    if st.session_state.admin_logged_in:
        st.markdown("### ✏️ Teams & Captains bearbeiten")
        edited_df = st.data_editor(
            teams_df[["id", "team", "captain"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "team": st.column_config.TextColumn("Team-Name"),
                "captain": st.column_config.TextColumn("Captain")
            }
        )
        if st.button("Änderungen an Teams speichern"):
            new_teams = edited_df.to_dict('records')
            st.session_state.teams = new_teams
            st.success("Teams & Captains erfolgreich aktualisiert!")
            st.rerun()
    else:
        st.dataframe(
            teams_df[["id", "team", "captain"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": st.column_config.NumberColumn("#", width="small"),
                "team": st.column_config.TextColumn("Team Name"),
                "captain": st.column_config.TextColumn("Captain Name")
            }
        )

# ----------------------------------------------------
# TAB 4: SPIELREGELN
# ----------------------------------------------------
with tabs[3]:
    st.subheader("📜 Offizielle Turnierregeln")
    st.markdown("""
    * **24 Teams im K.o.-System:**
      * **Runde 1:** 12 Spiele (Best of 3 Sätze). Die 12 Verlierer scheiden direkt aus.
      * **Runde 2:** 6 Spiele (Best of 3 Sätze).
      * **Runde 3:** 3 Spiele (Best of 3 Sätze).
      * **Finale:** 3er-Finale der verbliebenen 3 Teams.
    * **Wertung:**
      * Jedes Team hat **4 Würfe pro Durchgang/Satz**.
      * Erreichbare Punkte pro Wurf: **1 bis 12 Punkte**.
      * Im Finale entscheidet die höchste Gesamtpunktzahl.
    """)
