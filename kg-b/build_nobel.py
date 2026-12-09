"""Build nobel.xlsx from Wikipedia.

Run: uv run --with pandas --with lxml --with openpyxl --with requests python build_nobel.py
"""
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import lxml.html
import pandas as pd
import requests
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
OUT = HERE / "nobel.xlsx"
COUNTRIES_XLSX = HERE.parent / "kg-a" / "countries.xlsx"
HEADERS = {"User-Agent": "NobelTableBuilder/1.0 (educational script; python-requests)"}
BASE = "https://en.wikipedia.org/wiki/"
URL_BY_COUNTRY = BASE + "List_of_Nobel_laureates_by_country"
URL_LAUREATES = BASE + "List_of_Nobel_laureates"
FIRST_YEAR = 2000

# Wikipedia name -> name used in countries.xlsx (Info sheet)
ALIASES = {
    "Russia/ USSR": "Russia",
    "Russia/USSR": "Russia",
    "Russia and Soviet Union": "Russia",
    "Czechia": "Czech Republic",
    "East Timor": "Timor-Leste",
    "China, People's Republic of": "China",
    "China, Republic of": "Taiwan",
    "Congo, Democratic Republic": "Democratic Republic of the Congo",
    "Myanmar (Burma)": "Myanmar",
}


def fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=60)
    r.raise_for_status()
    r.encoding = "utf-8"
    return lxml.html.fromstring(r.text), datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def clean(text):
    text = re.sub(r"\[[^\]]*\]", "", text)  # footnote markers like [Note 1], [13], [a]
    return re.sub(r"\s+", " ", text).strip()


def tokens(name):
    n = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return {t for t in re.findall(r"[a-z]+", n) if len(t) > 2}


def norm_cat(c):
    c = c.lower()
    for k in ("physics", "chemistry", "medicine", "literature", "peace", "econom"):
        if k in c:
            return k
    return c


def href_key(a):
    h = a.get("href", "")
    return h.split("/wiki/")[-1].split("#")[0] if "/wiki/" in h else None


