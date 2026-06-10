import requests, os, json
from dotenv import load_dotenv

load_dotenv()
data = requests.get("https://api.the-odds-api.com/v4/sports/soccer_fifa_world_cup/odds", params={"apiKey": os.getenv("ODDS_API_KEY"), "regions": "eu", "markets": "h2h"}).json()
for e in data:
    ht = e['home_team']
    at = e['away_team']
    if 'Korea' in ht or 'Korea' in at or 'Canada' in ht or 'Canada' in at:
        print(f"MATCH: {ht} vs {at}")
