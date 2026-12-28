# tanwangshu.com

Personal academic website of Wangshu Tan, built with [Astro](https://astro.build) (static output, deployed to GitHub Pages).

## Daily use

```powershell
npm install        # once, after cloning
npm run dev        # preview at http://localhost:4321
npm run build      # production build into dist/
```

Node.js >= 22.23 is required.

## Where things live

| What | Where |
| --- | --- |
| Name, bio, experience, education, grants, awards, talks, service, contact, nav | `src/data/site.ts` |
| Publications (English, Chinese, submitted) | `src/content/publications/<slug>/index.md` (+ `featured.png`); PDFs in `public/papers/` |
| Blog posts (Markdown/MDX, LaTeX supported) | `src/content/posts/*.md` |
| CV page & downloads, avatar | `src/pages/cv.astro`, `public/files/cv.docx`, `public/avatar.jpg` |
| Colors / layout | `src/styles/global.css`, `src/layouts/`, `src/components/` |
| Collection schemas | `src/content.config.ts` |

### Add a publication
Create `src/content/publications/my-paper/index.md`:

```md
---
title: "Paper title"
authors: ["Wangshu Tan", "Someone Else"]
date: 2026-03-01
venue: "Journal Name"
venueShort: "J. Name"
doi: "10.xxxx/xxxx"
abstract: "..."
featured: true          # show in "Featured Publications" on the home page
pdf: "/papers/my-paper.pdf"   # file placed in public/papers/
---
```

### Add a blog post
Create `src/content/posts/hello.md` with `title`, `date` (optional `description`, `tags`, `draft: true`).

### Add a new section (e.g. Talks, News)
1. Define a collection in `src/content.config.ts`.
2. Add pages under `src/pages/`.
3. Add a link in `nav` in `src/data/site.ts`.

## Deployment
Pushing to `main` triggers `.github/workflows/deploy.yml`, which builds and publishes to GitHub Pages.
`public/CNAME` keeps the custom domain `tanwangshu.com`.

One-time GitHub setup: repo → Settings → Pages → Source = **GitHub Actions**.

## Tools
`scripts/migrate_content.py` was the one-off script that imported the old Hugo site and ORCID/Crossref data.
