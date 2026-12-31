// Topo das paginas internas (31/12/2026): titulo, texto curto, telefone, botao de orcamento,
// selos e formulario na primeira dobra, no celular e no computador. O <main> continua vindo dos
// JSON em data/; so o <section class="hero"> e remontado aqui, sem trocar o H1 nem o subtitulo.

const FORM = "https://api.leadconnectorhq.com/widget/form/mVcqX1c7CEUptfopvZL2"
const LOCATION_ID = "BQd0L6DeFvVbjKS8VYZ9"
const PHONE_ICON =
  '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z"/></svg>'
const CHECKS = ["$2M Insured", "Founded 2003", "Free assessment"]

export function withHeroForm(html: string, params: Record<string, string> = {}, fallbackText = ""): string {
  const start = html.indexOf('<section class="hero')
  if (start < 0) return html
  const end = html.indexOf("</section>", start) + "</section>".length
  const hero = html.slice(start, end)
  const h1 = hero.match(/<h1[^>]*>([\s\S]*?)<\/h1>/)
  if (!h1) return html

  const img = hero.match(/<img[^>]*>/)?.[0] ?? ""
  // As paginas reescritas na fase 2 nao tem subtitulo no JSON: usa a descricao propria da pagina.
  const text = fallbackText.replace(/&(?!\w+;|#\d+;)/g, "&amp;").replace(/</g, "&lt;")
  const subtitle =
    hero.match(/<p class="hero__subtitle"[^>]*>[\s\S]*?<\/p>/)?.[0] ??
    (text && `<p class="hero__subtitle">${text}</p>`)
  const at = h1[1].indexOf(" in ")
  const title =
    at > 2 ? `<b class="hero-top__key">${h1[1].slice(0, at)}</b>${h1[1].slice(at)}` : h1[1]
  // Paginas de cidade ja tinham o formulario no topo: mantem o mesmo iframe (e o ?city=).
  const iframe =
    hero.match(/<iframe[\s\S]*?<\/iframe>/)?.[0].replace(' loading="lazy"', "") ??
    `<iframe src="${FORM}?${new URLSearchParams({ ...params, locationId: LOCATION_ID })
      .toString()
      .replace(/\+/g, "%20")
      .replace(/&/g, "&amp;")}" width="100%" height="460" style="width:100%;height:460px;border:none;display:block;background:#fff;" id="hero-form-frame" title="Free facility assessment request form"></iframe>`

  return (
    html.slice(0, start) +
    `<section class="hero hero--inner hero-top"><div class="hero__background">${img}</div><div class="container"><div class="hero-top__grid"><div class="hero-top__text"><span class="hero-top__tag">Free Facility Assessment</span><h1 class="hero__title">${title}</h1>${subtitle}<div class="hero-top__ctas"><a href="tel:+19783078107" class="btn btn--primary btn--lg">${PHONE_ICON} (978) 307-8107</a><a href="#hero-form" class="btn btn--outline-light btn--lg">Get Your Free Quote</a></div><ul class="hero-top__checks">${CHECKS.map((c) => `<li>${c}</li>`).join("")}</ul></div><div class="hero-top__form" id="hero-form">${iframe}</div></div></div></section>` +
    html.slice(end)
  )
}
