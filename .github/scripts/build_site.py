#!/usr/bin/env python3
"""Build the searchable page, the Atom feed, and release notes from README.md.

README.md stays the only source: this reads its paper tables and its Updates
log and writes plain files, so a merged pull request shows up on the page
without anyone editing the page. Standard library only.

    python .github/scripts/build_site.py OUT_DIR
    python .github/scripts/build_site.py --notes [LAST_TAG]   # to stdout

Row text comes from contributors. It is reduced to plain text and escaped, and
only http(s) links are kept, so nothing in a row can add markup to the page.
"""

import datetime
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPO = "https://github.com/sukoji/awesome-self-evolving-agents"
SITE = "https://sukoji.github.io/awesome-self-evolving-agents/"
ROW = re.compile(r'^<tr><td valign="top"><b>(.*?)</b><br>(.*?)</td><td valign="top">(.*)</td></tr>$')
ENTRY = re.compile(r"^- \*\*(\d{4}-\d{2}-\d{2})\*\* — (.+)$")


def text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def slug(heading):
    return re.sub(r"[^\w\- ]", "", heading.lower()).strip().replace(" ", "-")


def papers(readme):
    """Unique papers, newest first; a cross-listed paper keeps all its topics."""
    body = readme[readme.index("## Surveys and roadmaps"):readme.index("## Community spotlight")]
    found, topic, rows = {}, None, 0
    for line in body.split("\n"):
        if line.startswith("## "):
            topic = line[3:].strip()
        if not line.startswith("<tr><td"):
            continue
        rows += 1
        m = ROW.match(line)
        if not m:
            raise SystemExit("row does not parse: " + line[:160])
        title, badges, desc = m.groups()
        links = dict((alt, html.unescape(url)) for url, alt in
                     re.findall(r'<a href="(https?://[^"]+)"><img [^>]*alt="([^"]+)"', badges))
        venue = html.unescape(re.search(r'alt="([^"]*)"', badges).group(1))
        url = links.get("arXiv") or links.get("paper")
        if not url:
            raise SystemExit("row has no paper link: " + text(title))
        if url in found:
            found[url]["topics"].append(topic)
            continue
        arxiv = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", url)
        year = re.search(r"20\d\d", venue)
        found[url] = {
            "title": text(title), "url": url, "venue": venue, "topics": [topic],
            "year": "20" + arxiv.group(1)[:2] if arxiv else year.group() if year else "",
            "code": links.get("code", ""), "project": links.get("project", ""),
            "new": 'alt="new"' in badges, "desc": text(desc),
            "arxiv": arxiv.group(1) if arxiv else "",
        }
    out = sorted(found.values(), key=lambda p: (p["year"], p["arxiv"]), reverse=True)
    if not out or sum(len(p["topics"]) for p in out) != rows:
        raise SystemExit("parsed %d papers from %d rows" % (len(out), rows))
    return out


def updates(readme):
    log = readme[readme.index("## Updates"):]
    return [m.groups() for m in map(ENTRY.match, log.split("\n")) if m]


def md_to_html(md):
    """The Markdown the Updates log uses: links, bold, italics, code."""
    def link(m):
        url = m.group(2)
        if url.startswith("#"):
            url = REPO + url
        elif not url.startswith(("http://", "https://")):
            url = REPO + "/blob/main/" + url
        return '<a href="%s">%s</a>' % (url, m.group(1))
    s = html.escape(md)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", s)


def feed(log):
    items = "".join(
        "<entry><title>%s update</title><id>%s#%s</id><link href=\"%s#updates\"/>"
        "<updated>%sT00:00:00Z</updated><content type=\"html\">%s</content></entry>\n"
        % (d, SITE, d, REPO, d, html.escape("<p>" + md_to_html(body) + "</p>"))
        for d, body in log)
    return ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
            "<title>Self-Evolving Agents: list updates</title><id>%s</id>"
            '<link href="%s"/><link rel="self" href="%sfeed.xml"/><updated>%sT00:00:00Z</updated>'
            "<author><name>sukoji</name></author>\n%s</feed>\n" % (SITE, SITE, SITE, log[0][0], items))


