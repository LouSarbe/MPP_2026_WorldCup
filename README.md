# MonPetitProno 2026 World Cup Predictor

This tool calculates the mathematically optimal scores to predict on the game **MonPetitProno** (MPP) during the 2026 World Cup. It aims to maximize your points by balancing the probability of a score with the rarity bonus offered by the game.

## How It Works

1. **Live Odds**: It fetches the real-time bookmaker odds (1N2) for upcoming matches using [The-Odds-API](https://the-odds-api.com/). Real odds are a highly accurate representation of MPP odds.
2. **Poisson Distribution**: It removes the bookmaker margin to find the "true" probabilities of a Home Win, Draw, or Away Win. It then estimates the **Expected Goals (xG)** for each team that best fits these probabilities. Using a Poisson distribution, it generates the mathematical probability of every possible exact score (e.g., 2-1, 0-0, 3-0).
3. **Expected Value (EV)**: MonPetitProno awards points equal to the odds if you get the result right, plus a **Rarity Bonus** if you get the exact score right. The script estimates the rarity of a score prediction and calculates the *Expected Points* for each possible score.

It then outputs the top 3 best score predictions to make to maximize your points over the long term.

## Setup & Installation

1. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

2. Get a free API key from [The-Odds-API](https://the-odds-api.com/).

3. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

4. Open `.env` and replace `your_api_key_here` with your actual API key.

## Usage

To run the predictor using live odds from the API (where MPP points default to bookmaker odds):
```bash
python main.py
```

If you don't have an API key yet, or there are no matches currently available in the API, you can run the script in **mock mode** with fabricated data to see how it works:
```bash
python main.py --mock
```

### Advanced: Using Actual MonPetitProno Payout Points (Highly Recommended)

Since MPP uses custom points/odds for matches, you can feed these points directly into the calculator:

1. Copy the text or HTML of the match list from the MonPetitProno app/web page.
2. Paste it into a new file named `mpp_input.txt` in the root folder of this project.
3. Run the parser script:
   ```bash
   python parse_mpp_input.py
   ```
   This will extract the teams and the 3 points options (1, N, 2) and output them to `mpp_matches.json`.
4. Run the main script:
   ```bash
   python main.py
   ```
   The script will automatically detect `mpp_matches.json`. It will use **live bookmaker odds** (from the API) to calculate the probabilities of outcomes and **your custom MPP points** to calculate the point payout, giving you the ultimate mathematically accurate prediction for the game.

## Tips for MonPetitProno

- **Expected Value is long-term:** Sometimes the math will suggest betting on a 1-1 draw instead of a 2-0 win because the rarity bonus for 1-1 outweighs the probability drop. Over the span of a whole competition, playing the EV game mathematically guarantees better results than gut feeling.
- **Rarity Bonus Estimates:** Since MPP does not publish exact rarity percentages until the match starts, this script estimates rarity based on how frequently people guess standard scores (which correlates highly with statistical probability).

