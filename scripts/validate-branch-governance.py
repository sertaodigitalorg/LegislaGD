#!/usr/bin/env python3
"""Validate LegislaGD pull-request governance using trusted PR metadata only."""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

OFFICIAL_REPOSITORY = "sertaodigitalorg/LegislaGD"
TEAM_ORG = "sertaodigitalorg"
DEFAULT_TEAM_SLUG = "guardioes-digitais-do-legislagd"
WORK_BRANCH_PREFIXES = ("feature/", "fix/", "bugfix/", "chore/", "docs/")


class ValidationError(RuntimeError):
    """A policy violation that should fail the required check."""


class GitHubAPI:
    def __init__(self, token: str, api_url: str = "https://api.github.com") -> None:
        self.token = token
        self.api_url = api_url.rstrip("/")

    def get(self, path: str) -> Any:
        request = urllib.request.Request(
            f"{self.api_url}{path}",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self.token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "LegislaGD-branch-governance",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            raise ValidationError(
                f"GitHub API returned {error.code} for {path}: {detail}"
            ) from error


def _pull_request(event: dict[str, Any]) -> dict[str, Any]:
    try:
        return event["pull_request"]
    except KeyError as error:
        raise ValidationError("The event does not contain pull_request metadata.") from error


def _single_issue_line(body: str, label: str) -> list[int]:
    matches = re.findall(rf"(?mi)^{re.escape(label)}:\s*(.*?)\s*$", body)
    if len(matches) != 1 or not matches[0]:
        raise ValidationError(f"Use exactly one '{label}: #number' line in the PR body.")

    value = matches[0]
    if label == "Publicação":
        match = re.fullmatch(r"#([1-9][0-9]*)", value)
        if not match:
            raise ValidationError("Use exactly 'Publicação: #number' for a promotion PR.")
        return [int(match.group(1))]

    if not re.fullmatch(r"#[1-9][0-9]*(?:\s*,\s*#[1-9][0-9]*)*", value):
        raise ValidationError(
            "Use 'Issues: #number' or 'Issues: #number, #number' for community PRs."
        )
    return [int(number) for number in re.findall(r"#([1-9][0-9]*)", value)]


def _assert_legislagd_issues(api: GitHubAPI, numbers: list[int]) -> None:
    for number in numbers:
        issue = api.get(f"/repos/{OFFICIAL_REPOSITORY}/issues/{number}")
        if "pull_request" in issue:
            raise ValidationError(f"#{number} is a pull request, not a LegislaGD work issue.")


def _assert_official_source(pr: dict[str, Any], expected_branch: str) -> None:
    head_repo = ((pr.get("head") or {}).get("repo") or {}).get("full_name")
    head_branch = (pr.get("head") or {}).get("ref")
    if head_repo != OFFICIAL_REPOSITORY or head_branch != expected_branch:
        raise ValidationError(
            f"This promotion must originate from {OFFICIAL_REPOSITORY}:{expected_branch}."
        )


def _publication_issue(body: str, api: GitHubAPI) -> int:
    number = _single_issue_line(body, "Publicação")[0]
    _assert_legislagd_issues(api, [number])
    return number


def _assert_same_publication_reached_integration(
    api: GitHubAPI, publication: int, integration_head_sha: str
) -> None:
    query = urllib.parse.urlencode(
        {
            "state": "closed",
            "base": "integration",
            "head": "sertaodigitalorg:community",
            "per_page": 100,
        }
    )
    pulls = api.get(f"/repos/{OFFICIAL_REPOSITORY}/pulls?{query}")
    for candidate in pulls:
        if not candidate.get("merged_at") or not candidate.get("merge_commit_sha"):
            continue
        try:
            candidate_publication = _single_issue_line(
                candidate.get("body") or "", "Publicação"
            )[0]
        except ValidationError:
            continue
        if candidate_publication != publication:
            continue
        merge_sha = candidate["merge_commit_sha"]
        comparison = api.get(
            f"/repos/{OFFICIAL_REPOSITORY}/compare/{merge_sha}...{integration_head_sha}"
        )
        if comparison.get("status") in {"identical", "ahead"}:
            return
    raise ValidationError(
        "The same publication issue must identify a merged community → integration PR "
        "whose merge is present in the current integration head."
    )


def validate_flow(event: dict[str, Any], api: GitHubAPI) -> str:
    pr = _pull_request(event)
    base_repo = ((pr.get("base") or {}).get("repo") or {}).get("full_name")
    base_branch = (pr.get("base") or {}).get("ref")
    head_repo = ((pr.get("head") or {}).get("repo") or {}).get("full_name")
    head_branch = (pr.get("head") or {}).get("ref") or ""
    body = pr.get("body") or ""

    if base_repo != OFFICIAL_REPOSITORY:
        raise ValidationError(f"Unsupported base repository: {base_repo!r}.")

    if base_branch == "community":
        issues = _single_issue_line(body, "Issues")
        _assert_legislagd_issues(api, issues)
        return f"Valid community contribution from {head_repo}:{head_branch}."

    if base_branch == "integration":
        _assert_official_source(pr, "community")
        publication = _publication_issue(body, api)
        return f"Valid beta promotion using publication issue #{publication}."

    if base_branch == "main":
        _assert_official_source(pr, "integration")
        publication = _publication_issue(body, api)
        integration_head_sha = (pr.get("head") or {}).get("sha") or ""
        _assert_same_publication_reached_integration(api, publication, integration_head_sha)
        return f"Valid stable promotion using publication issue #{publication}."

    if base_branch == "dev":
        if head_repo != OFFICIAL_REPOSITORY or not head_branch.startswith(WORK_BRANCH_PREFIXES):
            raise ValidationError("Legacy PRs to dev must use an official work branch.")
        return "Valid legacy work branch -> dev flow."

    if base_branch == "hml":
        if head_repo != OFFICIAL_REPOSITORY or head_branch != "dev":
            raise ValidationError("Legacy PRs to hml must originate from official dev.")
        return "Valid legacy dev -> hml flow."

    raise ValidationError(f"Unsupported destination branch: {base_branch!r}.")


def validate_membership(event: dict[str, Any], api: GitHubAPI, team_slug: str) -> str:
    pr = _pull_request(event)
    base_branch = (pr.get("base") or {}).get("ref")
    if base_branch not in {"integration", "main"}:
        return "Guardian membership is not required for this destination."
    username = (pr.get("user") or {}).get("login")
    if not username:
        raise ValidationError("The PR author could not be identified.")
    membership = api.get(f"/orgs/{TEAM_ORG}/teams/{team_slug}/memberships/{username}")
    if membership.get("state") != "active":
        raise ValidationError(f"@{username} is not an active LegislaGD Guardian.")
    return f"@{username} is an active member of {TEAM_ORG}/{team_slug}."


def _load_event() -> dict[str, Any]:
    event_path = os.environ.get("GITHUB_EVENT_PATH")
    if not event_path:
        raise ValidationError("GITHUB_EVENT_PATH is not set.")
    return json.loads(Path(event_path).read_text(encoding="utf-8"))


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else "flow"
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        print("::error::GITHUB_TOKEN is not configured.", file=sys.stderr)
        return 2
    api = GitHubAPI(token, os.environ.get("GITHUB_API_URL", "https://api.github.com"))
    try:
        event = _load_event()
        if mode == "flow":
            message = validate_flow(event, api)
        elif mode == "membership":
            message = validate_membership(
                event, api, os.environ.get("LEGISLAGD_GUARDIANS_TEAM", DEFAULT_TEAM_SLUG)
            )
        else:
            raise ValidationError(f"Unknown validation mode: {mode!r}.")
    except (ValidationError, json.JSONDecodeError, OSError) as error:
        print(f"::error::{error}", file=sys.stderr)
        return 1
    print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
