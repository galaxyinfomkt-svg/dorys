"""Trava de fatos e de forma para data/local/... (fase 2, 22/12/2026).
uso: python scripts/conteudo/trava.py services/urgent-care-cleaning/wellesley-ma locations/acton-ma ...
     python scripts/conteudo/trava.py --all
Reprova: campo faltando; tamanho fora da faixa; numero que nao esta na ficha da cidade, no arquivo do servico
ou na ficha da empresa; palavra proibida (preco, garantia, best/#1, estrela/avaliacao, licensed/insured/certified,
GHL, MBE/WBE, cliente); travessao ou "!"; cidade atendida que nao e a propria nem vizinha da ficha; falta de link."""
import json, os, re, sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = lambda *p: os.path.join(R, "data", *p)
CITIES = {s: json.load(open(D("facts", s + ".json"), encoding="utf-8"))["name"] for s in json.load(open(D("locations-index.json")))}
RANGE = {"services": (450, 720), "locations": (600, 920)}
BAN = [
    r"\$", r"\bprice", r"\bpricing\b", r"\b(?:our|hourly|flat|competitive|low) rates?\b", r"\bcheap", r"\baffordable", r"\bguarantee", r"\bwarrant",
    r"\bbest\b", r"#1", r"\bnumber one\b", r"\btop[- ]rated", r"\bleading\b", r"\bpremier\b", r"\bstars?\b", r"\breviews\b", r"\bgoogle review", r"\breview count",
    r"\brating", r"\blicensed\b", r"\binsured\b", r"\binsurance\b", r"\bcertified\b", r"\bbonded\b", r"\bGHL\b", r"HighLevel",
    r"\bMBE\b", r"\bWBE\b", r"\bCIMS\b", r"\bour clients?\b", r"\bclients include", r"\btestimonial", r"—", r"!",
    r"\bworld[- ]class", r"\bcutting[- ]edge", r"\bstate[- ]of[- ]the[- ]art", r"\bseamless", r"\bpeace of mind",
    r"\bin today's", r"\bnestled\b", r"\bbustling\b", r"\bvibrant\b", r"\bdelve", r"\btapestry", r"\bunparalleled",
    r"\bwithin \d+ (?:minutes|hours)", r"\bsame[- ]day\b", r"\b24/7\b", r"\bhundreds of\b", r"\bthousands of\b",
]
YEAR_OK = {str(y) for y in range(1900, 2027)}


def nums_in(obj, out):
    if isinstance(obj, dict):
        for v in obj.values(): nums_in(v, out)
    elif isinstance(obj, list):
        for v in obj: nums_in(v, out)
    elif isinstance(obj, bool) or obj is None:
        return
    elif isinstance(obj, (int, float)):
        out.add(str(obj).rstrip("0").rstrip(".") if isinstance(obj, float) else str(obj))
        if isinstance(obj, float): out.add(str(round(obj)))
    else:
        for n in re.findall(r"\d[\d,]*(?:\.\d+)?", str(obj)):
            out.add(n.replace(",", ""))


def text_of(loc):
    parts = [loc["answer"]]
    for s in loc["sections"]:
        parts.append(s["heading"])
        for p in s["paragraphs"]:
            parts += p if isinstance(p, list) else [p]
    for f in loc["faqs"]:
        parts += [f["q"], f["a"]]
    return "\n".join(parts)


