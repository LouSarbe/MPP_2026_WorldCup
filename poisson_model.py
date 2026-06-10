import numpy as np
from scipy.stats import poisson
from scipy.optimize import minimize

def get_true_probabilities(odds_home, odds_draw, odds_away):
    """
    Removes the bookmaker margin and returns true probabilities for 1, N, 2.
    """
    p_home = 1.0 / odds_home
    p_draw = 1.0 / odds_draw
    p_away = 1.0 / odds_away
    
    total_margin = p_home + p_draw + p_away
    
    true_p_home = p_home / total_margin
    true_p_draw = p_draw / total_margin
    true_p_away = p_away / total_margin
    
    return true_p_home, true_p_draw, true_p_away

def _poisson_match_probabilities(xg_home, xg_away, max_goals=10):
    """
    Calculates P(Home Win), P(Draw), P(Away Win) given expected goals.
    """
    p_home_win = 0.0
    p_draw = 0.0
    p_away_win = 0.0
    
    for i in range(max_goals):
        for j in range(max_goals):
            prob = poisson.pmf(i, xg_home) * poisson.pmf(j, xg_away)
            if i > j:
                p_home_win += prob
            elif i == j:
                p_draw += prob
            else:
                p_away_win += prob
                
    return p_home_win, p_draw, p_away_win

def estimate_expected_goals(true_p_home, true_p_draw, true_p_away):
    """
    Finds the expected goals (xG_home, xG_away) that best fit the 1N2 probabilities.
    """
    def objective_function(x):
        xg_home, xg_away = x
        p_h, p_d, p_a = _poisson_match_probabilities(xg_home, xg_away)
        # We minimize the squared error between poisson probabilities and target probabilities
        error = (p_h - true_p_home)**2 + (p_d - true_p_draw)**2 + (p_a - true_p_away)**2
        return error

    # Initial guess: usually home team scores ~1.4, away ~1.1
    # Adjust based on probabilities roughly
    initial_guess = [1.5, 1.2]
    if true_p_away > true_p_home:
        initial_guess = [1.2, 1.5]

    bounds = ((0.1, 5.0), (0.1, 5.0))
    result = minimize(objective_function, initial_guess, bounds=bounds, method='L-BFGS-B')
    
    return result.x[0], result.x[1]

def get_score_probabilities(xg_home, xg_away, max_goals=6):
    """
    Returns a dictionary of {(home_goals, away_goals): probability}
    """
    scores = {}
    for i in range(max_goals + 1):
        for j in range(max_goals + 1):
            prob = poisson.pmf(i, xg_home) * poisson.pmf(j, xg_away)
            scores[(i, j)] = prob
    return scores
