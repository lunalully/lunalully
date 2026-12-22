#!/usr/bin/env python3
"""Fetch real GitHub telemetry for lunalully and write data/telemetry.json.

Nothing here is invented: every number comes from the GitHub GraphQL API
(public, non-fork repositories owned by the user + last-12-months
contributions calendar). The build script turns this JSON into the two
telemetry panels; a workflow refreshes it daily.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import urllib.request

USERNAME = "lunalully"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "telemetry.json")
TOP_LANGS = 5

QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    followers { totalCount }
    contributionsCollection {
      totalCommitContributions
      totalIssueContributions
      totalPullRequestContributions
      totalPullRequestReviewContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def graphql(token: str | None) -> dict:
    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME}})
    if token:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload.encode(),
            headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "telemetry-refresh"},
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    # local fallback: use the authenticated gh CLI
    p = subprocess.run(
        ["gh", "api", "graphql", "--input", "-"],
        input=payload, capture_output=True, text=True, check=True, timeout=60,
    )
    return json.loads(p.stdout)


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    data = graphql(token)
    if data.get("errors"):
        print("GraphQL errors:", data["errors"], file=sys.stderr)
        return 1
    u = data["data"]["user"]
    repos = u["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    forks = sum(n["forkCount"] for n in repos["nodes"])

    langs: dict[str, int] = {}
    for n in repos["nodes"]:
        for e in n["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values())
    ranked = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)
    top = ranked[:TOP_LANGS]
    other_bytes = total - sum(v for _, v in top)

    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    # keep a clean 53-week window for the sparkline
    weeks = weeks[-53:]

    out = {
        "username": USERNAME,
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window": "last 12 months",
        "profile": {
            "followers": u["followers"]["totalCount"],
            "public_repos": repos["totalCount"],
            "stars": stars,
            "forks": forks,
        },
        "activity": {
            "commits": u["contributionsCollection"]["totalCommitContributions"],
            "contributions": cal["totalContributions"],
            "weeks": weeks,
        },
        "languages": {
            "total_bytes": total,
            "items": [{"name": k, "bytes": v, "pct": round(100 * v / total, 1)} for k, v in top]
            + ([{"name": "Others", "bytes": other_bytes, "pct": round(100 * other_bytes / total, 1)}] if other_bytes else []),
        },
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print("wrote", OUT, "| repos", out["profile"]["public_repos"], "stars", stars, "commits", out["activity"]["commits"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
