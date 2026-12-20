#!/usr/bin/env python3
"""Regenerate the README's human contributor avatar gallery from GitHub."""
import json
from html import escape
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlencode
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

    def remember(user, login):
        record = people.setdefault(login.casefold(), {"login": login, "id": None, "prs": []})
        user_id = user.get("id")
        if type(user_id) is int and user_id > 0:
            record["id"] = user_id
        return record

    for entry in contributors:
        login = human_login(entry)
        if login:
            remember(entry, login)
    for pr in pulls:
        if not pr.get("merged_at"):
            continue
        login = human_login(pr.get("user"))
        number = pr.get("number")
        if login and isinstance(number, int) and number > 0:
            record = remember(pr["user"], login)
            record["prs"].append(number)
    return people


def badge(count):
    return f"[![Human contributors](https://img.shields.io/badge/human_contributors-{count}-blue?style=flat-square)](#hall-of-fame)"


def avatar(login, user_id):
    # GitHub sanitizes CSS border-radius in README HTML. Use a PNG circle mask
    # on the public profile image, so the circle works in light and dark mode.
    source = (
        f"https://avatars.githubusercontent.com/u/{user_id}?v=4"
        if type(user_id) is int and user_id > 0
        else f"https://github.com/{login}.png"
    )
    query = urlencode({
        "url": source, "w": 160, "h": 160, "fit": "cover",
        "mask": "circle", "output": "png",
    })
    return escape("https://wsrv.nl/?" + query, quote=True)


def render(readme, repo, people):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise RuntimeError("README contributor markers missing or duplicated")
    before, remainder = readme.split(START)
    previous, after = remainder.split(END)
    owner = repo.split("/")[0].casefold()
    if not people:
        raise RuntimeError("No human contributors returned; refusing to erase the list")
    cards = []
    for key, person in sorted(people.items(), key=lambda pair: (pair[0] != owner, pair[0])):
        login = person["login"]
        profile = f"https://github.com/{login}"
        label = escape(login)
        src = avatar(login, person.get("id"))
        role = "Maintainer" if key == owner else "Contributor"
        prs = sorted(set(person["prs"]))
        detail = role
        if prs:
            if len(prs) == 1:
                pr_url = f"https://github.com/{repo}/pull/{prs[0]}"
            else:
                pr_url = f"https://github.com/{repo}/pulls?" + urlencode({
                    "q": f"is:pr is:merged author:{login}"
                })
            pr_label = f"{len(prs)} PR" + ("s" if len(prs) != 1 else "")
            detail += f' · <a title="{len(prs)} merged pull request(s)" href="{escape(pr_url, quote=True)}">{pr_label}</a>'
        cards.append(
            f'    <td align="center" width="164">\n'
            f'      <a href="{profile}"><img src="{src}" width="80" height="80" alt="{label}"/></a><br/>\n'
            f'      <a href="{profile}"><b>{label}</b></a><br/>\n'
            f'      <sub>{detail}</sub>\n'
            '    </td>'
        )
    gallery = ['<div align="center">', '<table>']
    for offset in range(0, len(cards), 4):
        gallery.extend(["  <tr>", *cards[offset:offset + 4], "  </tr>"])
    gallery.extend(["</table>", "</div>"])
    output = before + START + "\n\n" + "\n".join(gallery) + "\n\n" + END + after
    output, count = BADGE.subn(lambda _: badge(len(cards)), output)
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
