// Commercial deep cleaning: a town has its own page only when its text was written
// (data/services-cities.json lists them). Every other town links to the main page.
import cityIndex from "@/data/services-cities.json"
import towns from "@/data/cities-list.json"

const SLUG = "commercial-deep-cleaning"
const GRID = '<div class="service-mini-grid">'
const written: string[] = cityIndex[SLUG]

/** Adds the deep cleaning card to the service grid of a town page. */
export function withDeepCleaningCard(html: string, slug: string, city: string): string {
  const start = html.indexOf(GRID)
  const end = start < 0 ? -1 : html.indexOf("</div>", start)
  if (end < 0) return html
  const href = `/services/${SLUG}${written.includes(slug) ? `/${slug}` : ""}`
  return (
    html.slice(0, end) +
    `<a class="service-mini" href="${href}"><strong class="service-mini__title">Commercial Deep Cleaning in ${city}</strong><span class="service-mini__text">Vents, grout, carpet and corners, on top of the routine schedule.</span></a>` +
    html.slice(end)
  )
}

/** Fills the town list of the main deep cleaning page. */
export function withDeepCleaningTowns(html: string): string {
  const links = towns
    .filter((t) => written.includes(t.s))
    .map((t) => `<a href="/services/${SLUG}/${t.s}" class="nearby-cities__link">${t.n}</a>`)
    .join("")
  return html.replace(
    "<!-- DEEP-CLEANING-TOWNS -->",
    links && `<div class="nearby-cities"><div class="nearby-cities__list">${links}</div></div>`
  )
}
