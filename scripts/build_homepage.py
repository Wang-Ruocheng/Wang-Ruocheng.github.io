#!/usr/bin/env python3
"""Generate the Minimal Light inspired homepage and local search index.

Run with Python 3 from any directory. All personal/publication records stay in
shared data/*.json; no Jekyll installation or browser-side framework is needed.
"""

import json
from hashlib import sha256
from pathlib import Path
from homepage_template import render_homepage

ROOT = Path(__file__).resolve().parents[1]


def read_json(name):
    return json.loads((ROOT / "data" / name).read_text())


def search_record(title, content, path, record_type="page", authors=None, tags=None):
    return {
        "title": title, "summary": content[:300], "content": content,
        "authors": authors or [], "tags": tags or [], "categories": [],
        "type": record_type, "kind": "page", "section": record_type,
        "relpermalink": path, "permalink": PROFILE["site_url"] + path,
        "objectID": path, "lang": "en", "date": 0, "lastmod": 0,
    }


def make_search_index(profile, publications, news, honors):
    biography = (f"{profile['name']} {profile['name_zh']}. {profile['role']}, "
                 f"{profile['institution']} and {profile['affiliation']}. "
                 f"Supervisor: {profile['supervisor']}. "
                 + ", ".join(profile["research_interests"]) + ". "
                 + profile["internship"]["message"] + " " + profile["email"])
    records = [search_record(profile["name"], biography, "/#about", "authors", [profile["name"]])]
    for publication in publications:
        content = (publication["title"] + ". " + ", ".join(publication["authors"]) + ". "
                   + publication["venue"] + f" ({publication['year']}). "
                   + publication.get("distinction", "") + " " + (publication.get("doi") or ""))
        tags = [publication["short_venue"], publication["type"], *publication.get("search_aliases", [])]
        records.append(search_record(publication["title"], content, publication["path"], "publication", publication["authors"], tags))
    additional = ROOT / "publication/preprint/uhwp/index.html"
    if additional.exists() and "Universal Hamming Weight Preserving Variational Quantum Ansatz" in additional.read_text():
        records.append(search_record("Universal Hamming Weight Preserving Variational Quantum Ansatz", "Ge Yan, Kaisen Pan, Ruocheng Wang, Mengfei Ran, Hongxu Chen, Xunuo Wang, Junchi Yan. arXiv:2412.04825 (2024). Additional preprint.", "/publication/preprint/uhwp/", "publication", ["Ge Yan", "Kaisen Pan", "Ruocheng Wang", "Mengfei Ran", "Hongxu Chen", "Xunuo Wang", "Junchi Yan"], ["Preprint", "Quantum Algorithms"]))
    records.append(search_record("Recent News", " ".join(item["date"] + ": " + item["text"] for item in news), "/#news"))
    honor_text = " ".join(honor["title"] + " (" + ", ".join(map(str, honor["years"])) + ")." for honor in honors)
    records.append(search_record("Honors and Awards", honor_text, "/#honors"))
    records.append(search_record("Curriculum Vitae", f"{profile['name']} CV. PhD research internship. Education, publications, research experience and awards.", "/authors/admin/CV.pdf"))
    (ROOT / "index.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    PROFILE = read_json("profile.json")
    publications = read_json("publications.json")
    news = read_json("news.json")
    honors = read_json("honors.json")
    asset_paths = ("/css/styles.css", "/js/homepage.js", "/js/site-search.js")
    asset_versions = {path: sha256((ROOT / path.lstrip("/")).read_bytes()).hexdigest()[:12] for path in asset_paths}
    document = render_homepage(PROFILE, publications, news, honors, asset_versions)
    document = "\n".join(line.rstrip() for line in document.splitlines()) + "\n"
    (ROOT / "index.html").write_text(document)
    make_search_index(PROFILE, publications, news, honors)
    (ROOT / "newslist.dat").write_text("\n".join(f'[{item["date"]}] {item["text"]} {item["url"]}' for item in news) + "\n")
    (ROOT / "honorslist.dat").write_text("\n".join(f'[{", ".join(map(str, honor["years"]))}] {honor["title"]}' for honor in honors) + "\n")
    print(f"Updated Minimal Light homepage and search index: {len(publications)} selected publications.")
