#!/usr/bin/env python3
"""Regenerate the README's human contributor list from GitHub."""
import json
import os
import re
import sys
from pathlib import Path
from urllib.request import Request, urlopen

START = "<!-- CONTRIBUTORS:START -->"
END = "<!-- CONTRIBUTORS:END -->"
BOT_LOGINS = {"copilot", "github-copilot", "github-actions", "dependabot", "renovate", "web-flow"}
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?")
BADGE = re.compile(r"^\[!\[Human contributors\]\(https://img\.shields\.io/badge/human_contributors-\d+-blue\?style=flat-square\)\]\(#hall-of-fame\)$", re.MULTILINE)


def human_login(user):
    if not isinstance(user, dict) or user.get("type") != "User":
        return None
    login = user.get("login")
    if not isinstance(login, str) or not LOGIN.fullmatch(login):
        return None
    if login.casefold() in BOT_LOGINS:
        return None
    return login


def list_pages(repo, endpoint, query, token):
    results = []
    page = 1
    while True:
        url = f"https://api.github.com/repos/{repo}/{endpoint}?per_page=100&page={page}"
        if query:
            url += "&" + query
        request = Request(url, headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "bd-hackathon-archive-contributor-sync",
        })
        with urlopen(request, timeout=30) as response:
            batch = json.load(response)
        if not isinstance(batch, list):
            raise RuntimeError(f"Unexpected API response for {endpoint}")
        results.extend(batch)
        if len(batch) < 100:
            return results
        page += 1


def collect(contributors, pulls):
    people = {}
    for entry in contributors:
        login = human_login(entry)
        if login:
            people.setdefault(login.casefold(), {"login": login, "prs": []})
    for pr in pulls:
        if not pr.get("merged_at"):
            continue
        login = human_login(pr.get("user"))
        number = pr.get("number")
        if login and isinstance(number, int) and number > 0:
            record = people.setdefault(login.casefold(), {"login": login, "prs": []})
            record["prs"].append(number)
    return people


def badge(count):
    return f"[![Human contributors](https://img.shields.io/badge/human_contributors-{count}-blue?style=flat-square)](#hall-of-fame)"


def render(readme, repo, people):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise RuntimeError("README contributor markers missing or duplicated")
    before, remainder = readme.split(START)
    previous, after = remainder.split(END)
    owner = repo.split("/")[0].casefold()
    rows = []
    for key, person in sorted(people.items(), key=lambda pair: (pair[0] != owner, pair[0])):
        login = person["login"]
        row = f"- [@{login}](https://github.com/{login})"
        labels = []
        if key == owner:
            labels.append("Maintainer")
        prs = sorted(set(person["prs"]))
        if prs:
            labels.append(", ".join(f"[PR #{n}](https://github.com/{repo}/pull/{n})" for n in prs))
        if labels:
            row += " — " + " · ".join(labels)
        rows.append(row)
    if not rows:
        raise RuntimeError("No human contributors returned; refusing to erase the list")
    output = before + START + "\n" + "\n".join(rows) + "\n" + END + after
    output, count = BADGE.subn(lambda _: badge(len(rows)), output)
    if count != 1:
        raise RuntimeError("README human contributor badge missing or duplicated")
    return output


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("Invalid repository name")
    token = os.environ["GH_TOKEN"]
    contributors = list_pages(repo, "contributors", "", token)
    pulls = list_pages(repo, "pulls", "state=closed", token)
    people = collect(contributors, pulls)
    readme = Path("README.md")
    current = readme.read_text(encoding="utf-8")
    updated = render(current, repo, people)
    if updated != current:
        readme.write_text(updated, encoding="utf-8")
    print(f"Synced {len(people)} human contributors")


if __name__ == "__main__":
    main()
