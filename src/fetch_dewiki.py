"""Fetch plain-text extracts of German Wikipedia articles in logic / foundations
categories (CC BY-SA) as domain text for the language model.
Output: data/ext/dewiki/articles.jsonl (title, text)."""
import json, sys, time, urllib.parse, urllib.request

API = "https://de.wikipedia.org/w/api.php"
UA = "research-script/0.1 (language model corpus; python-urllib)"
CATS = ["Logik", "Mathematische Logik", "Prädikatenlogik", "Aussagenlogik", "Beweistheorie", "Mengenlehre",
        "Modelltheorie", "Logikkalkül", "Grundlagen der Mathematik", "Philosophie der Mathematik", "Klassische Logik",
        "Philosophische Logik", "Berechenbarkeitstheorie", "Sprachphilosophie", "Erkenntnistheorie", "Mathematischer Grundbegriff",
        "Zahlentheorie", "Algebra", "Analysis", "Geometrie", "Logiker", "Satz (Mathematik)", "Axiom", "Formale Sprachen",
        "Wissenschaftstheorie", "Ordnungstheorie", "Mathematischer Satz", "Beweis (Mathematik)"]


def get(params):
    params = dict(params, format="json", formatversion="2")
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:  # noqa
            time.sleep(2 + 3 * attempt)
    return {}


def members(cat, depth=1, seen=None):
    seen = seen if seen is not None else set()
    titles, cont = [], {}
    while True:
        r = get(dict(action="query", list="categorymembers", cmtitle="Kategorie:" + cat, cmlimit="500", cmtype="page|subcat", **cont))
        for m in r.get("query", {}).get("categorymembers", []):
            if m["ns"] == 0:
                titles.append(m["title"])
            elif m["ns"] == 14 and depth > 0:
                sub = m["title"].split(":", 1)[1]
                if sub not in seen:
                    seen.add(sub)
                    titles += members(sub, depth - 1, seen)
        if "continue" in r:
            cont = r["continue"]
        else:
            break
    return titles


def main():
    titles = []
    for c in CATS:
        t = members(c, depth=1)
        print(c, len(t), flush=True)
        titles += t
    titles = sorted(set(titles))
    print("articles", len(titles), flush=True)
    n = 0
    with open("/project/data/ext/dewiki/articles.jsonl", "w", encoding="utf-8") as f:
        for i in range(0, len(titles), 20):
            cont = {}
            got = {}
            while True:
                r = get(dict(action="query", prop="extracts", explaintext="1", exlimit="20", titles="|".join(titles[i:i + 20]), **cont))
                for p in r.get("query", {}).get("pages", []):
                    if p.get("extract"):
                        got[p["title"]] = got.get(p["title"], "") + p["extract"]
                if "continue" in r:
                    cont = r["continue"]
                else:
                    break
            for t, x in got.items():
                f.write(json.dumps(dict(title=t, text=x), ensure_ascii=False) + "\n"); n += len(x.split())
            if (i // 20) % 25 == 0:
                print(i, n, flush=True)
            time.sleep(0.2)
    print("words", n)


if __name__ == "__main__":
    main()
