"""Enforce immutable commit-SHA references for GitHub Actions workflows."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS_DIR = ROOT / ".github" / "workflows"
USES_PATTERN = re.compile(r"^\s*uses:\s*([^\s#]+)", re.MULTILINE)
PINNED_ACTION_PATTERN = re.compile(
    r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-fA-F]{40}$"
)


def find_unpinned_actions(workflow_text):
    """Return remote action references that are not pinned to a full commit SHA."""
    unpinned = []
    for reference in USES_PATTERN.findall(workflow_text):
        if reference.startswith(("./", "docker://")):
            continue
        if not PINNED_ACTION_PATTERN.fullmatch(reference):
            unpinned.append(reference)
    return unpinned


class GitHubWorkflowSecurityTests(unittest.TestCase):
    def test_remote_actions_must_use_full_commit_sha(self):
        workflow_files = sorted(
            (*WORKFLOWS_DIR.rglob("*.yml"), *WORKFLOWS_DIR.rglob("*.yaml"))
        )
        self.assertTrue(workflow_files, "No GitHub Actions workflow files found")

        violations = []
        for workflow_file in workflow_files:
            content = workflow_file.read_text(encoding="utf-8")
            for reference in find_unpinned_actions(content):
                violations.append(f"{workflow_file.relative_to(ROOT)}: {reference}")

        self.assertEqual(
            violations,
            [],
            "Pin every remote GitHub Action to a full 40-character commit SHA",
        )

    def test_accepts_full_commit_sha_reference(self):
        reference = "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"
        self.assertEqual(find_unpinned_actions(f"uses: {reference}\n"), [])

    def test_rejects_tag_and_short_sha_references(self):
        workflow = (
            "uses: actions/checkout@v4\n"
            "uses: owner/action@1234567\n"
        )
        self.assertEqual(
            find_unpinned_actions(workflow),
            ["actions/checkout@v4", "owner/action@1234567"],
        )

    def test_allows_local_and_docker_actions(self):
        workflow = (
            "uses: ./.github/actions/local-check\n"
            "uses: docker://alpine:3.20\n"
        )
        self.assertEqual(find_unpinned_actions(workflow), [])


if __name__ == "__main__":
    unittest.main()
