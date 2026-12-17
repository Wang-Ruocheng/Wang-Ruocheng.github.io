"""Render a buildless academic homepage inspired by Minimal Light."""

from html import escape
import json


def h(value):
    return escape(str(value), quote=True)


def icon(name):
    paths = {
        "email": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
        "cv": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h6"/>',
        "code": '<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-2-15-4 18"/>',
        "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>',
    }
    return '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">' + paths[name] + '</svg>'


def resource_link(label, url):
    return f'<a class="resource-link" href="{h(url)}" target="_blank" rel="noopener">{h(label)}</a>'


def publication_html(publication, name):
    authors = []
    for author in publication["authors"]:
        label = h(author)
        if author == name:
            label = f'<strong>{label}</strong>'
        if author in publication.get("equal_contributors", []):
            label += '<sup title="Equal contribution">*</sup>'
        authors.append(label)
    links = []
    if publication.get("pdf_url"):
        links.append(resource_link(publication.get("pdf_label", "PDF"), publication["pdf_url"]))
    links.append(resource_link("Paper", publication["url"]))
    if publication.get("doi"):
        links.append(resource_link("DOI", "https://doi.org/" + publication["doi"]))
    links.append(f'<button class="resource-link js-cite-modal" type="button" data-filename="{h(publication["cite_path"])}" data-title="{h(publication["title"])}">BibTeX</button>')
    if publication.get("code_url"):
        links.append(resource_link("Code", publication["code_url"]))
    distinction = f' <span class="publication-distinction">{h(publication["distinction"])}</span>' if publication.get("distinction") else ""
    note = '<p class="contribution-note"><sup>*</sup> Equal contribution.</p>' if publication.get("equal_contributors") else ""
    venue_year = "" if str(publication["year"]) in publication["short_venue"] else f', {publication["year"]}'
    return f'''<article class="publication-item" id="pub-{h(publication['id'])}">
  <h3 class="publication-title"><a href="{h(publication['path'])}">{h(publication['title'])}</a></h3>
  <p class="publication-authors">{', '.join(authors)}</p>
  <p class="publication-venue"><em>{h(publication['short_venue'])}</em>{venue_year}.{distinction}</p>
  {note}
  <div class="publication-resources">{' '.join(links)}</div>
</article>'''


def date_label(value):
    parts = value.split("-")
    months = ("Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.", "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec.")
    return f"{months[int(parts[1]) - 1]} {parts[0]}" if len(parts) > 1 else value


