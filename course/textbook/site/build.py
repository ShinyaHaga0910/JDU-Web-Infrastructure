"""Assemble the public textbook site from the checked-in language editions."""

import argparse
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import posixpath
import re
import shutil
from urllib.parse import unquote, urlsplit


REPOSITORY = Path(__file__).resolve().parents[3]
TEXTBOOK = "course/textbook"
HTML_DIRECTORY = f"{TEXTBOOK}/output/html"
PORTAL = REPOSITORY / "development/student-portal"
LANGUAGES = ("uz", "ru")
CHAPTER_PAGES = tuple(
    (f"{HTML_DIRECTORY}/web_textbook_ch{chapter:02d}_{lang}.html", lang, f"c{chapter:02d}")
    for lang in LANGUAGES
    for chapter in range(1, 14)
)
CONTENTS = {"uz": "O‘quv rejasi", "ru": "План курса"}
ATTRIBUTIONS = (
    f"{TEXTBOOK}/assets/third-party/rdp-desktop-example.md",
    f"{TEXTBOOK}/assets/third-party/MicrosoftDocs-CC-BY-4.0.txt",
)
SITE_ASSETS = ("reading.css", "MonaSans.woff2", "MonaSans-OFL.txt")
PUBLIC_RESOURCES = re.compile(
    rf"{TEXTBOOK}/(?:assets/figures/[a-zA-Z0-9_-]+\.(?:png|svg)|"
    r"docs/(?:uz|ru)/[a-zA-Z0-9_-]+\.md)"
)


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        self.urls.extend(value for key, value in attrs if key in {"href", "src"} and value)


def linked_files(page, markup):
    links = PageLinks()
    links.feed(markup)
    for link in links.urls:
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        if url.path.startswith("/"):
            raise ValueError(f"{page} uses a root-relative URL: {link}")
        yield posixpath.normpath(posixpath.join(posixpath.dirname(page), unquote(url.path)))


def render_edition(page):
    markup = (REPOSITORY / page).read_text(encoding="utf-8")
    stylesheet = posixpath.relpath("assets/reading.css", posixpath.dirname(page))
    markup, replaced = re.subn(
        r"<style>.*?</style>",
        f'<link rel="stylesheet" href="{stylesheet}">',
        markup,
        count=1,
        flags=re.DOTALL,
    )
    if replaced != 1 or "<main>" not in markup:
        raise ValueError(f"Unrecognized textbook page layout: {page}")
    return markup.replace("<main>", '<main class="markdown-body">', 1)


def index_route(language):
    return f"{'index' if language == 'ja' else language}.html"


def page_link(page, destination):
    return posixpath.relpath(destination, posixpath.dirname(page))


def old_index(page, language):
    label = escape(CONTENTS[language])
    url = page_link(page, index_route(language))
    return (
        f'<!doctype html><html lang="{language}"><head><meta charset="utf-8">'
        f'<title>{label}</title><meta http-equiv="refresh" content="0;url={url}"></head>'
        f'<body><p><a href="{url}">{label}</a></p></body></html>'
    )


def chapter_with_pager(page, language, chapter, order, labels):
    markup = render_edition(page)
    other = "ru" if language == "uz" else "uz"
    other_label = "Русский" if other == "ru" else "O‘zbekcha"
    index = page_link(page, index_route(language))
    menu = (
        f'<nav class="bar" aria-label="{CONTENTS[language]}"><strong>JDU</strong>'
        f'<a href="{index}">{CONTENTS[language]}</a>'
        f'<a lang="ja" href="{page_link(page, f"ja-{chapter}.html")}">日本語</a>'
        f'<a lang="{other}" href="web_textbook_ch{chapter[1:]}_{other}.html">{other_label}</a></nav>'
    )
    markup, replaced = re.subn(r'<nav class="bar"[^>]*>.*?</nav>', menu, markup, count=1, flags=re.DOTALL)
    if replaced != 1:
        raise ValueError(f"Missing chapter navigation: {page}")
    i = order.index(chapter)
    actions = [f"<strong>C{int(chapter[1:])}</strong>"]
    if not i:
        setup = page_link(page, f"{language}-setup.html")
        actions.insert(0, f'<a rel="prev" href="{setup}">{labels["setup"]}</a>')
    for position, relation, word in ((i - 1, "prev", "previous"), (i + 1, "next", "next")):
        if 0 <= position < len(order):
            item = order[position]
            label = f"{labels[word]}（{item[0].upper()}{int(item[1:])}）"
            url = page_link(page, f"{language}-{item}.html")
            action = f'<a rel="{relation}" href="{url}">{label}</a>'
            if relation == "prev":
                actions.insert(0, action)
            else:
                actions.append(action)
    pager = (
        f'<section class="course-navigation"><h2>{labels["neighbours"]}</h2>'
        f'<nav class="pager" aria-label="{labels["neighbours"]}">{"".join(actions)}</nav>'
        f'<h2>{labels["contents"]}</h2><p><a href="{index}">{labels["contents"]}</a></p></section>'
    )
    sources = re.search(r"<h2\b[^>]*>(?:Источники|Список источников|Manbalar|Foydalanilgan manbalar)", markup)
    if sources:
        return markup[:sources.start()] + pager + markup[sources.start():]
    return markup.replace("</main>", f"{pager}</main>", 1)


def build(destination):
    if destination.exists() and any(destination.iterdir()):
        raise ValueError(f"Use an empty output directory: {destination}")

    site_dir = Path(__file__).parent
    portal_dist = PORTAL / "dist"
    order = [item for group in json.loads((PORTAL / "sequence.json").read_text(encoding="utf-8")) for item in group["items"]]
    navigation = json.loads((PORTAL / "navigation.json").read_text(encoding="utf-8"))
    pages = {}
    glossary = f"{HTML_DIRECTORY}/terminology.html"
    pages[glossary] = render_edition(glossary)
    for language in LANGUAGES:
        page = f"{HTML_DIRECTORY}/index_{language}.html"
        pages[page] = old_index(page, language)
    for page, language, chapter in CHAPTER_PAGES:
        pages[page] = chapter_with_pager(page, language, chapter, order, navigation[language])
    files = {f"assets/{name}": site_dir / name for name in SITE_ASSETS}
    files.update({path: REPOSITORY / path for path in ATTRIBUTIONS})
    for source in portal_dist.rglob("*"):
        if not source.is_file():
            continue
        path = source.relative_to(portal_dist).as_posix()
        if source.suffix == ".html":
            pages[path] = source.read_text(encoding="utf-8")
        else:
            files[path] = source
    if not {"index.html", "uz.html", "ru.html"}.issubset(pages):
        raise ValueError("Build the public course reader before assembling the site")
    for page, markup in pages.items():
        for target in linked_files(page, markup):
            if target in pages or target in files:
                continue
            if not PUBLIC_RESOURCES.fullmatch(target):
                raise ValueError(f"{page} links to an unexpected file: {target}")
            files[target] = REPOSITORY / target

    for name, source in files.items():
        if not source.is_file() or not source.resolve().is_relative_to(REPOSITORY):
            raise ValueError(f"Missing or invalid site input: {name}")
    for name, source in sorted(files.items()):
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    for name, markup in pages.items():
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(markup, encoding="utf-8", newline="\n")
    print(f"Built {len(pages)} HTML pages and {len(files)} supporting files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    build(args.destination.resolve())
