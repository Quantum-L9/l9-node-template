"""Unit tests for GitHub Actions workflow version bumps (actions/checkout v7).

Since CICV-D2 every action is pinned by full commit SHA (Core's org sha-pins
check), with the released version as the trailing comment
(``actions/checkout@<40-hex sha> # v7.0.1``). The v7-not-v4 obligation is
asserted on that pin: the reference is a SHA and its comment names major 7.

Covers the PR that bumped actions/checkout from v4 to v7 in:
  - .github/workflows/ci.yml
  - .github/workflows/dependency-review.yml
  - .github/workflows/gitleaks.yml
  - .github/workflows/pr-pipeline.yml
"""

from __future__ import annotations

import pathlib
import re

import pytest
import yaml

WORKFLOWS_DIR = pathlib.Path(__file__).resolve().parents[1] / ".github" / "workflows"

CI_YML = WORKFLOWS_DIR / "ci.yml"
DEPENDENCY_REVIEW_YML = WORKFLOWS_DIR / "dependency-review.yml"
GITLEAKS_YML = WORKFLOWS_DIR / "gitleaks.yml"
PR_PIPELINE_YML = WORKFLOWS_DIR / "pr-pipeline.yml"

CHECKOUT_V4 = "actions/checkout@v4"
CHECKOUT_PIN = re.compile(r"actions/checkout@[0-9a-f]{40}")
CHECKOUT_V7_LINE = re.compile(r"uses: actions/checkout@[0-9a-f]{40} # v7(\.\d+)*\s*$")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _load_yaml(path: pathlib.Path) -> dict:
    """Parse a workflow YAML file and return its contents as a dict."""
    return yaml.safe_load(path.read_text())  # type: ignore[return-value]


def _all_step_uses(workflow: dict) -> list[str]:
    """Collect every `uses:` value from all steps across all jobs."""
    uses_values: list[str] = []
    for job in workflow.get("jobs", {}).values():
        for step in job.get("steps", []):
            if "uses" in step:
                uses_values.append(step["uses"])
    return uses_values


def _checkout_uses_values(workflow: dict) -> list[str]:
    """Return only the checkout `uses:` values from all steps."""
    return [u for u in _all_step_uses(workflow) if u.startswith("actions/checkout")]


def _is_checkout_v7(uses: str) -> bool:
    """A checkout reference is a full commit SHA pin (the YAML value)."""
    return CHECKOUT_PIN.fullmatch(uses) is not None


def _assert_checkout_lines_v7(path: pathlib.Path) -> None:
    """Every checkout line in the file is SHA-pinned with a v7 version comment."""
    lines = [line for line in path.read_text().splitlines() if "actions/checkout@" in line]
    assert lines, f"No checkout reference in {path.name}"
    stale = [line.strip() for line in lines if not CHECKOUT_V7_LINE.search(line)]
    assert not stale, f"checkout not pinned to a v7 commit in {path.name}: {stale}"


# ---------------------------------------------------------------------------
# YAML validity
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_ci_yml_is_valid_yaml() -> None:
    """ci.yml parses without error."""
    data = _load_yaml(CI_YML)
    assert isinstance(data, dict)


@pytest.mark.unit
def test_dependency_review_yml_is_valid_yaml() -> None:
    """dependency-review.yml parses without error."""
    data = _load_yaml(DEPENDENCY_REVIEW_YML)
    assert isinstance(data, dict)


@pytest.mark.unit
def test_gitleaks_yml_is_valid_yaml() -> None:
    """gitleaks.yml parses without error."""
    data = _load_yaml(GITLEAKS_YML)
    assert isinstance(data, dict)


@pytest.mark.unit
def test_pr_pipeline_yml_is_valid_yaml() -> None:
    """pr-pipeline.yml parses without error."""
    data = _load_yaml(PR_PIPELINE_YML)
    assert isinstance(data, dict)


# ---------------------------------------------------------------------------
# actions/checkout version is v7 (the changed line)
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_ci_yml_uses_checkout_v7() -> None:
    """ci.yml checkout step uses actions/checkout@v7."""
    workflow = _load_yaml(CI_YML)
    checkout_uses = _checkout_uses_values(workflow)
    assert checkout_uses, "No checkout step found in ci.yml"
    _assert_checkout_lines_v7(CI_YML)
    assert all(_is_checkout_v7(u) for u in checkout_uses), (
        f"Expected every checkout step pinned to a v7 commit, got {checkout_uses}"
    )


