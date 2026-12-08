#!/usr/bin/env python3
"""Build papers.json for the website from the Awesome-Visual-Tool-Use-Agent README.

    python3 build_data.py ../Awesome-Visual-Tool-Use-Agent/README.md
"""
import datetime, json, re, sys

src = open(sys.argv[1] if len(sys.argv) > 1 else "README.md", encoding="utf-8").read()
toc = src[src.index("## 📖 Paper List"):]
groups, sec_group, sec_emoji = [], {}, {}
cur = None
for line in toc.split("\n### ")[0].splitlines():
    m = re.match(r"\*\*(.+)\*\*$", line.strip())
    if m:
        cur = m.group(1); groups.append({"name": cur, "sections": []}); continue
    m = re.match(r"- (\S+) \[(.+?)\]\(#", line)
    if m and cur:
        groups[-1]["sections"].append(m.group(2)); sec_group[m.group(2)] = cur; sec_emoji[m.group(2)] = m.group(1)

def field(e, name):
    f = re.search(r"\*\*" + re.escape(name) + r":\*\* (.+)", e)
    return f.group(1).strip() if f else ""

def link(e, name):
    f = re.search(r"\*\*" + re.escape(name) + r":\*\* \[[^\]]*\]\(([^)]+)\)", e)
    return f.group(1) if f else ""

papers = []
for block in re.split(r"(?m)^### ", src)[1:]:
    sec = block.split("\n", 1)[0].strip()
    if sec not in sec_group:
        continue
    for e in re.split(r"(?m)^(?=🔹 )", block):
        if not e.startswith("🔹"):
            continue
        m = re.match(r"🔹 \[(.+?)\]\((.+?)\)\n", e)
        title, url = m.group(1), m.group(2)
        aid = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", url)
        code = link(e, "Official Code")
        repo = re.search(r"img\.shields\.io/github/stars/([^?]+)\?", e)
        if not repo and code:
            r = re.match(r"https://github\.com/([^/]+/[^/#?]+)", code)
            repo = r and r.group(1).removesuffix(".git")
        else:
            repo = repo and repo.group(1)
        ab = re.search(r"<summary>Expand</summary>\s*\n\s*(.+?)\n\s*</details>", e, re.S)
        alias = re.match(r"(.+?) \(from (.+)\)$", title)
        papers.append({
            "section": sec, "group": sec_group[sec], "title": title, "url": url,
            "arxiv": aid.group(1) if aid else "",
            "authors": field(e, "Authors"), "date": field(e, "Date"),
            "venue": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", field(e, "Publisher")),
            "type": field(e, "Type"),
            "tldr": re.sub(r"<!--.*?-->", "", field(e, "TL;DR")).strip(),
            "abstract": " ".join(ab.group(1).split()) if ab else "",
            "code": code, "repo": repo or "",
            "project": link(e, "Project Page"), "data": link(e, "Data"),
            "alias": bool(alias),
        })

out = {"groups": groups, "emoji": sec_emoji, "papers": papers, "updated": datetime.date.today().isoformat()}
json.dump(out, open("papers.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
uniq = len({p["arxiv"] or p["url"] for p in papers})
print(len(papers), "entries,", uniq, "unique papers,", sum(len(g["sections"]) for g in groups), "sections")
