import requests

from backend.config import GITHUB_API_URL, GITHUB_TOKEN

session = requests.Session()

session.headers.update({
    "Accept": "application/vnd.github+json",
    "X-Github-Api-Version": "2026-03-10"
})

if GITHUB_TOKEN:
    session.headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

def _request(url: str, params: None) -> requests.Response:
    if not url.startswith(f"{GITHUB_API_URL}/"):
        raise ValueError("Invalid Github API URL")

    response = session.get(
        url,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    return response


def github_request(endpoint: str, params= None):
    url = f"{GITHUB_API_URL}{endpoint}"

    return _request(url, params).json()

def get_authenticated_user():
    return github_request("/user")

def get_repository(owner: str, repo: str) -> dict:
    return github_request(f"/repos/{owner}/{repo}")

#for fetching any particular issue with the issue number
def get_issue(owner: str, repo: str, issue_number: int) -> dict:
    if issue_number <= 0:
        raise ValueError("Issue number must be valid !!!")
    
    endpoint = f"/repos/{owner}/{repo}/issues/{issue_number}"

    issue = github_request(endpoint)

    if "pull_request" in issue:
        raise ValueError("The given Number belongs to pull request !!")

    return issue

#fetches only one page
def get_issues(owner: str, repo: str, state: str ="open", page: int = 1, per_page: int = 30) -> list[dict]:
    endpoint = f"/repos/{owner}/{repo}/issues"

    params = {
        "state" : state,
        "page": page,
        "per_page": per_page
    }

    issues = github_request(endpoint, params= params)

    return [
        issue for issue in issues
        if "pull_request" not in issue
    ]

def get_issue_comments(owner: str, repo: str, issue_number: int, page: int = 1, per_page: int = 30) -> list[dict]:

    #python concatinates these adjacent strings
    endpoint = (
        f"/repos/{owner}/{repo}"
        f"/issues/{issue_number}/comments"
    )

    params = {
        "page": page,
        "per_page": per_page
    }

    return github_request(endpoint, params=params)

def get_paginated_results(endpoint: str, params=None, max_pages: int = 10) -> list[dict]:
    results = []

    url = f"{GITHUB_API_URL}{endpoint}"

    params = dict(params or {})

    params.setdefault("per_page", 100)

    for _ in range(max_pages):
        response = _request(url, params)

        results.extend(response.json())

        url = response.links.get("next", {}).get("url")

        if not url:
            return results

        params = None

    raise RuntimeError("Pagination Limit Reached")

#for fetching paginated result of issues 
def get_all_issues(owner: str, repo: str, state: str = "open") -> list[dict]:

    endpoint = f"/repos/{owner}/{repo}/issues"

    issues = get_paginated_results(
        endpoint,
        params= {"state": state}
    )

    return [
        issue for issue in issues
        if "pull_request" not in issue
    ]

#paginated comments
def get_all_issue_comments(owner: str, repo: str, issue_number: int) -> list[dict]:

    endpoint = (
        f"/repos/{owner}/{repo}"
        f"/issues/{issue_number}/comments"
    )

    return get_paginated_results(endpoint)

def get_issue_context(owner: str, repo: str, issue_number: int) -> dict:

    issue = get_issue(owner, repo, issue_number)

    comments = get_all_issue_comments(owner, repo, issue_number)

    issue_context = {
        "repository": f"{owner}/{repo}",
        "issue_number": issue["number"],
        "title": issue["title"],
        "description": issue.get("body") or "",
        "state": issue["state"],
        "labels": [
            label["name"] for label in issue["labels"]
        ],
        "comments": [
            {
                "author": comment["user"]["login"],
                "body": comment["body"]
            }
            for comment in comments
        ]
    }

    return issue_context

def get_all_bug_issues(owner: str, repo: str) -> list[dict]:
    endpoint = f"/repos/{owner}/{repo}/issues"

    params = {
        "state": "open",
        "labels": "bug"
    }

    return get_paginated_results(
        endpoint, 
        params= params
    )

def create_pull_request(
    owner: str,
    repo: str,
    title: str,
    body: str,
    head: str,
    base: str
) -> dict:

    url = (
        f"{GITHUB_API_URL.rstrip('/')}"
        f"/repos/{owner}/{repo}/pulls"
    )

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    payload = {
        "title": title,
        "body": body,
        "head": head,
        "base": base
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    return response.json()