def render_homepage(profile, publications, news, honors, asset_versions=None):
    def asset_url(path):
        version = (asset_versions or {}).get(path)
        return path + ("?v=" + version if version else "")

    name, email = profile["name"], profile["email"]
    site_url = profile["site_url"].rstrip("/")
    biography = "Ruocheng Wang, PhD student at SJTU and SII. Quantum algorithms, machine learning and neural operators. Seeking PhD research internships."
    author_schema = {
        "@context": "https://schema.org", "@type": "Person", "name": name,
        "alternateName": profile["name_zh"], "url": site_url + "/",
        "email": "mailto:" + email, "jobTitle": profile["role"],
        "image": site_url + "/authors/admin/wrc_ox.jpg",
        "affiliation": [{"@type": "Organization", "name": profile["institution"]},
                        {"@type": "Organization", "name": profile["affiliation"]}],
        "knowsAbout": profile["research_interests"],
    }
    schema = json.dumps(author_schema, ensure_ascii=False).replace("<", "\\u003c")
    news_rows = []
    for item in news:
        external = ' target="_blank" rel="noopener"' if item["url"].startswith("https://") else ""
        news_rows.append(f'<li><time datetime="{h(item["date"])}">{date_label(item["date"])}</time><a href="{h(item["url"])}"{external}>{h(item["text"])}</a></li>')
    honor_rows = []
    for honor in sorted(honors, key=lambda item: max(item["years"]), reverse=True):
        years = ", ".join(str(year) for year in sorted(honor["years"], reverse=True))
        honor_rows.append(f'<li><span class="honor-title">{h(honor["title"])}</span><span class="honor-years">{years}</span></li>')
    bsc_start = profile.get("bsc_start")
    bsc_dates = f"{bsc_start}–{profile['bsc_end']}" if bsc_start else str(profile["bsc_end"])
    papers = "\n".join(publication_html(publication, name) for publication in publications)
    visitor_image_url = h("https://smallcounter.com/map/view.php?type=180&id=1797533279")
    return f'''<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{h(name)} | Academic Homepage</title>
  <meta name="author" content="{h(name)}">
  <meta name="description" content="{h(biography)}">
  <meta name="theme-color" content="#ffffff">
  <link rel="canonical" href="{site_url}/">
  <link rel="icon" href="/media/site-icon.svg" type="image/svg+xml">
  <link rel="manifest" href="/manifest.webmanifest">
  <link rel="alternate" type="application/rss+xml" href="/index.xml" title="{h(name)} — Publications">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{h(name)}'s homepage">
  <meta property="og:title" content="{h(name)} | Academic Homepage">
  <meta property="og:description" content="{h(biography)}">
  <meta property="og:url" content="{site_url}/">
  <meta property="og:image" content="{site_url}/authors/admin/wrc_ox.jpg">
  <meta property="og:updated_time" content="{profile['updated']}T00:00:00+08:00">
  <meta name="twitter:card" content="summary">
  <script>
    try {{
      const mode = localStorage.getItem('wcTheme') || '0';
      document.documentElement.dataset.theme = mode === '1' || (mode === '2' && matchMedia('(prefers-color-scheme: dark)').matches) ? 'dark' : 'light';
    }} catch (_) {{}}
  </script>
  <link rel="stylesheet" href="{asset_url('/css/styles.css')}">
  <script type="application/ld+json">{schema}</script>
  <script src="{asset_url('/js/homepage.js')}" defer></script>
  <script src="{asset_url('/js/site-search.js')}" defer></script>
</head>
<body class="minimal-light">
  <a class="skip-link" href="#main-content">Skip to content</a>
  <div class="site-layout">
    <aside class="profile-sidebar" aria-label="Profile">
      <img class="profile-avatar" src="/authors/admin/wrc_ox.jpg" width="160" height="160" alt="{h(name)}">
      <h1 class="profile-name">{h(name)}</h1>
      <p class="profile-role">PhD Student</p>
      <p class="profile-affiliation"><a href="https://soai.sjtu.edu.cn" target="_blank" rel="noopener">School of Artificial Intelligence<br>Shanghai Jiao Tong University</a><br>{h(profile['affiliation'])}</p>
      <a class="profile-email" href="mailto:{email}">{email}</a>
      <div class="profile-links">
        <a href="mailto:{email}">{icon('email')}<span>Email</span></a>
        <a href="/authors/admin/CV.pdf" target="_blank" rel="noopener">{icon('cv')}<span>CV</span></a>
        <a href="https://github.com/Wang-Ruocheng" target="_blank" rel="noopener">{icon('code')}<span>GitHub</span></a>
      </div>
      <nav class="sidebar-nav" aria-label="Page sections">
        <a href="#about">About</a>
        <a href="#news">News</a>
        <a href="#publications">Publications</a>
        <a href="#education">Education</a>
        <a href="#honors">Honors &amp; Awards</a>
      </nav>
      <div class="sidebar-controls">
        <button class="search-toggle" type="button" data-open-search>{icon('search')}<span>Search</span></button>
        <label class="theme-label"><span class="visually-hidden">Color theme</span><select id="theme-select" aria-label="Color theme"><option value="0">Light</option><option value="1">Dark</option><option value="2">System</option></select></label>
      </div>
      <a class="visitor-map" href="https://smallcounter.com/vmap/1797533279/" data-image-url="{visitor_image_url}" target="_blank" rel="noopener" aria-label="View visitor statistics">
        <svg class="visitor-map-filter" aria-hidden="true" width="0" height="0" focusable="false">
          <defs>
            <filter id="visitor-dots" color-interpolation-filters="sRGB">
              <!-- SmallCounter paints saturated red markers. Use excess red as opacity on the blue overlay. -->
              <feColorMatrix type="matrix" values="0 0 0 0 .208
                                                   0 0 0 0 .435
                                                   0 0 0 0 .612
                                                   6 -5 -1 0 -1.42"/>
              <feMorphology operator="erode" radius="1"/>
            </filter>
          </defs>
        </svg>
        <img src="/media/visitor-map-land.svg" width="180" height="90" alt="">
        <noscript><img class="visitor-map-dots" src="{visitor_image_url}" width="180" height="90" referrerpolicy="origin" alt=""></noscript>
      </a>
    </aside>

    <main class="site-content" id="main-content">
      <section class="content-section" id="about" aria-labelledby="about-heading">
        <h2 id="about-heading">About Me</h2>
        <p class="internship-note" id="contact"><strong>{h(profile['internship']['message'])}</strong> Please feel free to <a href="mailto:{email}">get in touch</a>.</p>
        <p>I am a PhD student in Computer Science at the <a href="https://soai.sjtu.edu.cn" target="_blank" rel="noopener">School of Artificial Intelligence, Shanghai Jiao Tong University</a> and {h(profile['affiliation'])}, supervised by <a href="{h(profile['supervisor_url'])}" target="_blank" rel="noopener">Professor {h(profile['supervisor'])}</a>.</p>
        <p>My research focuses on quantum algorithms and machine learning, with applications to differential equations and quantum chemistry. My recent work includes <a href="/publication/journal-article/nmi-quanonet/">quantum neural operators</a> and <a href="/publication/conference-paper/icml-coevol-no/">neural operator learning</a>.</p>
        <p class="research-interests"><strong>Research interests:</strong> {h(' · '.join(profile['research_interests']))}</p>
      </section>

      <section class="content-section" id="news" aria-labelledby="news-heading">
        <h2 id="news-heading">News</h2>
        <ul class="news-list">{''.join(news_rows)}</ul>
      </section>

      <section class="content-section" id="publications" aria-labelledby="publications-heading">
        <h2 id="publications-heading">Selected Publications</h2>
        <p class="section-intro"><a href="/publication/">View all publications</a></p>
        <div class="publication-list">{papers}</div>
      </section>

      <section class="content-section" id="education" aria-labelledby="education-heading">
        <h2 id="education-heading">Education</h2>
        <div class="education-item">
          <h3>Shanghai Jiao Tong University &amp; Shanghai Innovation Institute</h3>
          <p>PhD in Computer Science</p>
          <p class="education-meta">{profile['phd_start']}–present · Supervisor: {h(profile['supervisor'])}</p>
        </div>
        <div class="education-item">
          <h3>Zhiyuan College, Shanghai Jiao Tong University</h3>
          <p>BSc in Physics</p>
          <p class="education-meta">{bsc_dates}</p>
        </div>
        <p class="teaching-note"><strong>Teaching assistant:</strong> Quantum Mechanics II, Autumn 2024, SJTU.</p>
      </section>

      <section class="content-section" id="honors" aria-labelledby="honors-heading">
        <h2 id="honors-heading">Honors &amp; Awards</h2>
        <ul class="honor-list">{''.join(honor_rows)}</ul>
      </section>

      <footer class="site-footer">
        <p>© {profile['updated'][:4]} {h(name)}. Design inspired by <a href="https://github.com/yaoyao-liu/minimal-light" target="_blank" rel="noopener">Minimal Light</a>.</p>
      </footer>
    </main>
  </div>

  <dialog class="search-dialog" id="search-dialog" aria-labelledby="search-title">
    <div class="dialog-heading"><h2 id="search-title">Search</h2><button class="dialog-close" type="button" data-close-dialog="search-dialog" aria-label="Close search">Close</button></div>
    <label for="search-query">Search papers and homepage</label>
    <input id="search-query" type="search" placeholder="Title, author, or topic" autocomplete="off">
    <div id="search-hits" aria-live="polite"></div>
  </dialog>
  <dialog class="citation-dialog" id="citation-dialog" aria-labelledby="citation-title">
    <div class="dialog-heading"><h2 id="citation-title">BibTeX</h2><button class="dialog-close" type="button" data-close-dialog="citation-dialog" aria-label="Close citation">Close</button></div>
    <pre><code id="citation-code"></code></pre>
    <div class="citation-actions"><button type="button" id="copy-citation">Copy BibTeX</button><a id="download-citation" download>Download .bib</a></div>
    <p class="citation-status" id="citation-status" role="status" aria-live="polite"></p>
  </dialog>
</body>
</html>
'''
