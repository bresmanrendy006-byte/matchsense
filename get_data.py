import pandas as pd

seasons = ["2122", "2223", "2324", "2425", "2526"]
frames = []
for s in seasons:
    df = pd.read_csv(f"https://datahub.io/football/german-bundesliga/_r/-/season-{s}.csv")
    df["Season"] = f"20{s[:2]}/{s[2:]}"
    frames.append(df)

data = pd.concat(frames)
matches = data[(data.HomeTeam == "Bayern Munich") | (data.AwayTeam == "Bayern Munich")].copy()

is_home = matches.HomeTeam == "Bayern Munich"
matches["Venue"] = is_home.map({True: "Home", False: "Away"})
matches["Win"] = (is_home & (matches.FTR == "H")) | (~is_home & (matches.FTR == "A"))

print(len(matches))
print(matches.groupby("Venue")["Win"].mean())
matches.to_csv("bayern_matches.csv", index=False)