import requests
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("ODDS_API_KEY")
url = "https://api.the-odds-api.com/v4/sports/soccer_fifa_world_cup/odds"
params = {
    "apiKey": api_key,
    "regions": "eu",
    "markets": "h2h",
    "oddsFormat": "decimal"
}
response = requests.get(url, params=params)
data = response.json()

matches = []
for event in data:
    matches.append(event['home_team'] + " vs " + event['away_team'])

print("Total events in RAW API:", len(data))
print("Is 'South Korea vs Canada' in raw data?", "South Korea vs Canada" in matches or "Canada vs South Korea" in matches)

# Print a few matches to see
print("Some matches:", matches[:10])
