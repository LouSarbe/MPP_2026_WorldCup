def calculate_expected_values(score_probabilities, true_p_home, true_p_draw, true_p_away, mpp_odds_home, mpp_odds_draw, mpp_odds_away):
    """
    Given the probabilities of each exact score (derived from bookmaker odds), 
    and the actual MPP points (odds) for the match, calculates the Expected Value (EV)
    of points for MonPetitProno.
    """
    
    # Use the mathematically accurate true probabilities (margin removed)
    # rather than summing up truncated exact scores which underestimates favorites
    p_home_win = true_p_home
    p_draw = true_p_draw
    p_away_win = true_p_away
    
    evs = []
    
    for (home_goals, away_goals), p_score in score_probabilities.items():
        if home_goals > away_goals:
            p_result = p_home_win
            mpp_odds = mpp_odds_home
        elif home_goals == away_goals:
            p_result = p_draw
            mpp_odds = mpp_odds_draw
        else:
            p_result = p_away_win
            mpp_odds = mpp_odds_away
            
        if p_result == 0:
            continue
            
        # Rarity estimation: assuming the crowd guesses scores with a frequency 
        # proportional to the mathematical probability of that score occurring.
        # "player_percentage" is the estimated % of people who guess this exact score, 
        # among all people who guessed the correct result.
        player_percentage = (p_score / p_result) * 100
        
        # Expected Points Formula:
        # EV = P(Result) * mpp_odds
        expected_points = (p_result * mpp_odds)
        
        evs.append({
            "score": f"{home_goals}-{away_goals}",
            "expected_points": expected_points,
            "probability": p_score,
            "mpp_odds": mpp_odds,
            "rarity_percentage": player_percentage
        })
        
    # Return sorted by expected value, then by probability (both highest first)
    return sorted(evs, key=lambda x: (x['expected_points'], x['probability']), reverse=True)

