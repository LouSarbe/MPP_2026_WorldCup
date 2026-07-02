import re
import json

with open('mpp_input.txt', 'r') as f:
    content = f.read()

# Find all team names
team_pattern = re.compile(r'font-family: Futura;\s*font-size: 16px;\s*line-height: 20px;\s*"\s*>\s*(.*?)\s*</div>', re.DOTALL)
teams = team_pattern.findall(content)

# Find all odds
odds_pattern = re.compile(r'class="css-146c3p1 r-mbap13 r-1b43r93 r-10yl4k [^"]*"[^>]*>\s*(\d+)\s*</div>')
odds = odds_pattern.findall(content)

print(f"Found {len(teams)} teams")
print(f"Found {len(odds)} odds")

matches = []
for i in range(len(teams) // 2):
    home_team = teams[i * 2]
    away_team = teams[i * 2 + 1]
    mpp_home = float(odds[i * 3])
    mpp_draw = float(odds[i * 3 + 1])
    mpp_away = float(odds[i * 3 + 2])
    
    matches.append({
        "home_team": home_team,
        "away_team": away_team,
        "mpp_home": mpp_home,
        "mpp_draw": mpp_draw,
        "mpp_away": mpp_away
    })

with open('mpp_matches.json', 'w') as f:
    json.dump(matches, f, indent=2)

print("Done")