@pytest.mark.unit
def test_dependency_review_yml_uses_checkout_v7() -> None:
    """dependency-review.yml checkout step uses actions/checkout@v7."""
    workflow = _load_yaml(DEPENDENCY_REVIEW_YML)
    checkout_uses = _checkout_uses_values(workflow)
    assert checkout_uses, "No checkout step found in dependency-review.yml"
    _assert_checkout_lines_v7(DEPENDENCY_REVIEW_YML)
    assert all(_is_checkout_v7(u) for u in checkout_uses), (
        f"Expected every checkout step pinned to a v7 commit, got {checkout_uses}"
    )


@pytest.mark.unit
def test_gitleaks_yml_uses_checkout_v7() -> None:
    """gitleaks.yml checkout step uses actions/checkout@v7."""
    workflow = _load_yaml(GITLEAKS_YML)
    checkout_uses = _checkout_uses_values(workflow)
    assert checkout_uses, "No checkout step found in gitleaks.yml"
    _assert_checkout_lines_v7(GITLEAKS_YML)
    assert all(_is_checkout_v7(u) for u in checkout_uses), (
        f"Expected every checkout step pinned to a v7 commit, got {checkout_uses}"
    )


@pytest.mark.unit
def test_pr_pipeline_yml_uses_checkout_v7_in_all_jobs() -> None:
    """Every checkout step in pr-pipeline.yml is pinned to checkout v7 (3 jobs).

    The test job was removed (CICV-D2): pull-request tests run once, in Core's
    required "Analyze (central Core)" check, through the make-v2 contract.
    """
    workflow = _load_yaml(PR_PIPELINE_YML)
    checkout_uses = _checkout_uses_values(workflow)
    assert len(checkout_uses) == 3, (
        f"Expected 3 checkout steps in pr-pipeline.yml, found {len(checkout_uses)}"
    )
    _assert_checkout_lines_v7(PR_PIPELINE_YML)
    assert all(_is_checkout_v7(u) for u in checkout_uses), (
        f"Expected every checkout step pinned to a v7 commit, got {checkout_uses}"
    )


@pytest.mark.unit
def test_pr_pipeline_classify_job_uses_checkout_v7() -> None:
    """The classify job in pr-pipeline.yml uses actions/checkout@v7."""
    workflow = _load_yaml(PR_PIPELINE_YML)
    classify_steps = workflow["jobs"]["classify"]["steps"]
    checkout_steps = [s for s in classify_steps if s.get("uses", "").startswith("actions/checkout")]
    assert checkout_steps, "No checkout step in classify job"
    assert _is_checkout_v7(checkout_steps[0]["uses"])


@pytest.mark.unit
def test_pr_pipeline_lint_job_uses_checkout_v7() -> None:
    """The lint job in pr-pipeline.yml uses actions/checkout@v7."""
    workflow = _load_yaml(PR_PIPELINE_YML)
    lint_steps = workflow["jobs"]["lint"]["steps"]
    checkout_steps = [s for s in lint_steps if s.get("uses", "").startswith("actions/checkout")]
    assert checkout_steps, "No checkout step in lint job"
    assert _is_checkout_v7(checkout_steps[0]["uses"])


@pytest.mark.unit
def test_pr_pipeline_security_job_uses_checkout_v7() -> None:
    """The security job in pr-pipeline.yml uses actions/checkout@v7."""
    workflow = _load_yaml(PR_PIPELINE_YML)
    security_steps = workflow["jobs"]["security"]["steps"]
    checkout_steps = [s for s in security_steps if s.get("uses", "").startswith("actions/checkout")]
    assert checkout_steps, "No checkout step in security job"
    assert _is_checkout_v7(checkout_steps[0]["uses"])


# ---------------------------------------------------------------------------
# Regression: no stale v4 references remain
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_no_checkout_v4_in_ci_yml() -> None:
    """ci.yml must not reference the old actions/checkout@v4."""
    assert CHECKOUT_V4 not in CI_YML.read_text(), (
        "Found stale actions/checkout@v4 reference in ci.yml"
    )


@pytest.mark.unit
def test_no_checkout_v4_in_dependency_review_yml() -> None:
    """dependency-review.yml must not reference actions/checkout@v4."""
    assert CHECKOUT_V4 not in DEPENDENCY_REVIEW_YML.read_text(), (
        "Found stale actions/checkout@v4 reference in dependency-review.yml"
    )


