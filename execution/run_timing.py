#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Where an implementer session's wall time went: model time against tool time, and the slowest commands.

Reads the Claude Code transcript of a run's implementer (implement and fix rounds share one session)
and pairs every tool call with its result.

usage: run_timing.py RUN [--top N] [--min SECONDS]
  RUN   a run name such as aiventure3d-32-20261128-1900
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

STATE = Path.home() / ".local/share/vampire"


def transcript(run: str) -> Path:
    out = STATE / "runs" / run / "logs" / "implement.out.json"
    data = json.loads(out.read_text())
    if isinstance(data, list):
        data = data[-1]
    session = data["session_id"]
    hits = list((Path.home() / ".claude/projects").glob(f"*/{session}.jsonl"))
    if not hits:
        sys.exit(f"no transcript for session {session}")
    return hits[0]


def label(name: str, inp: dict) -> str:
    """Group key: the tool, and for Bash the command with paths and numbers removed."""
    if name != "Bash":
        return name
    cmd = inp.get("command", "")
    cmd = re.sub(r"^(cd \S+ *(&&|;) *)+", "", cmd.strip())
    cmd = re.sub(r"^(\w+=\S+ +)+", "", cmd)
    words = cmd.split()
    key = " ".join(words[:3])
    key = re.sub(r"/\S*/", "", key)
    return "Bash: " + key[:48]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("--top", type=int, default=15, help="groups to list (default 15)")
    ap.add_argument("--min", type=float, default=120, help="list single calls at least this long, seconds (default 120)")
    a = ap.parse_args()

    started: dict[str, tuple[datetime, str, dict]] = {}
    groups: dict[str, list[float]] = defaultdict(list)
    calls: list[tuple[float, datetime, str]] = []
    first = last = None
    for line in transcript(a.run).read_text().splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        ts = e.get("timestamp")
        content = (e.get("message") or {}).get("content")
        if not ts or not isinstance(content, list):
            continue
        t = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        first = first or t
        last = t
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use":
                started[part["id"]] = (t, part["name"], part.get("input") or {})
            elif part.get("type") == "tool_result" and part.get("tool_use_id") in started:
                t0, name, inp = started.pop(part["tool_use_id"])
                secs = (t - t0).total_seconds()
                groups[label(name, inp)].append(secs)
                if secs >= a.min:
                    calls.append((secs, t0, (inp.get("command") or name).replace("\n", " ")[:110]))

    wall = (last - first).total_seconds()
    tool = sum(sum(v) for v in groups.values())
    print(f"{a.run}: session {wall / 60:.0f} min, in tools {tool / 60:.0f} min ({100 * tool / wall:.0f}%), "
          f"{sum(len(v) for v in groups.values())} tool calls")
    print("\nminutes  calls  group")
    for key, v in sorted(groups.items(), key=lambda kv: -sum(kv[1]))[: a.top]:
        print(f"{sum(v) / 60:7.1f}  {len(v):5d}  {key}")
    print(f"\nsingle calls of {a.min:.0f} s or more")
    for secs, t0, cmd in sorted(calls, key=lambda c: c[1]):
        print(f"{t0.astimezone():%H:%M}  {secs / 60:5.1f} min  {cmd}")


if __name__ == "__main__":
    main()
