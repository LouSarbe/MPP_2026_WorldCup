import re
from bs4 import BeautifulSoup
import json

COUNTRY_KEYWORDS = {
    "algeria", "angola", "argentina", "australia", "austria", "belgium",
    "bosnia", "brazil", "cameroon", "canada", "colombia", "costa rica",
    "croatia", "czechia", "denmark", "dr congo", "ecuador", "egypt", "england", "france",
    "gabon", "germany", "hungary", "iran", "iraq", "italy", "ivory coast",
    "jamaica", "japan", "mali", "mexico", "morocco", "netherlands", "new zealand",
    "nigeria", "norway", "panama", "paraguay", "peru", "poland", "portugal",
    "qatar", "saudi arabia", "scotland", "senegal", "serbia", "slovakia",
    "south africa", "south korea", "spain", "sweden", "switzerland",
    "tunisia", "turkey", "ukraine", "united states", "uruguay", "wales"
}

with open("mpp_input.txt", "r") as f:
    html = f.read()

soup = BeautifulSoup(html, "html.parser")
lines = [line.strip() for line in soup.get_text('\n').split('\n') if line.strip()]

def clean_name(name):
    return re.sub(r'[^a-zA-Z\s\-]', '', name).strip().lower()

matches = []
for i in range(len(lines) - 5):
    # Check for the 6-line block: num, num%, num, num%, num, num%
    try:
        val1 = float(lines[i])
        if not lines[i+1].endswith('%'): continue
        val2 = float(lines[i+2])
        if not lines[i+3].endswith('%'): continue
        val3 = float(lines[i+4])
        if not lines[i+5].endswith('%'): continue
    except ValueError:
        continue
        
    # We found a block!
    mpp_home, mpp_draw, mpp_away = val1, val2, val3
    
    # Scan upwards for Team 1 (max 15 lines)
    team_home = None
    for j in range(i-1, max(-1, i-15), -1):
        # Could be multi-line like "United", "States"
        # Let's check 1, 2, or 3 words combining backwards
        for k in range(1, 4):
            if j - k + 1 >= 0:
                candidate = " ".join(lines[j-k+1:j+1])
                c_clean = clean_name(candidate)
                if c_clean in COUNTRY_KEYWORDS:
                    team_home = candidate.replace('\n', ' ')
                    break
        if team_home:
            break
            
    # Scan downwards for Team 2 (max 15 lines)
    team_away = None
    for j in range(i+6, min(len(lines), i+20)):
        for k in range(1, 4):
            if j + k <= len(lines):
                candidate = " ".join(lines[j:j+k])
                c_clean = clean_name(candidate)
                if c_clean in COUNTRY_KEYWORDS:
                    team_away = candidate.replace('\n', ' ')
                    break
        if team_away:
            break
            
    if team_home and team_away:
        matches.append({
            "home": team_home,
            "away": team_away,
            "1": mpp_home,
            "N": mpp_draw,
            "2": mpp_away
        })

for m in matches[:10]:
    print(f"{m['home']} - {m['away']}: {m['1']} - {m['N']} - {m['2']}")
print(f"Total found: {len(matches)}")
