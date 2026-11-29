"""P6 Stage C task dispatcher contracts without installing packages or starting servers."""

from pathlib import Path

from scripts import tasks


def test_all_runs_locked_steps_and_stops_at_first_failure(monkeypatch):
    """The all task preserves setup → check → exp-quick → e2e ordering."""
    steps = []
    monkeypatch.setattr(tasks, "project_python", lambda: Path("test-python"))
    monkeypatch.setattr(tasks, "setup", lambda: steps.append("setup") or 0)
    monkeypatch.setattr(tasks, "check", lambda _python: steps.append("check") or 0)
    monkeypatch.setattr(tasks, "experiments", lambda command, _python: steps.append(command) or 0)
    monkeypatch.setattr(tasks, "run", lambda *args, python=None: steps.append(tuple(args)) or 0)
    assert tasks.dispatch("all") == 0
    assert steps == ["setup", "check", "exp-quick", ("-m", "pytest", "-m", "e2e", "-q")]

    steps.clear()
    monkeypatch.setattr(tasks, "check", lambda _python: steps.append("check") or 7)
    assert tasks.dispatch("all") == 7
    assert steps == ["setup", "check"]


def test_demo_sets_mode_and_clean_check_calls_isolated_script(monkeypatch):
    """Demo mode reaches the normal migrating server; clean-check uses its own script."""
    calls = []
    monkeypatch.setenv("DEMO_MODE", "false")
    monkeypatch.setattr(tasks, "project_python", lambda: Path("test-python"))
    monkeypatch.setattr(tasks, "serve", lambda python: calls.append(("serve", python)) or 0)
    monkeypatch.setattr(tasks, "run", lambda *args, python=None: calls.append((args, python)) or 0)
    assert tasks.dispatch("demo") == 0
    assert tasks.os.environ["DEMO_MODE"] == "true"
    assert calls[0] == ("serve", Path("test-python"))
    assert tasks.dispatch("clean-check") == 0
    assert calls[1] == (("scripts/check_clean_clone.py",), Path("test-python"))


def test_run_respects_container_bind_host(monkeypatch):
    """The container can bind to all interfaces while local run keeps its default."""
    commands = []
    monkeypatch.setenv("BUDGET_HOST", "0.0.0.0")
    monkeypatch.setattr(tasks, "run", lambda *args, python=None: commands.append(tuple(args)) or 0)
    assert tasks.serve(Path("test-python")) == 0
    assert commands[0] == ("-m", "alembic", "upgrade", "head")
    assert commands[1][commands[1].index("--host") + 1] == "0.0.0.0"
