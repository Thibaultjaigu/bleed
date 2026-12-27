#!/usr/bin/env python3
"""Writes invented transcripts to demo/logs, to try bleed or take screenshots without real data."""
import json, pathlib, random

random.seed(7)
OUT = pathlib.Path(__file__).parent / "logs"
MODEL = "claude-opus-5-6"
FILES = ["src/checkout/cart.ts", "src/checkout/payment.ts", "src/api/orders.ts", "src/db/schema.sql", "src/ui/Button.tsx",
         "package-lock.json", "src/generated/client.ts", "README.md", "tests/checkout.spec.ts", "src/lib/money.ts"]
SIZE = {"package-lock.json": 95000, "src/generated/client.ts": 70000, "src/db/schema.sql": 30000}
CMDS = [("npm test", 22000), ("git diff", 9000), ("git status", 900), ("npm run build", 14000), ("ls -la", 1500), ("docker logs api", 40000), ("cat server.log", 30000)]


def session(name, project, turns, day, sub=False):
    rows, ctx, n = [], 0, 0
    cwd = f"/home/demo/{project}"
    base = 9000 if sub else 31000
    def row(**k):
        rows.append({"timestamp": f"2026-12-{day:02d}T10:00:00Z", "cwd": cwd, **k})
    row(type="user", message={"role": "user", "content": "Fix the failing checkout test. " * 8})
    if not sub:
        row(type="ai-title", aiTitle=name)
    pending, cached = 90 + base, 0
    for t in range(turns):
        kind = random.random()
        if kind < .42:
            f = random.choice(FILES); size = SIZE.get(f, random.randint(3000, 16000))
            tool, inp = "Read", {"file_path": f"{cwd}/{f}"}
        elif kind < .8:
            c, size = random.choice(CMDS); tool, inp = "Bash", {"command": c}
        elif kind < .88:
            size, tool, inp = 2500, "Grep", {"pattern": "total"}
        elif kind < .94:
            size, tool, inp = 26000, "mcp__browser__snapshot", {}
        else:
            size, tool, inp = 300, "Edit", {"file_path": f"{cwd}/{FILES[0]}", "old_string": "a" * 400, "new_string": "b" * 500}
        out = random.randint(150, 1400)
        cold = t and random.random() < .025
        write = pending + (cached if cold else 0)
        usage = {"input_tokens": 3, "cache_read_input_tokens": 0 if cold else cached, "cache_creation_input_tokens": write, "output_tokens": out}
        cached += pending
        n += 1
        row(type="assistant", isSidechain=sub, message={"id": f"msg_{name}_{n}", "role": "assistant", "model": MODEL, "usage": usage, "content": [
            {"type": "thinking", "thinking": "", "signature": "s" * out},
            {"type": "tool_use", "id": f"t{n}", "name": tool, "input": inp}]})
        row(type="user", message={"role": "user", "content": [{"type": "tool_result", "tool_use_id": f"t{n}", "content": "x" * size}]})
        pending = int(size / 3.5) + out
    d = OUT / project / ("s/subagents" if sub else "")
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name.replace(' ', '-')}.jsonl").write_text("\n".join(map(json.dumps, rows)) + "\n")


for i, (name, project, turns, day) in enumerate([
        ("Fix the flaky checkout test", "shop", 160, 3), ("Migrate orders to Postgres", "shop", 220, 5), ("Add Apple Pay", "shop", 90, 6),
        ("Landing page redesign", "website", 120, 8), ("Speed up the image pipeline", "website", 70, 9), ("On-call bot", "infra", 140, 11), ("Upgrade Kubernetes", "infra", 60, 14)]):
    session(name, project, turns, day)
    session(f"helper {i}", project, 25, day, sub=True)
