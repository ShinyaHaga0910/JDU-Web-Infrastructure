"""Write the shared learning sequence and navigation into GitHub's Markdown previews."""

import json
from pathlib import Path
import posixpath
import re
from urllib.parse import urlencode


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
LANGUAGES = {"ja": "日本語", "uz": "O‘zbekcha", "ru": "Русский"}
PUBLIC_SITE = "https://shinyahaga0910.github.io/JDU-Web-Infrastructure/"
INDEXES = {
    "ja": "course/labs/README.md#教科書と演習を進める順番",
    "uz": "course/textbook/docs/uz/README.md",
    "ru": "course/textbook/docs/ru/README.md",
}
SETUP = "README.md#学生側のコマンド"
SOURCES = re.compile(
    r"(?mi)^#{2,3}[ \t]+(?:出典|参考文献|参考資料|参考リンク|Источники|"
    r"Список источников|Manbalar|Foydalanilgan manbalar).*?$"
)
TITLE = re.compile(r"(?m)^# [^\n]+$")
OLD_LANGUAGE_ROW = re.compile(r"(?m)^\[日本語\]\(\.\./ja/[pm]\d+\.md\).*?\n\n")
OLD_TASK_PAGER = re.compile(r"\n---\n\n\[(?:前の課題|次の課題|Oldingi|Keyingi|Предыдущее|Следующее):.+?\][^\n]*\n?\Z")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def block(name, content):
    return f"<!-- jdu:{name}:start -->\n{content}\n<!-- jdu:{name}:end -->\n"


def without_blocks(markdown):
    return re.sub(
        r"(?ms)^<!-- jdu:(top|bottom):start -->\n.*?^<!-- jdu:\1:end -->\n(?:\n)?",
        "",
        markdown,
    )


def display(item):
    return f"{item[0].upper()}{int(item[1:])}"


def link(text, url):
    return f"[{text}]({url})"


def relative(current, target):
    return posixpath.relpath(target, posixpath.dirname(current))


def source_paths(order):
    paths = {}
    for language in LANGUAGES:
        for item in order:
            if item.startswith("c"):
                folder = ROOT / f"course/textbook/docs/{language}"
                matches = sorted(folder.glob(f"{item[1:]}-*.md"))
            else:
                path = ROOT / f"course/labs/docs/{language}/{item}.md"
                matches = [path] if path.is_file() else []
            if len(matches) == 1:
                paths[language, item] = matches[0].relative_to(ROOT).as_posix()
            elif language == "ja" or not item.startswith("c") or matches:
                raise ValueError(f"Expected one Markdown source for {language} {item}")
    return paths


def destination(paths, current, language, item):
    if (language, item) in paths:
        return relative(current, paths[language, item])
    return f"{PUBLIC_SITE}{language}-{item}.html"


def add_navigation(groups, navigation, curriculum):
    order = [item for group in groups for item in group["items"]]
    notes = {item: group["note"] for group in groups if "note" in group for item in group["items"]}
    positions = {item: i for i, item in enumerate(order)}
    aliases = curriculum["practice_display_ids"] | curriculum["mission_display_ids"]
    task_ids = {aliases.get(task, task).lower(): task for task in curriculum["active_order"]}
    paths = source_paths(order)
    for (language, item), current in paths.items():
        path = ROOT / current
        source = without_blocks(path.read_text(encoding="utf-8"))
        if item in task_ids:
            source = OLD_LANGUAGE_ROW.sub("", source, count=1)
            source = OLD_TASK_PAGER.sub("\n", source)
        title = TITLE.search(source)
        if not title:
            raise ValueError(f"Missing top-level heading: {current}")
        choices = []
        for choice, name in LANGUAGES.items():
            if choice == language:
                choices.append(f"**{name}**")
            else:
                suffix = "（日本語本文）" if (choice, item) not in paths else ""
                choices.append(link(name + suffix, destination(paths, current, choice, item)))
        source = source[:title.end()] + "\n\n" + block("top", " · ".join(choices)) + "\n" + source[title.end():].lstrip("\n")
        labels = navigation[language]
        i = positions[item]
        around = [f"**{display(item)}**"]
        if i:
            previous = order[i - 1]
            text = f"{labels['previous']}（{display(previous)}）"
            around.insert(0, "← " + link(text, destination(paths, current, language, previous)))
        else:
            around.insert(0, "← " + link(labels["setup"], relative(current, SETUP)))
        if i + 1 < len(order):
            after = order[i + 1]
            text = f"{labels['next']}（{display(after)}）"
            around.append(link(text, destination(paths, current, language, after)) + " →")
        sections = []
        if item in task_ids:
            grade_url = navigation["grading_guide_url"]
            if navigation["grading_url"]:
                query = urlencode({"lang": language, "task_id": task_ids[item]})
                grade_url = f"{navigation['grading_url']}?{query}"
            sections.append(f"## {labels['grading']}\n\n{link(labels['grade'], grade_url)}")
        if item in notes:
            sections.append(notes[item][language])
        sections.extend((
            f"## {labels['neighbours']}\n\n" + " · ".join(around),
            f"## {labels['contents']}\n\n" + link(labels["contents"], relative(current, INDEXES[language])),
        ))
        sources = SOURCES.search(source)
        index = sources.start() if sources else len(source)
        updated = source[:index].rstrip("\n") + "\n\n" + block("bottom", "\n\n".join(sections))
        if sources:
            updated += "\n" + source[index:]
        path.write_text(updated.rstrip("\n") + "\n", encoding="utf-8", newline="\n")

    for language in ("uz", "ru"):
        path = ROOT / INDEXES[language]
        original = path.read_text(encoding="utf-8")
        before, separator, _ = original.partition("\n| ")
        if not separator:
            before = original.split("\n## ", 1)[0].rstrip()
        title = {"uz": "O‘quv rejasi", "ru": "План курса"}[language]
        notes = []
        for number, group in enumerate(groups, 1):
            items = []
            for item in group["items"]:
                missing = (language, item) not in paths
                suffix = " (日本語)" if missing else ""
                items.append(link(display(item) + suffix, destination(paths, INDEXES[language], language, item)))
            note = " · " + group["note"][language] if "note" in group else ""
            notes.append(f"{number}. **{group['titles'][language]}**  \n   " + " → ".join(items) + note)
        setup = link(navigation[language]["setup"], relative(INDEXES[language], SETUP))
        content = before.rstrip() + f"\n\n## {title}\n\n{setup}\n\n" + "\n".join(notes) + "\n"
        path.write_text(content, encoding="utf-8", newline="\n")
    print(f"Updated navigation for {len(paths)} Markdown materials.")


if __name__ == "__main__":
    add_navigation(load(HERE / "sequence.json"), load(HERE / "navigation.json"), load(ROOT / "course/curriculum.json"))
