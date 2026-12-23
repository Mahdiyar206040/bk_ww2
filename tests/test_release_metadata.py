"""Release metadata consistency checks."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT / "VERSION"
CHANGELOG_FILE = ROOT / "CHANGELOG.md"
RELEASE_WORKFLOW = ROOT / ".github" / "workflows" / "release.yml"


class ReleaseMetadataTests(unittest.TestCase):
    def test_version_file_uses_semantic_versioning(self):
        version = VERSION_FILE.read_text(encoding="utf-8").strip()
        self.assertRegex(version, r"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?$")

    def test_version_has_a_changelog_section(self):
        version = VERSION_FILE.read_text(encoding="utf-8").strip()
        changelog = CHANGELOG_FILE.read_text(encoding="utf-8")
        self.assertRegex(changelog, rf"(?m)^## {re.escape(version)}(?:\\s|$)")

    def test_release_workflow_requires_ci_and_publishes_only_tagged_releases(self):
        workflow = RELEASE_WORKFLOW.read_text(encoding="utf-8")
        self.assertIn('tags:', workflow)
        self.assertIn('gh run list --commit "$GITHUB_SHA" --workflow CI', workflow)
        self.assertIn('gh release create "${args[@]}"', workflow)
        self.assertIn('contents: write', workflow)


if __name__ == "__main__":
    unittest.main()
