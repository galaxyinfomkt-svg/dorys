import { NextResponse, type NextRequest } from "next/server"
import pruned from "@/data/redirects-pruned-cities.json"
import juntar from "@/data/redirects-juntar-2212.json"

/**
 * Legacy URL consolidation.
 *
 * Two things happen here, both 301:
 *
 *  1. The 187 pruned place names. 31 of them were villages or neighbourhoods of
 *     a municipality we do serve (Nonantum -> Newton, Waverley -> Belmont), and
 *     those redirect to the parent page because the content is genuinely
 *     equivalent. The rest were towns outside the operating radius; they go to
 *     /locations. Google may score those as soft 404s, which is the honest
 *     outcome — the content is gone, not moved — and the visitor still lands on
 *     the real service area rather than an error.
 *
 *  2. Service pages that lived at the site root. Every service now lives under
 *     /services/, so there is one hierarchy and one breadcrumb shape.
 *
 * A Map lookup rather than ~1,100 entries in next.config: literal rules that
 * numerous bloat the routing table and are checked on every request.
 */

type Rule = { source: string; destination: string }

const MAP = new Map<string, string>()
for (const r of pruned as Rule[]) MAP.set(r.source, r.destination)

/** Legacy service pages that still live at the site root (app/{slug}/page.tsx).
 *
 * Only THESE THREE were rebuilt as /services/{slug} hubs (data/services/{slug}/
 * index.json exists), so the root duplicate 301s to the canonical hub. */
const ROOT_TO_HUB = [
  "dental-office-cleaning",
  "urgent-care-cleaning",
  "assisted-living-cleaning",
]
for (const s of ROOT_TO_HUB) MAP.set(`/${s}`, `/services/${s}`)

/** The combined "rehab & nursing" hub duplicated the rehab + senior care
 * pillar page (2026-09-22); it 301s there, and so does every rule that used
 * to land on it (no redirect chains). */
const PILLAR = "/senior-care-rehab-cleaning"
for (const [k, v] of MAP) if (v === "/services/rehab-nursing") MAP.set(k, PILLAR)
MAP.set("/services/rehab-nursing", PILLAR)

/** 22/12/2026 (fase 1 da indexacao): servico x cidade sem fato proprio, sem
 * clique e sem aparicao no Google, juntada a pagina da cidade (301). A lista
 * vem de data/redirects-juntar-2212.json. Qualquer regra antiga que caia numa
 * dessas paginas passa a ir direto ao destino final (sem cadeia). */
const JUNTAR = new Map<string, string>()
for (const r of juntar as Rule[]) JUNTAR.set(r.source, r.destination)
for (const [k, v] of MAP) if (JUNTAR.has(v)) MAP.set(k, JUNTAR.get(v)!)
for (const [k, v] of JUNTAR) MAP.set(k, v)

/** These have NO /services/{slug} hub — the root page is their only real page.
 * We must NOT redirect the root away (doing so sent a live page into a 404).
 * Instead, the /services/{slug} URL that a visitor or a stale Google result
 * might try is redirected ONTO the real root page. */
const ROOT_ONLY = [
  "cardiology-clinic-cleaning",
  "dialysis-clinic-cleaning",
  "surgery-center-cleaning",
  "covid-disinfection",
  "emergency-cleaning",
]
for (const s of ROOT_ONLY) MAP.set(`/services/${s}`, `/${s}`)

/** Services the company no longer offers, plus old-builder paths. */
const GONE =
  /^\/(services\/(general-housekeeping|janitorial-service|deep-cleaning|carpet-cleaning|upholstery-cleaning)(\/.*)?|home-[^/]*|calendar(-[^/]*)?(\/.*)?|builder-preview(\/.*)?|gemin-2|open|locales(\/.*)?|tmp(\/.*)?|workspace(\/.*)?)$/

export function middleware(req: NextRequest) {
  // Normalise a trailing slash before lookup; the site is trailingSlash: false,
  // so /locations/foo-ma/ and /locations/foo-ma are the same intent.
  let pathname = req.nextUrl.pathname
  if (pathname.length > 1 && pathname.endsWith("/")) pathname = pathname.slice(0, -1)

  // Old-site URLs whose content is gone for good. They answer 410 rather than
  // 404 so Google drops them from the index faster — and robots.txt must NOT
  // block them, or Google never sees this answer and keeps the cached page
  // (deep cleaning, "Licensed", "MA HIC #…") in search results.
  if (GONE.test(pathname)) {
    return new NextResponse("Gone", { status: 410, headers: { "X-Robots-Tag": "noindex" } })
  }

  const destination = MAP.get(pathname)
  if (destination) {
    return NextResponse.redirect(new URL(destination, req.url), 301)
  }

  // Two legacy category slugs have hub pages but never got per-city pages:
  // rehab-nursing was split into skilled-nursing + rehabilitation-clinics, and
  // healthcare-admin-offices has no city tier. The /locations directory still
  // cross-links ~590 of their /{city} URLs, which 404. Map each onto the
  // closest service that actually has that city page.
  const deadCity = pathname.match(
    /^\/services\/(rehab-nursing|healthcare-admin-offices)\/(.+)$/
  )
  if (deadCity) {
    const to = deadCity[1] === "rehab-nursing" ? "skilled-nursing" : "medical-office-cleaning"
    const target = `/services/${to}/${deadCity[2]}`
    return NextResponse.redirect(new URL(MAP.get(target) ?? target, req.url), 301)
  }

  return NextResponse.next()
}

export const config = {
  matcher: ["/((?!_next/|api/|assets/|.*\\.[a-zA-Z0-9]+$).*)"],
}
