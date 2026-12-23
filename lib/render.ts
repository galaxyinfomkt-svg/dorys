// Fase 2 (22/12/2026): texto proprio por pagina. scripts/conteudo/render.py grava
// data/render/<locations|services>/....json com o <main> novo, o <aside> (blocos fixos
// que sairam do <main>) e, quando a pagina tem texto escrito, a descricao e os schemas.
import fs from "node:fs/promises"
import path from "node:path"

export type Rendered = {
  mainHtml: string
  asideHtml?: string
  description?: string
  schemas?: unknown[]
}

export async function loadRendered(rel: string): Promise<Rendered | null> {
  try {
    const file = path.join(process.cwd(), "data", "render", `${rel}.json`)
    return JSON.parse(await fs.readFile(file, "utf-8")) as Rendered
  } catch {
    return null
  }
}
