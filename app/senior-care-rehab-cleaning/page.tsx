// Route for the rehab clinic + senior care pillar page.
// Source: data/pages/senior-care-rehab-cleaning.json, built by
// scripts/build-senior-rehab-page.mjs (npm run build:service-pages).

import { withHeroForm } from "@/lib/hero-top"
import type { Metadata } from "next"
import { ldJson } from "@/lib/ld-json"
import fs from "node:fs/promises"
import path from "node:path"
import Header from "@/components/Header"
import Footer from "@/components/Footer"

const SLUG = "senior-care-rehab-cleaning"

type Data = {
  title: string
  description: string
  aiSummary: string
  keywords: string
  robots: string
  canonical: string
  ogType: string
  ogUrl: string
  ogTitle: string
  ogDescription: string
  ogImage: string
  ogLocale: string
  ogSiteName: string
  twitterTitle: string
  twitterDescription: string
  twitterImage: string
  schemas: unknown[]
  mainHtml: string
}

async function load(): Promise<Data | null> {
  try {
    const file = path.join(process.cwd(), "data", "pages", `${SLUG}.json`)
    return JSON.parse(await fs.readFile(file, "utf-8")) as Data
  } catch {
    return null
  }
}

export async function generateMetadata(): Promise<Metadata> {
  const d = await load()
  if (!d) return { title: SLUG }
  const indexable = !d.robots.toLowerCase().includes("noindex")
  return {
    title: d.title,
    description: d.description,
    robots: { index: indexable, follow: true },
    alternates: { canonical: d.canonical || `/${SLUG}` },
    openGraph: {
      type: "website",
      url: d.ogUrl || d.canonical,
      title: d.ogTitle || d.title,
      description: d.ogDescription || d.description,
      images: d.ogImage ? [d.ogImage] : undefined,
      locale: d.ogLocale,
      siteName: d.ogSiteName,
    },
    twitter: {
      card: "summary_large_image",
      title: d.twitterTitle || d.title,
      description: d.twitterDescription || d.description,
      images: d.twitterImage ? [d.twitterImage] : undefined,
    },
    other: d.aiSummary ? { "ai-summary": d.aiSummary } : undefined,
  }
}

export default async function Page() {
  const d = await load()
  if (!d) {
    return (
      <>
        <Header />
        <main id="main-content">
          <section className="section" style={{ padding: "6rem 0", textAlign: "center" }}>
            <h1>{SLUG}</h1>
          </section>
        </main>
        <Footer />
      </>
    )
  }
  return (
    <>
      <Header />
      {d.schemas.map((schema, i) => (
        <script
          key={`ld-${i}`}
          id={`ld-${SLUG}-${i}`}
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: ldJson(schema) }}
        />
      ))}
      <main id="main-content" dangerouslySetInnerHTML={{ __html: withHeroForm(d.mainHtml) }} />
      <Footer />
    </>
  )
}
