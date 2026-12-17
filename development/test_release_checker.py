import json
from pathlib import Path
import shutil
import tempfile
import unittest

import release_checker as release


class ReleaseTests(unittest.TestCase):
    def test_scope(self):
        paths = release.student_paths()
        self.assertIn("development/web_portal_poc/student_checker_handler.py", paths)
        self.assertTrue(any(p.endswith("/db_observer.py") for p in paths))
        self.assertFalse(any("/web/" in p or "/docs/" in p or "/test_" in p for p in paths))

    def test_patch_and_consistency(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name in ("classroom-release.json", "web_portal_poc/classroom_version.py",
                         "setup-classroom.sh", "STUDENT-UPDATE.md"):
                (root / name).parent.mkdir(exist_ok=True)
                shutil.copyfile(release.DEV / name, root / name)
            old = json.loads((root / "classroom-release.json").read_bytes())["version"]
            new = release.advance(old)
            self.assertEqual(release.advance("v1.2.9"), "v1.2.10")
            release.prepare(root, old, new)
            self.assertEqual(json.loads((root / "classroom-release.json").read_bytes()), {"version": new})
            self.assertIn(f"CURRENT = '{new}'", (root / "web_portal_poc/classroom_version.py").read_text())
            self.assertIn(f"refs/tags/{new};", (root / "setup-classroom.sh").read_text(encoding="utf-8"))
            self.assertEqual((root / "STUDENT-UPDATE.md").read_text(encoding="utf-8").count("Complete: " + new), 3)
            with self.assertRaises(ValueError):
                release.prepare(root, old, new)
