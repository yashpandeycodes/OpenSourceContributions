import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ["GITHUB_USERNAME"]
TOKEN = os.environ.get("GITHUB_TOKEN", "")

def fetch_prs():
    # Fetches all public PRs authored by you in OTHER people's repos
    url = f"https://api.github.com/search/issues?q=is:pr+author:{USERNAME}+-user:{USERNAME}&sort=created&order=desc&per_page=100"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "OpenSourceContributions-Tracker",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"

    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as res:
        data = json.loads(res.read().decode("utf-8"))
    return data.get("items", [])

def generate_readme(prs):
    total_prs = len(prs)
    merged_prs = sum(1 for pr in prs if pr.get("pull_request", {}).get("merged_at"))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        "<div align='center'>",
        "  <h1>Open Source Contributions</h1>",
        "  <p>A running log of pull requests I've worked on across the open-source ecosystem.</p>",
        f"  <img src='https://img.shields.io/badge/PULL%20REQUESTS-{total_prs}-0969da?style=for-the-badge' alt='Pull Requests' />",
        f"  <img src='https://img.shields.io/badge/MERGED-{merged_prs}-2da44e?style=for-the-badge' alt='Merged' />",
        "</div>\n",
        f"*Last scanned: {now}*\n",
        "| Repository | Pull Request | Status | Date |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for pr in prs:
        repo_url = pr["repository_url"].replace("https://api.github.com/repos/", "https://github.com/")
        repo_name = pr["repository_url"].split("/repos/")[-1]
        title = pr["title"].replace("|", "\\|")
        pr_url = pr["html_url"]
        date = pr["created_at"][:10]

        if pr.get("pull_request", {}).get("merged_at"):
            status = "🟣 Merged"
        elif pr["state"] == "open":
            status = "🟢 Open"
        else:
            continue  # Skips closed/unmerged PRs (remove this line if you want to show them)

        lines.append(f"| [{repo_name}]({repo_url}) | [{title}]({pr_url}) | {status} | {date} |")

    return "\n".join(lines) + "\n"

if __name__ == "__main__":
    prs = fetch_prs()
    readme_content = generate_readme(prs)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
