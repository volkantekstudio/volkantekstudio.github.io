#!/usr/bin/env python3
"""Builds the static site. Edit site.json and content/, then run: python3 build.py

A new app needs one entry in site.json and its pages in content/tr/<app>/ and content/en/<app>/.
"""
import html
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
site = json.loads((root / "site.json").read_text())
PAGES = {  # key: (Turkish folder, English folder)
    "app": ("", ""),
    "support": ("destek", "support"),
    "privacy": ("gizlilik", "privacy"),
    "terms": ("kosullar", "terms"),
}
WORDS = {
    "tr": dict(skip="İçeriğe geç", other="English", app="Tanıtım", support="Destek", privacy="Gizlilik politikası", terms="Kullanım koşulları",
               short="Gizlilik", shortterms="Koşullar", lost="Bu sayfa bulunamadı", back="Ana sayfaya dön", updated="Yürürlük tarihi", missing="E-posta adresi eklenecek"),
    "en": dict(skip="Skip to content", other="Türkçe", app="Overview", support="Support", privacy="Privacy policy", terms="Terms of use",
               short="Privacy", shortterms="Terms", lost="This page could not be found", back="Back to the home page", updated="Effective date", missing="Email address to be added"),
}


def url(lang, app=None, page="app"):
    parts = [] if lang == "tr" else ["en"]
    if app:
        parts.append(app)
        folder = PAGES[page][lang == "en"]
        if folder:
            parts.append(folder)
    return "/" + "".join(p + "/" for p in parts)


def mail(lang):
    address = site["email"]
    return f'<a class="mail" href="mailto:{address}">{address}</a>' if address else f'<strong class="missing">{WORDS[lang]["missing"]}</strong>'


def fill(text, lang, app=None):
    text = text.replace("{{mail}}", mail(lang)).replace("{{developer}}", site["developer"]).replace("{{studio}}", site["name"])
    text = text.replace("{{date}}", site["date"][lang]).replace("{{updated}}", WORDS[lang]["updated"])
    if app:
        for page in PAGES:
            text = text.replace("{{" + page + "}}", url(lang, app, page))
    assert "{{" not in text, text[text.index("{{"):][:60]
    return text


def write(path, text):
    file = root / path.strip("/") / "index.html" if path.endswith("/") else root / path.strip("/")
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(text)


