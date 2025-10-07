# app.py
import streamlit as st
import pandas as pd
import numpy as np

# -----------------------
# 1️⃣ Placeholder Stats Functions
# -----------------------

def fetch_nba_stats():
    df = pd.DataFrame({
        'Player':['LeBron James','Stephen Curry','Kevin Durant'],
        'Team':['LAL','GSW','PHI'],
        'League':['NBA','NBA','NBA'],
        'Recent_Avg':[30,28,27],
        'Prop_Line':[29.5,27.5,26.5],
        'Odds':[1.9,1.9,1.9],
        'Prop_Type':['PTS','PTS','PTS'],
        'MP':[35,34,33]
    })
    df = df[df['MP']>0]
    return df[['Player','Team','League','Recent_Avg','Prop_Line','Odds','Prop_Type']]

def fetch_nfl_stats():
    df = pd.DataFrame({
        'Player':['Patrick Mahomes','Derrick Henry','Justin Jefferson'],
        'Team':['KC','TEN','MIN'],
        'League':['NFL','NFL','NFL'],
        'Recent_Avg':[305,95,110],
        'Prop_Line':[295.5,90.5,105.5],
        'Odds':[1.9,1.85,1.88],
        'Prop_Type':['Passing Yards','Rushing Yards','Receiving Yards'],
        'Snaps':[70,60,65]
    })
    df = df[df['Snaps']>=50]
    return df[['Player','Team','League','Recent_Avg','Prop_Line','Odds','Prop_Type']]

def fetch_mlb_stats():
    df = pd.DataFrame({
        'Player':['Aaron Judge','Mike Trout','Mookie Betts'],
        'Team':['NYY','LAA','LAD'],
        'League':['MLB','MLB','MLB'],
        'Recent_Avg':[2,1,1],
        'Prop_Line':[1.5,1.2,1.1],
        'Odds':[2.0,1.95,1.9],
        'Prop_Type':['HR','HR','HR'],
        'PA':[4,4,4]
    })
    df = df[df['PA']>=3]
    return df[['Player','Team','League','Recent_Avg','Prop_Line','Odds','Prop_Type']]

def fetch_cfb_stats():
    df = pd.DataFrame({
        'Player':['QB Star','RB Star','WR Star'],
        'Team':['Alabama','Georgia','Ohio State'],
        'League':['CFB','CFB','CFB'],
        'Recent_Avg':[280,130,90],
        'Prop_Line':[270,120,85],
        'Odds':[1.9,1.85,1.88],
        'Prop_Type':['Passing Yards','Rushing Yards','Receiving Yards'],
        'Snaps':[55,60,50]
    })
    df = df[df['Snaps']>=20]
    return df[['Player','Team','League','Recent_Avg','Prop_Line','Odds','Prop_Type']]

# -----------------------
# 2️⃣ EV Calculation Functions
# -----------------------

required_cols = ['Player','Team','League','Recent_Avg','Prop_Line','Odds','Prop_Type']

def standardize_df(df, league_name):
    for col in required_cols:
        if col not in df.columns:
            df[col] = np.nan
    df['League'] = league_name
    df['Recent_Avg'] = pd.to_numeric(df['Recent_Avg'], errors='coerce')
    df['Prop_Line'] = pd.to_numeric(df['Prop_Line'], errors='coerce')
    df['Odds'] = pd.to_numeric(df['Odds'], errors='coerce')
    df = df.dropna(subset=['Player'])
    return df[required_cols]

def calc_player_props(df):
    df['Prop_Line'] = df['Prop_Line'].replace(0, np.nan)
    df['Prob_Hit'] = df['Recent_Avg'] / df['Prop_Line']
    df['Expected_Value'] = (df['Prob_Hit'] * df['Odds']) - 1
    df['Reason'] = df.apply(lambda row:
                            f"{row['League']} {row['Player']}: Avg={row['Recent_Avg']}, "
                            f"Line={row['Prop_Line']}, Odds={row['Odds']}, EV={row['Expected_Value']:.2f}",
                            axis=1)
    return df[df['Expected_Value']>0].sort_values('Expected_Value', ascending=False)

# -----------------------
# 3️⃣ Streamlit Frontend
# -----------------------

st.set_page_config(page_title="Sports Betting AI Simulator", layout="wide")
st.title("Sports Betting AI Simulator")

# Sidebar: select leagues
league_option = st.sidebar.multiselect(
    "Select Leagues",
    ["NBA","NFL","MLB","CFB"],
    default=["NBA","NFL","MLB","CFB"]
)

# Fetch and combine stats
dfs = []
if "NBA" in league_option:
    dfs.append(standardize_df(fetch_nba_stats(), "NBA"))
if "NFL" in league_option:
    dfs.append(standardize_df(fetch_nfl_stats(), "NFL"))
if "MLB" in league_option:
    dfs.append(standardize_df(fetch_mlb_stats(), "MLB"))
if "CFB" in league_option:
    dfs.append(standardize_df(fetch_cfb_stats(), "CFB"))

all_players = pd.concat(dfs, ignore_index=True)

# Sidebar: select specific teams/games
if 'Team' in all_players.columns:
    teams = st.sidebar.multiselect("Select Teams/Games", all_players['Team'].unique())
    if teams:
        all_players = all_players[all_players['Team'].isin(teams)]

# Calculate EV
best_props = calc_player_props(all_players)

# Display results
st.subheader("Top Bets")
st.dataframe(best_props[['League','Player','Team','Prop_Type','Prop_Line','Recent_Avg','Odds','Expected_Value','Reason']])

# CSV download
csv = best_props.to_csv(index=False)
st.download_button("Download Bets CSV", data=csv, file_name="best_bets.csv", mime="text/csv")
