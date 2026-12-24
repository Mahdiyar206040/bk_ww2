"""Guard GitHub Actions workflows against mutable third-party action refs."""

from pathlib import Path
import re
import unittest


WORKFLOWS_DIR = Path(__file__).resolve().parents[1] / ".github" / "workflows"
USES_PATTERN = re.compile(r"^\s*uses:\s*([^\s#]+)", re.MULTILINE)
FULL_SHA_PATTERN = re.compile(r"[0-9a-fA-F]{40}")


def external_action_refs(workflow_text: str) -> list[str]:
    """Return refs for remote actions, excluding local and Docker actions."""
    refs = []
    for value in USES_PATTERN.findall(workflow_text):
        if value.startswith("./") or value.startswith("docker://"):
            continue
        if "@" not in value:
            refs.append(value)
            continue
        refs.append(value.rsplit("@", 1)[1])
    return refs


class GitHubActionPinningTests(unittest.TestCase):
    def test_remote_actions_must_use_full_commit_shas(self):
        workflow_files = sorted(WORKFLOWS_DIR.glob("*.yml"))
        workflow_files += sorted(WORKFLOWS_DIR.glob("*.yaml"))
        self.assertTrue(workflow_files, "No GitHub Actions workflow files found")

        violations = []
        for workflow in workflow_files:
            for ref in external_action_refs(workflow.read_text(encoding="utf-8")):
                if not FULL_SHA_PATTERN.fullmatch(ref):
                    violations.append(f"{workflow.relative_to(WORKFLOWS_DIR)}: {ref}")

        self.assertEqual(
            violations,
            [],
            "Pin every external GitHub Action to a full 40-character commit SHA",
        )

    def test_local_and_docker_actions_are_not_treated_as_remote_refs(self):
        text = """
        uses: ./.github/actions/example
        uses: docker://alpine:3.20
        uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
        """
        self.assertEqual(
            external_action_refs(text),
            ["11bd71901bbe5b1630ceea73d27597364c9af683"],
        )

    def test_mutable_tag_is_detected(self):
        self.assertEqual(external_action_refs("uses: actions/checkout@v4"), ["v4"])

    def test_checkout_steps_do_not_persist_github_credentials(self):
        workflow_files = sorted(WORKFLOWS_DIR.glob("*.yml"))
        workflow_files += sorted(WORKFLOWS_DIR.glob("*.yaml"))
        checkout_steps = []

        for workflow in workflow_files:
            lines = workflow.read_text(encoding="utf-8").splitlines()
            for index, line in enumerate(lines):
                if not re.match(r"^\s*uses:\s*actions/checkout@", line):
                    continue

                step_lines = []
                base_indent = len(line) - len(line.lstrip())
                for following in lines[index + 1:]:
                    if following.strip():
                        indent = len(following) - len(following.lstrip())
                        if indent < base_indent or re.match(r"^\s*-\s+", following):
                            break
                    step_lines.append(following)

                checkout_steps.append((workflow.name, "\n".join(step_lines)))

        self.assertTrue(checkout_steps, "No actions/checkout steps found")
        for workflow_name, step_text in checkout_steps:
            with self.subTest(workflow=workflow_name):
                self.assertRegex(step_text, r"(?m)^\s*with:\s*$")
                self.assertRegex(
                    step_text,
                    r"(?m)^\s+persist-credentials:\s*false\s*$",
                    f"{workflow_name} must disable persisted checkout credentials",
                )


    def test_workflows_declare_explicit_token_permissions(self):
        workflow_files = sorted(WORKFLOWS_DIR.glob("*.yml"))
        workflow_files += sorted(WORKFLOWS_DIR.glob("*.yaml"))
        self.assertTrue(workflow_files, "No GitHub Actions workflow files found")

        for workflow in workflow_files:
            content = workflow.read_text(encoding="utf-8")
            with self.subTest(workflow=workflow.name):
                self.assertRegex(
                    content,
                    r"(?m)^permissions:\\s*$",
                    "Every workflow must declare explicit top-level token permissions",
                )


if __name__ == "__main__":
    unittest.main()
