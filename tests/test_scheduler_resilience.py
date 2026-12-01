from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def _text(name: str) -> str:
    return (WORKFLOWS / name).read_text(encoding="utf-8")


def test_market_workflows_have_no_automatic_wake() -> None:
    for name in ("intraday_engine.yml", "strategy_live.yml", "eod.yml", "monitoring.yml"):
        header = _text(name).split("permissions:", 1)[0]
        assert "  workflow_dispatch:" in header
        for trigger in ("schedule", "workflow_run", "push", "pull_request"):
            assert f"  {trigger}:" not in header


def test_scheduler_watchdog_only_dispatches_missing_guarded_workflows() -> None:
    workflow = _text("scheduler_watchdog.yml")

    assert "actions: write" in workflow
    assert "has_recent_or_active_run" in workflow
    assert "dispatch_if_stale intraday_engine.yml 1200 intraday" in workflow
    assert 'if [ "$INTRADAY_WINDOW" = "true" ]' in workflow
    assert 'if [ "$MARKET_LIVE" = "true" ]' in workflow
    assert 'if [ "$EOD_WINDOW" = "true" ]' in workflow
    assert "dispatch_if_stale intraday_engine.yml 2100 intraday" not in workflow
    assert "dispatch_if_stale eod.yml 2100 eod" in workflow
    assert "dispatch_if_stale monitoring.yml 3900 monitoring" in workflow
    assert "dispatch_if_stale strategy_live.yml 2100 strategy_live" in workflow
    assert "gh workflow run" in workflow
    assert "unconditional main-push execution: disabled" in workflow


def test_watchdog_retries_transient_api_failures_with_recovery_mesh() -> None:
    workflow = _text("scheduler_watchdog.yml")

    assert "  workflow_run:" not in workflow.split("permissions:", 1)[0]
    assert "list_runs_with_retry" in workflow
    assert "dispatch_with_retry" in workflow
    assert "for attempt in 1 2 3" in workflow
    assert "inspection_failed" in workflow
    assert "dispatch_failed" in workflow
    assert "if: always()" in workflow


def test_strategy_live_has_no_embedded_cross_wake() -> None:
    workflow = _text("strategy_live.yml")

    assert "watchdog_cross_wake:" not in workflow
    assert "gh workflow run scheduler_watchdog.yml" not in workflow


def test_intraday_watchdog_budget_is_shorter_than_logical_heartbeat_cadence() -> None:
    workflow = _text("scheduler_watchdog.yml")

    # Retain the legacy guard budgets for a future reviewed reactivation.
    assert "dispatch_if_stale intraday_engine.yml 1200 intraday" in workflow
    assert "dispatch_if_stale strategy_live.yml 2100 strategy_live" in workflow


def test_watchdog_counts_only_recent_active_or_successful_runs() -> None:
    workflow = _text("scheduler_watchdog.yml")

    assert "--json createdAt,status,conclusion,event,databaseId,headSha" in workflow
    assert 'active_cutoff=$((cutoff - 1800))' in workflow
    assert '--argjson active_cutoff "$active_cutoff"' in workflow
    assert '.conclusion == "success"' in workflow
    assert '.status != "completed"' in workflow
    assert '>= $active_cutoff' in workflow
    assert '>= $cutoff' in workflow


def test_split_crons_never_contain_literal_newline_escape() -> None:
    for name in (
        "intraday_engine.yml",
        "eod.yml",
        "monitoring.yml",
        "scheduler_watchdog.yml",
        "strategy_live.yml",
    ):
        assert "\\n    - cron:" not in _text(name)


def test_watchdog_circuit_breaks_known_deterministic_eod_failures_without_self_wake() -> None:
    workflow = _text("scheduler_watchdog.yml")

    assert "deterministic_failure_circuit_open" in workflow
    assert '.headSha == $sha' in workflow
    assert 'gh run view "$run_id" --repo "$repo" --log-failed' in workflow
    assert "utils.recovery_failure_policy classify" in workflow
    assert "dispatch_if_stale eod.yml 2100 eod true" in workflow
    assert "blocked_deterministic_" in workflow
    assert "failing open to normal recovery" in workflow


def test_watchdog_requires_eod_guard_to_still_be_due_before_dispatch() -> None:
    workflow = _text("scheduler_watchdog.yml")

    assert "from utils.workflow_guards import should_run" in workflow
    assert '"eod_due": str(eod_guard.get("run") == "true").lower()' in workflow
    assert 'EOD_DUE: ${{ steps.market.outputs.eod_due }}' in workflow
    assert 'if [ "$EOD_WINDOW" = "true" ] && [ "$EOD_DUE" = "true" ]' in workflow
    assert 'echo "eod=${EOD_REASON:-not_due}"' in workflow
    assert "bash scripts/checkpoint_state.sh restore" in workflow


def test_watchdog_uses_new_york_market_calendar_not_raw_utc_hour() -> None:
    workflow = _text("scheduler_watchdog.yml")

    assert "Resolve NYSE recovery windows" in workflow
    assert "from utils.market_session import ET, get_session_info" in workflow
    assert "market_live = info.market_open <= now < info.market_close" in workflow
    assert "info.market_close + timedelta(minutes=20)" in workflow
    assert 'utc_hour="$(date -u +%H)"' not in workflow


def test_intraday_engine_preserves_nominal_heartbeat_grid() -> None:
    workflow = _text("intraday_engine.yml")

    assert "--decision-only" in workflow
    assert "needs.gate.outputs.kind == 'intraday'" in workflow
    assert '--marker-kind "${{ needs.gate.outputs.kind }}"' in workflow
