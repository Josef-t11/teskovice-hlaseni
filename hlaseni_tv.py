#!/usr/bin/env python3
"""
Hlášení místního rozhlasu Těškovice -> velká stránka pro TV.

Stáhne nejnovější hlášení z webu obce a uloží ho jako HTML s velkým písmem,
které si chytrá TV otevře přes pevnou URL (stejně jako monitoring domu).

Spouští ho GitHub Actions (viz .github/workflows/update.yml),
výsledek je v docs/index.html a vystavuje ho GitHub Pages.

Lokální test:  pip install beautifulsoup4 && python3 hlaseni_tv.py
"""
import html
import re
import sys
import urllib.request

from bs4 import BeautifulSoup

BASE = "https://www.teskovice.cz"
LIST_URL = BASE + "/aktuality/hlaseni-rozhlasu/"
OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/index.html"


def get(url: str) -> BeautifulSoup:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (hlaseni-tv)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return BeautifulSoup(r.read(), "html.parser")


def latest_link(soup: BeautifulSoup) -> tuple[str, str]:
    """První odkaz na 'zpravy-mistniho-rozhlasu-...' = nejnovější hlášení."""
    for a in soup.find_all("a", href=True):
        if "zpravy-mistniho-rozhlasu" in a["href"]:
            href = a["href"]
            url = href if href.startswith("http") else BASE + "/" + href.lstrip("/")
            return url, a.get_text(" ", strip=True)
    raise RuntimeError("Nenalezen odkaz na hlášení")


def extract_items(soup: BeautifulSoup) -> list[str]:
    """Hlášení jsou odrážkový seznam – vezmeme seznam s nejdelším textem
    (menu a patička mají krátké položky)."""
    best, best_len = [], 0
    for ul in soup.find_all(["ul", "ol"]):
        items = [li.get_text(" ", strip=True) for li in ul.find_all("li", recursive=False)]
        items = [i for i in items if i]
        total = sum(len(i) for i in items)
        if total > best_len:
            best, best_len = items, total
    if not best:  # záloha: odstavce
        best = [p.get_text(" ", strip=True) for p in soup.find_all("p")
                if len(p.get_text(strip=True)) > 40]
    return best


def render(title: str, items: list[str], src: str) -> str:
    lis = "\n".join(f"<li>{html.escape(i)}</li>" for i in items)
    return f"""<!DOCTYPE html>
<html lang="cs"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="1800">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hlášení rozhlasu</title>
<style>
 html,body{{margin:0;background:#000;color:#fff;font-family:Arial,Helvetica,sans-serif}}
 header{{position:sticky;top:0;background:#003a80;padding:1.5vh 3vw}}
 h1{{margin:0;font-size:5vh}}
 ol{{font-size:4.6vh;line-height:1.45;padding:2vh 4vw 2vh 8vw;margin:0}}
 li{{margin-bottom:3vh;padding-bottom:2vh;border-bottom:2px solid #444}}
 footer{{font-size:2.2vh;color:#aaa;padding:2vh 3vw 40vh}}
</style></head><body>
<header><h1>📢 {html.escape(title)}</h1></header>
<ol>
{lis}
</ol>
<footer>Zdroj: {html.escape(src)}</footer>
<script>
 // pomalé automatické posouvání, na konci pauza a znovu od začátku
 let y = 0;
 function step() {{
   const max = document.body.scrollHeight - innerHeight;
   y += 1; window.scrollTo(0, y);
   if (y >= max) {{ setTimeout(() => {{ y = 0; scrollTo(0, 0); setTimeout(step, 8000); }}, 8000); }}
   else setTimeout(step, 40);
 }}
 setTimeout(step, 8000);
</script>
</body></html>"""


def main() -> None:
    url, title = latest_link(get(LIST_URL))
    items = extract_items(get(url))
    if not items:
        raise RuntimeError("Hlášení neobsahuje žádné položky – stránku nepřepisuji")
    import os
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(render(title or "Zprávy místního rozhlasu", items, url))
    print(f"OK: {len(items)} hlášení -> {OUT}")


if __name__ == "__main__":
    main()
