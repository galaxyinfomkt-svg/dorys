"""Gera data/render/... para as paginas servico x cidade e cidade (fase 2, 22/12/2026).
- Tem texto proprio em data/local/<tipo>/... -> layout novo: hero + migalhas + texto escrito + formulario no <main>;
  vizinhas e faixa de chamada no <aside> (fora do <main>).
- Nao tem -> mesma pagina, mas os blocos fixos repetidos (avaliacoes/citacoes, FAQ igual, listas de cidades e
  servicos, faixa de chamada, "Working with", perguntas ao fornecedor) saem do <main> para o <aside>.
Os modelos app/services/[service]/[city]/page.tsx e app/locations/[city]/page.tsx leem data/render quando existe.
uso: python scripts/conteudo/render.py [--only services/urgent-care-cleaning/wellesley-ma ...]"""
import json, os, re, sys, html

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = lambda *p: os.path.join(R, "data", *p)
SITE = "https://doryscleaningservices.com"

FIXED = [  # blocos que saem do <main>
    "section--primary", "nearby-cities", "benefit-card", 'class="accordion"', "Also serving nearby",
    "Questions to ask any", "Working with ", 'id="services"',
]


def chunks(h):
    return [c for c in re.split(r"\n(?=<(?:section|nav|aside|div)\b)", h) if c.strip()]


def md(t):
    t = html.escape(t, quote=False)
    return re.sub(r"\[([^\]]+)\]\((/[^)\s]*)\)", r'<a href="\2">\1</a>', t)


def paras(ps):
    out = []
    for p in ps:
        if isinstance(p, list):
            out.append('<ul class="list list--check">' + "".join("<li>%s</li>" % md(x) for x in p) + "</ul>")
        else:
            out.append("<p>%s</p>" % md(p))
    return "".join(out)


def faq_html(faqs, title):
    items = "".join(
        '<div class="accordion__item"><button type="button" class="accordion__header" aria-expanded="false">%s'
        '<svg class="accordion__icon" viewBox="0 0 24 24" fill="currentColor"><path d="M7 10l5 5 5-5z"/></svg></button>'
        '<div class="accordion__content"><div class="accordion__body"><p>%s</p></div></div></div>'
        % (html.escape(f["q"], quote=False), md(f["a"])) for f in faqs)
    return ('<section class="section section--alt"><div class="container container--narrow"><h2 class="section__title">%s</h2>'
            '<div class="accordion">%s</div></div></section>' % (html.escape(title), items))


def faq_schema(faqs):
    strip = lambda t: re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": strip(f["a"])}} for f in faqs]}


def body(loc, city):
    out = ['<section class="section"><div class="container container--narrow"><p class="lead">%s</p>' % md(loc["answer"])]
    for i, s in enumerate(loc["sections"]):
        if i:
            out.append('<section class="section%s"><div class="container container--narrow">' % (" section--alt" if i % 2 else ""))
        out.append("<h2>%s</h2>%s" % (html.escape(s["heading"], quote=False), paras(s["paragraphs"])))
        out.append("</div></section>")
    out.append(faq_html(loc["faqs"], "Questions from %s" % city))
    if loc.get("sources"):
        out.append('<section class="section"><div class="container container--narrow"><p class="text-muted" style="font-size:0.85rem">Sources: %s</p></div></section>'
                   % md(loc["sources"]))
    return "".join(out)


def render(kind, key, d):
    cs = chunks(d["mainHtml"])
    lp = D("local", kind, key + ".json")
    loc = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else None
    fixed = lambda c: any(k in c for k in FIXED)
    r = {}
    if not loc:
        main = [c for c in cs if not fixed(c)]
        aside = [c for c in cs if fixed(c)]
        r["mainHtml"] = "\n".join(main)
        r["asideHtml"] = "\n".join(aside)
        return r
    city = d["city"]
    hero = [c for c in cs if 'class="hero' in c][0]
    # selos ficam (Rhai 23/12 15h58): subtitulo com "insured"/"licensed" continua no mesmo lugar e texto
    sub = re.search(r'<p class="hero__subtitle">(.*?)</p>', hero, re.S)
    if sub and not re.search(r"(?i)insured|licensed", sub.group(1)):
        hero = hero.replace(sub.group(0), "", 1)
    crumb = [c for c in cs if c.startswith('<nav class="breadcrumb')]
    main = [hero] + crumb + [body(loc, city)]
    if kind == "services":
        form = re.search(r'<div class="form-bare".*?</iframe></div>', d["mainHtml"], re.S).group(0)
        main.append('<section class="section" id="quote"><div class="container container--narrow">'
                    '<h2>Book a walkthrough in %s</h2>%s</div></section>' % (html.escape(city), form))
    aside = [c for c in cs if ("nearby-cities" in c or "Also serving nearby" in c or 'id="services"' in c or "section--primary" in c)]
    r["mainHtml"] = "\n".join(main)
    r["asideHtml"] = "\n".join(aside)
    r["description"] = loc["meta"]
    r["schemas"] = [s for s in d["schemas"] if s.get("@type") != "FAQPage"] + [faq_schema(loc["faqs"])]
    return r


def pages():
    for s in json.load(open(D("locations-index.json"))):
        yield "locations", s, D("locations", s + ".json")
    for svc, cities in json.load(open(D("services-cities.json"))).items():
        for c in cities:
            yield "services", svc + "/" + c, D("services", svc, c + ".json")


def main():
    only = set(sys.argv[sys.argv.index("--only") + 1:]) if "--only" in sys.argv else None
    n = nl = 0
    for kind, key, src in pages():
        if only and kind + "/" + key not in only:
            continue
        d = json.load(open(src, encoding="utf-8"))
        r = render(kind, key, d)
        out = D("render", kind, key + ".json")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        json.dump(r, open(out, "w", encoding="utf-8"), ensure_ascii=False)
        n += 1
        nl += "description" in r
    print("render:", n, "paginas;", nl, "com texto proprio")


if __name__ == "__main__":
    main()