def notes(log, last):
    """Release notes: every entry after the last tag, or the newest two."""
    fresh = [e for e in log if e[0] > last] if last else log[:2]
    body = "\n\n".join("### %s\n\n%s" % (d, re.sub(r"\]\(#", "](%s#" % REPO,
                       re.sub(r"\]\((?!https?:|#)", "](%s/blob/main/" % REPO, b))) for d, b in fresh)
    return "%s\n\n---\n\nSearch every paper: %s\n" % (body, SITE)


def row_html(p):
    e = html.escape
    code = "".join('<a href="%s">%s</a>' % (e(p[k]), k) for k in ("code", "project") if p[k])
    return ('<li data-t="%s" data-y="%s" data-c="%d" data-n="%d"><h2><a href="%s">%s</a></h2>'
            '<p class="meta"><span>%s</span>%s%s%s</p><p>%s</p></li>' % (
                e(" ".join(slug(t) for t in p["topics"])), p["year"], bool(p["code"]), p["new"],
                e(p["url"]), e(p["title"]), e(p["venue"]),
                '<span class="new">new</span>' if p["new"] else "", code,
                "".join('<a class="topic" href="#topic=%s">%s</a>' % (slug(t), e(t)) for t in p["topics"]),
                e(p["desc"])))


def page(items, log):
    e = html.escape
    order = []
    for p in items:
        order += [t for t in p["topics"] if t not in order]
    order.sort(key=str.lower)
    count = {t: sum(t in p["topics"] for p in items) for t in order}
    years = sorted({p["year"] for p in items if p["year"]}, reverse=True)
    values = {
        "N": str(len(items)), "TOPICN": str(len(order)), "SITE": SITE, "REPO": REPO, "DATE": log[0][0],
        "TOPICS": "".join('<option value="%s">%s (%d)</option>' % (slug(t), e(t), count[t]) for t in order),
        "YEARS": "".join('<option>%s</option>' % y for y in years),
        "ROWS": "\n".join(map(row_html, items)),
        "LD": json.dumps({
            "@context": "https://schema.org", "@type": "Dataset",
            "name": "Awesome Self-Evolving Agents", "url": SITE, "sameAs": REPO,
            "description": "%d papers on self-evolving and self-improving LLM agents, sorted into %d topics."
                           % (len(items), len(order)),
            "license": "https://creativecommons.org/publicdomain/zero/1.0/",
            "dateModified": log[0][0], "isAccessibleForFree": True,
            "creator": {"@type": "Person", "name": "sukoji", "url": "https://github.com/sukoji"},
            "distribution": {"@type": "DataDownload", "encodingFormat": "application/json",
                             "contentUrl": SITE + "papers.json"},
        }).replace("<", "\\u003c"),
    }
    template = (Path(__file__).with_name("site_template.html")).read_text(encoding="utf-8")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)


def main():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    log = updates(readme)
    if sys.argv[1] == "--notes":
        sys.stdout.reconfigure(encoding="utf-8")
        print(notes(log, sys.argv[2] if len(sys.argv) > 2 else ""))
        return
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    items = papers(readme)

    def write(name, content):
        (out / name).write_text(content, encoding="utf-8", newline="\n")
    write("index.html", page(items, log))
    write("papers.json", json.dumps(items, ensure_ascii=False, indent=1))
    write("feed.xml", feed(log))
    write("robots.txt", "User-agent: *\nAllow: /\nSitemap: %ssitemap.xml\n" % SITE)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/'
          'schemas/sitemap/0.9"><url><loc>%s</loc><lastmod>%s</lastmod></url></urlset>\n'
          % (SITE, datetime.date.today().isoformat()))
    shutil.copy(ROOT / "assets" / "social-preview.png", out / "social-preview.png")
    print("%d papers, %d updates -> %s" % (len(items), len(log), out))


if __name__ == "__main__":
    main()
