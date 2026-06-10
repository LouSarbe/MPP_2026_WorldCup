import requests, os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("ODDS_API_KEY")
url = "https://api.the-odds-api.com/v4/sports/soccer_fifa_world_cup/odds"
params = {
    "apiKey": api_key,
    "regions": "uk,eu,us,au",
    "markets": "h2h"
}
data = requests.get(url, params=params).json()

matches = []
for event in data:
    matches.append(event['home_team'] + " vs " + event['away_team'])

print("Total events across all regions:", len(data))
print("Is 'South Korea vs Canada' in all regions data?", "South Korea vs Canada" in matches or "Canada vs South Korea" in matches)
