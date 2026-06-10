import json
import odds_api

with open('mpp_matches.json') as f:
    mpp = json.load(f)

mpp_teams = set()
for m in mpp:
    mpp_teams.add(m['home_team'])
    mpp_teams.add(m['away_team'])

api_matches = odds_api.fetch_matches_odds()
api_teams = set()
for m in api_matches:
    api_teams.add(m['home_team'])
    api_teams.add(m['away_team'])

print("Teams in MPP but not in API:", sorted(list(mpp_teams - api_teams)))
print("Teams in API but not in MPP:", sorted(list(api_teams - mpp_teams)))