@pytest.mark.unit
def test_no_checkout_v4_in_gitleaks_yml() -> None:
    """gitleaks.yml must not reference actions/checkout@v4."""
    assert CHECKOUT_V4 not in GITLEAKS_YML.read_text(), (
        "Found stale actions/checkout@v4 reference in gitleaks.yml"
    )


@pytest.mark.unit
def test_no_checkout_v4_in_pr_pipeline_yml() -> None:
    """pr-pipeline.yml must not reference actions/checkout@v4 anywhere."""
    assert CHECKOUT_V4 not in PR_PIPELINE_YML.read_text(), (
        "Found stale actions/checkout@v4 reference in pr-pipeline.yml"
    )


# ---------------------------------------------------------------------------
# Structural integrity of the changed workflows
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_gitleaks_checkout_has_fetch_depth_zero() -> None:
    """gitleaks.yml checkout step retains fetch-depth: 0 (full history for secret scanning)."""
    workflow = _load_yaml(GITLEAKS_YML)
    scan_steps = workflow["jobs"]["scan"]["steps"]
    checkout_step = next(
        (s for s in scan_steps if s.get("uses", "").startswith("actions/checkout")), None
    )
    assert checkout_step is not None, "No checkout step in gitleaks scan job"
    assert checkout_step.get("with", {}).get("fetch-depth") == 0


@pytest.mark.unit
def test_pr_pipeline_classify_checkout_has_fetch_depth_zero() -> None:
    """pr-pipeline.yml classify job checkout retains fetch-depth: 0."""
    workflow = _load_yaml(PR_PIPELINE_YML)
    classify_steps = workflow["jobs"]["classify"]["steps"]
    checkout_step = next(
        (s for s in classify_steps if s.get("uses", "").startswith("actions/checkout")), None
    )
    assert checkout_step is not None, "No checkout step in pr-pipeline classify job"
    assert checkout_step.get("with", {}).get("fetch-depth") == 0


@pytest.mark.unit
def test_ci_yml_has_required_jobs() -> None:
    """ci.yml still defines the expected ci job after the version bump."""
    workflow = _load_yaml(CI_YML)
    assert "ci" in workflow["jobs"]


@pytest.mark.unit
def test_pr_pipeline_yml_has_required_jobs() -> None:
    """pr-pipeline.yml still defines classify, lint, security, gate jobs.

    Its test job ran tests a second time and reported success over failures;
    tests now run in Core's required check (CICV-D2), so it must not return.
    """
    workflow = _load_yaml(PR_PIPELINE_YML)
    required_jobs = {"classify", "lint", "security", "gate"}
    assert required_jobs.issubset(workflow["jobs"].keys())
    assert "test" not in workflow["jobs"]


@pytest.mark.unit
def test_dependency_review_yml_has_required_jobs() -> None:
    """dependency-review.yml still defines the review job."""
    workflow = _load_yaml(DEPENDENCY_REVIEW_YML)
    assert "review" in workflow["jobs"]


@pytest.mark.unit
def test_gitleaks_yml_has_required_jobs() -> None:
    """gitleaks.yml still defines the scan job."""
    workflow = _load_yaml(GITLEAKS_YML)
    assert "scan" in workflow["jobs"]


# ---------------------------------------------------------------------------
# Boundary / negative: checkout version is exactly v7 (not a partial match)
# ---------------------------------------------------------------------------


@pytest.mark.unit
def test_checkout_version_is_exactly_v7_not_partial() -> None:
    """Ensure the pinned checkout is major 7 exactly, not v70 or v7x."""
    for path in (CI_YML, DEPENDENCY_REVIEW_YML, GITLEAKS_YML, PR_PIPELINE_YML):
        text = path.read_text()
        # Each checkout reference is a commit SHA followed by its version comment.
        matches = re.findall(r"actions/checkout@(\S+) # (\S+)", text)
        assert matches, f"No pinned checkout reference in {path.name}"
        for sha, version in matches:
            assert re.fullmatch(r"[0-9a-f]{40}", sha), (
                f"checkout in {path.name} is not pinned by commit SHA: '{sha}'"
            )
            assert re.fullmatch(r"v7(\.\d+)*", version), (
                f"Unexpected checkout version '{version}' in {path.name}; expected major 7"
            )
