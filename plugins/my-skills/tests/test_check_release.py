"""Tests of check_release.py, standard library only: `python3 -m unittest discover -s plugins/my-skills/tests`."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "plugin-release" / "scripts"))
import check_release as release  # noqa: E402

SKILL = "---\nname: alpha\ndescription: |-\n  Does a thing.\n---\n\n# Alpha\n"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_repo(root):
    """A committed marketplace with one local plugin `p` at 0.1.0 holding one valid skill."""
    desc = "A plugin."
    write(root / ".claude-plugin" / "marketplace.json", json.dumps(
        {"name": "m", "plugins": [
            {"name": "p", "source": "./plugins/p", "description": desc},
            {"name": "far", "source": {"source": "url", "url": "https://example.invalid/x.git"}},
        ]}))
    write(root / "plugins/p/.claude-plugin/plugin.json", json.dumps({"name": "p", "version": "0.1.0", "description": desc}))
    write(root / "plugins/p/skills/alpha/SKILL.md", SKILL)
    write(root / "README.md", "| `p` | a plugin |\n")
    for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "x"]):
        subprocess.run(["git", "-C", str(root), *cmd], check=True)


class Check(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        make_repo(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self):
        return release.check(self.root, "HEAD")

    def test_a_clean_marketplace_has_no_problem(self):
        self.assertEqual(self.run_check(), [])

    def test_a_changed_plugin_with_the_same_version_is_reported(self):
        write(self.root / "plugins/p/skills/alpha/SKILL.md", SKILL + "more\n")
        self.assertTrue(any("version is still 0.1.0" in p for p in self.run_check()))

    def test_a_new_untracked_file_counts_as_a_change(self):
        write(self.root / "plugins/p/skills/beta/SKILL.md", SKILL.replace("alpha", "beta"))
        self.assertTrue(any("version is still" in p for p in self.run_check()))

    def test_bumping_the_version_clears_it(self):
        write(self.root / "plugins/p/skills/alpha/SKILL.md", SKILL + "more\n")
        manifest = self.root / "plugins/p/.claude-plugin/plugin.json"
        data = json.loads(manifest.read_text())
        data["version"] = "0.1.1"
        write(manifest, json.dumps(data))
        self.assertEqual(self.run_check(), [])

    def test_a_skill_whose_name_is_not_its_folder_is_reported(self):
        write(self.root / "plugins/p/skills/alpha/SKILL.md", SKILL.replace("name: alpha", "name: other"))
        self.assertTrue(any("not the folder name" in p for p in self.run_check()))

    def test_a_skill_without_description_is_reported(self):
        write(self.root / "plugins/p/skills/alpha/SKILL.md", "---\nname: alpha\n---\n")
        self.assertTrue(any("empty description" in p for p in self.run_check()))

    def test_a_description_that_differs_is_reported(self):
        manifest = self.root / "plugins/p/.claude-plugin/plugin.json"
        data = json.loads(manifest.read_text())
        data["description"] = "Other."
        write(manifest, json.dumps(data))
        self.assertTrue(any("description differs" in p for p in self.run_check()))

    def test_a_plugin_missing_from_the_readme_is_reported(self):
        write(self.root / "README.md", "nothing\n")
        self.assertTrue(any("not mentioned" in p for p in self.run_check()))

    def test_a_bad_version_string_is_reported(self):
        manifest = self.root / "plugins/p/.claude-plugin/plugin.json"
        data = json.loads(manifest.read_text())
        data["version"] = "v1"
        write(manifest, json.dumps(data))
        self.assertTrue(any("MAJOR.MINOR.PATCH" in p for p in self.run_check()))

    def test_main_exits_1_on_a_problem_and_0_otherwise(self):
        self.assertEqual(release.main(["--root", str(self.root), "--base", "HEAD"]), 0)
        write(self.root / "README.md", "nothing\n")
        self.assertEqual(release.main(["--root", str(self.root), "--base", "HEAD"]), 1)


if __name__ == "__main__":
    unittest.main()
