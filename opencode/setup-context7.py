#!/usr/bin/env python3
"""Add the Context7 MCP server to the global OpenCode config, keeping everything else.

Safe to run repeatedly. Optional: export CONTEXT7_API_KEY first for higher rate limits;
only the reference {env:CONTEXT7_API_KEY} is written, never the key itself.
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

URL = "https://mcp.context7.com/mcp"
RULE = ("Use the context7 MCP tools to look up current documentation before writing code "
        "against a library, framework, SDK or CLI.")

cfg_dir = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "opencode"
cfg_dir.mkdir(parents=True, exist_ok=True)
path = cfg_dir / "opencode.json"
if not path.exists() and (cfg_dir / "opencode.jsonc").exists():
    sys.exit(f"Found opencode.jsonc instead of opencode.json. Add context7 by hand: {URL}")

try:
    cfg = json.loads(path.read_text()) if path.exists() else {"$schema": "https://opencode.ai/config.json"}
except ValueError as e:
    sys.exit(f"{path} is not plain JSON ({e}); nothing changed.")

try:
    version = subprocess.run(["opencode", "--version"], capture_output=True, text=True, timeout=30).stdout
except (OSError, subprocess.TimeoutExpired):
    sys.exit("opencode not found in PATH; nothing changed.")
major = int(version.strip().split()[-1].lstrip("v").split(".")[0])

server = {"type": "remote", "url": URL}
if os.environ.get("CONTEXT7_API_KEY"):
    server["headers"] = {"CONTEXT7_API_KEY": "{env:CONTEXT7_API_KEY}"}

mcp = cfg.setdefault("mcp", {})
servers = mcp.setdefault("servers", {}) if major >= 2 else mcp
if "context7" in servers:
    print("context7 already configured, config left as is")
else:
    servers["context7"] = server
    if path.exists():
        backup = path.with_name(f"opencode.json.bak-{time.strftime('%Y%m%d-%H%M%S')}")
        shutil.copy2(path, backup)
        print(f"backup: {backup}")
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o600
    path.write_text(json.dumps(cfg, indent=2) + "\n")
    path.chmod(mode)
    print(f"context7 added to {path} (OpenCode v{major})")

rules = cfg_dir / "AGENTS.md"
text = rules.read_text() if rules.exists() else ""
if "context7" not in text:
    rules.write_text(text + ("\n" if text and not text.endswith("\n") else "") + RULE + "\n")
    print(f"usage rule added to {rules}")
