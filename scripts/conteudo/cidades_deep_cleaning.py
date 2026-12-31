"""Paginas /services/commercial-deep-cleaning/<cidade>, criadas so a partir de texto proprio (31/12/2026).
Fonte unica: data/local/services/commercial-deep-cleaning/<cidade>-ma.json (mesmo formato dos outros servicos).
Para cada arquivo: grava o registro base em data/services/, a pagina em data/render/, a lista em
data/services-cities.json e o mapa do site. Cidade sem arquivo nao tem pagina (404), nao entra no mapa
e o cartao da pagina da cidade aponta para a pagina principal do servico.
uso: python scripts/conteudo/cidades_deep_cleaning.py   (rode a trava.py antes)"""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import D, R, SITE, render

SVC, NAME = "commercial-deep-cleaning", "Commercial Deep Cleaning"
IMG = "/assets/images/services/healthcare-cleaning-office"
FORM = "https://api.leadconnectorhq.com/widget/form/mVcqX1c7CEUptfopvZL2"


def load(p):
    return json.load(open(p, encoding="utf-8"))


def save(p, d, **k):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(d, ensure_ascii=False, **k) + "\n")


def base(slug, have):
    loc, fact = load(D("local", "services", SVC, slug + ".json")), load(D("facts", slug + ".json"))
    city = fact["name"]
    url, title = f"{SITE}/services/{SVC}/{slug}", f"{NAME} in {city}, MA"
    full = title + " | Dory's Cleaning" if len(title) <= 42 else title + " | Dory's"
    crumbs = [("Home", "/"), ("Services", "/services"), (NAME, "/services/" + SVC)]
    link = lambda n: (f'<a href="/services/{SVC}/{n["slug"]}" class="nearby-cities__link">{NAME} in {n["name"]} '
                      f'<span class="nearby-cities__dist">{n["miles"]} mi</span></a>')
    near = "".join(link(n) for n in fact["nearbyServed"] if n["slug"] in have and n["slug"] != slug)
    near = f'<h2 class="section__title">Neighboring towns we serve</h2><div class="nearby-cities"><div class="nearby-cities__list">{near}</div></div>' if near else "<!-- nearby-cities -->"
    main = "\n".join([
        f'<section class="hero hero--inner"><div class="hero__background"><img src="{IMG}.webp" width="800" height="533" alt="Cleaner in gloves and a mask wiping down beds in a healthcare facility" loading="eager" fetchpriority="high"></div><div class="container"><div class="hero__content hero__content--center"><h1 class="hero__title">{title}</h1></div></div></section>',
        '<nav class="breadcrumb breadcrumb--page" aria-label="Breadcrumb"><div class="container"><ol class="breadcrumb__list">'
        + "".join(f'<li class="breadcrumb__item"><a class="breadcrumb__link" href="{u}">{n}</a></li>' for n, u in crumbs)
        + f'<li class="breadcrumb__item" aria-current="page">{city}, MA</li></ol></div></nav>',
        f'<div class="form-bare" style="max-width:620px;margin:1.5rem auto;width:100%;"><iframe src="{FORM}?service={NAME.replace(" ", "%20")}&amp;city={city.replace(" ", "%20")}" style="width:100%;height:600px;border:none;border-radius:8px" title="Facility assessment request form"></iframe></div>',
        f'<section class="section"><div class="container">{near}<div class="text-center mt-xl"><a href="/locations/{slug}" class="btn btn--secondary">All services in {city}</a> <a href="/services/{SVC}" class="btn btn--primary">{NAME}: full scope</a></div></div></section>',
        f'<section class="section section--primary"><div class="container text-center"><h2 class="text-white mb-lg">Plan a deep clean in {city}</h2><div class="btn-group btn-group--center"><a href="#quote" class="btn btn--white btn--lg">Request Assessment</a><a href="tel:+19783078107" class="btn btn--outline-light btn--lg">Call (978) 307-8107</a></div></div></section>',
    ])
    trail = [(n, SITE + (u if u != "/" else "")) for n, u in crumbs] + [(city + ", MA", url)]
    schemas = [
        {"@context": "https://schema.org", "@type": "Service", "name": title, "serviceType": NAME, "url": url,
         "provider": {"@type": "LocalBusiness", "@id": SITE + "/#business", "name": "Dory's Cleaning Services Inc.", "telephone": "+19783078107"},
         "areaServed": {"@type": "City", "name": city + ", MA"}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(trail)]}]
    og = SITE + IMG + ".jpg"
    return {"title": full, "description": loc["meta"], "aiSummary": "", "keywords": "", "robots": "index, follow",
            "canonical": url, "ogUrl": url, "ogTitle": title, "ogDescription": loc["meta"], "ogImage": og, "ogLocale": "en_US",
            "ogSiteName": "Dory's Cleaning Services", "twitterTitle": title, "twitterDescription": loc["meta"], "twitterImage": og,
            "schemas": schemas, "mainHtml": main, "slug": slug, "category": SVC, "categoryLabel": NAME, "city": city}


def sitemap(have):
    name = f"sitemap-services-{SVC}.xml"
    p, today = os.path.join(R, "public", name), datetime.date.today().isoformat()
    old = dict(re.findall(r"/([a-z-]+)</loc><lastmod>([\d-]+)", open(p, encoding="utf-8").read())) if os.path.exists(p) else {}
    idx = os.path.join(R, "public", "sitemap.xml")
    s = open(idx, encoding="utf-8").read()
    s = re.sub(rf"  <sitemap><loc>{SITE}/{name}</loc>.*?</sitemap>\n", "", s)
    if have:
        rows = "".join(f"  <url><loc>{SITE}/services/{SVC}/{c}</loc><lastmod>{old.get(c, today)}</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n" for c in have)
        open(p, "w", encoding="utf-8", newline="\n").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n")
        s = s.replace("</sitemapindex>", f"  <sitemap><loc>{SITE}/{name}</loc><lastmod>{today}</lastmod></sitemap>\n</sitemapindex>")
    elif os.path.exists(p):
        os.remove(p)
    open(idx, "w", encoding="utf-8", newline="\n").write(s)


def main():
    src = D("local", "services", SVC)
    have = sorted(f[:-5] for f in os.listdir(src) if f.endswith(".json")) if os.path.isdir(src) else []
    towns = set(load(D("locations-index.json")))
    assert set(have) <= towns, "cidade fora da area: %s" % (set(have) - towns)
    for folder in (D("services", SVC), D("render", "services", SVC)):  # texto apagado = pagina apagada
        for f in os.listdir(folder) if os.path.isdir(folder) else []:
            if f != "index.json" and f[:-5] not in have:
                os.remove(os.path.join(folder, f))
    for c in have:
        d = base(c, have)
        save(D("services", SVC, c + ".json"), d)
        save(D("render", "services", SVC, c + ".json"), render("services", SVC + "/" + c, d))
    idx = load(D("services-cities.json"))
    idx[SVC] = have
    save(D("services-cities.json"), idx, indent=2)
    sitemap(have)
    print("deep cleaning:", len(have), "cidades")


if __name__ == "__main__":
    main()
