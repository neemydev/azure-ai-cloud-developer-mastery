#!/usr/bin/env python3
"""Hook: Claude may LOOK at Azure, but only the user may CHANGE it.

Why: real Azure resources cost money, and deleting them can lose data.
So the user types every command that creates, changes, deploys or deletes
something in Azure. Claude writes the command and explains it. The user runs it.

Allowed for Claude (read-only):
  az account show, az group list, az resource list, az monitor ... query, az version
Blocked for Claude (the user runs these):
  az group create, az group delete, az acr build, az containerapp up,
  azd up, func azure functionapp publish, ...

How it decides: the command is split into parts at  &&  ||  ;  |
For each part that starts with `az` or `azd`, it reads the words before the
first --flag. If one of them is a "change" word (create, delete, up, ...),
the command is blocked. For `func`, the word `publish` is blocked.

Exit code 2 = block the action. The text on stderr is shown to Claude.
"""
import json
import re
import shlex
import sys

# Words that make an az / azd command change something in Azure.
CHANGE_WORDS = {
    "create", "delete", "update", "set", "add", "remove", "purge", "recover",
    "up", "down", "deploy", "provision", "publish", "build", "run", "import",
    "start", "stop", "restart", "scale", "rotate", "swap", "upgrade", "assign",
    "attach", "detach", "invoke", "restore", "backup", "regenerate", "renew",
}

SPLIT_PARTS = re.compile(r"&&|\|\||;|\|")


def block(reason: str) -> None:
    print(reason, file=sys.stderr)
    sys.exit(2)


def words_before_flags(part: str) -> list[str]:
    try:
        words = shlex.split(part)
    except ValueError:
        words = part.split()
    result = []
    for word in words:
        if word.startswith("-"):
            break
        result.append(word.lower())
    return result


def changes_azure(part: str) -> bool:
    words = words_before_flags(part)
    if not words:
        return False
    tool = words[0].split("/")[-1].removesuffix(".cmd").removesuffix(".exe")
    if tool in ("az", "azd"):
        return any(word in CHANGE_WORDS for word in words[1:])
    if tool == "func":
        return "publish" in words[1:]
    return False


def main() -> None:
    data = json.load(sys.stdin)
    if data.get("tool_name") not in ("Bash", "PowerShell"):
        sys.exit(0)

    command = (data.get("tool_input") or {}).get("command", "")
    for part in SPLIT_PARTS.split(command):
        if changes_azure(part.strip()):
            block(
                "Blocked by project hook (azure_cost_guard): this command changes real Azure resources, "
                "which can cost money or delete data. Show the command to the user, explain what it does "
                "and what it costs, and let the user run it."
            )

    sys.exit(0)


if __name__ == "__main__":
    main()
