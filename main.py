import argparse
import os
import json
import pandas as pd
from odds_api import fetch_matches_odds
from poisson_model import get_true_probabilities, estimate_expected_goals, get_score_probabilities
from mpp_calculator import calculate_expected_values

def fuzzy_match_odds(home_json, away_json, api_matches):
    """
    Tries to find a match in the API matches list using basic name matching.
    Returns (match, is_swapped)
    """
    aliases = {
        "usa": "united states",
        "czechia": "czech republic",
        "türkiye": "turkey"
    }
    
    h_clean = home_json.lower().replace("-", " ")
    a_clean = away_json.lower().replace("-", " ")
    
    h_clean = aliases.get(h_clean, h_clean)
    a_clean = aliases.get(a_clean, a_clean)
    
    for match in api_matches:
        h_api = match['home_team'].lower().replace("-", " ")
        a_api = match['away_team'].lower().replace("-", " ")
        
        h_api = aliases.get(h_api, h_api)
        a_api = aliases.get(a_api, a_api)
        
        # Check if the names are very similar (Standard order)
        if (h_clean in h_api or h_api in h_clean) and (a_clean in a_api or a_api in a_clean):
            return match, False
            
        # Check if the names are very similar (Swapped order)
        if (h_clean in a_api or a_api in h_clean) and (a_clean in h_api or h_api in a_clean):
            return match, True
            
    return None, False

def main():
    parser = argparse.ArgumentParser(description="MonPetitProno 2026 World Cup Predictor")
    parser.add_argument('--mock', action='store_true', help="Use mock data instead of calling the API")
    parser.add_argument('--file', type=str, default="mpp_matches.json", 
                        help="Path to JSON file containing MPP match points (default: mpp_matches.json)")
    args = parser.parse_args()

    # Determine if we are using a JSON file
    use_file = False
    matches_data = []
    
    if os.path.exists(args.file):
        print(f"Loading MPP points from file: {args.file}")
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                import re
                content = f.read()
                content = re.sub(r'//.*', '', content)
                matches_data = json.loads(content)
            use_file = True
        except Exception as e:
            print(f"Error loading {args.file}: {e}. Falling back to default behavior.")
    
    # Fetch real odds from API to get accurate probabilities
    print("Fetching live bookmaker odds for probability estimation...")
    api_matches = fetch_matches_odds(mock=args.mock)
    
    if use_file:
        processed_matches = []
        for match in matches_data:
            home = match.get("home_team")
            away = match.get("away_team")
            
            # 1. MPP Odds are taken from the JSON
            mpp_home = match.get("mpp_home")
            mpp_draw = match.get("mpp_draw")
            mpp_away = match.get("mpp_away")
            
            if mpp_home is None or mpp_draw is None or mpp_away is None:
                print(f"Skipping {home} vs {away}: missing MPP points (mpp_home, mpp_draw, mpp_away)")
                continue

            # 2. Get real odds for probability calculation (try API first, fallback to JSON)
            real_home = match.get("real_odds_home")
            real_draw = match.get("real_odds_draw")
            real_away = match.get("real_odds_away")
            
            matched_api, is_swapped = fuzzy_match_odds(home, away, api_matches)
            if matched_api:
                print(f"Merged probability odds from API for {home} vs {away}")
                if is_swapped:
                    real_home = matched_api["odds_away"]
                    real_draw = matched_api["odds_draw"]
                    real_away = matched_api["odds_home"]
                else:
                    real_home = matched_api["odds_home"]
                    real_draw = matched_api["odds_draw"]
                    real_away = matched_api["odds_away"]
            elif real_home and real_draw and real_away:
                print(f"Using JSON fallback odds for probabilities: {home} vs {away}")
            else:
                print(f"Warning: No bookmaker odds found for {home} vs {away}. Using MPP points as probability proxy.")
                real_home = mpp_home
                real_draw = mpp_draw
                real_away = mpp_away
                
            processed_matches.append({
                "home_team": home,
                "away_team": away,
                "odds_home": real_home,
                "odds_draw": real_draw,
                "odds_away": real_away,
                "mpp_home": mpp_home,
                "mpp_draw": mpp_draw,
                "mpp_away": mpp_away
            })
        matches = processed_matches
    else:
        # If no file, use API/Mock odds as both probabilities and payouts
        print("No JSON file found. Predicting using live/mock odds as MPP points proxy.")
        if not api_matches:
            print("No matches found.")
            return
        for match in api_matches:
            match["mpp_home"] = match["odds_home"]
            match["mpp_draw"] = match["odds_draw"]
            match["mpp_away"] = match["odds_away"]
        matches = api_matches

    print(f"\nProcessing {len(matches)} matches...\n")

    for match in matches:
        home_team = match['home_team']
        away_team = match['away_team']
        odds_home = match['odds_home']
        odds_draw = match['odds_draw']
        odds_away = match['odds_away']
        mpp_home = match['mpp_home']
        mpp_draw = match['mpp_draw']
        mpp_away = match['mpp_away']
        
        print(f"=== {home_team} vs {away_team} ===")
        print(f"Probability Odds (Bookmaker) -> 1: {odds_home:.2f} | N: {odds_draw:.2f} | 2: {odds_away:.2f}")
        print(f"MPP Payout Points            -> 1: {mpp_home:.1f} | N: {mpp_draw:.1f} | 2: {mpp_away:.1f}")
        
        # 1. Get true probabilities (remove bookmaker margin)
        true_p_home, true_p_draw, true_p_away = get_true_probabilities(odds_home, odds_draw, odds_away)
        
        # 2. Estimate Expected Goals (xG) using Poisson matching
        xg_home, xg_away = estimate_expected_goals(true_p_home, true_p_draw, true_p_away)
        print(f"Estimated xG                 -> {home_team}: {xg_home:.2f} | {away_team}: {xg_away:.2f}")
        
        # 3. Get exact score probabilities up to 6 goals each
        score_probs = get_score_probabilities(xg_home, xg_away, max_goals=6)
        
        # 4. Calculate MonPetitProno Expected Values using mpp odds
        evs = calculate_expected_values(score_probs, true_p_home, true_p_draw, true_p_away, mpp_home, mpp_draw, mpp_away)
        
        # 5. Display top predictions
        def print_bets(bets):
            if not bets:
                return
            df = pd.DataFrame(bets)
            df['probability'] = (df['probability'] * 100).map("{:.1f}%".format)
            df['rarity_percentage'] = df['rarity_percentage'].map("{:.1f}%".format)
            df['expected_points'] = df['expected_points'].map("{:.2f}".format)
            print(df[['score', 'expected_points', 'probability', 'mpp_odds', 'rarity_percentage']].to_string(index=False))

        print("\nTop 3 Best Bets for MonPetitProno:")
        print_bets(evs[:3])
        
        def get_outcome(score_str):
            h, a = map(int, score_str.split('-'))
            if h > a: return 'Home Win'
            elif h == a: return 'Draw'
            else: return 'Away Win'

        if evs:
            best_outcome = get_outcome(evs[0]['score'])
            bets_by_outcome = {'Home Win': [], 'Draw': [], 'Away Win': []}
            for bet in evs:
                bets_by_outcome[get_outcome(bet['score'])].append(bet)
                
            for outcome in ['Home Win', 'Draw', 'Away Win']:
                if outcome != best_outcome:
                    print(f"\nTop 2 Best Bets for {outcome}:")
                    print_bets(bets_by_outcome[outcome][:2])

        print("\n" + "="*40 + "\n")

if __name__ == "__main__":
    main()