def page(lang, path, other, title, description, body, app=None, current=None, stage=False):
    w = WORDS[lang]
    tr, en = (path, other) if lang == "tr" else (other, path)
    nav = ""
    if app:
        links = "".join(
            f'<a href="{url(lang, app["id"], key)}"{" aria-current=page" if key == current else ""}>{w[label]}</a>'
            for key, label in (("app", "app"), ("support", "support"), ("privacy", "short"), ("terms", "shortterms")))
        nav = f'<nav aria-label="{app["name"]}">{links}</nav>'
    image = site["url"] + (f'/assets/{app["id"]}-icon.png' if app else "/assets/duyduy-icon.png")
    write(path, f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{site["url"]}{path}">
<link rel="alternate" hreflang="tr" href="{site["url"]}{tr}">
<link rel="alternate" hreflang="en" href="{site["url"]}{en}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="{image}">
<meta name="theme-color" content="{app["stage"] if stage else "#0f0822"}" {'' if stage else 'media="(prefers-color-scheme: dark)"'}>
<link rel="icon" href="/assets/{app["id"] if app else "duyduy"}-icon.png">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body{f' class="on-stage" style="--stage:{app["stage"]};--art:url(/assets/{app["id"]}-stage.jpg)"' if stage else ''}>
<a class="skip" href="#main">{w["skip"]}</a>
<header class="top"><a class="studio" href="{url(lang)}">{site["name"]}</a>{nav}<a class="lang" href="{other}" lang="{'en' if lang == 'tr' else 'tr'}">{w["other"]}</a></header>
<main id="main">
{body}
</main>
<footer><p>© {site["year"]} {site["developer"]}</p>{mail(lang)}</footer>
</body>
</html>
""")


def main():
    for lang in WORDS:
        w = WORDS[lang]
        home = site["home"][lang]
        apps = site["apps"]
        # The first app gets the large stage. The others follow in pairs; an odd one out takes the full row.
        cards, rows = "", ""
        for number, app in enumerate(apps):
            t = app[lang]
            at = lambda key: url(lang, app["id"], key)
            big = number == 0
            wide = big or (number == len(apps) - 1 and number % 2 == 1)
            shots = "".join(
                f'<img src="/assets/{app["id"]}-{name}{"-en" if lang == "en" else ""}.jpg" alt="" width="600" height="1304"{"" if big else " loading=lazy"}>'
                for name in app["shots"][:2 if wide else 1])
            points = "<ul>" + "".join(f"<li>{point}</li>" for point in t["points"]) + "</ul>" if wide else ""
            cards += f"""<article class="app{" wide" if wide else ""}{" big" if big else ""}" id="{app["id"]}" style="--from:{app["colors"][0]};--to:{app["colors"][1]}">
<div class="words"><img class="icon" src="/assets/{app["id"]}-icon.png" alt="" width="512" height="512">
<h2>{app["name"]}</h2><p class="line">{t["line"]}</p><p>{t["about"]}</p>{points}
<p class="go"><a class="button" href="{at("app")}">{home["more"].format(app["name"])}</a><span>{t["status"]}</span></p></div>
<div class="phones" aria-hidden="true">{shots}</div>
</article>
"""
            rows += f'<li><strong>{app["name"]}</strong><span class="links"><a href="{at("support")}">{w["support"]}</a><a href="{at("privacy")}">{w["privacy"]}</a><a href="{at("terms")}">{w["terms"]}</a></span></li>\n'
        jump = "".join(f'<li><a href="#{app["id"]}"><img src="/assets/{app["id"]}-icon.png" alt="" width="512" height="512">{app["name"]}</a></li>' for app in apps)
        jump = f'<ul class="jump" aria-label="{home["all"]}">{jump}</ul>' if len(apps) > 1 else ""
        body = f"""<section class="hello"><h1>{home["title"]}</h1><p>{home["text"]}</p>{jump}</section>
<section class="apps" aria-label="{home["apps"]}">
{cards}</section>
<section class="desk"><div><h2>{home["legal"]}</h2><ul class="rows">
{rows}</ul></div>
<div><h2>{home["contact"]}</h2><p>{home["contacttext"]}</p>{mail(lang)}</div></section>"""
        other = "en" if lang == "tr" else "tr"
        page(lang, url(lang), url(other), site["name"], home["text"], body)
        for app in site["apps"]:
            for key in PAGES:
                text = fill((root / "content" / lang / app["id"] / f"{key}.html").read_text(), lang, app["id"])
                if key == "app":
                    title, description = f'{app["name"]}: {app[lang]["line"]}', app[lang]["about"]
                else:
                    title = f'{app["name"]} – {w[key]}'
                    description = title
                    text = f'<article class="paper">{text}</article>'
                page(lang, url(lang, app["id"], key), url(other, app["id"], key), title, description, text, app, key, key == "app")
    w = WORDS["tr"]
    page("tr", "/404.html", "/en/", w["lost"], w["lost"], f'<article class="paper"><h1>{w["lost"]}</h1><p><a href="/">{w["back"]}</a></p><p lang="en"><a href="/en/">{WORDS["en"]["lost"]}. {WORDS["en"]["back"]}</a></p></article>')
    (root / ".nojekyll").touch()
    if not site["email"]:
        print("WARNING: site.json has no email address. Do not publish yet.")
        if "--release" in sys.argv:
            sys.exit(1)
    print("Built", len(list(root.rglob("*.html"))) - len(list((root / "content").rglob("*.html"))), "pages")


main()
