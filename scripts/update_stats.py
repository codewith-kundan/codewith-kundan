#!/usr/bin/env python3
"""
Fetch live GitHub stats (repos, commits, followers, LOC) and
update assets/stats-3d.svg in place (zero external dependencies).
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("USER_NAME", "codewith-kundan")
TOKEN = os.environ.get("ACCESS_TOKEN") or os.environ.get("GITHUB_TOKEN", "")


def api_get(url: str) -> tuple[dict, object]:
    headers = {
        "User-Agent": f"{USERNAME}-3d-profile-updater",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        hdrs = {k.lower(): v for k, v in resp.headers.items()}
        body = resp.read().decode("utf-8")
        return hdrs, json.loads(body) if body.strip() else None


def fetch_stats() -> dict:
    _, user = api_get(f"https://api.github.com/users/{USERNAME}")
    _, repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    repos = repos or []

    total_commits = 0
    total_add = 0
    total_del = 0

    for r in repos:
        name = r["name"]
        if r.get("size", 0) == 0:
            continue

        try:
            hdrs, data = api_get(f"https://api.github.com/repos/{USERNAME}/{name}/commits?per_page=1")
            link = hdrs.get("link", "")
            m = re.search(r'[?&]page=(\d+)>;\s*rel="last"', link)
            if m:
                total_commits += int(m.group(1))
            elif isinstance(data, list):
                total_commits += len(data)
        except Exception:
            pass

        for _ in range(2):
            try:
                _, stats = api_get(f"https://api.github.com/repos/{USERNAME}/{name}/stats/code_frequency")
                if isinstance(stats, list) and stats:
                    for week in stats:
                        if isinstance(week, list) and len(week) == 3:
                            total_add += max(0, int(week[1]))
                            total_del += abs(int(week[2]))
                    break
                time.sleep(2)
            except Exception:
                break

    return {
        "repos": int(user.get("public_repos", len(repos))),
        "commits": total_commits,
        "followers": int(user.get("followers", 0)),
        "loc_add": total_add,
        "loc_del": total_del,
        "loc_net": total_add - total_del,
    }


def replace_id(svg: str, element_id: str, new_text: str) -> str:
    pattern = rf'(<(?:text|tspan)[^>]*\bid="{re.escape(element_id)}"[^>]*>)[^<]*(</(?:text|tspan)>)'
    return re.sub(pattern, rf"\g<1>{new_text}\g<2>", svg, count=1)


def main() -> None:
    stats = fetch_stats()
    print("Live stats:", json.dumps(stats))
    svg_path = Path("assets/stats-3d.svg")
    if not svg_path.exists():
        return
    svg = svg_path.read_text(encoding="utf-8")
    updates = {
        "repo_data": str(stats["repos"]),
        "follower_data": str(stats["followers"]),
    }
    if stats["commits"] > 0:
        updates["commit_data"] = f'{stats["commits"]:,}'
    if stats["loc_add"] > 0:
        updates["loc_data"] = f'{stats["loc_net"]:,}'
        updates["loc_add"] = f'+{stats["loc_add"]:,}'
        updates["loc_del"] = f'-{stats["loc_del"]:,}'
    for elem_id, val in updates.items():
        svg = replace_id(svg, elem_id, val)
    svg_path.write_text(svg, encoding="utf-8")
    print(f"Updated {svg_path}")


if __name__ == "__main__":
    main()
