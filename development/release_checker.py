"""Prepare a patch release only when files packaged in the student checker changed."""
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT / "development"
PORTAL = DEV / "web_portal_poc"
sys.path.insert(0, str(PORTAL))
from build_checker_package import FILES


def student_paths():
    builders = ["build_checker_package.py", "build_grade_package.py", "build_portal_services_package.py"]
    return sorted({path.relative_to(ROOT).as_posix() for path in
                   [*FILES.values(), *(PORTAL / name for name in builders)]})


def advance(old):
    major, minor, patch = re.fullmatch(r"v(\d{1,3})\.(\d{1,3})\.(\d{1,3})", old).groups()
    if int(patch) >= 999:
        raise ValueError("Manual minor release required")
    return f"v{major}.{minor}.{int(patch)+1}"


def prepare(root, old, new):
    replacements = {
        "classroom-release.json": (f'"{old}"', 1),
        "web_portal_poc/classroom_version.py": (f"CURRENT = '{old}'", 1),
        "setup-classroom.sh": (f"source_ref=refs/tags/{old};", 1),
        "STUDENT-UPDATE.md": (f"Complete: {old}", 3),
    }
    changes = {}
    for filename, (needle, count) in replacements.items():
        path = root / filename
        text = path.read_text(encoding="utf-8")
        if text.count(needle) != count:
            raise ValueError(f"Release metadata mismatch in {filename}")
        text = text.replace(needle, needle.replace(old, new))
        if filename == "STUDENT-UPDATE.md":
            title, body = text.split("\n", 1)
            if not title.endswith(" " + old):
                raise ValueError("Missing student release title")
            text = title.removesuffix(old) + new + "\n" + body
        changes[path] = text
    for path, text in changes.items():
        path.write_text(text, encoding="utf-8", newline="\n")


def main():
    old = json.loads((DEV / "classroom-release.json").read_bytes())["version"]
    new = advance(old)
    tag = "refs/tags/" + old
    subprocess.run(["git", "fetch", "--no-tags", "--depth=1", "origin", tag + ":" + tag], check=True, cwd=ROOT)
    changed = subprocess.check_output(["git", "diff", "--name-only", tag, "HEAD", "--", *student_paths()], cwd=ROOT)
    if changed:
        prepare(DEV, old, new)
        print(new)


if __name__ == "__main__":
    main()
