from bs4 import BeautifulSoup
with open("mpp_input.txt", "r") as f:
    html = f.read()
soup = BeautifulSoup(html, "html.parser")
lines = [line.strip() for line in soup.get_text('\n').split('\n') if line.strip()]

for i in range(len(lines)):
    if lines[i] == '125' and lines[i-2] == '117':
        print("--- MATCH ---")
        for j in range(i, i+15):
            print(lines[j])
