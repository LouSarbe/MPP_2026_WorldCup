from odds_api import fetch_matches_odds
matches = fetch_matches_odds(mock=False)
for m in matches:
    print(m['home_team'], "vs", m['away_team'])
