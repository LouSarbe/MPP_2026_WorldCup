import re

with open('mpp_input.txt', 'r') as f:
    content = f.read()

team_pattern = re.compile(r'font-family: Futura;\s*font-size: 16px;\s*line-height: 20px;\s*"\s*>\s*(.*?)\s*</div>', re.DOTALL)
teams = team_pattern.findall(content)
print(f"Teams ({len(teams)}):", teams[:4])

odds_pattern = re.compile(r'class="css-146c3p1 r-mbap13 r-1b43r93 r-10yl4k [^"]*"[^>]*>\s*(\d+)\s*</div>')
odds = odds_pattern.findall(content)
print(f"Odds ({len(odds)}):", odds[:6])
