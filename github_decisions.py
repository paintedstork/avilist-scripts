#!/usr/bin/env python3

GITHUB_URL = "https://github.com/aviantaxonomy/English-names/issues?q=is%3Aissue%20state%3Aclosed%20label%3A2026"

MYTOKEN = ""

import csv
import os
from urllib.parse import urlparse, parse_qs, unquote

import requests


def parse_search_url(search_url):
    """
    Extract owner, repo, state and labels from a GitHub issue search URL.
    """

    parsed = urlparse(search_url)

    parts = parsed.path.strip("/").split("/")

    if len(parts) < 3 or parts[2] != "issues":
        raise ValueError("This does not appear to be a GitHub Issues URL.")

    owner = parts[0]
    repo = parts[1]

    query = parse_qs(parsed.query)
    q = unquote(query.get("q", [""])[0])

    state = "open"
    labels = []

    for item in q.split():

        if item.startswith("state:"):
            state = item.split(":", 1)[1]

        elif item.startswith("label:"):
            labels.append(item.split(":", 1)[1])

    return owner, repo, state, labels


def fetch_issues(owner, repo, state, labels):

    headers = {
        "Authorization": f"Bearer {MYTOKEN}",
        "Accept": "application/vnd.github+json",
    }

    issues = []

    page = 1

    while True:

        url = f"https://api.github.com/repos/{owner}/{repo}/issues"

        params = {
            "state": state,
            "labels": ",".join(labels),
            "per_page": 100,
            "page": page,
            "sort": "created",
            "direction": "asc",
        }

        r = requests.get(url, headers=headers, params=params)
        r.raise_for_status()

        data = r.json()

        if not data:
            break

        for issue in data:

            # Skip pull requests
            if "pull_request" in issue:
                continue

            issues.append({
                "Number": issue["number"],
                "Title": issue["title"],
                "URL": issue["html_url"],
            })

        page += 1

    return issues


def download_issue(issue, owner, repo):

    headers = {
        "Authorization": f"Bearer {MYTOKEN}",
        "Accept": "application/vnd.github+json",
    }

    number = issue["Number"]

    issue_url = f"https://api.github.com/repos/{owner}/{repo}/issues/{number}"

    r = requests.get(issue_url, headers=headers)
    r.raise_for_status()

    data = r.json()

    # Download ALL comments (handles pagination)

    comments = []
    page = 1

    while True:

        r = requests.get(
            data["comments_url"],
            headers=headers,
            params={
                "per_page": 100,
                "page": page
            }
        )

        r.raise_for_status()

        batch = r.json()

        if not batch:
            break

        comments.extend(batch)

        page += 1

    os.makedirs("issues", exist_ok=True)

    safe_title = "".join(
        c for c in data["title"]
        if c.isalnum() or c in " -_"
    ).rstrip()

    filename = os.path.join(
        "issues",
        f"{number:03d} - {safe_title}.md"
    )

    with open(filename, "w", encoding="utf-8") as f:

        f.write("---\n")
        f.write(f"number: {number}\n")
        f.write(f"title: {data['title']}\n")
        f.write(f"state: {data['state']}\n")
        f.write(f"created: {data['created_at']}\n")
        f.write(f"closed: {data['closed_at']}\n")
        f.write(f"author: {data['user']['login']}\n")
        f.write(f"url: {data['html_url']}\n")
        f.write("labels:\n")

        for label in data["labels"]:
            f.write(f"  - {label['name']}\n")

        f.write("---\n\n")

        f.write("# Original Issue\n\n")

        if data["body"]:
            f.write(data["body"])
        else:
            f.write("*No description*")

        f.write("\n\n")

        for i, comment in enumerate(comments, start=1):

            f.write("\n---\n\n")

            f.write(f"## Comment {i}\n\n")

            f.write(f"**Author:** {comment['user']['login']}\n\n")

            f.write(f"**Date:** {comment['created_at']}\n\n")

            f.write(comment["body"] or "*Empty comment*")

            f.write("\n")


def main():

    global MYTOKEN

    with open("token.txt") as f:
        MYTOKEN = f.read().strip()

    owner, repo, state, labels = parse_search_url(GITHUB_URL)

    print(f"Repository : {owner}/{repo}")
    print(f"State      : {state}")
    print(f"Labels     : {', '.join(labels)}")

    issues = fetch_issues(owner, repo, state, labels)

    print(f"\nFound {len(issues)} issues.\n")

    for issue in issues:
        print(f"Downloading #{issue['Number']} - {issue['Title']}")
        download_issue(issue, owner, repo)

    outfile = f"{repo}_issues.csv"

    with open(outfile, "w", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=["Number", "Title", "URL"]
        )

        writer.writeheader()
        writer.writerows(issues)

    print(f"\nSaved {outfile}")
    print(f"Downloaded {len(issues)} markdown files into ./issues/")


if __name__ == "__main__":
    main()
    