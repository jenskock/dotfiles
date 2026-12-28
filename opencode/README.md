# OpenCode

Context7 (current library docs) for every OpenCode instance:

```sh
python3 opencode/setup-context7.py
opencode mcp list   # context7 should show as connected
```

The script only adds the `context7` entry to `~/.config/opencode/opencode.json` (with a backup)
and one usage rule to `~/.config/opencode/AGENTS.md`. Models and providers stay untouched,
so each machine keeps its own setup.

Optional API key (higher limits, from https://context7.com/dashboard): put
`export CONTEXT7_API_KEY=...` into your shell profile, never into this repo, then run the script.
If context7 is already configured, add the header to the config by hand:
`"headers": {"CONTEXT7_API_KEY": "{env:CONTEXT7_API_KEY}"}`.
