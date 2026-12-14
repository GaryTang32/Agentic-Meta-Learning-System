"""Build the HTML documentation from the Markdown documents. The Markdown is the source; the HTML is never edited.

    python scripts/build_docs.py [--mermaid PATH/mermaid.min.js] [--out docs] [--embed-images]

Pages: docs/overview.md -> docs/index.html, and design, results and blueprint beside it. Each page is one file with
its styles inside it. Charts are the PNG files in docs/img, linked by a relative path (or put inside the page with
--embed-images, for a copy that is sent somewhere on its own).

Diagrams are drawn at build time into the page as SVG, so the page needs no network and no script to show them.
That needs Node with the `playwright` package and a local mermaid.min.js: give its path with --mermaid, or in the
MERMAID_JS variable, or unpack `npm pack mermaid` into node_modules. Without it the page loads Mermaid from a CDN
when it is opened, and says so here.

It needs one Python package, `markdown-it-py` (MIT licence): pip install -e ".[docs]".
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt
from markdown_it.token import Token

ROOT = Path(__file__).resolve().parents[1]
GITHUB = "https://github.com/GaryTang32/Agentic-Meta-Learning-System"
BRANCH = "main"
SITE = "Agentic Meta-Learning System"
# Source, page, name in the menu, one line under the title.
PAGES = [
    ("docs/overview.md", "index.html", "Overview", "The idea, the design, how it is built, and what the runs show"),
    ("docs/design.md", "design.html", "Design", "The implementation, part by part"),
    ("docs/results.md", "results.html", "Results", "Every run, every number, and how far the evidence goes"),
    ("docs/blueprint.md", "blueprint.html", "Blueprint", "The first plan, kept as it was written"),
]
MERMAID_CDN = "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.esm.min.mjs"

CSS = """
:root{--bg:#ffffff;--surface:#f6f8fa;--ink:#1b1f24;--ink-2:#59636e;--line:#d8dee4;--accent:#0b62d6;--accent-soft:#e7f0fd;--code:#f3f4f6;--top:56px}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#0f1317;--surface:#161b22;--ink:#e6edf3;--ink-2:#9aa5b1;--line:#2b323b;--accent:#6aa9ff;--accent-soft:#16263d;--code:#1b222b}}
:root[data-theme="dark"]{--bg:#0f1317;--surface:#161b22;--ink:#e6edf3;--ink-2:#9aa5b1;--line:#2b323b;--accent:#6aa9ff;--accent-soft:#16263d;--code:#1b222b}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.top{position:sticky;top:0;z-index:10;height:var(--top);display:flex;align-items:center;gap:20px;padding:0 20px;background:var(--bg);border-bottom:1px solid var(--line)}
.brand{font-weight:650;color:var(--ink);white-space:nowrap}
.pages{display:flex;gap:4px;flex:1;overflow-x:auto}
.pages a{padding:6px 10px;border-radius:6px;color:var(--ink-2);white-space:nowrap;font-size:15px}
.pages a:hover{background:var(--surface);text-decoration:none}
.pages a.on{color:var(--ink);background:var(--surface);font-weight:600}
.top .right{display:flex;gap:8px;align-items:center}
.top .right a,.top button{font:inherit;font-size:14px;color:var(--ink-2);background:none;border:1px solid var(--line);border-radius:6px;padding:4px 10px;cursor:pointer;white-space:nowrap}
.top .right a:hover,.top button:hover{color:var(--ink);text-decoration:none;background:var(--surface)}
.shell{display:grid;grid-template-columns:280px minmax(0,1fr);max-width:1320px;margin:0 auto}
.side{position:sticky;top:var(--top);align-self:start;height:calc(100vh - var(--top));overflow-y:auto;padding:22px 12px 40px 20px;border-right:1px solid var(--line);font-size:14px}
.side summary{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-2);font-weight:600;margin-bottom:8px;cursor:pointer;list-style:none}
.side summary::-webkit-details-marker{display:none}
.toc ul{list-style:none;margin:0;padding:0}
.toc li a{display:block;padding:4px 10px;border-left:2px solid transparent;color:var(--ink-2);line-height:1.35}
.toc li a:hover{color:var(--ink);text-decoration:none}
.toc ul ul{display:none;margin:2px 0 6px}
.toc ul ul a{padding-left:24px;font-size:13px}
.toc li.open>ul{display:block}
.toc a.on{color:var(--accent);border-left-color:var(--accent);font-weight:600}
.doc{min-width:0;padding:34px 40px 90px;max-width:980px}
.doc h1{font-size:2.05rem;line-height:1.2;margin:0 0 6px;letter-spacing:-.01em}
.lead{color:var(--ink-2);margin:0 0 26px;font-size:1.05rem}
.doc h2{font-size:1.5rem;line-height:1.25;margin:2.6em 0 .6em;padding-top:1.1em;border-top:1px solid var(--line)}
.doc h3{font-size:1.16rem;margin:2em 0 .5em}
.doc h4{font-size:1rem;margin:1.6em 0 .4em}
.doc h2,.doc h3,.doc h4{scroll-margin-top:calc(var(--top) + 14px);position:relative}
.anchor{margin-left:.4em;color:var(--ink-2);opacity:0;font-weight:400}
h2:hover .anchor,h3:hover .anchor,h4:hover .anchor,.anchor:focus{opacity:1}
.doc p{margin:.8em 0}
.doc ul,.doc ol{padding-left:1.4em;margin:.7em 0}
.doc li{margin:.3em 0}
.doc blockquote{margin:1.1em 0;padding:.5em 1.1em;border-left:3px solid var(--accent);background:var(--accent-soft);border-radius:0 8px 8px 0}
.doc blockquote p{margin:.4em 0}
.doc hr{border:0;border-top:1px solid var(--line);margin:2em 0}
code{font:0.86em/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;background:var(--code);padding:.12em .36em;border-radius:5px;overflow-wrap:break-word}
pre{background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:14px 16px;overflow-x:auto;margin:1.1em 0}
pre code{background:none;padding:0;font-size:13px;overflow-wrap:normal}
.table-wrap{overflow-x:auto;margin:1.1em 0;border:1px solid var(--line);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:14px;line-height:1.5}
table.wide{min-width:1080px}
th,td{padding:8px 12px;text-align:left;vertical-align:top}
th{background:var(--surface);font-weight:600;white-space:nowrap}
tbody tr+tr td,thead+tbody tr:first-child td{border-top:1px solid var(--line)}
td code{font-size:.84em}
.fig{margin:1.3em 0;padding:14px;background:#fff;border:1px solid var(--line);border-radius:10px;overflow-x:auto;text-align:center}
.fig img{max-width:100%;height:auto;display:block;margin:0 auto}
.fig svg{max-width:100%;height:auto;display:block;margin:0 auto}
.fig pre.mermaid{border:0;background:none;text-align:left;color:#1b1f24}
.foot{margin-top:60px;padding-top:16px;border-top:1px solid var(--line);color:var(--ink-2);font-size:13px}
@media (max-width: 900px){
 .shell{display:block}
 .side{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line);padding:12px 16px}
 .side summary{margin:0}
 .side details[open] summary{margin-bottom:8px}
 .doc{padding:22px 16px 70px}
 .doc h1{font-size:1.7rem}
 .top{gap:10px;padding:0 12px}
 .brand{display:none}
 .fig.diagram svg{min-width:min(var(--w,0px),720px)}
}
@media print{.top,.side{display:none}.shell{display:block}.doc{max-width:none;padding:0}.fig,.table-wrap,pre{break-inside:avoid}}
"""

JS = """
(function(){
 var root=document.documentElement;
 try{var t=localStorage.getItem('amls-theme');if(t)root.setAttribute('data-theme',t);}catch(e){}
 var btn=document.getElementById('theme');
 if(btn)btn.addEventListener('click',function(){
  var dark=root.getAttribute('data-theme')==='dark'||(!root.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme: dark)').matches);
  var next=dark?'light':'dark';root.setAttribute('data-theme',next);
  try{localStorage.setItem('amls-theme',next);}catch(e){}
 });
 var det=document.querySelector('.side details');
 if(det&&matchMedia('(max-width: 900px)').matches)det.removeAttribute('open');
 var links={};
 document.querySelectorAll('.toc a').forEach(function(a){links[decodeURIComponent(a.getAttribute('href').slice(1))]=a;});
 var heads=[].slice.call(document.querySelectorAll('.doc h2[id],.doc h3[id]')).filter(function(h){return links[h.id];});
 var cur=null;
 function mark(){
  var y=window.scrollY+90,best=heads[0];
  for(var i=0;i<heads.length;i++){if(heads[i].offsetTop<=y)best=heads[i];else break;}
  if(!best||best===cur)return;cur=best;
  document.querySelectorAll('.toc a.on').forEach(function(a){a.classList.remove('on');});
  document.querySelectorAll('.toc li.open').forEach(function(l){l.classList.remove('open');});
  var a=links[best.id];a.classList.add('on');
  var li=a.parentElement;li.classList.add('open');
  var up=li.parentElement.closest('li');if(up)up.classList.add('open');
  var side=document.querySelector('.side');
  if(side&&side.scrollHeight>side.clientHeight){var r=a.getBoundingClientRect(),s=side.getBoundingClientRect();if(r.top<s.top+40||r.bottom>s.bottom-40)side.scrollTop+=r.top-s.top-s.height/3;}
 }
 var tick=false;
 window.addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(function(){tick=false;mark();});}},{passive:true});
 mark();
})();
"""


def slug(text: str, seen: dict) -> str:
    """The anchor GitHub gives a heading, so that links written for the Markdown also work in the page."""
    s = re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")
    n = seen.get(s, 0)
    seen[s] = n + 1
    return s if n == 0 else f"{s}-{n}"


def png_size(path: Path) -> tuple[int, int] | None:
    try:
        head = path.read_bytes()[:24]
    except OSError:
        return None
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else None


def plain(inline: Token) -> str:
    return "".join(c.content for c in (inline.children or []) if c.type in ("text", "code_inline"))


class Page:
    def __init__(self, src: str, out: str, name: str, lead: str):
        self.src, self.out, self.name, self.lead = src, out, name, lead
        self.dir = (ROOT / src).parent
        self.title, self.toc, self.diagrams = name, [], []

    def href(self, target: str, built: dict) -> str:
        """A link written in the Markdown, as it must be in the page: to another page if the target is built, else to GitHub."""
        if re.match(r"^[a-z][a-z0-9+.\-]*:", target) or target.startswith("#"):
            return target
        path, _, frag = target.partition("#")
        full = (self.dir / path).resolve()
        try:
            rel = full.relative_to(ROOT).as_posix()
        except ValueError:
            return target
        frag = f"#{frag}" if frag else ""
        if rel in built:
            return built[rel] + frag
        if rel == "README.md":
            return GITHUB + "#readme"
        kind = "tree" if full.is_dir() else "blob"
        return f"{GITHUB}/{kind}/{BRANCH}/{rel}{frag}" if rel != "." else GITHUB

    def image(self, target: str, embed: bool) -> str:
        if re.match(r"^[a-z][a-z0-9+.\-]*:", target):
            return target
        full = (self.dir / target).resolve()
        if embed and full.exists():
            kind = {"png": "image/png", "svg": "image/svg+xml", "jpg": "image/jpeg"}.get(full.suffix.lstrip("."), "application/octet-stream")
            return f"data:{kind};base64," + base64.b64encode(full.read_bytes()).decode()
        return os.path.relpath(full, ROOT / "docs").replace(os.sep, "/")

    def render(self, built: dict, embed: bool) -> str:
        md = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])
        tokens = md.parse((ROOT / self.src).read_text(encoding="utf-8"))
        seen, out, skip_title = {}, [], False
        for i, tok in enumerate(tokens):
            if tok.type == "heading_open":
                inline = tokens[i + 1]
                text = plain(inline)
                if tok.tag == "h1" and not skip_title:
                    self.title, skip_title = text, True
                    tok.meta["drop"] = inline.meta["drop"] = tokens[i + 2].meta["drop"] = True      # the title is drawn by the page
                    continue
                anchor = slug(text, seen)
                tok.attrSet("id", anchor)
                mark = Token("html_inline", "", 0)
                mark.content = f'<a class="anchor" href="#{anchor}" aria-label="Link to this section">#</a>'
                inline.children.append(mark)
                if tok.tag == "h2":
                    self.toc.append((anchor, text, []))
                elif tok.tag == "h3" and self.toc:
                    self.toc[-1][2].append((anchor, text))
            elif tok.type == "fence" and tok.info.strip() == "mermaid":
                n = len(self.diagrams)
                self.diagrams.append(tok.content)
                tok.type, tok.content = "html_block", f"<!--MERMAID:{n}-->\n"
            elif tok.type == "inline":
                for c in tok.children or []:
                    if c.type == "link_open":
                        c.attrSet("href", self.href(c.attrGet("href") or "", built))
                    elif c.type == "image":
                        size = png_size((self.dir / (c.attrGet("src") or "")).resolve())
                        c.attrSet("src", self.image(c.attrGet("src") or "", embed))
                        c.attrSet("loading", "lazy")
                        if size:                        # the place is kept before the picture loads, so a link to a section lands on it
                            c.attrSet("width", str(size[0]))
                            c.attrSet("height", str(size[1]))
        md.options["html"] = True                       # only for the tokens made above: the source's own text was parsed with it off
        body = md.renderer.render([t for t in tokens if not t.meta.get("drop")], md.options, {})
        body = re.sub(r"<p>(<img [^>]*>)</p>", r'<figure class="fig">\1</figure>', body)
        body = re.sub(r"<thead>\s*<tr>\s*(?:<th[^>]*></th>\s*)+</tr>\s*</thead>", "", body)           # a table with no headings

        def table(m: re.Match) -> str:
            cols = len(re.findall(r"<t[hd][ >]", m.group(0).split("</tr>")[0]))
            return f'<div class="table-wrap"><table{" class=\"wide\"" if cols >= 8 else ""}>{m.group(1)}</table></div>'
        return re.sub(r"<table>(.*?)</table>", table, body, flags=re.S)

    def nav(self) -> str:
        items = []
        for anchor, text, subs in self.toc:
            inner = "".join(f'<li><a href="#{a}">{html.escape(t)}</a></li>' for a, t in subs)
            items.append(f'<li><a href="#{anchor}">{html.escape(text)}</a>{f"<ul>{inner}</ul>" if inner else ""}</li>')
        return "<ul>" + "".join(items) + "</ul>"


def draw(pages: list[Page], lib: Path | None) -> dict:
    """Every diagram of every page as SVG, keyed by (page, number). Empty if they cannot be drawn here."""
    items = [{"id": f"mmd-{Path(p.out).stem}-{n}", "code": code, "key": [p.out, n]} for p in pages for n, code in enumerate(p.diagrams)]
    if not items or lib is None:
        return {}
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / "in.json", Path(tmp) / "out.json"
        src.write_text(json.dumps(items))
        try:
            r = subprocess.run(["node", str(ROOT / "scripts" / "mermaid_svg.js"), str(lib), str(src), str(dst)], capture_output=True, text=True, timeout=600)
        except (OSError, subprocess.TimeoutExpired) as e:
            print(f"diagrams not drawn here ({e}); the pages will load Mermaid when opened", file=sys.stderr)
            return {}
        print((r.stdout + r.stderr).strip())
        if not dst.exists():
            return {}
        done = {o["id"]: o for o in json.loads(dst.read_text())}
    return {tuple(it["key"]): done[it["id"]]["svg"] for it in items if "svg" in done.get(it["id"], {})}


def find_mermaid(given: str | None) -> Path | None:
    for c in (given, os.environ.get("MERMAID_JS"), ROOT / "node_modules" / "mermaid" / "dist" / "mermaid.min.js"):
        if c and Path(c).exists():
            return Path(c)
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mermaid", help="path to a local mermaid.min.js")
    ap.add_argument("--out", default="docs")
    ap.add_argument("--embed-images", action="store_true", help="put the charts inside the page")
    a = ap.parse_args()
    out = Path(a.out) if Path(a.out).is_absolute() else ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    pages = [Page(*p) for p in PAGES if (ROOT / p[0]).exists()]
    built = {p.src: p.out for p in pages}
    bodies = {p.out: p.render(built, a.embed_images) for p in pages}
    lib = find_mermaid(a.mermaid)
    if lib is None:
        print("no local mermaid.min.js: the pages will load Mermaid from a CDN when opened", file=sys.stderr)
    svgs = draw(pages, lib)
    for p in pages:
        live = False

        def diagram(m: re.Match) -> str:
            nonlocal live
            n = int(m.group(1))
            svg = svgs.get((p.out, n))
            if svg:
                w = re.search(r"max-width:\s*([\d.]+)px", svg[:600])       # its natural width: on a phone it scrolls sideways and stays readable
                return f'<figure class="fig diagram"{f" style=\"--w:{w.group(1)}px\"" if w else ""}>{svg}</figure>'
            live = True
            return f'<figure class="fig diagram"><pre class="mermaid">{html.escape(p.diagrams[n])}</pre></figure>'
        body = re.sub(r"<!--MERMAID:(\d+)-->", diagram, bodies[p.out])
        menu = "".join(f'<a href="{q.out}"{" class=\"on\"" if q is p else ""}>{q.name}</a>' for q in pages)
        loader = (f'<script type="module">import mermaid from "{MERMAID_CDN}";mermaid.initialize({{startOnLoad:true}});</script>' if live else "")
        page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(p.name)} · {SITE}</title>
<meta name="description" content="{html.escape(p.lead)}">
<style>{CSS}</style>
<noscript><style>.toc ul ul{{display:block}}</style></noscript>
</head>
<body>
<header class="top">
<a class="brand" href="index.html">{SITE}</a>
<nav class="pages" aria-label="Pages">{menu}</nav>
<div class="right"><button id="theme" type="button" aria-label="Switch between light and dark">Theme</button><a href="{GITHUB}">GitHub</a></div>
</header>
<div class="shell">
<aside class="side"><details open><summary>On this page</summary><nav class="toc" aria-label="On this page">{p.nav()}</nav></details></aside>
<main class="doc">
<h1>{html.escape(p.title)}</h1>
<p class="lead">{html.escape(p.lead)}</p>
{body}
<p class="foot">Built from <a href="{GITHUB}/blob/{BRANCH}/{p.src}"><code>{p.src}</code></a> by <code>scripts/build_docs.py</code>. To change this page, edit the Markdown and build again.</p>
</main>
</div>
<script>{JS}</script>
{loader}
</body>
</html>
"""
        (out / p.out).write_text(page, encoding="utf-8")
        drawn = sum(1 for n in range(len(p.diagrams)) if (p.out, n) in svgs)
        print(f"{p.out}: {len(page) / 1e6:.2f} MB, {len(p.toc)} sections, {drawn} of {len(p.diagrams)} diagrams drawn")


if __name__ == "__main__":
    main()
