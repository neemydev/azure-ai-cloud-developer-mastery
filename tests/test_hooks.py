"""Tests for the three project hooks in .claude/hooks/.

Each test sends the hook the same JSON that Claude Code sends,
then checks the exit code: 0 = allowed, 2 = blocked.
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOKS = Path(__file__).resolve().parent.parent / ".claude" / "hooks"


def run_hook(name, tool_name, tool_input, project_dir=None):
    env = {"CLAUDE_PROJECT_DIR": str(project_dir)} if project_dir else {}
    payload = {"tool_name": tool_name, "tool_input": tool_input, "cwd": str(project_dir or ".")}
    result = subprocess.run(
        [sys.executable, str(HOOKS / name)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=env,
    )
    return result.returncode, result.stderr


# ---------- protect_env.py ----------

@pytest.mark.parametrize("tool,tool_input", [
    ("Read", {"file_path": "/proj/.env"}),
    ("Read", {"file_path": "/proj/.env.local"}),
    ("Edit", {"file_path": "/proj/.env", "old_string": "a", "new_string": "b"}),
    ("Write", {"file_path": "/proj/projects/shop_agent/.env", "content": "KEY=1"}),
    ("Grep", {"pattern": "KEY", "path": "/proj/.env"}),
    ("Bash", {"command": "cat .env"}),
    ("Bash", {"command": "source .env && echo $OPENAI_API_KEY"}),
    ("Bash", {"command": "grep KEY /proj/.env.local | head"}),
    ("Bash", {"command": "git add .env"}),
])
def test_protect_env_blocks_secret_files(tool, tool_input):
    code, err = run_hook("protect_env.py", tool, tool_input)
    assert code == 2
    assert "protect_env" in err


@pytest.mark.parametrize("tool,tool_input", [
    ("Read", {"file_path": "/proj/.env.example"}),
    ("Read", {"file_path": "/proj/.venv/bin/activate"}),
    ("Read", {"file_path": "/proj/CLAUDE.md"}),
    ("Write", {"file_path": "/proj/.gitignore", "content": ".env\n"}),
    ("Bash", {"command": "cp .env.example .env.example.bak"}),
    ("Bash", {"command": "uv run pytest"}),
    ("Bash", {"command": "ls .venv"}),
])
def test_protect_env_allows_normal_files(tool, tool_input):
    code, _ = run_hook("protect_env.py", tool, tool_input)
    assert code == 0


# ---------- spec_gate.py ----------
# Rule: code in projects/<project>/ needs an OPEN plan in specs/<project>/<NNN-feature>/plan.md
# "Open" means status Approved or Built. Tested = finished, so new work needs a new plan.

def make_plan(project, rel_folder, status):
    spec_dir = project / "specs" / rel_folder
    spec_dir.mkdir(parents=True)
    (spec_dir / "plan.md").write_text(f"# Plan\n\n**Status:** {status}\n")


def write_call(project, rel_path):
    return {"file_path": str(project / rel_path), "content": "print('hi')"}


CODE = "projects/shop_agent/agent.py"


def test_gate_blocks_when_no_specs_for_project(tmp_path):
    code, err = run_hook("spec_gate.py", "Write", write_call(tmp_path, CODE), tmp_path)
    assert code == 2
    assert "no specs" in err


def test_gate_blocks_when_no_plan_yet(tmp_path):
    (tmp_path / "specs" / "shop_agent" / "001-fake-tools").mkdir(parents=True)
    code, err = run_hook("spec_gate.py", "Write", write_call(tmp_path, CODE), tmp_path)
    assert code == 2
    assert "no open plan" in err


@pytest.mark.parametrize("status", ["Draft", "Tested"])
def test_gate_blocks_when_no_open_plan(tmp_path, status):
    make_plan(tmp_path, "shop_agent/001-fake-tools", status)
    code, err = run_hook("spec_gate.py", "Edit", write_call(tmp_path, CODE), tmp_path)
    assert code == 2
    assert "no open plan" in err


@pytest.mark.parametrize("status", ["Approved", "Built"])
def test_gate_allows_open_plan(tmp_path, status):
    make_plan(tmp_path, "shop_agent/001-fake-tools", status)
    code, _ = run_hook("spec_gate.py", "Write", write_call(tmp_path, CODE), tmp_path)
    assert code == 0


def test_gate_allows_when_any_plan_is_open(tmp_path):
    make_plan(tmp_path, "shop_agent/001-fake-tools", "Tested")
    make_plan(tmp_path, "shop_agent/005-pgvector-search", "Approved")
    code, _ = run_hook("spec_gate.py", "Write", write_call(tmp_path, "projects/shop_agent/tools.py"), tmp_path)
    assert code == 0


def test_gate_ignores_files_outside_projects(tmp_path):
    for rel in ["specs/shop_agent/001-fake-tools/plan.md", "progress/log.md", "projects/README.md",
                "Dockerfile", "docker-compose.yml", "CLAUDE.md"]:
        code, _ = run_hook("spec_gate.py", "Write", write_call(tmp_path, rel), tmp_path)
        assert code == 0, rel


def test_gate_matches_the_right_project(tmp_path):
    make_plan(tmp_path, "shop_agent/001-fake-tools", "Approved")
    code, _ = run_hook("spec_gate.py", "Write", write_call(tmp_path, "projects/store_web/app.py"), tmp_path)
    assert code == 2


# ---------- azure_cost_guard.py ----------
# Rule: Claude may run read-only Azure commands. Commands that create, change,
# deploy or delete Azure resources are blocked: the user runs those.

@pytest.mark.parametrize("command", [
    "az group create --name rg-pine-peak --location swedencentral",
    "az group delete --name rg-pine-peak --yes",
    "az acr build --registry pinepeak --image shop-agent:v1 .",
    "az containerapp up --name shop-agent --source .",
    "az keyvault secret set --vault-name kv-pinepeak --name db-password --value x",
    "az cosmosdb sql container create -a acc -d shop -n products -p /category",
    "azd up",
    "func azure functionapp publish pine-peak-func",
    "az account show && az group create -n rg -l westeurope",
    "cd infra; az deployment group create -g rg -f main.bicep",
])
def test_cost_guard_blocks_changes(command):
    code, err = run_hook("azure_cost_guard.py", "Bash", {"command": command})
    assert code == 2
    assert "azure_cost_guard" in err


@pytest.mark.parametrize("command", [
    "az account show",
    "az group list --output table",
    "az resource list -g rg-pine-peak",
    "az version",
    "az monitor log-analytics query -w abc --analytics-query 'AppRequests | take 5'",
    "func start",
    "docker compose up -d",
    "uv run pytest",
    "echo 'we will run az group create later'",
])
def test_cost_guard_allows_read_only_and_local(command):
    code, _ = run_hook("azure_cost_guard.py", "Bash", {"command": command})
    assert code == 0


def test_cost_guard_also_checks_powershell():
    code, _ = run_hook("azure_cost_guard.py", "PowerShell", {"command": "az group create -n rg -l westeurope"})
    assert code == 2