def check(rel):
    errs = []
    kind, key = rel.split("/", 1)
    city = key.split("/")[-1]
    p = D("local", rel + ".json")
    try:
        loc = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return ["nao abre: %s" % e]
    for k in ("meta", "answer", "sections", "faqs", "sources"):
        if not loc.get(k): errs.append("falta " + k)
    if errs: return errs
    if len(loc["meta"]) > 158: errs.append("meta com %d letras" % len(loc["meta"]))
    if not 2 <= len(loc["sections"]) <= 6: errs.append("sections: %d" % len(loc["sections"]))
    if len(loc["faqs"]) != 3: errs.append("faqs: %d (precisa 3)" % len(loc["faqs"]))
    t = text_of(loc)
    nw = len(re.findall(r"[A-Za-z0-9']+", re.sub(r"\]\([^)]*\)", "]", t)))
    lo, hi = RANGE[kind]
    if not lo <= nw <= hi: errs.append("tamanho %d palavras (faixa %d-%d)" % (nw, lo, hi))
    full = t + "\n" + loc["meta"] + "\n" + loc["sources"]
    for b in BAN:
        m = re.search(b, re.sub(r"\]\([^)]*\)", "]", full), re.I if b not in (r"\bGHL\b", r"\bMBE\b", r"\bWBE\b") else 0)
        if m: errs.append("proibido: %r em '...%s...'" % (b, full[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")))
    facts = json.load(open(D("facts", city + ".json"), encoding="utf-8"))
    ok = set(YEAR_OK) | {str(i) for i in range(0, 13)}
    nums_in(facts, ok)
    nums_in(json.load(open(D("facts", "_company.json"), encoding="utf-8")), ok)
    svcs = [key.split("/")[0]] if kind == "services" else [f[:-5] for f in os.listdir(D("services", "_meta")) if not f.startswith("_")]
    for s in svcs + ["_survey-findings"]:
        nums_in(json.load(open(D("services", "_meta", s + ".json"), encoding="utf-8")), ok)
    for n in re.findall(r"(?<![\w/.-])\d[\d,]*(?:\.\d+)?", re.sub(r"\]\([^)]*\)", "]", full)):
        n2 = n.replace(",", "").rstrip(".")
        if n2 not in ok:
            errs.append("numero fora da ficha: %s" % n)
    derived = loc.get("derived") or {}
    errs = [e for e in errs if not (e.startswith("numero fora") and e.split(": ")[1].replace(",", "") in derived)]
    near = {x["slug"] for x in facts["nearbyServed"]} | {city, "marlborough-ma"}
    tc = re.sub(r"\]\([^)]*\)", "]", t)
    for fa in facts["healthcareSettings"]["facilities"]:
        tc = tc.replace(fa["name"], " ")
    tc = re.sub(r"\b[A-Z][a-z]+ (?:Street|Road|Avenue|Turnpike|Pike)\b", " ", tc)
    for s, name in CITIES.items():
        if s in near: continue
        if re.search(r"\b%s\b" % re.escape(name), tc) and not any(name in CITIES[n] for n in near):
            errs.append("cidade fora das vizinhas: %s" % name)
    links = re.findall(r"\]\((/[^)\s]*)\)", t)
    if kind == "services":
        svc = key.split("/")[0]
        if "/services/" + svc not in links: errs.append("falta link para /services/" + svc)
        if "/locations/" + city not in links: errs.append("falta link para /locations/" + city)
    else:
        if sum(1 for l in links if re.match(r"/services/[^/]+/" + city + "$", l)) < 3:
            errs.append("precisa 3+ links para /services/<servico>/" + city)
    valid = set(["/locations/" + c for c in CITIES] + ["/services/" + s for s in json.load(open(D("services-cities.json")))])
    for s, cs in json.load(open(D("services-cities.json"))).items():
        valid |= {"/services/%s/%s" % (s, c) for c in cs}
    valid |= {"/" + p for p in json.load(open(D("pages-index.json")))} | {"/services", "/locations", "/contact", "/about"}
    for l in links:
        if l.split("#")[0] not in valid: errs.append("link invalido: " + l)
    return errs


def main():
    rels = sys.argv[1:]
    if rels == ["--all"]:
        rels = []
        for dp, _, fs in os.walk(D("local")):
            for f in fs:
                rels.append(os.path.relpath(os.path.join(dp, f), D("local")).replace("\\", "/")[:-5])
    bad = 0
    for r in rels:
        e = check(r)
        if e:
            bad += 1
            print("REPROVA", r)
            for x in e: print("   -", x)
    print("trava: %d de %d passam" % (len(rels) - bad, len(rels)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