def main():
    info_names = set(pd.read_excel(COUNTRIES_XLSX, sheet_name="Info")["Country"].dropna().astype(str))

    def to_info(name):
        n = ALIASES.get(name, name)
        return n if n in info_names else None

    unmatched = []

    # ---- 1. ByCountry --------------------------------------------------------
    doc_c, ret_c = fetch(URL_BY_COUNTRY)
    tbl = next(t for t in doc_c.iter("table") if "Number of Nobel laureates" in t.text_content())
    by_country = []
    nonnum = []  # (country, text on Wikipedia) where the count is not a single number
    for tr in tbl.iter("tr"):
        tds = tr.findall("td")
        if len(tds) < 2:
            continue
        wiki_name = clean(tds[0].text_content())
        raw = clean(tds[1].text_content())
        country = to_info(wiki_name)
        if country is None:
            unmatched.append(("ByCountry", wiki_name, raw))
            continue
        m = re.fullmatch(r"(\d+)(?:\s*\(\d+\))?", raw)  # "426 (429)" -> laureates 426 (prizes 429)
        if not m:  # e.g. a range like "1–6": leave the cell empty, never guess a number
            nonnum.append((country, raw))
        by_country.append((country, int(m.group(1)) if m else None))

    # ---- country of each laureate (sections of the by-country page) ----------
    # each list item reads "Name, [notes,] Category, Year"
    entries = {}  # (year, category) -> list of [name_tokens, href, countries]
    for h in doc_c.iter("h3"):
        country = to_info(clean(h.text_content()))
        node = h.getparent() if "mw-heading" in (h.getparent().get("class") or "") else h
        node = node.getnext()
        while node is not None and not (
            node.tag in ("h2", "h3") or "mw-heading" in (node.get("class") or "")
        ):
            for li in node.iter("li") if node.tag in ("ol", "ul") else []:
                a = li.find(".//a")
                parts = [x.strip() for x in clean(li.text_content()).split(",")]
                if a is None or len(parts) < 3 or not re.fullmatch(r"\d{4}", parts[-1]):
                    continue
                if country is None:
                    unmatched.append(("Laureates section", clean(h.text_content()), clean(a.text_content())))
                    continue
                key = (int(parts[-1]), norm_cat(parts[-2]))
                lst = entries.setdefault(key, [])
                toks, hk = tokens(a.text_content()), href_key(a)
                for e in lst:
                    if e[1] == hk:
                        if country not in e[2]:
                            e[2].append(country)
                        break
                else:
                    lst.append([toks, hk, [country]])
            node = node.getnext()

    def countries_for(name, a, year, cat):
        cands = entries.get((year, norm_cat(cat)), [])
        hk = href_key(a) if a is not None else None
        for e in cands:
            if hk and e[1] == hk:
                return e[2]
        toks = tokens(name)
        scored = sorted(((len(toks & e[0]), e) for e in cands), key=lambda x: -x[0])
        if scored and scored[0][0] > 0 and (len(scored) == 1 or scored[1][0] < scored[0][0]):
            return scored[0][1][2]
        return []

    # ---- 2. Laureates (2000..today) -----------------------------------------
    doc_l, ret_l = fetch(URL_LAUREATES)
    main_tbl = doc_l.find(".//table")
    for br in main_tbl.find(".//tr").iter("br"):
        br.tail = " " + (br.tail or "")
    header = [clean(th.text_content()) for th in main_tbl.find(".//tr").findall("th")]
    categories = header[1:]
    laureates = []
    for tr in main_tbl.iter("tr"):
        th = tr.find("th")
        if th is None or not re.fullmatch(r"\d{4}", clean(th.text_content())):
            continue
        year = int(clean(th.text_content()))
        if year < FIRST_YEAR:
            continue
        for cat, td in zip(categories, tr.findall("td")):
            for sup in td.findall(".//sup"):
                sup.drop_tree()
            vcards = td.xpath(".//span[contains(@class,'vcard')]")
            if vcards:
                people = [(clean(v.text_content()), v.find(".//a")) for v in vcards]
            else:  # organisations / plain text, separated by ';'
                links = td.findall(".//a")
                people = [(clean(a.text_content()), a) for a in links] or [
                    (p, None) for p in (clean(x) for x in td.text_content().split(";")) if p
                ]
            for name, a in people:
                if not name or name.lower().startswith("not awarded") or name == "—":
                    continue
                cs = countries_for(name, a, year, cat)
                for c in cs or [None]:  # one row per country
                    laureates.append((name, year, cat, c))

    # ---- 3. ByCategory (each laureate counted once per prize, not per country) --
    df = pd.DataFrame(laureates, columns=["Name", "Year", "Category", "Country"])
    counts = df.drop_duplicates(["Name", "Year", "Category"])["Category"].value_counts()
    by_category = [(c, int(counts.get(c, 0))) for c in categories]

    # ---- 4. Sources ------------------------------------------------------------
    sources = [
        ("ByCountry", URL_BY_COUNTRY, ret_c,
         "Number of laureates per country (the figure outside the parentheses)"
         + "".join(f"; {c} is left empty because Wikipedia gives a range ({v}), not a single number"
                   for c, v in nonnum)),
        ("Laureates", URL_LAUREATES, ret_l, "Name, Year, Category for 2000 to today"),
        ("Laureates", URL_BY_COUNTRY, ret_c,
         "Country; a laureate listed under several countries has one row per country; "
         "organisations not on this page have an empty Country"),
        ("ByCategory", URL_LAUREATES, ret_l,
         "Laureates per category, 2000 to today; each laureate counted once per prize, "
         "not once per country"),
    ]

    # ---- write -----------------------------------------------------------------
    wb = Workbook()
    wb.remove(wb.active)
    sheets = [
        ("ByCountry", ["Country", "Laureates"], by_country, "tblByCountry"),
        ("Laureates", ["Name", "Year", "Category", "Country"], laureates, "tblLaureates"),
        ("ByCategory", ["Category", "Count"], by_category, "tblByCategory"),
        ("Sources", ["Sheet", "URL", "Retrieved", "Note"], sources, "tblSources"),
    ]
    for title, cols, rows, tname in sheets:
        ws = wb.create_sheet(title)
        ws.append(cols)
        for r in rows:
            ws.append(list(r))
        ref = f"A1:{get_column_letter(len(cols))}{len(rows) + 1}"
        t = Table(displayName=tname, ref=ref)
        t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
        ws.add_table(t)
        for i, c in enumerate(cols, 1):
            width = max([len(str(c))] + [len(str(r[i - 1])) for r in rows if r[i - 1] is not None])
            ws.column_dimensions[get_column_letter(i)].width = min(width + 2, 70)
        ws.freeze_panes = "A2"
    wb.save(OUT)

    print(f"Wrote {OUT}")
    for title, _, rows, _ in sheets:
        print(f"  {title}: {len(rows)} rows")
    no_country = [r for r in laureates if r[3] is None]
    print(f"Laureates without a country on the by-country page: {len(no_country)}")
    for r in no_country:
        print("   ", r[:3])
    if nonnum:
        print("ByCountry values left empty (not a single number on Wikipedia):", nonnum)
    if unmatched:
        print("Skipped (no matching name in countries.xlsx Info):")
        for u in sorted(set(unmatched)):
            print("   ", u)


if __name__ == "__main__":
    main()
