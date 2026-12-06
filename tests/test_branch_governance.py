import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).parents[1] / "scripts" / "validate-branch-governance.py"
SPEC = importlib.util.spec_from_file_location("branch_governance", MODULE_PATH)
governance = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(governance)


class FakeAPI:
    def __init__(self, *, pull_issue=False, membership="active", publication=28):
        self.pull_issue = pull_issue
        self.membership = membership
        self.publication = publication
        self.paths = []

    def get(self, path):
        self.paths.append(path)
        if "/memberships/" in path:
            return {"state": self.membership}
        if "/issues/" in path:
            return {"number": int(path.rsplit("/", 1)[1]), **({"pull_request": {}} if self.pull_issue else {})}
        if "/pulls?" in path:
            return [{
                "merged_at": "2026-12-05T00:00:00Z",
                "merge_commit_sha": "merged-community",
                "body": f"Publicação: #{self.publication}",
            }]
        if "/compare/" in path:
            return {"status": "ahead"}
        raise AssertionError(f"Unexpected API path: {path}")


def event(base, head, body, *, head_repo=governance.OFFICIAL_REPOSITORY,
          author="wellingtoncs", sha="shared-sha"):
    return {
        "pull_request": {
            "body": body,
            "user": {"login": author},
            "base": {"ref": base, "repo": {"full_name": governance.OFFICIAL_REPOSITORY}},
            "head": {"ref": head, "sha": sha, "repo": {"full_name": head_repo}},
        }
    }


class BranchGovernanceTests(unittest.TestCase):
    def test_community_accepts_fork_and_multiple_work_issues(self):
        api = FakeAPI()
        message = governance.validate_flow(
            event("community", "feature/open", "Issues: #28, #22", head_repo="citizen/LegislaGD"), api
        )
        self.assertIn("citizen/LegislaGD", message)

    def test_community_rejects_missing_or_malformed_traceability(self):
        for body in ("", "Issues: 28", "Issues: #28 #22", "Issues: #0"):
            with self.subTest(body=body), self.assertRaises(governance.ValidationError):
                governance.validate_flow(event("community", "feature/x", body), FakeAPI())

    def test_community_rejects_pull_request_as_work_issue(self):
        with self.assertRaisesRegex(governance.ValidationError, "pull request"):
            governance.validate_flow(
                event("community", "feature/x", "Issues: #28"), FakeAPI(pull_issue=True)
            )

    def test_integration_requires_official_community_and_publication(self):
        self.assertIn("beta", governance.validate_flow(
            event("integration", "community", "Publicação: #28"), FakeAPI()
        ))
        for wrong in (
            event("integration", "dev", "Publicação: #28"),
            event("integration", "community", "Publicação: #28", head_repo="fork/LegislaGD"),
        ):
            with self.assertRaises(governance.ValidationError):
                governance.validate_flow(wrong, FakeAPI())

    def test_main_requires_same_publication_present_in_integration(self):
        self.assertIn("stable", governance.validate_flow(
            event("main", "integration", "Publicação: #28", sha="integration-tip"), FakeAPI()
        ))
        with self.assertRaisesRegex(governance.ValidationError, "same publication"):
            governance.validate_flow(
                event("main", "integration", "Publicação: #29"), FakeAPI(publication=28)
            )

    def test_description_edit_is_revalidated_for_same_head(self):
        valid = event("community", "feature/x", "Issues: #28", sha="same")
        invalid = event("community", "feature/x", "No traceability", sha="same")
        governance.validate_flow(valid, FakeAPI())
        with self.assertRaises(governance.ValidationError):
            governance.validate_flow(invalid, FakeAPI())

    def test_two_prs_with_same_commit_are_evaluated_independently(self):
        governance.validate_flow(
            event("community", "feature/x", "Issues: #28", sha="shared"), FakeAPI()
        )
        with self.assertRaises(governance.ValidationError):
            governance.validate_flow(
                event("community", "feature/x", "Issues: invalid", sha="shared"), FakeAPI()
            )

    def test_guardian_membership(self):
        promotion = event("integration", "community", "Publicação: #28")
        self.assertIn("active member", governance.validate_membership(
            promotion, FakeAPI(), governance.DEFAULT_TEAM_SLUG
        ))
        with self.assertRaises(governance.ValidationError):
            governance.validate_membership(
                promotion, FakeAPI(membership="pending"), governance.DEFAULT_TEAM_SLUG
            )

    def test_legacy_dev_and_hml_are_preserved_but_hml_to_main_is_rejected(self):
        governance.validate_flow(event("dev", "feature/x", ""), FakeAPI())
        governance.validate_flow(event("hml", "dev", ""), FakeAPI())
        with self.assertRaises(governance.ValidationError):
            governance.validate_flow(event("main", "hml", "Publicação: #28"), FakeAPI())


if __name__ == "__main__":
    unittest.main()
