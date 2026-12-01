from pathlib import Path

import yaml


WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"
CONFIRMATION_GATED = (
    "historical_eod_backfill.yml",
    "runtime_checkpoint_repair.yml",
    "scheduler_watchdog.yml",
    "pages_source_guard.yml",
)


def _workflow(path: Path) -> dict:
    # BaseLoader preserves GitHub's literal "on" key (YAML 1.1 otherwise
    # interprets it as a boolean).
    return yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


def test_research_only_mode_has_no_automatic_runtime_or_research_fanout() -> None:
    for path in sorted(WORKFLOWS.glob("*.y*ml")):
        workflow = _workflow(path)
        triggers = set(workflow["on"])
        if path.name == "ci.yml":
            assert triggers == {"push", "pull_request", "workflow_dispatch"}
        else:
            assert triggers == {"workflow_dispatch"}, (path.name, triggers)


def test_legacy_recovery_dispatchers_require_explicit_confirmation() -> None:
    for name in CONFIRMATION_GATED:
        workflow = _workflow(WORKFLOWS / name)
        confirmation = workflow["on"]["workflow_dispatch"]["inputs"]["confirm_legacy_run"]
        assert confirmation["required"] == "true"
        assert confirmation["type"] == "string"
        for job in workflow["jobs"].values():
            assert "inputs.confirm_legacy_run == 'RESUME_LEGACY'" in job["if"]
