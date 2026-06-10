import odds_api
import requests
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("ODDS_API_KEY")
url = "https://api.the-odds-api.com/v4/sports/soccer_fifa_world_cup/odds"
params = {"apiKey": api_key, "regions": "eu", "markets": "h2h", "oddsFormat": "decimal"}
data = requests.get(url, params=params).json()

raw_matches = [e['home_team'] + " vs " + e['away_team'] for e in data]
parsed_matches = [m['home_team'] + " vs " + m['away_team'] for m in odds_api.fetch_matches_odds()]

missing = set(raw_matches) - set(parsed_matches)
print("Matches in RAW but missing from parsed:", missing)
