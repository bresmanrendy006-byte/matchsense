# MatchSense
An interactive dashboard exploring when Bayern Munich is at risk of not winning (Bundesliga 2021/22 to 2025/26).

## Features
- Home vs away comparison
- Match stats: wins vs dropped points
- Half-time comebacks and dropped leads

## Key findings
- Win rate: 78% at home, 65% away
- Shots on target: 8.59 in wins, 6.18 in draws or losses
- Led at half-time but did not win: 14 matches
- Win rate by half-time position: 86% leading, 59% level, 27% trailing
- Bayern failed to win 7 of 10 matches against Leverkusen

## Actionable impact
[Your own idea: what should a coach do with these findings?]

## Run locally
    pip install -r requirements.txt
    python get_data.py
    streamlit run app.py

Data: football-data.co.uk via DataHub