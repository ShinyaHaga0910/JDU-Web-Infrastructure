"""Assemble the public textbook site from the checked-in language editions."""

import argparse
from html.parser import HTMLParser
from pathlib import Path
import posixpath
import re
import shutil
from urllib.parse import unquote, urlsplit


REPOSITORY = Path(__file__).resolve().parents[3]
TEXTBOOK = "course/textbook"
HTML_DIRECTORY = f"{TEXTBOOK}/output/html"
LANGUAGES = ("uz", "ru")
EDITION_PAGES = (
    f"{HTML_DIRECTORY}/terminology.html",
    *(f"{HTML_DIRECTORY}/index_{lang}.html" for lang in LANGUAGES),
    *(
        f"{HTML_DIRECTORY}/web_textbook_ch{chapter:02d}_{lang}.html"
        for lang in LANGUAGES
        for chapter in range(1, 10)
    ),
)
ATTRIBUTIONS = (
    f"{TEXTBOOK}/assets/third-party/rdp-desktop-example.md",
    f"{TEXTBOOK}/assets/third-party/MicrosoftDocs-CC-BY-4.0.txt",
)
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


def linked_files(page, source):
    links = PageLinks()
    links.feed(source.read_text(encoding="utf-8"))
    for link in links.urls:
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        if url.path.startswith("/"):
            raise ValueError(f"{page} uses a root-relative URL: {link}")
        yield posixpath.normpath(posixpath.join(posixpath.dirname(page), unquote(url.path)))


def build(destination):
    if destination.exists() and any(destination.iterdir()):
        raise ValueError(f"Use an empty output directory: {destination}")

    pages = {"index.html": Path(__file__).with_name("index.html")}
    pages.update({page: REPOSITORY / page for page in EDITION_PAGES})
    files = dict(pages)
    files.update({path: REPOSITORY / path for path in ATTRIBUTIONS})
    for page, source in pages.items():
        for target in linked_files(page, source):
            if target in files:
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
    print(f"Built {len(pages)} HTML pages and {len(files) - len(pages)} supporting files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    build(args.destination.resolve())
