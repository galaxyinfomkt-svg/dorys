"""Medidor local (mesma conta de ~/repos/_indexacao/ferramentas/rastreia.py): texto visivel do <main>, 3-gramas, Jaccard,
cada pagina contra TODAS as outras do sitemap.
Paginas com data/render usam o <main> gerado aqui; as demais usam o texto do rastreio do site no ar (--base rastreio.json).
uso: python scripts/conteudo/mede.py --base <rastreio.json> [--out pares.json] [--list N] [--gate 0.10 --new a,b,...]"""
import json, os, re, sys
from collections import Counter
from bs4 import BeautifulSoup

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://doryscleaningservices.com"


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def words(t):
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", t.lower())


def shingles(t, n=3):
    w = words(t)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def visible(h):
    s = BeautifulSoup("<main>" + h + "</main>", "lxml")
    for tag in s(["script", "style", "noscript", "svg", "header", "nav", "footer", "form", "iframe", "template"]):
        tag.decompose()
    for tag in s.select('[role=navigation],[aria-hidden=true]'):
        tag.decompose()
    m = s.find("main")
    return re.sub(r"\s+", " ", m.get_text(" ")).strip()


def main():
    base = json.load(open(arg("--base"), encoding="utf-8"))
    texts = {}
    for u in base["sitemap"]:
        p = base["pages"].get(u) or {}
        if p.get("status") == 200:
            texts[u] = p.get("text", "")
    rd = os.path.join(R, "data", "render")
    local = set()
    for dp, _, fs in os.walk(rd):
        for f in fs:
            rel = os.path.relpath(os.path.join(dp, f), rd).replace("\\", "/")[:-5]
            u = SITE + "/" + rel
            r = json.load(open(os.path.join(dp, f), encoding="utf-8"))
            if u in texts or r.get("description"):  # pagina nova ainda nao esta no rastreio
                texts[u] = visible(r["mainHtml"])
                if r.get("description"):
                    local.add(u)
    sh = {u: shingles(t) for u, t in texts.items()}
    inv = {}
    for u, s in sh.items():
        for g in s:
            inv.setdefault(g, []).append(u)
    worst = {}
    for u, s in sh.items():
        cnt = Counter()
        for g in s:
            l = inv[g]
            if len(l) > 1:
                for v in l:
                    if v != u:
                        cnt[v] += 1
        best = (0.0, None)
        for v, k in cnt.items():
            j = k / (len(s) + len(sh[v]) - k)
            if j > best[0]:
                best = (j, v)
        worst[u] = (round(best[0], 4), best[1], len(words(texts[u])))
    ok = [u for u in worst if worst[u][0] < 0.10]
    print("paginas: %d  passam (<10%%): %d (%.1f%%)  com texto proprio: %d" % (len(worst), len(ok), 100 * len(ok) / len(worst), len(local)))
    w = max(worst.items(), key=lambda x: x[1][0])
    print("pior par: %.1f%%  %s x %s" % (w[1][0] * 100, w[0], w[1][1]))
    if local:
        lw = max(((u, worst[u]) for u in local), key=lambda x: x[1][0])
        print("texto proprio: passam %d/%d; pior %.1f%% %s x %s" % (sum(1 for u in local if worst[u][0] < 0.10), len(local), lw[1][0] * 100, lw[0], lw[1][1]))
        for u in sorted(local, key=lambda u: -worst[u][0])[:int(arg("--list", "0"))]:
            print("  %.1f%% %4dw %s x %s" % (worst[u][0] * 100, worst[u][2], u, worst[u][1]))
    if arg("--out"):
        json.dump({u: list(v) for u, v in worst.items()}, open(arg("--out"), "w"), indent=0)
    gate = float(arg("--gate", "0"))
    if gate:
        bad = [u for u in local if worst[u][0] >= gate]
        if bad:
            print("REPROVA:", len(bad))
            sys.exit(1)


if __name__ == "__main__":
    main()
