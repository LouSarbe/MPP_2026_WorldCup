import os
import requests
from dotenv import load_dotenv

load_dotenv()

ODDS_API_KEY = os.getenv("ODDS_API_KEY")
BASE_URL = "https://api.the-odds-api.com/v4/sports"

# For the 2026 World Cup, the key might be 'soccer_fifa_world_cup'.
# If it's not active yet, 'soccer_uefa_euro' or 'soccer_epl' can be used for testing.
SPORT_KEY = "soccer_fifa_world_cup"

def fetch_matches_odds(mock=False):
    """
    Fetches the 1N2 (h2h) odds for upcoming matches.
    If mock is True, returns generated sample data.
    """
    if mock:
        return _get_mock_data()

    if not ODDS_API_KEY or ODDS_API_KEY == "your_api_key_here":
        print("Warning: No valid ODDS_API_KEY found. Falling back to mock data.")
        return _get_mock_data()

    url = f"{BASE_URL}/{SPORT_KEY}/odds"
    params = {
        "apiKey": ODDS_API_KEY,
        "regions": "eu", # Using EU bookmakers for standard odds
        "markets": "h2h",
        "oddsFormat": "decimal",
        #"bookmakers": "betclic" # Can use betclic directly if available, or unibet, etc.
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        # If the API returned no matches for the world cup (e.g. out of season), fallback
        if not data:
            print("No matches found for the requested sport. Falling back to mock data.")
            return _get_mock_data()

        matches = []
        for event in data:
            home_team = event['home_team']
            away_team = event['away_team']
            
            # Find the odds in the bookmaker data
            bookmakers = event.get('bookmakers', [])
            if not bookmakers:
                continue
                
            # Take the first bookmaker's odds (Betclic if specified)
            markets = bookmakers[0].get('markets', [])
            h2h_market = next((m for m in markets if m['key'] == 'h2h'), None)
            
            if not h2h_market:
                continue
                
            outcomes = h2h_market['outcomes']
            
            # Extract odds mapping
            odds = {}
            for outcome in outcomes:
                if outcome['name'] == home_team:
                    odds['home'] = outcome['price']
                elif outcome['name'] == away_team:
                    odds['away'] = outcome['price']
                elif outcome['name'].lower() == 'draw':
                    odds['draw'] = outcome['price']
            
            if len(odds) == 3:
                matches.append({
                    "home_team": home_team,
                    "away_team": away_team,
                    "commence_time": event['commence_time'],
                    "odds_home": odds['home'],
                    "odds_draw": odds['draw'],
                    "odds_away": odds['away']
                })
        return matches

    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from API: {e}. Falling back to mock data.")
        return _get_mock_data()

def _get_mock_data():
    """Returns sample World Cup style matches for testing."""
    return [
        {
            "home_team": "France",
            "away_team": "Brazil",
            "commence_time": "2026-07-10T19:00:00Z",
            "odds_home": 2.50,
            "odds_draw": 3.10,
            "odds_away": 2.80
        },
        {
            "home_team": "Argentina",
            "away_team": "Senegal",
            "commence_time": "2026-06-15T16:00:00Z",
            "odds_home": 1.35,
            "odds_draw": 4.50,
            "odds_away": 9.50
        },
        {
            "home_team": "England",
            "away_team": "Spain",
            "commence_time": "2026-06-20T20:00:00Z",
            "odds_home": 2.75,
            "odds_draw": 3.00,
            "odds_away": 2.65
        }
    ]
