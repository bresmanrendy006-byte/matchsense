import pandas as pd
import streamlit as st
import plotly.express as px

RED, GREY = "#DC052D", "#8B93A7"

st.set_page_config(page_title="MatchSense", page_icon="⚽", layout="wide")
st.markdown("""
<style>
@keyframes rise {from {opacity:0; transform:translateY(24px)} to {opacity:1; transform:none}}
.hero {background:linear-gradient(120deg,#DC052D,#5c0014); padding:2rem; border-radius:20px;
       color:white; animation:rise .7s ease both; margin-bottom:1rem}
.hero h1 {color:white; margin:0; padding:0}
[data-testid="stMetric"] {background:#171B26; border:1px solid #2a3040; border-radius:16px;
       padding:1rem; animation:rise .8s ease both; transition:.25s}
[data-testid="stMetric"]:hover {transform:translateY(-6px); border-color:#DC052D}
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {animation:rise .9s ease both}
[role="tab"][aria-selected="true"] p {color:#FF6B81 !important; font-weight:700}
</style>
<div class="hero"><h1>⚽ MatchSense</h1>
<p>When is Bayern Munich at risk of not winning?</p></div>
""", unsafe_allow_html=True)

df = pd.read_csv("bayern_matches.csv")
seasons = sorted(df.Season.unique())
selected = st.multiselect("Season", seasons, default=seasons)
df = df[df.Season.isin(selected)].copy()
if df.empty:
    st.warning("Please select at least one season.")
    st.stop()

is_home = df.Venue == "Home"
def bayern(home_col, away_col):
    return df[home_col].where(is_home, df[away_col])

df["Goals scored"] = bayern("FTHG", "FTAG")
df["Goals conceded"] = bayern("FTAG", "FTHG")
df["Shots on target"] = bayern("HST", "AST")
df["Yellow cards"] = bayern("HY", "AY")
df["Opponent"] = bayern("AwayTeam", "HomeTeam")
ht_diff = bayern("HTHG", "HTAG") - bayern("HTAG", "HTHG")
df["Half-time"] = ht_diff.apply(lambda d: "Leading" if d > 0 else "Trailing" if d < 0 else "Level")
df["Result"] = df.Win.map({True: "Win", False: "Draw or loss"})

def show(fig):
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      legend=dict(orientation="h", y=1.1, title=""), margin=dict(t=80))
    fig.update_traces(textposition="outside", cliponaxis=False)
    st.plotly_chart(fig)

a, b, c, d = st.columns(4)
a.metric("Matches", len(df))
b.metric("Win rate", f"{df.Win.mean():.0%}")
c.metric("Goals scored / match", f"{df['Goals scored'].mean():.2f}")
d.metric("Goals conceded / match", f"{df['Goals conceded'].mean():.2f}")

tab1, tab2, tab3, tab4 = st.tabs(["🏟️ Home vs Away", "📉 Dropped Points",
                                  "⏱️ Second Half", "🆚 Opponents"])

with tab1:
    left, right = st.columns(2)
    order = {"Venue": ["Home", "Away"]}
    avg = df.groupby("Venue")[["Goals scored", "Goals conceded"]].mean().reset_index()
    rate = (df.groupby("Venue").Win.mean() * 100).reset_index()
    with left:
        show(px.bar(avg, x="Venue", y=["Goals scored", "Goals conceded"], barmode="group",
                    text_auto=".2f", title="Average goals per match", category_orders=order,
                    color_discrete_sequence=[RED, GREY], labels={"value": "Goals"}))
    with right:
        show(px.bar(rate, x="Venue", y="Win", range_y=[0, 110], text_auto=".0f",
                    title="Win rate (%)", category_orders=order,
                    color_discrete_sequence=[RED], labels={"Win": "Win rate (%)"}))

with tab2:
    stats = df.groupby("Result")[["Shots on target", "Yellow cards"]].mean().reset_index()
    show(px.bar(stats, x="Result", y=["Shots on target", "Yellow cards"], barmode="group",
                text_auto=".2f", title="Average per match", color_discrete_sequence=[RED, GREY],
                category_orders={"Result": ["Win", "Draw or loss"]},
                labels={"value": "Average"}))

with tab3:
    x, y = st.columns(2)
    x.metric("Trailing at half-time, then won", int(((ht_diff < 0) & df.Win).sum()))
    y.metric("Leading at half-time, did not win", int(((ht_diff > 0) & ~df.Win).sum()))
    ht = (df.groupby("Half-time").Win.mean() * 100).reset_index()
    show(px.bar(ht, x="Half-time", y="Win", range_y=[0, 110], text_auto=".0f",
                title="Win rate by half-time position", color_discrete_sequence=[RED],
                category_orders={"Half-time": ["Leading", "Level", "Trailing"]},
                labels={"Win": "Win rate (%)"}))

with tab4:
    opp = df.groupby("Opponent").agg(Matches=("Win", "size"), Wins=("Win", "sum"))
    opp["Not won"] = opp.Matches - opp.Wins
    opp["Not won (%)"] = (opp["Not won"] / opp.Matches * 100).round()
    opp = opp.drop(columns="Wins").sort_values(["Not won", "Not won (%)"], ascending=False)
    st.subheader("Which opponents stop Bayern most often?")
    st.dataframe(opp.reset_index(), hide_index=True, column_config={
        "Not won (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d%%")})
    st.caption("Small sample sizes: check the number of matches before comparing percentages.")