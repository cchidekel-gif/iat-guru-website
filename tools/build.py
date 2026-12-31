#!/usr/bin/env python3
"""Builds the Integration & Test Guru site from src/ into the repo root.

Run from the repo root:  python3 tools/build.py
Edit pages in src/pages, blog posts in src/blog, article web versions in
src/articles. Never edit the generated .html files at the root, in blog/
or in articles/ directly: the next build overwrites them.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- settings filled in from Chuck's accounts ------------------------------
CONFIG = {
    "ga_id": "G-5VHLN47227",            # Google Analytics measurement ID, e.g. G-XXXXXXX
    "kit_form_id": "10402559",      # Kit form ID (number in the form's embed code)
    "web3forms_key": "f7e38527-53cd-4d48-b165-796bacebb99c",    # Web3Forms access key (public by design)
    "site_url": "https://integrationandtest.guru",
}
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;0,700;1,400'
         '&family=Source+Serif+4:ital,opsz,wght@0,8..60,300;0,8..60,400;0,8..60,600;1,8..60,300;1,8..60,400'
         '&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">')
NAV = [("education", "Education", "i%26t-education"), ("consulting", "Consulting", "#services"),
       ("blog", "Blog", "blog"), ("about", "About", "about")]


def prefix(out):
    depth = out.count("/")
    return "../" * depth if depth else "./"


def header(p, current):
    items = []
    for key, label, href in NAV:
        url = (p + ("" if href.startswith("#") else "") + href) if not href.startswith("#") else (p + href)
        cur = ' aria-current="page"' if key == current else ""
        items.append(f'<li><a href="{url}"{cur}>{label}</a></li>')
    items.append(f'<li><a class="gs-btn" href="{p}contact">Get in touch</a></li>')
    return (f'<header class="gs-header"><nav aria-label="Main">'
            f'<a class="gs-logo" href="{p}">Integration &amp; Test Guru</a>'
            f'<ul class="gs-links">{"".join(items)}</ul></nav></header>')


def signup_form(form_class=""):
    fid = CONFIG["kit_form_id"]
    if fid:
        attrs = f'action="https://app.kit.com/forms/{fid}/subscriptions" method="post"'
    else:
        attrs = 'action="#" data-gs-pending'
    return (f'<form {attrs} class="{form_class}">'
            '<label class="gs-hidden" for="gs-email">Email address</label>'
            '<input id="gs-email" type="email" name="email_address" required placeholder="you@example.com" autocomplete="email">'
            '<button type="submit">Sign up</button></form>')


def footer(p):
    return (f'<footer class="gs-footer" id="signup"><div class="gs-signup"><div style="max-width:560px">'
            '<h2>Get new articles and course news</h2>'
            '<p>One email when a new article in the I&amp;T education series goes up, and first word on the online course.</p></div>'
            f'{signup_form()}</div>'
            '<div class="gs-legal"><span>Copyright &copy; 2024&ndash;2026 Integration and Test Guru LLC. All rights reserved.</span>'
            '<nav aria-label="Footer">'
            '<a href="https://www.linkedin.com/in/charles-chidekel-024514">LinkedIn</a>'
            '<a href="https://www.x.com/IandTGuru">X</a>'
            '<a href="https://bsky.app/profile/iantguru.bsky.social">Bluesky</a>'
            f'<a href="{p}contact">Contact</a><a href="{p}privacy-policy">Privacy</a>'
            f'<a href="{p}terms-and-conditions">Terms</a></nav></div></footer>'
            '<div class="gs-cookie" id="gs-cookie" role="dialog" aria-label="Cookies">'
            '<p>This site uses Google Analytics cookies to count visits and see which articles people read. '
            f'Nothing is used to identify you. <a href="{p}privacy-policy">Privacy policy</a></p>'
            '<div class="gs-row"><button class="gs-accept" type="button">Accept</button>'
            '<button class="gs-decline" type="button">Decline</button></div></div>')


def head(p, title, desc, out, extra=""):
    canon = CONFIG["site_url"] + "/" + re.sub(r"(index)?\.html$", "", out)
    ga = f'<meta name="gs-ga-id" content="{CONFIG["ga_id"]}">' if CONFIG["ga_id"] else ""
    return (f'<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">'
            f'<link rel="canonical" href="{canon}">{ga}{FONTS}'
            f'<link rel="icon" href="{p}favicon.ico" sizes="any"><link rel="icon" href="{p}favicon.svg" type="image/svg+xml">'
            f'<link rel="apple-touch-icon" href="{p}apple-touch-icon.png">'
            f'<link rel="stylesheet" href="{p}css/site.css?v={ASSET_V}">{extra}'
            f'<script src="{p}js/site.js?v={ASSET_V}" defer></script></head>')


def page(out, title, desc, body, current=None, extra_head=""):
    p = prefix(out)
    body = body.replace("{{P}}", p)
    doc = (f'<!doctype html>\n<html lang="en">{head(p, title, desc, out, extra_head)}'
           f'<body class="gs">{header(p, current)}<main>{body}</main>{footer(p)}</body></html>\n')
    write(out, doc)


# Links to other sites open in a new tab (Chuck's standing rule, Dec 30 2026).
# Applied to every page the build writes, so new pages follow it automatically.
OWN_HOSTS = ("integrationandtest.guru", "cchidekel-gif.github.io")
EXT_LINK = re.compile(r'<a\b([^>]*?)\bhref="(https?://[^"]+)"([^>]*)>', re.I)


def external_links_new_tab(text):
    def fix(m):
        tag = m.group(0)
        host = re.sub(r"^https?://", "", m.group(2), flags=re.I).split("/")[0].split(":")[0].lower()
        if any(host == h or host.endswith("." + h) for h in OWN_HOSTS):
            return tag
        tag = re.sub(r'\s+target="[^"]*"', "", tag)
        tag = re.sub(r'\s+rel="[^"]*"', "", tag)
        return tag[:-1] + ' target="_blank" rel="noopener noreferrer">'
    return EXT_LINK.sub(fix, text)


def write(out, text):
    if out.endswith(".html"):
        text = external_links_new_tab(text)
    path = os.path.join(ROOT, out)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def read_src(path):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    m = re.match(r"\s*<!--(.*?)-->\s*", s, re.S)
    meta = {}
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        s = s[m.end():]
    return meta, s


import hashlib as _h
NAV_V = _h.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'articles', 'series-nav.js'), 'rb').read()).hexdigest()[:8]
ASSET_V = _h.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'css', 'site.css'), 'rb').read() + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'js', 'site.js'), 'rb').read()).hexdigest()[:8]

OLD_BLOG_SLUGS = {
    "its-just-software-\u2014-and-other-expensive-assumptions": "its-just-software-and-other-expensive-assumptions",
    "the-inspector-isnt-the-last-line-of-defense-\u2014-your-culture-is": "the-inspector-isnt-the-last-line-of-defense-your-culture-is",
}


def redirect(out, target):
    p = prefix(out)
    url = p + target
    write(out, f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><title>Redirecting</title>'
               f'<meta http-equiv="refresh" content="0; url={url}"><link rel="canonical" href="{CONFIG["site_url"]}/{target}">'
               f'<meta name="robots" content="noindex"></head><body><p>This page has moved to '
               f'<a href="{url}">{url}</a>.</p></body></html>\n')


def build_blog():
    posts = []
    d = os.path.join(ROOT, "src", "blog")
    for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not name.endswith(".html"):
            continue
        meta, body = read_src(os.path.join(d, name))
        meta["slug"] = name[:-5]
        meta["body"] = body
        posts.append(meta)
    posts.sort(key=lambda m: m.get("date", ""), reverse=True)
    for m in posts:
        out = f"blog/f/{m['slug']}.html"
        img = (f'<img src="{{{{P}}}}images/blog/{m["image"]}" alt="{html.escape(m.get("image_alt", ""))}">'
               if m.get("image") and "images/blog/" not in m["body"] else "")
        body = (f'<article class="gs-section"><div class="gs-narrow gs-prose">'
                f'<p class="gs-eyebrow">{m["date_text"]}</p><h1>{html.escape(m["title"], quote=False)}</h1>{img}{m["body"]}'
                f'<p><a href="{{{{P}}}}blog">&larr; All blog posts</a></p></div></article>')
        page(out, m["title"] + " | Integration & Test Guru", m.get("blurb", ""), body, "blog")
    return posts


def post_cards(posts, p):
    cards = []
    for m in posts:
        img = f'<img src="{p}images/blog/{m["image"]}" alt="" loading="lazy">' if m.get("image") else ""
        cards.append(f'<a class="gs-post-card" href="{p}blog/f/{m["slug"]}">{img}'
                     f'<span class="gs-date">{m["date_text"]}</span><span class="gs-title">{html.escape(m["title"], quote=False)}</span>'
                     f'<span class="gs-blurb">{html.escape(m.get("blurb", ""), quote=False)}</span></a>')
    return '<div class="gs-posts">' + "".join(cards) + "</div>"


def build_pages(posts):
    d = os.path.join(ROOT, "src", "pages")
    for name in sorted(os.listdir(d)):
        if not name.endswith(".html"):
            continue
        meta, body = read_src(os.path.join(d, name))
        out = meta["out"]
        p = prefix(out)
        body = body.replace("{{LATEST_POSTS}}", post_cards(posts[:3], p))
        body = body.replace("{{ALL_POSTS}}", post_cards(posts, p))
        body = body.replace("{{SIGNUP_FORM}}", signup_form("gs-form"))
        body = body.replace("{{WEB3FORMS_KEY}}", CONFIG["web3forms_key"])
        if not CONFIG["web3forms_key"]:
            body = body.replace('action="https://api.web3forms.com/submit"', 'action="#" data-gs-pending')
        page(out, meta["title"], meta.get("description", ""), body, meta.get("nav"))


ARTICLE_NAV = re.compile(r"<!-- SITE NAV -->\s*<nav class=\"site-nav\".*?</nav>", re.S)


def build_articles():
    d = os.path.join(ROOT, "src", "articles")
    for name in sorted(os.listdir(d)):
        if not name.endswith(".html"):
            continue
        meta, body = read_src(os.path.join(d, name))
        out = "articles/" + name
        p = prefix(out)
        body = ARTICLE_NAV.sub("", body)
        body = body.replace('src="series-nav.js"', f'src="series-nav.js?v={NAV_V}"')
        # the fragment loads its own fonts and stylesheet; the wrapper supplies the page around it
        doc = (f'<!doctype html>\n<html lang="en">{head(p, meta.get("title", "I&T education series"), meta.get("description", ""), out)}'
               f'<body class="gs gs-article">{header(p, "education")}<main id="top-anchor">{body}</main>{footer(p)}</body></html>\n')
        write(out, doc)


if __name__ == "__main__":
    posts = build_blog()
    build_pages(posts)
    build_articles()
    redirect("home.html", "")
    redirect("faq.html", "contact")
    for old, new in OLD_BLOG_SLUGS.items():
        redirect(f"blog/f/{old}.html", f"blog/f/{new}")
        redirect(f"blog/f/{old}/index.html", f"blog/f/{new}")
    print(f"built {len(posts)} posts")
