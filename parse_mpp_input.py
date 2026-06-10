import re
import json
import os
from bs4 import BeautifulSoup

# List of typical World Cup / common football country names in French and English
COUNTRY_KEYWORDS = {
    # French names
    "france", "brésil", "bresil", "argentine", "allemagne", "espagne", "italie", "angleterre",
    "portugals", "portugal", "belgique", "pays-bas", "pays bas", "croatie", "uruguay", "colombie",
    "sénégal", "senegal", "maroc", "tunisie", "cameroun", "algérie", "algerie", "egypte",
    "mexique", "états-unis", "etats unis", "usa", "canada", "japon", "corée du sud", "coree du sud",
    "australie", "suisse", "suède", "suede", "danemark", "pologne", "autriche", "turquie",
    "ukraine", "pays de galles", "ecosse", "irlande", "arabie saoudite", "iran", "irak",
    "équateur", "equateur", "pérou", "perou", "chili", "paraguay", "venezuela", "bolivie",
    "côte d'ivoire", "cote d ivoire", "ghana", "nigéria", "nigeria", "mali", "maroc",
    # English names
    "brazil", "argentina", "germany", "spain", "italy", "england", "belgium", "netherlands",
    "croatia", "senegal", "morocco", "tunisia", "cameroon", "algeria", "egypt", "mexico",
    "united states", "south korea", "australia", "switzerland", "sweden", "denmark", "poland",
    "austria", "turkey", "wales", "scotland", "ireland", "saudi arabia", "ecuador", "peru",
    "chile", "ivory coast", "czechia", "czech republic", "bosnia & herzegovina", "bosnia",
    "cape verde", "colombia", "curaçao", "dr congo", "haiti", "iraq", "japan", "jordan",
    "new zealand", "norway", "panama", "qatar", "south africa", "usa", "uzbekistan", "türkiye"
}

def parse_html(html_content):
    """
    Parses MPP page HTML.
    Looks for match blocks.
    In MPG/MPP:
    - Team names are usually inside specific classes or just text.
    - Points (odds) are usually numbers (e.g. 10, 12, 15) near the teams.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    matches = []
    
    # Let's search for divs or buttons that might represent match cards
    # MPP often uses standard structures. Let's look for text blocks first.
    text_lines = [line.strip() for line in soup.get_text('\n').split('\n') if line.strip()]
    return parse_text_lines(text_lines)

def clean_name(name):
    return name.strip().lower()

def parse_text_lines(lines):
    matches = []
    n = len(lines)
    
    # We look for a highly structured 6-line block that contains the points and percentages:
    # point_home
    # percentage_home%
    # point_draw
    # percentage_draw%
    # point_away
    # percentage_away%
    
    i = 0
    while i < n - 5:
        try:
            val1 = float(lines[i])
            if not lines[i+1].endswith('%'): 
                i += 1
                continue
            val2 = float(lines[i+2])
            if not lines[i+3].endswith('%'): 
                i += 1
                continue
            val3 = float(lines[i+4])
            if not lines[i+5].endswith('%'): 
                i += 1
                continue
        except ValueError:
            i += 1
            continue
            
        # We found a valid points block!
        mpp_home, mpp_draw, mpp_away = val1, val2, val3
        
        # Scan upwards for Team 1 (up to 15 lines backwards)
        team_home = None
        for j in range(i-1, max(-1, i-15), -1):
            # Try combining 1, 2, or 3 words (for names like "United States")
            for k in range(1, 4):
                if j - k + 1 >= 0:
                    candidate = " ".join(lines[j-k+1:j+1])
                    if clean_name(candidate) in COUNTRY_KEYWORDS:
                        # Convert newlines to spaces for multi-line team names
                        team_home = candidate.replace('\n', ' ')
                        break
            if team_home:
                break
                
        # Scan downwards for Team 2 (up to 20 lines forward)
        team_away = None
        for j in range(i+6, min(n, i+20)):
            for k in range(1, 4):
                if j + k <= n:
                    candidate = " ".join(lines[j:j+k])
                    if clean_name(candidate) in COUNTRY_KEYWORDS:
                        team_away = candidate.replace('\n', ' ')
                        break
            if team_away:
                break
                
        if team_home and team_away:
            matches.append({
                "home_team": team_home,
                "away_team": team_away,
                "mpp_home": mpp_home,
                "mpp_draw": mpp_draw,
                "mpp_away": mpp_away
            })
            # Skip past this block
            i += 5
        i += 1
        
    return matches

def main():
    input_file = "mpp_input.txt"
    output_file = "mpp_matches.json"
    
    if not os.path.exists(input_file):
        print(f"Error: '{input_file}' not found.")
        return

    print(f"Reading '{input_file}'...")
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Always parse as HTML if possible, otherwise plain text fallback
    if "<div" in content or "<html" in content or "<body" in content:
        print("HTML detected. Parsing HTML content...")
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(content, "html.parser")
        lines = [line.strip() for line in soup.get_text('\n').split('\n') if line.strip()]
        matches = parse_text_lines(lines)
    else:
        print("Plain text detected. Parsing line-by-line...")
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        matches = parse_text_lines(lines)

    if not matches:
        print("Warning: Could not parse any matches.")
    else:
        print(f"Successfully extracted {len(matches)} matches!")

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(matches, f, indent=4, ensure_ascii=False)
        
    print(f"Written output to '{output_file}'!")

if __name__ == "__main__":
    main()
