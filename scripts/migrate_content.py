"""One-off migration: old Hugo Academic content + ORCID/Crossref -> src/content/publications."""
import json, os, re, shutil, urllib.request, urllib.parse, html, time, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
OLD = os.path.join(os.environ["OLD_DIR"], "pub")
OUT = "src/content/publications"
ORCID = "0000-0002-9910-9692"

def get(url, accept="application/json"):
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "personal-site-migration (mailto:tanws@bit.edu.cn)"})
            return json.loads(urllib.request.urlopen(req, timeout=40).read().decode("utf-8"))
        except Exception as e:
            err = e; time.sleep(2)
    print("FAIL", url, err); return None

norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or ""); s = html.unescape(s)
    s = re.sub(r"^\s*Abstract\s*", "", s)
    return re.sub(r"\s+", " ", s).strip()
def slugify(t): return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower())).strip("-")[:110]

def parse_old(path):
    d = {}
    txt = open(path, encoding="utf-8").read().split("---")[1]
    for line in txt.splitlines():
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if m and not line.startswith("#"):
            k, v = m.group(1), m.group(2).strip()
            try: d[k] = json.loads(v) if v and v[0] in '["' else v
            except Exception: d[k] = v.strip('"')
    return d

def cr_item(msg):
    a = [(" ".join([x.get("given", ""), x.get("family", "")])).strip() for x in msg.get("author", [])]
    dp = (msg.get("issued", {}).get("date-parts") or [[None]])[0]
    y = dp[0]; mth = dp[1] if len(dp) > 1 else 1; day = dp[2] if len(dp) > 2 else 1
    return dict(title=clean((msg.get("title") or [""])[0]), authors=a,
                date="%04d-%02d-%02d" % (y, mth, day) if y else None,
                venue=(msg.get("container-title") or [""])[0],
                venueShort=(msg.get("short-container-title") or [""])[0],
                doi=msg.get("DOI", ""), abstract=clean(msg.get("abstract", "")))

pubs = {}  # key=normalized title
# 1. old content
for slug in sorted(os.listdir(OLD)):
    f = os.path.join(OLD, slug)
    d = parse_old(os.path.join(f, "index.md"))
    p = dict(title=d["title"], authors=d.get("authors") or [], date=d["date"][:10], venue=d.get("publication", ""),
             venueShort=d.get("publication_short", ""), doi=d.get("doi", ""), abstract=d.get("abstract", ""),
             summary=d.get("summary", ""), featured=d.get("featured") == "true", dataset=d.get("url_dataset") or "",
             dir=f, has_pdf=os.path.exists(os.path.join(f, "paper.pdf")), has_img=os.path.exists(os.path.join(f, "featured.png")))
    pubs[norm(p["title"])] = p
# 2. fill gaps from Crossref (by title search for old ones)
for k, p in list(pubs.items()):
    q = urllib.parse.quote(p["title"])
    r = get("https://api.crossref.org/works?query.bibliographic=%s&rows=5&filter=type:journal-article" % q)
    for it in (r or {}).get("message", {}).get("items", []):
        c = cr_item(it)
        if norm(c["title"]) == k:
            p["doi"] = c["doi"]
            if not p["authors"]: p["authors"] = c["authors"]
            if not p["venue"]: p["venue"], p["venueShort"] = c["venue"], c["venueShort"]
            if not p["abstract"]: p["abstract"] = c["abstract"]
            break
    else: print("no crossref match:", p["title"])
# 3. ORCID works not yet present
w = get("https://pub.orcid.org/v3.0/%s/works" % ORCID)
for g in w["group"]:
    s = g["work-summary"][0]
    dois = [e["external-id-value"] for e in g["external-ids"]["external-id"] if e["external-id-type"] == "doi"]
    if not dois: continue
    doi = dois[0]
    if "supplement" in doi or "egusphere" in doi: continue
    r = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))
    if not r: continue
    msg = r["message"]
    if msg.get("type") != "journal-article": continue
    c = cr_item(msg)
    if not c["date"]: continue
    if norm(c["title"]) in pubs: continue
    if any(p["doi"].lower() == c["doi"].lower() for p in pubs.values()): continue
    if not any("Wangshu Tan" in a for a in c["authors"]): print("author not found:", c["title"])
    c.update(summary="", featured=False, dataset="", dir=None, has_pdf=False, has_img=False)
    pubs[norm(c["title"])] = c

# write
if os.path.exists(OUT): shutil.rmtree(OUT)
shutil.rmtree("public/papers", ignore_errors=True)
for p in sorted(pubs.values(), key=lambda x: x["date"], reverse=True):
    slug = slugify(p["title"]); slug = slug + "-" + p["date"][:4] if os.path.exists(os.path.join(OUT, slug)) else slug; d = os.path.join(OUT, slug); os.makedirs(d)
    fm = {"title": p["title"], "authors": p["authors"], "date": p["date"], "venue": p["venue"], "venueShort": p["venueShort"], "doi": p["doi"],
          "abstract": p["abstract"], "summary": p.get("summary", ""), "featured": bool(p.get("featured"))}
    if p.get("dataset"): fm["dataset"] = p["dataset"]
    if p["has_pdf"]: os.makedirs("public/papers", exist_ok=True); shutil.copy(os.path.join(p["dir"], "paper.pdf"), "public/papers/%s.pdf" % slug); fm["pdf"] = "/papers/%s.pdf" % slug
    if p["has_img"]: shutil.copy(os.path.join(p["dir"], "featured.png"), os.path.join(d, "featured.png")); fm["image"] = "./featured.png"
    open(os.path.join(d, "index.md"), "w", encoding="utf-8").write("---\n" + "\n".join("%s: %s" % (k, json.dumps(v, ensure_ascii=False)) for k, v in fm.items()) + "\n---\n")
    print(p["date"], p["doi"], "|", p["title"][:70], "|", len(p["authors"]), "authors", "| abs" if p["abstract"] else "| NO ABSTRACT")


