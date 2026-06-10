import requests, os
from dotenv import load_dotenv

load_dotenv()
res = requests.get("https://api.the-odds-api.com/v4/sports", params={"apiKey": os.getenv("ODDS_API_KEY")}).json()
for s in res:
    if 'soccer' in s['key'] or 'world' in s['key']:
        print(s['key'], "-", s['title'])
